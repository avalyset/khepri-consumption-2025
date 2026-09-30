# ADR-0016: Direkte (operasjonelle) utslippsfaktorer for det forbruksbaserte laget

- **Status:** Proposed — UTKAST, ikke besluttet
- **Date:** 2026-09-22
- **Builds on:** [ADR-0001](0001-ci-beregningsmetode.md) (livsløpsfaktorer, produksjonsbasert CI), [ADR-0002](0002-nan-materialitetsterskel.md) (NaN er genuint manglende)
- **Relates to:** [ADR-0010](0010-balansering-forbrukslag.md), [ADR-0015](0015-flow-tracing-metode.md)

## Kontekst

Det forbruksbaserte laget beregnes med to faktorsett, slik at resultatet kan
sammenlignes både med litteraturen (livsløp) og med operatørenes egne tall
(operasjonelt). Sett (a) er uendret fra ADR-0001. Dette ADR-et fastsetter sett (b).

**Hvorfor (b) trengs.** Google oppgir for hver skyregion «Grid carbon intensity
(gCO2eq/kWh)» og definerer den som *"the average operational gross emissions per
unit of energy from the grid"* (`GoogleCloudPlatform/region-carbon-info`, README,
lest 2026-09-22). *Operational* er direkte utslipp, ikke livsløp. En
etterprøving mot Google på livsløpsbasis ville sammenligne to ulike størrelser.

## Beslutning (Proposed)

### Kilde

**IPCC WG3 AR5 Annex III, Tabell A.III.2**, kolonnen **«Direct emissions —
Min / Median / Max»**, medianverdien. Samme tabell og samme primærkilde som
ADR-0001 bruker for livsløpskolonnen, lastet ned på nytt 2026-09-22 til
`/Volumes/Vault/khepri-data/flowtracing/kilder/ipcc_wg3_ar5_annex-iii.pdf`,
757 191 byte, **sha256 `dec39383e03caf843f833ad8f4b373f72be3b86ada6d826bd172e8955ffe24c2`
— byte-identisk med hashen `src/khepri/factors.py` allerede registrerer.**
Verdiene er lest ordrett fra tabellen (`pdftotext -layout`, s. 1335):

| Rad i A.III.2 | Direct (min/median/max) | ENTSO-E-type | Faktor (b) |
|---|---|---|---:|
| Coal — PC | 670 / **760** / 870 | Fossil Hard coal | 760 |
| Gas — Combined Cycle | 350 / **370** / 490 | Fossil Gas | 370 |
| Geothermal | 0 | Geothermal | 0 |
| Hydropower | 0 | Hydro Water Reservoir / Run-of-river / Pumped Storage | 0 |
| Nuclear | 0 | Nuclear | 0 |
| Solar PV — utility | 0 | Solar | 0 |
| Wind onshore | 0 | Wind Onshore | 0 |
| Wind offshore | 0 | Wind Offshore | 0 |
| Ocean | 0 | Marine | 0 |

### Typer uten direkte median — EKSKLUDERT fra primær (b)

Samme disiplin som ADR-0001 Decision 2: en faktor som ikke finnes i kilden blir
ikke oppfunnet.

- **Biomasse.** A.III.2 oppgir `n. a.` for både «Biomass — cofiring» og
  «Biomass — dedicated», med fotnote ii ordrett: *«Direct emissions from biomass
  combustion at the power plant are positive and significant, but should be seen
  in connection with the CO2 absorbed by growing plants.»* Kilden sier altså
  eksplisitt at direkte biomasseutslipp er **positive og betydelige**, men gir
  ingen median. Biomasse er derfor ekskludert fra primær (b).
  **Retning er kjent: eksklusjonen trekker (b) NED i biomassetunge soner (FI, SE, DK, GB).**
- **Fossil Oil.** A.III.2 har ingen oljerad i det hele tatt (samme funn som
  ADR-0001). Ekskludert fra (b); i (a) bærer den en flagget tilnærming på 650.
- **Fossil Brown coal/Lignite, Fossil Oil shale, Fossil Coal-derived gas,
  Fossil Peat.** Ingen egen AR5-rad. Ekskludert fra primær i **begge** sett.
  Dette var immaterielt i v1 (Norden), men er **materielt i regionen** (DE, PL,
  CZ, GR, RO, RS, BA er lignittunge). Retningen er kjent: eksklusjon
  undervurderer intensiteten i de sonene, og dermed intensiteten på det Norden
  importerer derfra.
- **Waste, Other, Other renewable.** Uendret fra ADR-0001.

### Obligatorisk rapportering

Fordi eksklusjonslisten er materiell i regionen, er følgende **ikke valgfritt**:

1. **Inkludert energiandel** rapporteres per sone, for begge sett. Et tall uten
   den andelen er ikke tolkbart.
2. **Sensitivitet med flaggede gulvproxyer** kjøres ved siden av primær, med
   samme gulv-logikk som `SENSITIVITY_PROXY` allerede bruker for torv:
   lignitt / oljeskifer / koksgass / torv = 820 (kull-ekvivalent, **gulv ikke
   tak** — alle fire er minst like karbonintensive som steinkull), waste = 580,
   other = 475. Primær og sensitivitet rapporteres som et **bånd**, aldri
   primær alene.
3. **Sporet andel fra utelatte typer.** Flow-tracingen gir forbruksmiksen per
   type, så andelen av nordisk forbruk som stammer fra ekskluderte typer er en
   målbar størrelse og skal oppgis. Det er den eneste måten å vise om
   regioneksklusjonen faktisk berører de nordiske tallene.
4. **Biogen konvensjon (b′) som egen kolonne.** Ved sammenligning mot operatører
   som regner biogent CO2 som nøytralt, oppgis en tilleggskolonne der biomasse
   = 0 i (b). **Dette er en konvensjon, ikke en AR5-verdi**, og merkes slik
   hver gang den vises. Den erstatter aldri primær (b).

## Konsekvenser

- (a) og (b) har **ulike nevnere** (ulike inkluderte typer). De er to svar på to
  ulike spørsmål og skal aldri subtraheres fra hverandre uten at nevnerne oppgis.
- Flow-tracingen kjøres på **fysisk energi med alle typer** og faktorsettene
  påføres først på den sporede miksen. Eksklusjon skjer altså i siste ledd, ikke
  i tracingen, slik at nettverket forblir fysisk konsistent.
- Sett (b) er ikke sammenlignbart med v1s publiserte tall; v1 er og forblir (a).

## Alternativer vurdert

- **Biomasse = 0 i primær (b).** Avvist som primær: kilden sier eksplisitt at
  direkte utslipp er positive og betydelige. Beholdt som flagget (b′).
- **Utlede biomassefaktor fra karboninnhold og virkningsgrad** (som fotnote ii
  antyder er mulig). Avvist her: det ville være vår egen beregning presentert
  som en AR5-verdi. Kan gjenopptas som eget ADR med egen kildekjede.
- **Bruke EPA/EEA/Ember direkte-faktorer i stedet.** Avvist: ville blande
  kildegrunnlag innenfor samme tabell. AR5 brukes for begge kolonner eller ingen.

---

# Tillegg 2026-09-22 (fase 2b): residualkategoriene lukkes

Statusen er fortsatt **Proposed**. Tillegget erstatter punktet «Typer uten direkte
median — EKSKLUDERT fra primær (b)» for de kategoriene som nå har en kilde, og
lar resten stå ekskludert med rapportert andel.

## Hvorfor dette måtte gjøres

Fase 2 viste at den ekskluderte andelen ikke var en detalj: den var 3,6 % (SE3),
6,5 % (SE4) og 4,2 % (FI) av forbruksmiksen på livsløpsbasis, og 13,5 % for FI på
direkte basis. Sensitivitetsbåndet ble i praksis satt av «Other»-proxyen på 475,
et tall uten kilde. Et bånd som drives av en ukildet proxy er ikke et
usikkerhetsanslag, det er en manglende måling.

## Torv (FI) — fastsatt, men som et allokeringsvalg

**Direkte 877 g/kWh_el, «direkte+» 983 g/kWh_el.**

| Ledd | Verdi | Kilde |
|---|---|---|
| CO2 per brensel, torv | 106 000 kg/TJ (100 000–108 000) | IPCC 2006 GL Vol. 2 kap. 2, Tabell 2.2, s. 2.17 |
| Finsk implisitt faktor 2023 | 104,7 g CO2/MJ | Finlands NID, Table 3_App_3b, s. 149 |
| Klassifisering | jyrsinturve 107,6 t/TJ, palaturve 103,2 t/TJ, oksidasjon 0,99 | Tilastokeskus, Polttoaineluokitus 2026 |
| Kondens 2024 | 90 GWh_el, η 0,270 → 1 396 g/kWh_el | StatFin 13j5 |
| CHP 2024 | 595 GWh_el av 9 943 TJ → 799 g/kWh_el | StatFin 13j5 + nyttefordeling |
| CHP-allokering | 39 % el-alene / 90 % varme-alene | co2data.fi, *Energy service R01.01*, s. 9 |
| Brenselkjede (→ «direkte+») | +9 forsyning, +3 infrastruktur, +0,5 CH4/N2O g CO2e/MJ | co2data.fi R01.01, s. 7 (via Sokka 2018, Kirkinen 2007) |

Ordrett, co2data.fi s. 9: *«In the benefit allocation method, fuel consumption in
CHP was allocated to electricity and heat in relation to an assumed situation in
which corresponding energy types would have been produced separately using the
same fuels. As efficiency rate, 39% was used for electricity-only and 90% for
heat-only production.»*

**Båndet er et metodevalg, ikke en usikkerhet:** samme anlegg, samme år, samme
brensel gir **467** g/kWh (energiallokering), **877** (finsk nyttefordeling) eller
**1 753** (alt på el). Vi fører nyttefordelingen fordi det er konvensjonen Finland
bruker på sine egne anlegg, og båndet oppgis hver gang tallet vises.

**Ingen publisert livsløpsfaktor for finsk torv-el finnes.** «983» er vår summering
av fire kilder og utelater dreneringsutslipp fra påvirket myrareal (Finlands NID
fører dem per hektar i LULUCF, ikke per TJ). Merkes **«direkte+»**, aldri «LCA».

## «Other» i Sverige (SE1–SE4) — fastsatt

Svenska kraftnät, *Description of the statistics*, ordrett om **Other thermal power**:
*«This heading includes production from thermal power plants excluding nuclear power
or standby power regardless of the fuel type (coal, oil, wood fuels, household waste,
etc.)»* — altså kraftvärme og industrielt mottrykk, uavhengig av brensel. Sverige
rapporterer ingen Biomass- eller Waste-kategori til ENTSO-E i det hele tatt; hele
den termiske flåten havner i B20, som ENTSO-E selv definerer som *«Other
non-renewable»* (Manual of Procedures V2R1, kap. 8). **Om lag 71 % av det som ligger
der er biogent.** Det er en feilklassifisering i kilden, ikke i vår behandling.

| Basis | Verdi | Bånd | Merknad |
|---|---|---|---|
| Direkte | **119** g/kWh | 97–131 | Robust. Biogent CO2 = 0; kun fossil andel av avfall |
| Livsløp | **263** g/kWh | 100–300 | **USIKKER** — se under |

Brenselmiks for elproduksjon 2025 (Energiföretagen, *Energiåret 2025*): bio 76,7 %,
avfall 18,1 %, olje 1,7 %, gass 0,86 %, övrigt 2,6 %, kull 0,03 %. Kryssjekket mot
SCB EN0105A/BrforelARb (2024, 61 196 TJ): biogent 70,9 %, avfall 18,5 %.

**Livsløpstallet føres med uthevet forbehold.** 67 % av de 263 kommer fra ett tall:
AR5s biomassemedian 230. AR5 fotnote iv sier ordrett at *«Lifecycle emissions from
biomass are for dedicated energy crops and crop residues»*, mens svensk biobrensel er
dominert av **svartlut (40,5 %)** og skogsrester — biprodukter uten dyrkingskjede.
Med en biomassefaktor på 20–100 i stedet for 230 faller totalen til 102–164.
Tallet 263 skal aldri presenteres som målt.

**IKKE FUNNET** (eksplisitt): brenselmiks per elområde SE1–SE4 for noe år; og en
dokumentert uttalelse fra SvK, ENTSO-E eller Energimyndigheten om selve
mappingen «Övrig värmekraft → B20». Den er utledet, ikke sitert.

**SE4s høye andel er ikke en artefakt.** SE4 har bare 9,9 TWh egen produksjon
(mot SE3s 74,4) og en stor fjernvarme-CHP-flåte. ENTSO-E **underrapporterer**
svensk termisk produksjon (SE4: 14,95 % mot faktisk ~26,3 %), i tråd med SvKs egen
merknad om at *«the statistics for 'Other thermal power' … are initially too low»*.

## Lignitt og oljeskifer — fastsatt som vår sammensetning

AR5 Annex III har ingen rad for noen av dem. IPCC 2006 Tabell 2.2 (samme tabell,
samme PDF) gir brenselfaktorene, og AR5s egen Coal-PC-rad gir virkningsgraden:

- Lignite **101 000** kg CO2/TJ (90 900–115 000); Oil Shale and Tar Sands **107 000**
  (90 200–125 000); Other Bituminous Coal **94 600** — sistnevnte svarer til AR5s Coal-PC.
- AR5 Coal-PC direkte 760 g/kWh_el mot 94 600 kg/TJ ⇒ implisitt elvirkningsgrad **0,448**.
- Samme virkningsgrad ⇒ lignitt **812**, oljeskifer **860** g/kWh_el direkte.
  Livsløp = direkte + 60, der 60 er AR5s egen ikke-direkte kullkomponent (820 − 760)
  ⇒ **872** og **920**.

Dette er **vår sammensetning av to IPCC-kilder**, ikke en AR5-median, og merkes slik.

## «Fossil Coal-derived gas» — forblir EKSKLUDERT

IPCC 2006 Tabell 2.2 gir koksovnsgass **44 400** og masovngass **260 000** kg CO2/TJ —
nesten en faktor seks fra hverandre — og blandingsforholdet rapporteres ikke.
Spennet 357–2 089 g/kWh_el er for bredt til at ett tall kan forsvares. Andelen er
≤ 0,11 % av nordisk forbruksmiks og rapporteres som gjenstående eksklusjon.

---

# Rettelse 2026-09-22 (etter kryssingsrevisjon): torv og svensk «Other» ned til sensitivitet

Tillegget over førte **torv** (877/983) og **svensk «Other»** (263/119) som
primærfaktorer. **Det var feil, og rettes her.** Begge flyttes til flagget
sensitivitet. Verdiene og kildekjedene beholdes uendret — det er statusen som
endres, ikke tallene.

## Hvorfor torv ikke kan være primær

1. **V2_STATE har allerede avgjort dette for AR5-basisen**, ordrett: *«On the AR5
   basis peat stays in `EXCLUDED_NO_VERIFIED_FACTOR`: AR5 Annex III has no peat
   median, and 820 remains a flagged sensitivity floor, never primary.»*
   ADR-0016 kan ikke stilltiende oppheve det.
2. **STÅENDE LINJE står fortsatt:** *«FI-tallet går ikke oppstrøms til codecarbon
   før tilordningen mellom A75s torvkolonne og nasjonal statistikk er avklart.
   Tallet flytter seg 12–18 % på den antakelsen alene.»* Fingrid-svaret av
   13.09.2026 (ENTSO-E sak #9470141) bekrefter **mekanismen** — hel-anlegg-føring
   etter primærbrensel, for alle anlegg — men avklarer **ikke**
   kondens/kraftvarme-tilordningen. Linjen står.
3. **Fingrid-svaret gjør en ren torvfaktor direkte uegnet som primær.** Når hele
   anleggets produksjon føres under `Fossil Peat` uansett brenselmiks, inneholder
   kolonnen elektrisitet fra tre, kull og REF. En torvfaktor påført hele kolonnen
   **overvurderer** utslippet. Alholmens AK2 hadde 46,78 % puu i 2021.
4. **Allokeringsbåndet er uansett 467–1 753 g/kWh.** En primærfaktor kan ikke
   hvile på et metodevalg med den spennvidden når huset ellers ekskluderer
   kategorier uten entydig kilde.

**Ny status for torv:** ekskludert fra primær i begge sett, som ADR-0001 og
ADR-0014 allerede foreskriver. **Gulv 820** (kull-ekvivalent, `SENSITIVITY_PROXY`)
er sensitivitetsverdien. **877 (direkte) / 983 («direkte+»)** beholdes som en
**dokumentert alternativ sensitivitetsverdi** med sin fulle kildekjede, merket med
allokeringsbåndet og med Fingrid-forbeholdet. Ingen av dem er primær.

## Hvorfor svensk «Other» ikke kan være primær

v1 ekskluderer `Other`, `Waste` og `Other renewable` fra primær og rapporterer dem
som sensitivitet (ADR-0001, Decision 2). De publiserte v1-tallene for SE1–SE4
hviler på den eksklusjonen. Å innføre 263/119 som primær i v2 ville gjøre
v1- og v2-tallene for de samme sonene uforenlige uten at noen ADR har besluttet
overgangen.

**Ny status for svensk «Other»:** ekskludert fra primær. **263 (livsløp) / 119
(direkte)** beholdes som sensitivitetsverdier med sine bånd (100–300 / 97–131) og
med forbeholdet om at 67 % av livsløpstallet drives av AR5s biomassemedian 230,
som gjelder energivekster og ikke svartlut/GROT.

## Hva som står uendret

- **Lignitt (872/812) og oljeskifer (920/860)** beholder statusen fra tillegget:
  vår sammensetning av IPCC 2006 og AR5, merket som det. De er ikke v1-kategorier
  og kolliderer ikke med noe publisert.
- **Koksgass** forblir ekskludert.
- Sett **(b)** som helhet er uendret: AR5s direkte-kolonne, biomasse og olje
  ekskludert.

## Konsekvens for utdata

Alt i `output/2025/` og `output/2025b/` er beregnet **før** denne rettelsen og
bærer derfor torv og svensk «Other» som primær. Utdataene er merket
**UTFORSKENDE** og må kjøres på nytt før noe tall derfra brukes. Ingen ny
beregning er gjort i denne økten.
