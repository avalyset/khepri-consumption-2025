"""Steg 4 — uavhengig kryssjekk av flow-tracingen.

Kryssjekk-doktrinen: to implementasjoner validerer bare der spesifikasjonene
skiller lag. Derfor testes tre ting som peker hver sin vei:

  TEST 1 — SOLVER. Primærløpet løser (diag(T) − Fᵀ) M = G med LU-faktorisering
    (`np.linalg.solve`, 21 høyresider). Her løses det samme systemet med
    ITERATIV PROPORSJONAL DELING — fikspunktiterasjonen
        c⁽ⁿ⁺¹⁾ = (b + Fᵀ c⁽ⁿ⁾) / T
    som er den fysiske lesningen av proporsjonal deling: kraft propagerer hopp
    for hopp gjennom nettet. Ingen faktorisering, ingen pivotering, ingen
    matriseinvers. Matematisk er dette Neumann-rekken til den inverse; numerisk
    er det en helt annen vei fram.

  TEST 2 — INPUTBYGGING. G og Fm bygges her på nytt fra prep-filene med egen
    kode, og resultatet sammenlignes mot de lagrede per-sone-seriene fra
    primærløpet. Det tester ledningen fra disk til matrise, ikke bare løseren.

  TEST 3 — FYSISK INVARIANT (den cellen der kolonnene peker motsatt). Verken
    solver eller inputbygging er konstruert for å oppfylle
        Σ_i C_i · m_ik = Σ_i G_ik      (all produsert energi av type k
                                        forbrukes et sted i regionen)
    Den følger av at systemet er riktig satt opp i det hele tatt, og brytes hvis
    fortegn, transponering eller eksportklipp er feil. En replikasjon som bare
    gjentar samme feil vil IKKE bestå denne.

Løpet er lesende: ingenting i output/2025 overskrives.
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regiondef as R  # noqa: E402
import factors_v2 as FV  # noqa: E402

PREP = "/Volumes/Vault/khepri-data/flowtracing/prep/2025"
OUT = "/Volumes/Vault/khepri-data/flowtracing/output/2025"
MAX_ITER, TOL = 5000, 1e-13


def bygg_input():
    """Uavhengig gjenoppbygging av G og Fm fra prep-filene."""
    gen = {}
    for z in R.ZONES:
        p = f"{PREP}/gen/gen_{z}.csv"
        if os.path.exists(p):
            d = pd.read_csv(p, index_col=0, parse_dates=True)
            gen[z] = d[[c for c in d.columns if c not in FV.NOT_GENERATION]]
    flows = pd.read_csv(f"{PREP}/flows_hourly.csv", index_col=0, parse_dates=True)
    hours, zones = flows.index, R.ZONES
    H, nz = len(hours), len(zones)
    types = sorted({c for d in gen.values() for c in d.columns}) + [FV.UNKNOWN]

    G = np.zeros((H, nz, len(types)))
    for iz, z in enumerate(zones):
        if z not in gen:
            continue
        for k, t in enumerate(types):
            if t in gen[z].columns:
                G[:, iz, k] = np.clip(np.nan_to_num(gen[z][t].to_numpy()), 0, None)

    Fm = np.zeros((H, nz, nz))
    for ia, a in enumerate(zones):
        for ib, b in enumerate(zones):
            if (a, b) not in R.BORDERS and (b, a) not in R.BORDERS:
                continue
            if ia >= ib:
                continue
            f1 = np.nan_to_num(flows[f"{a}__{b}"].to_numpy()) if f"{a}__{b}" in flows else np.zeros(H)
            f2 = np.nan_to_num(flows[f"{b}__{a}"].to_numpy()) if f"{b}__{a}" in flows else np.zeros(H)
            d = f1 - f2
            Fm[:, ia, ib], Fm[:, ib, ia] = np.maximum(d, 0), np.maximum(-d, 0)

    ku = types.index(FV.UNKNOWN)
    for iz, z in enumerate(zones):
        if z not in gen:
            G[:, iz, ku] = np.maximum(Fm[:, iz, :].sum(1) - Fm[:, :, iz].sum(1), 0)

    # samme eksportklipp som primærløpet (garanterer C >= 0 og invertibilitet)
    P = G.sum(2)
    for h in range(H):
        e, T = Fm[h].sum(1), P[h] + Fm[h].sum(0)
        o = e > T + 1e-9
        if o.any():
            Fm[h] *= np.where(o, np.divide(T, e, out=np.ones_like(T), where=e > 0), 1.0)[:, None]
    return G, Fm, types, zones, hours


def iterativ(b, Fm, T, aktiv):
    """Fikspunkt: c = (b + Fᵀc)/T. Returnerer (c, iterasjoner, residual)."""
    H, nz, nb = b.shape
    c = np.where(T[:, :, None] > 0, b / np.where(T[:, :, None] > 0, T[:, :, None], 1), 0.0)
    Ft = np.transpose(Fm, (0, 2, 1))
    inv_T = np.divide(1.0, T, out=np.zeros_like(T), where=T > 0)
    for it in range(1, MAX_ITER + 1):
        ny = (b + Ft @ c) * inv_T[:, :, None]
        ny = np.where(aktiv[:, :, None], ny, 0.0)
        d = np.max(np.abs(ny - c))
        c = ny
        if d < TOL:
            return c, it, d
    return c, MAX_ITER, d


def main():
    G, Fm, types, zones, hours = bygg_input()
    H, nz = len(hours), len(zones)
    P, imp = G.sum(2), Fm.sum(1)
    T = P + imp
    aktiv = T > 1e-9
    C = T - Fm.sum(2)
    print(f"input: {H} timer, {nz} soner, {len(types)} typer")

    # --- TEST 1: iterativ proporsjonal deling vs. primærløpets matriseløsning ---
    rapport = {}
    for navn in ["a_livslop", "b_direkte"]:
        fac, excl, _ = FV.SETT[navn]
        f = np.array([fac.get(t, 0.0) if (t in fac and t not in excl) else 0.0 for t in types])
        incl = np.array([(t in fac) and (t not in excl) for t in types], dtype=float)
        b = np.stack([G @ f, G @ incl], axis=2)          # 2 høyresider: utslippsrate, inkludert andel
        c, it, res = iterativ(b, Fm, T, aktiv)
        e, s = c[:, :, 0], c[:, :, 1]
        ci_it = np.divide(e, s, out=np.full((H, nz), np.nan), where=s > 1e-12)
        ci_it[~aktiv] = np.nan
        print(f"[{navn}] iterasjoner={it} residual={res:.2e}")

        # TEST 1a — SOLVER ISOLERT: LU-faktorisering i minnet, samme input, samme 2 høyresider.
        lu = np.full((H, nz, 2), np.nan)
        for h in range(H):
            act = aktiv[h]
            if not act.any():
                continue
            A = np.diag(T[h][act]) - Fm[h][np.ix_(act, act)].T
            lu[h, act] = np.linalg.solve(A, b[h][act])
        e2, s2 = lu[:, :, 0], lu[:, :, 1]
        ci_lu = np.divide(e2, s2, out=np.full((H, nz), np.nan), where=s2 > 1e-12)
        mm = np.isfinite(ci_lu) & np.isfinite(ci_it)
        d_solver = np.abs(ci_lu[mm] - ci_it[mm])
        print(f"   TEST 1a solver isolert (LU vs iterativ, i minnet): maks |avvik| "
              f"{d_solver.max():.3e} gCO2eq/kWh over {mm.sum():,} sone-timer")

        prim = np.full((H, nz), np.nan)
        for iz, z in enumerate(zones):
            p = f"{OUT}/soner/{z}_2025.csv"
            if os.path.exists(p):
                prim[:, iz] = pd.read_csv(p, index_col=0, parse_dates=True)[
                    f"ci_forbruk_{navn}"].to_numpy()
        m = np.isfinite(prim) & np.isfinite(ci_it)
        absd = np.abs(prim[m] - ci_it[m])
        rel = absd / np.maximum(np.abs(prim[m]), 1e-9)
        i = int(np.argmax(absd))
        hh, zz = np.where(m)[0][i], np.where(m)[1][i]
        rapport[navn] = dict(n=int(m.sum()), maks_abs=float(absd.max()),
                             maks_rel=float(rel.max()), median_abs=float(np.median(absd)),
                             verste=f"{zones[zz]} {hours[hh]}",
                             kun_prim=int((np.isfinite(prim) & ~np.isfinite(ci_it)).sum()),
                             kun_iter=int((~np.isfinite(prim) & np.isfinite(ci_it)).sum()),
                             solver_maks_abs=float(d_solver.max()))
        print(f"   TEST 2 mot lagret primærutdata ({m.sum():,} sone-timer) · maks |avvik| "
              f"{absd.max():.3e} gCO2eq/kWh · maks relativt {rel.max():.3e} · "
              f"verste celle {zones[zz]} {hours[hh]}")

    # --- TEST 3: fysisk invariant, Σ_i C_i·m_ik = Σ_i G_ik per type og time ---
    # (løses med full miks på et utvalg timer: hver 24. time = 365 døgnpunkter)
    prove = np.arange(0, H, 24)
    verst = 0.0
    for h in prove:
        act = aktiv[h]
        A = np.diag(T[h][act]) - Fm[h][np.ix_(act, act)].T
        M = np.linalg.solve(A, G[h][act])
        forbrukt = (C[h][act][:, None] * M).sum(0)
        produsert = G[h][act].sum(0)
        n = max(produsert.sum(), 1e-9)
        verst = max(verst, float(np.max(np.abs(forbrukt - produsert)) / n))
    print(f"\nTEST 3 invariant Σ_i C_i·m_ik = Σ_i G_ik: største relative brudd "
          f"{verst:.2e} over {len(prove)} prøvetimer")
    return rapport, verst


if __name__ == "__main__":
    main()
