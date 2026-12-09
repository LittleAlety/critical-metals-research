# U388-A1 — Independent evidence triage (2026-12-10)

## Source candidates, not admitted calibration data

| Source | Evidence to recover | Gate |
|---|---|---|
| https://doi.org/10.1039/D5RA06672G | Nd/TODGA equilibrium concentration and acidity series, operando spectroscopy | P0; distinguish equilibrium from kinetics; recover free ligand, phase ratio, initial Nd and uncertainties |
| https://doi.org/10.1080/07366299.2025.2511130 | TODGA diluent-dependent extraction slopes and Eu data | P0 bridge; check matched acid, diluent and ligand concentration, do not treat slope as direct stoichiometry |
| https://www.jstage.jst.go.jp/article/serdj/27/2/27_81/_article | Heavy REE in HCl, four DGA ligands, slope and IR evidence | P1; check binuclear versus mononuclear model; not automatically transferable to DMDODGA |
| https://objects.lib.uidaho.edu/etd/pdf/Lyon_idaho_0089E_11833.pdf | Fig 8.2, TODGA/DMDODGA/T2EHDGA, low-loading data | P0 provenance check: ORNL data courtesy of D. Brigham; may overlap historical Stamberga data, not independent until verified |
| https://doi.org/10.1021/acsomega.4c06091 | Fig 3 Yb concentration series, triplicates, ionic liquid | Separate mechanism; not conventional nitrate extraction calibration |
| https://doi.org/10.1080/07366299.2021.1956121 | DGA resin loading and Dy EXAFS | Structural context only; solid-supported extraction not liquid-liquid constants |

No numerical D points admitted: search excerpts only, full condition and provenance verification outstanding.

## New exact shared-pool discriminator

For fixed medium and positive free ligand activity a, D_i=sum_n k_in a^n with nonnegative coefficients. Define p_in=k_in a^n/D_i. Then d ln D_i/d ln a = sum_n n p_in, and its derivative is Var_i(n). Consequently d ln(D_M/D_N)/d ln a = E_M(n)-E_N(n). For a common support {2,3}, the absolute derivative is <=1. Integrating gives |ln SF(a_b)-ln SF(a_a)| <= |ln(a_b/a_a)|. This bound is sharp in the limiting case of opposite pure species. For two ligand columns, triangle inequality bounds the interaction change by the sum of their absolute log activity changes, provided each column's coefficients remain fixed between states. This is NOT a bound on changes of acid or diluent that alter the coefficients.

At 298.15 K, explaining 4–7 kJ/mol solely by this shared-pool mechanism requires the product of the two absolute activity-change factors to be at least exp(4/RT)=5.02 to exp(7/RT)=16.83. If both columns change by equal factors, each must change by at least 2.24–4.10. These are necessary, not sufficient, conditions. No historical source pair is adjudicated because fixed coefficients and free activities are not established.

Status: analytical result under stated assumptions; no independent reviewer or full repository tests.