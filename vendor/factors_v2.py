"""Faktorsett for det forbruksbaserte laget. Sett (a) = ADR-0001, sett (b) = ADR-0016.

Tracingen kjører på FYSISK energi med alle typer; faktorsettene påføres først på
den sporede miksen (ADR-0016). Eksklusjon skjer derfor i siste ledd.
"""
import os
import sys

from khepri.factors import FACTORS as _AR5_LIFECYCLE  # noqa: E402
from khepri.factors import EXCLUDED_NO_VERIFIED_FACTOR as _EXCL_V1  # noqa: E402

# ---------------------------------------------------------------- sett (a)
# ADR-0001: IPCC AR5 Annex III Tabell A.III.2, kolonne "Lifecycle emissions", median.
FACTORS_A = dict(_AR5_LIFECYCLE)
KILDE_A = "IPCC AR5 Annex III Tabell A.III.2, livsløpsmedian (ADR-0001)"

# ---------------------------------------------------------------- sett (b)
# ADR-0016: SAMME tabell, kolonnen "Direct emissions", median. Lest ordrett fra
# primærkilden (sha256 dec39383e03caf843f833ad8f4b373f72be3b86ada6d826bd172e8955ffe24c2).
FACTORS_B = {
    "Fossil Hard coal":                760,  # Coal — PC, direct median (670/760/870)
    "Fossil Gas":                      370,  # Gas — Combined Cycle, direct median (350/370/490)
    "Geothermal":                        0,  # Geothermal, direct 0
    "Hydro Water Reservoir":             0,  # Hydropower, direct 0
    "Hydro Run-of-river and poundage":   0,
    "Hydro Pumped Storage":              0,  # PROXY som i (a): Hydropower-raden
    "Nuclear":                           0,  # Nuclear, direct 0
    "Solar":                             0,  # Solar PV — utility, direct 0
    "Wind Onshore":                      0,  # Wind onshore, direct 0
    "Wind Offshore":                     0,  # Wind offshore, direct 0
    "Marine":                            0,  # Ocean, direct 0
}
KILDE_B = "IPCC AR5 Annex III Tabell A.III.2, kolonne 'Direct emissions', median (ADR-0016)"

# (b′) FLAGGET KONVENSJON, ikke en AR5-verdi: biogent CO2 regnet som nøytralt.
# Brukes kun som egen kolonne ved sammenligning mot operatørtall. ADR-0016 pkt. 4.
FACTORS_B_BIOGEN0 = dict(FACTORS_B, **{"Biomass": 0})

# ------------------------------------------------- ekskluderte typer per sett
# (a): v1s liste + de fossile uten AR5-rad (materielle i regionen, ikke i Norden).
FOSSIL_UTEN_AR5_RAD = {
    "Fossil Brown coal/Lignite", "Fossil Oil shale", "Fossil Coal-derived gas", "Fossil Peat",
}
EXCLUDED_A = set(_EXCL_V1) | FOSSIL_UTEN_AR5_RAD
# (b): i tillegg biomasse (A.III.2 gir 'n. a.') og olje (ingen rad i det hele tatt).
EXCLUDED_B = EXCLUDED_A | {"Biomass", "Fossil Oil"}
EXCLUDED_B_BIOGEN0 = EXCLUDED_B - {"Biomass"}

# ------------------------------------------------------ sensitivitet (gulv)
# ADR-0016 pkt. 2: flaggede GULV-proxyer, aldri primær. 820 = kull-ekvivalent gulv.
SENS_PROXY = {
    "Fossil Brown coal/Lignite": 820, "Fossil Oil shale": 820,
    "Fossil Coal-derived gas": 820, "Fossil Peat": 820,
    "Waste": 580, "Other": 475,
    # «Other renewable» FJERNET 2026-09-22: i NO3/NO4 er kategorien spillvarme fra
    # smelteverk, ikke biomasse (V2_STATE § «Funn 2026-09-22»). 230 var empirisk feil.
    # v1s egen SENSITIVITY_PROXY i src/khepri/factors.py er urørt — den er publisert.
}
FACTORS_A_SENS = dict(FACTORS_A, **SENS_PROXY)
FACTORS_B_SENS = dict(FACTORS_B, **SENS_PROXY, **{"Biomass": 230, "Fossil Oil": 650})

# Ikke produksjon (ADR-0001/ci.py): utladning fra lager er produsert et annet sted.
NOT_GENERATION = frozenset({"Energy storage"})
# Ukjent opprinnelse: nettoeksport fra soner uten A75 (AL, MT, TR, UA).
UNKNOWN = "UNKNOWN_ORIGIN"

SETT = {
    "a_livslop":      (FACTORS_A, EXCLUDED_A, KILDE_A),
    "b_direkte":      (FACTORS_B, EXCLUDED_B, KILDE_B),
    "b_biogen0":      (FACTORS_B_BIOGEN0, EXCLUDED_B_BIOGEN0,
                       "FLAGGET KONVENSJON: (b) med biomasse = 0, ikke en AR5-verdi"),
    "a_sensitivitet": (FACTORS_A_SENS, set(),
                       "(a) + flaggede GULV-proxyer (lignitt/torv/oljeskifer/koksgass 820, waste 580, other 475)"),
    "b_sensitivitet": (FACTORS_B_SENS, set(),
                       "(b) + flaggede GULV-proxyer, biomasse 230, olje 650"),
}

# ---------------------------------------------------------------- sett (c)
# EM-REPLIKA: Electricity Maps' EGNE publiserte faktorer og mapping, brukt som
# referanse når Googles tall (som bygger på EM) skal etterprøves.
#   Faktorer: config/defaults.yaml, sha256 b14dfa059ef6b958025ba794143402477e234333cbb6ba54b8d1c436e5f19519
#     livsløp kilde "IPCC 2014" (= AR5), direkte: biomass 0, coal 760, gas 370, oil 406, unknown 575
#   Mapping: electricitymap/contrib/parsers/ENTSOE.py:120-134,
#     sha256 933ceb0a87731828e3f304f1687a80792aceba9908363268cf44f410eedae1ee
#     BIOMASS=[B01,B17]  COAL=[B02,B05,B07,B08]  GAS=[B03,B04]  OIL=[B06]
#     UNKNOWN=[B20,B13,B15]  SOLAR=[B16]  WIND=[B18,B19]  HYDRO=[B11,B12]
# MERK: ingen kategori ekskluderes hos EM — «Other»/«Other renewable»/«Marine»
# bærer unknown = 700/575, og torv bærer kull. Det er hele forskjellen mot (a)/(b).
_EM = {  # ENTSO-E-navn -> (livsløp, direkte)
    "Biomass": (230, 0), "Waste": (230, 0),
    "Fossil Brown coal/Lignite": (820, 760), "Fossil Hard coal": (820, 760),
    "Fossil Oil shale": (820, 760), "Fossil Peat": (820, 760),
    "Fossil Coal-derived gas": (490, 370), "Fossil Gas": (490, 370),
    "Geothermal": (38, 0), "Hydro Run-of-river and poundage": (24, 0),
    "Hydro Water Reservoir": (24, 0), "Hydro Pumped Storage": (24, 0),
    "Nuclear": (12, 0), "Fossil Oil": (650, 406), "Solar": (45, 0),
    "Wind Offshore": (11, 0), "Wind Onshore": (11, 0),
    "Marine": (700, 575), "Other": (700, 575), "Other renewable": (700, 575),
}
FACTORS_C_LIV = {k: v[0] for k, v in _EM.items()}
FACTORS_C_DIR = {k: v[1] for k, v in _EM.items()}
SETT["c_em_livslop"] = (FACTORS_C_LIV, set(),
                        "Electricity Maps' egne faktorer (defaults.yaml, livsløp = IPCC 2014) + deres ENTSOE.py-mapping")
SETT["c_em_direkte"] = (FACTORS_C_DIR, set(),
                        "Electricity Maps' egne faktorer (defaults.yaml, direkte) + deres ENTSOE.py-mapping")
