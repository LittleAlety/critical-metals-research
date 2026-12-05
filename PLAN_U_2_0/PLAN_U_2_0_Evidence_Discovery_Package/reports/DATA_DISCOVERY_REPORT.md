# PLAN U 2.0 — First-Wave Data Discovery Report

## Executive result

The first search wave found several useful new source families and directly transcribable structured tables. It did **not** find a confirmed experiment that independently perturbs one metal feed while holding all other metal feeds and thermodynamic conditions fixed. Therefore UT07 remains untested.

### Highest-value findings

1. **Turgeon et al. (2023), Minerals 13, 714** — 14-Ln estimated equilibrium constants for D2EHPA, Cyanex 572, Cyanex 272, P507 and P507 dimer; P507 cross-literature SF variability; Cyanex 572 synthetic-vs-real PLS parameter comparison; multi-REE validation feed designs. Raw data are available on request. These are model parameters, not raw D values.
2. **Petraglia et al. (2026), Journal of Sustainable Metallurgy** — Nd/Pr/Dy/Fe multi-metal D and SF series versus D2EHPA concentration, A/O ratio and contact time; triplicate extraction percentages; stripping series. The feed is compositionally imbalanced, and the independent variable is not metal-specific feed.
3. **Belfqueh et al. (2024), Separation and Purification Technology 339, 126701** — TODGA extraction from real NdFeB acetic leachate; TODGA concentration, nitrate salting-out, temperature, diluent, A/O loading, third-phase modifier; explicit ICP-OES/ICP-MS LOQs and uncertainty metadata. Several series are figure/SI digitization candidates.
4. **Baldwin et al. (2018), ACS Central Science 4, 739–747** — orthogonal water co-extraction and outer-sphere nitrate/water cluster evidence with an SI table. This is highly relevant to M2/M3 mechanism constraints, but high-loading D values for Dy/Tm were below ICP-OES quantification and must not be treated as numeric.
5. **Allahkarami et al. (2022), Scientific Reports 12, 10379** — Cyanex 572 pH-series D for Ce, Nd, La, Pr, Y and corresponding Ce separation factors. Useful as a condition-response series, not a complete lanthanide sequence.
6. **Salehi et al. (2025), Rare Metals 44, 2071–2084** — open article with two publisher-linked DOCX supplementary files; five light REEs and several extractant/modifier combinations. Supplementary files remain to be retrieved and parsed.

## Structured data included

| Dataset | Rows | Status |
|---|---:|---|
| Turgeon 2023 Table 1 | 70 | Reported estimated equilibrium parameters |
| Turgeon 2023 Table 2 | 25 | P507 inter-study SF values |
| Turgeon 2023 Table 3 | 4 | Synthetic vs actual PLS equilibrium parameters |
| Turgeon 2023 Table 4 | 12 | Validation input conditions |
| Petraglia 2026 Table 5 | 13 | Extraction percentages |
| Petraglia 2026 Table 6 | 4 | Stripping percentages |
| Petraglia 2026 Table 12 | 13 | Reported D and SF |
| Allahkarami 2022 Table 4 | 6 | D and SF versus pH |
| Belfqueh 2024 Table 1 | 7 | Feed composition |
| Belfqueh 2024 Table 2 | 18 | Thermodynamic parameter table; entropy unit needs checking |
| Belfqueh 2024 Table 3 | 9 | Maximum loading capacities |
| Belfqueh 2024 method table | 1 | Analytical LOQs and uncertainty |
| Zhang 2020 review Table 5 | 14 | Secondary adjacent-pair SF summary |

These 196 rows are not 196 independent experiments. Conditions from the same paper remain clustered by source and experiment.

## Interpretation and limits

### P507 inter-study variability
Turgeon et al. report relative standard deviations of 92.2% for Ce/La, 49.2% for Nd/Pr and 123.2% for Eu/Sm across cited literature values. This warns that condition harmonization and source lineage matter. It does not identify a unique mechanism.

### D2EHPA loading competition
Petraglia et al. report D and SF changes as D2EHPA concentration, A/O ratio and contact time change. The feed contains Nd 0.034 M, Pr 0.012 M, Dy 0.00044 M and Fe 0.26 M. These series can constrain a multicomponent inventory model. They do not provide the partial derivatives with respect to independently perturbed Nd, Pr and Dy feed concentrations needed for UT07.

### TODGA outer-sphere constraints
Baldwin et al. report organic-phase water uptake changes with metal identity and loading, and that water co-extraction tracks selectivity trends. SI Table S4 is a high-priority retrieval target. Concentrated-system D for Dy and Tm could not be calculated because aqueous concentrations were undetectable by ICP-OES. Treat those as unquantifiable, not zero or finite D.

### Analytical limits
Belfqueh et al. report analyte-specific LOQs for ICP-OES and ICP-MS. Each observation must still be matched to the actual instrument, dilution, matrix and calibration used. Do not apply one global LOQ to every point.

## Highest-value missing data

1. Turgeon raw batch extraction dataset and uncertainty/fit workbook.
2. Baldwin SI Table S4 and raw water co-extraction data.
3. Belfqueh SI and digitized concentration/salting/diluent/A-O curves.
4. Salehi supplementary DOCX tables/figures.
5. Thakur 1993 full D-vs-acidity and initial-metal-concentration data.
6. Mohammadi 2015 full D2EHPA/EHEHPA tables and H+ release analysis.
7. A true UT07 source: independent one-metal-feed perturbation series with other feeds and conditions held fixed.

## Immediate recommendations

- Start with Baldwin SI, Petraglia tables, Turgeon raw data request, and TMDGA/ORNL coordination evidence.
- Treat Belfqueh as a high-priority data/observation source, preserving its real-leachate matrix and third-phase caveats.
- Do not count review tables as new independent data.
- Do not merge extraction chromatography resin data with liquid-liquid extraction data.
- Do not claim strict external validation until full source and condition lineage is established.
