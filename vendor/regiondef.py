"""Soner og grenser for Khepri v2 flow-tracing (2025). EIC-koder fra entsoe.mappings.Area (entsoe-py 0.8.0).

NB: entsoe.mappings.NEIGHBOURS er foreldet (bruker DE_AT_LU, IT_BRNN m.fl.), så grenselisten er kuratert
for 2025-budområdene (DE_LU, AT separat; IT: NORD/CNOR/CSUD/SUD/CALA/SICI/SARD). Fysisk flyt A11 hentes
begge retninger; par uten data får status no_data i manifestet (ikke gjettet).
"""
from entsoe.mappings import Area

# id -> (rolle)   "kjerne" = ENTSO-E-synkronområde/marked, "utkant" = UA/MD/TR (ENTSO-E-data kan være tynn)
ZONES = ["AL","AT","BA","BE","BG","CH","CZ","DE_LU","DK_1","DK_2","EE","ES","FI","FR","GB","GR","HR","HU",
         "IE_SEM","IT_NORD","IT_CNOR","IT_CSUD","IT_SUD","IT_CALA","IT_SICI","IT_SARD","LT","LV","MD","ME","MK",
         "MT","NL","NO_1","NO_2","NO_3","NO_4","NO_5","PL","PT","RO","RS","SE_1","SE_2","SE_3","SE_4","SI","SK",
         "TR","UA","XK"]
FRINGE = {"MD","TR","UA","XK"}
NO_A75 = {"GB"}          # GB publiserer ikke A75 etter 2021 -> egen kilde (Elexon/NESO)
ISOLATED = {"CY": "ingen sammenkobling; utelatt"}

BORDERS = """NO_1-NO_2 NO_1-NO_3 NO_1-NO_5 NO_1-SE_3 NO_2-NO_5 NO_2-DK_1 NO_2-DE_LU NO_2-NL NO_2-GB NO_3-NO_4
NO_3-NO_5 NO_3-SE_2 NO_4-SE_1 NO_4-SE_2 NO_4-FI SE_1-SE_2 SE_1-FI SE_2-SE_3 SE_3-SE_4 SE_3-FI SE_3-DK_1
SE_4-DK_2 SE_4-DE_LU SE_4-PL SE_4-LT DK_1-DK_2 DK_1-DE_LU DK_2-DE_LU DK_1-NL DK_1-GB FI-EE EE-LV LV-LT LT-PL
PL-DE_LU PL-CZ PL-SK PL-UA CZ-DE_LU CZ-AT CZ-SK AT-DE_LU AT-CH AT-HU AT-SI AT-IT_NORD CH-DE_LU CH-FR
CH-IT_NORD DE_LU-FR DE_LU-BE DE_LU-NL FR-BE FR-ES FR-GB FR-IT_NORD BE-NL BE-GB NL-GB ES-PT GB-IE_SEM SI-HR
SI-HU SI-IT_NORD HR-HU HR-BA HR-RS HU-SK HU-RO HU-RS HU-UA RO-BG RO-RS RO-UA RO-MD SK-UA BG-GR BG-MK BG-RS
BG-TR GR-AL GR-MK GR-TR GR-IT_SUD MK-RS MK-XK AL-ME AL-XK ME-RS ME-BA ME-XK ME-IT_SUD BA-RS RS-XK MD-UA
IT_NORD-IT_CNOR IT_CNOR-IT_CSUD IT_CNOR-IT_SARD IT_CSUD-IT_SARD IT_CSUD-IT_SUD IT_SUD-IT_CALA IT_CALA-IT_SICI
IT_SICI-MT""".split()
BORDERS = [tuple(b.split("-", 1)) if b.count("-") == 1 else None for b in BORDERS]
# IDer med '-' i navn finnes ikke (bruker _), så split er entydig.

# Grenser ut av området: (a, b, forventet datakilde for motsiden)
OUTSIDE = [("EE","RU"),("LV","RU"),("FI","RU"),("NO_4","RU"),("LT","BY"),("LT","RU_KGD"),("PL","BY"),("UA","BY"),("UA","RU")]

def eic(z): return Area[z].code
