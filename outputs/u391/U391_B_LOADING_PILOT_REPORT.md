# U391-B pilot — independent acid and water loading evidence
Date: 2026-12-10. Decision: PARTIALLY_SUPPORTED; experimental descriptive audit, not full model fit.

## Sources and scope
1. Woodhead et al. (2019), DOI 10.1080/07366299.2019.1625201, https://publikationen.bibliothek.kit.edu/1000096463/80255065 . Combined manuscript/SI, Table SI2, SI pp. 3–4 (PDF zero-based pages 25–26). Transcribed all 27 Series 4 rows, nine TODGA concentrations crossed with three initial acid concentrations. TODGA/Exxsol D80, no octanol in this table. All 27 rows marked used in original fitting. Other series and other tables not yet recovered; series 3 has systematic offset according to source footnote. Series 4 is Exxsol D80, ambient approximately 20–25 °C, A/O = 1 (Woodhead SI note below Table SI 2). The main experimental-methods section reports the overall contact protocol: equal phase volumes, 15 min shaking at 2500/min, with the relevant lab-specific temperature ranges.
2. Baldwin et al. (2018), DOI 10.1021/acscentsci.8b00223, https://s3-eu-west-1.amazonaws.com/pstorage-acs-6854636/11984150/oc8b00223_si_001.pdf . Tables S1 and S4, SI pp. S3/S7 (PDF pages 2/6 zero-based), joined by exact sample ID: 29 metal-containing rows, six lanthanides (La, Pr, Sm, Gd, Dy, Tm), plus two water blank values 0.046 and 0.047 M. 0.25 M TODGA/n-dodecane, initial HNO3 0.001 M, nominal equilibrium nitrate 0.5 M, 21 C, equal phase volumes. No claim of identical free activity across metals. Raw table cells visually inspected on PDF screenshots. The published water/nitrate values are calculated, not independent observations (SI p S6, equation SE1 assumes three ligands per metal and a linear free-ligand-associated water correction). We do not use these values to infer species count.
3. Nobley et al. 2025 DOI 10.1039/D5RA06672G and Nobley/Jensen DOI 10.1039/D5RA06417A: publisher SI PDF access unsuccessful this turn. Free TODGA is a corrected quantity in the article, not necessarily independently measured activity. No new coordinates recovered.
4. PDF raw bytes/hashes not captured; primary-source URL and exact page/table provenance retained. No independent second transcription or duplicate audit against existing repository files yet. Do not add these 56 observations to a frozen benchmark before that audit.

## Acid capacity inequality
If every organic-phase acid molecule is in a 1:1 ligand-bearing adduct HL, H_org=[HL]<=LT, regardless of kH or the acid activity law. This is a model-class bound, not a parameter-fitting test. Woodhead SI2 Series 4 gives:
| Initial acid M | N | H_org/LT range | point estimates >1 | >1 after subtracting reported estimated error once |
|---|---:|---:|---:|---:|
| 0.969 |9|0.160–0.253333|0|0|
| 2.858 |9|0.9275–1.04|3|0|
| 5.872 |9|1.68–1.893333|9|9|

The minimum lower ratio in the high group is 1.64304. The source error is a model-estimated measurement error (not a hard bound or a calibrated joint CI). The analysis assumes reported LT is the applicable organic concentration basis. The narrow claim is that a sole 1:1 acid-bearing species cannot account for total organic acid in this source at high acidity. It does NOT disprove the presence of HL or prove a specific higher adduct; acid dissolved without ligand, multiple acid adducts and aggregates are alternative explanations. It does not imply acid-bound ligand equals total organic acid. Source authors model multiple acid/TODGA adducts; their fit is not direct species identification.

For a more general acid-only subsystem with species concentrations c_{r,s}=b_{r,s} a_H^r a_L^s in a specified medium, acid inventory H_org=H_background+sum r*c_{r,s}; ligand inventory U_H=sum s*c_{r,s}. These are different moments. If each acid-bearing species has 1<=r/s<=R, then (H_org-H_background)/R <= U_H <= H_org-H_background, conditional on complete accounting. No universal R is asserted. A measured H_org alone cannot yield U_H without a speciation constraint or ligand measurement. Add independent acid inventory H_T=H_aq+phi H_org only when initial amounts, phase volumes and acid accounting are available. The earlier U391-A q model was a ligand-balance closure at specified acid activity, not a closed acid material balance.

## Water evidence
Use direct measured organic water and organic metal concentrations, not the source-derived water/nitrate ratio. Fit descriptive through-baseline slope W_org=0.047+b*C_org for each metal. No statistical inference or equal-loading matching claimed; repeat with baseline 0.046 and a restricted C_org<=0.016 M subset as sensitivity. Slopes (mol/mol):
| metal | N | full range baseline .047 | restricted n | restricted slope |
|---|---:|---:|---:|---:|
|La|6|1.8743|2|2.8905|
|Pr|6|2.5840|2|3.0703|
|Sm|4|4.2472|2|3.7714|
|Gd|4|4.6662|3|4.3571|
|Dy|4|4.4345|3|4.2450|
|Tm|5|4.4031|5|4.4031|

Water rises with organic metal loading; metal-associated differences persist descriptively in the restricted range, but sample sizes differ and the curves are not necessarily linear. These slopes measure net water uptake relative to blank, not water coordination number or water-bound ligand consumption. Metal–water association in outer sphere is distinct from the assumed competing WL adduct; cannot infer kW from these slopes. 15 of 29 rows have equal rounded initial and organic metal concentrations; at phi=1, subtracting these would give zero aqueous concentration. Do not compute precise absolute D from the rounded difference or set infinity as a measured value. Need actual equilibrium aqueous ICP values/uncertainty.

## Status
U391-B1 free activity anchor: BLOCKED. B2 acid-loading data: PARTIAL (27 numerical rows plus model-class falsification). B3 water loading data: PARTIAL (29 rows, no crossed acid/water activity design). B4 metal-resolved D/stoichiometry: BLOCKED for the current tables. B5 joint parameter recovery: NOT RUN; different medium and conditions prohibit pooling acid and water datasets as if jointly measured. No new K0, beta, kH or kW estimates.
Reproduce from repository root: node scripts/u391/u391_b_loading_pilot.mjs . Script embeds transcribed numerical cells and asserts counts and high-acid inequality. Calculation executed in JS during this turn; no full repository regression or independent reviewer.


## Source-context verification addendum (U391-C2)

The public KIT postprint/SI was re-opened and Table SI 2 was checked against the transcription. Series 4 conditions are explicitly identified in the SI note as Exxsol D80, ambient approximately 20–25 °C, A/O = 1. The reported “estimated error” is described as a one-standard-deviation error from a heteroscedastic gPROMS model; it is not a hard bound or a calibrated joint confidence interval.

The article's summary states that the preferred nitric-acid/TODGA model considered 4:1, 3:1, 2:1, 1:1 and 2:2 HNO3:TODGA adducts. Those are model-fitted/predicted species, not direct molecular identification. This independently supports broadening the acid inventory model beyond sole 1:1 HL accounting for the Woodhead solvent conditions, without establishing that the same adduct family applies universally.

Public postprint/SI: https://publikationen.bibliothek.kit.edu/1000096463/80255065


## Baldwin SI methods verification addendum (U391-C1.1)

The SI PDF is directly readable at https://s3-eu-west-1.amazonaws.com/pstorage-acs-6854636/11984150/oc8b00223_si_001.pdf. It confirms that the 0.25 M TODGA/n-dodecane phase was pre-equilibrated with water; initial aqueous HNO3 was 0.001 M and equilibrium aqueous nitrate was held at 0.5 M. Equal 1 mL aqueous/organic phases were contacted at 21 °C for at least one hour. Metal concentrations in both phases were measured by ICP-OES; organic water was measured by a Metrohm 831 Karl-Fischer coulometer. All metal and water analyses were performed in duplicate; estimated uncertainties were 2% for ICP-OES metal concentrations and 2% for water concentrations.

The SI Table S4 contains the 29 metal-containing rows plus the two blanks used here. Its “water per nitrate” calculation is not an independent measurement: it subtracts water assigned to free TODGA under a constant-average correction, divides by three times the metal concentration, and assumes mononuclear neutral Ln-TODGA species. The U391-B/C1 analysis therefore uses only the directly measured organic water and metal concentrations, not the calculated water/nitrate column.

Source: Baldwin et al., Supporting Information, Tables S1/S4 and methods, https://s3-eu-west-1.amazonaws.com/pstorage-acs-6854636/11984150/oc8b00223_si_001.pdf .
