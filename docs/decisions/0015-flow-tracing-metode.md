# ADR-0015: Flow-tracing method for the consumption-based layer

- **Status:** **Accepted 2026-09-22** (var Proposed til da)
- **Date:** 2026-09-21
- **Builds on:** ADR-0001 (production-based CI), ADR-0010 (balancing, Proposed)
- **Relates to:** ADR-0012 (resolution alignment)

## Context

ADR-0010 already documents one tracing input: INATECH's aggregated coupling flow
tracing, where nodal injections are net positions and no load enters the
construction. This ADR is about the alternative — running the tracing ourselves.

**Two candidate methods.** Bialek's proportional sharing assumes that power
entering a node is distributed to outgoing lines in proportion to their flows.
Tranberg et al. (2019), *Energy Strategy Reviews* 26:100367, apply it to
European electricity and derive hourly consumption-based intensities per zone.
Both rest on the same proportional-sharing axiom; Tranberg is the applied form.

**Tooling.** `FRESNA/netallocation` (★17, last push 2023-07-19) implements flow
and transmission-cost allocation for PyPSA networks. It is not under
`PyPSA/netallocation` and has had no push in over two years. Tranberg's own code
was not located in a public repository. **Neither is installed here.**

**Physical versus commercial flow.** This is the decisive fork and it is already
recorded: MASTER_KHEPRI L1029 notes that our upstream input is `commercial flows
total`, not physical, and that Electricity Maps uses physical flow. Proportional
sharing is a statement about physical power on a network. Applying it to
commercial schedules traces contracts, not electrons. ENTSO-E publishes both:
A11 is physical flow, A09-family is scheduled commercial exchange.

## Decision

**Taken 2026-09-22: opsjon 2.** Vi kjører proporsjonal deling selv på **A11 fysiske
flyter**, over **hele ENTSO-E-regionen** (51 budområder, 103 grensepar, 8 760 timer),
ikke på et to-ledds utsnitt.

Tre opsjoner var oppe:

1. Adopt INATECH's aggregated tracing as it stands (ADR-0010 path). — **ikke valgt**;
   den leverer en nettoimportmiks, ikke en forbruksmiks (se ADR-0010).
2. **Run proportional sharing ourselves on A11 physical flows. — VALGT.**
3. Run it on commercial schedules and state the difference explicitly. — **ikke valgt
   som hovedløp**; beholdes som sensitivitet. Proporsjonal deling er et utsagn om
   fysisk kraft på et nett; anvendt på kommersielle planer sporer den kontrakter,
   ikke elektroner.

**Begrunnelse for at valget kunne tas nå.** De tre åpne punktene nederst er lukket:
`netallocation` trengs ikke (vi implementerte selv, uten avhengigheten); A11-dekningen
er målt (2,05 % retning-timer NaN, hvorav 95 % er fire IT/ME-retninger uten data i det
hele tatt — nordisk-relevante hull er 13 timer på DK1↔DK2 og DK1↔GB); og GB-generering
etter 2021 er etablert fra Elexon BMRS FUELHH + NESO. Implementasjonen er kryssjekket
tre veier (LU mot iterativ proporsjonal deling 1,1e-12 over 438 839 sone-timer;
uavhengig gjenoppbygd input; fysisk invariant Σ_i C_i·m_ik = Σ_i G_ik til 2,8e-16), og
validert eksternt mot Googles publiserte regiontall (`~/dev/google-region-carbon-check`).

## Consequences of deferring

The production-based layer is unaffected; it does not depend on this. Nothing
downstream is blocked except the consumption-based layer, which ADR-0010 already
records as gated.

## Open

- Whether `netallocation` is maintained enough to depend on.
- Whether A11 coverage is complete for the two-hop region (see fetch manifest).
- GB generation after 2021 is not in ENTSO-E; source not yet established.
