# U388-C20: Existing-data audit and retrospective transfer test

Status: PARTIAL_REAL_DATA_VALIDATION; 24 executed audit tasks, 21 with computed results or concrete corrective gates, 3 explicitly blocked (11,12,20). No new independent experimental dataset; no claim of an independently validated universal model. Existing repository transcriptions only. All log-scale statistics use natural logarithms.

## Data audit and corrective decisions

Input paths and Git blob identities are frozen in U388_C20_EXISTING_DATA_RESULTS.json. There are 271 ledger rows (191 Stamberga, 80 Mowafy). The Stamberga wide matrix has 186 numeric cells across 15 ligand columns and 14 metal rows, but only 185 reconcile with uncensored ledger entries. The single conflict is DGA_3|Eu: the ledger describes a lower bound on D with no numeric measurement, while the wide table has a numeric entry. Quarantine this key from all C20 downstream calculations until the original figure is rechecked. The five other censored observations have no numeric wide-matrix entry. No censoring threshold is recorded quantitatively. This correction is non-destructive: historical source files are untouched. Mowafy transcription: 80 positive D values, 10 distinct normalized ligand labels and 8 measured elements (not 14); all 80 reconcile exactly with ledger. The prior U387-E narrative inventory is therefore not a reliable statement of this table's unique coverage. No condition-key duplicates detected, but no independent replicate identity verification.

All 185 ordinary Stamberga cells and 80 Mowafy cells reconcile numerically in lnD. Stamberga is log10 D, Mowafy is linear D. The new parser is tested on quoting, BOM and five concentration-unit examples. Legacy parser returns wrong scale for M and micromolar, although the two actual strings in this panel are correctly handled. Feed 5 mM is left ambiguous as total-or-single; no fabricated per-metal composition. The direction of the previous omega docstring's prose is inconsistent with its formula; retain pre-registered formula, not prose.

## Reversal evidence

Use only the two documented cross-source aliases DGA_1=TODGA, DGA_3=DMDODGA; alias mapping inherited from U387, not newly structure-certified. Seven common uncensored metals: La, Nd, Sm, Gd, Dy, Er, Lu. All 21 unordered metal pairs have defined double contrasts, 14 have opposite signs. Median absolute cross-source change 1.60797656 ln units; max 3.20243450. Pairwise contrasts overlap (only seven shared metal profiles); do not calculate a binomial p-value on 21 pseudo-independent pairs. Deleting one metal leaves 8–12 reversals among 15 contrasts, depending on removal. Four previously registered pairs remain eligible, and all four match historical numeric values to 1e-6 and reverse sign. Eu–Gd is excluded because of the DGA_3|Eu conflict. These are retrospective comparisons across two historical media, not independent confirmation and not acid-specific causal inference.

With fixed common exponent n for every metal in a shared pool, lnD_i=lnk_i+n ln x; the within-pool metal contrast cancels the common x term identically, as does a double contrast between two such pools. Thus shared free-ligand depletion alone cannot generate a selectivity reversal in that restrictive model. This is a conditional algebraic result, not an empirical test that the shared pool or common exponent applies to these experiments. If exponent or coefficients vary with metal/conditions, or samples are separate metal experiments, cancellation need not hold. For the Stamberga assumed feed of 14 x 0.5 mM and LT=0.1 M, phi scenarios 0.5,1,2 give lambda 0.14,0.07,0.035; phi is unknown, not measured. The corresponding 3lambda values are capacity bounds, not measured occupancy.

## Held-out prediction

Within each source, remove each target cell before computing any row, column, or rectangle statistic. Compare ligand mean, naive row+column-grand mean, and median of training-only rectangular additive reconstructions. All are descriptive within-source interpolation baselines, not fitted thermodynamic models or source-independent tests.

| Source | n | Ligand-mean RMSE | Naive additive RMSE | Rectangle median RMSE | Rectangle median MAE |
|---|---:|---:|---:|---:|---:|
| Stamberga |185|2.22411453|0.96773652|0.67821330|0.45810864|
| Mowafy |80|0.74908270|0.24505512|0.23146464|0.17622383|

Cross-medium transfer: for the common ligand contrast, hold out one target metal from both calibration vectors; compare target-medium mean-only, source contrast with fitted intercept and fixed unit slope, and fitted slope+intercept. Seven test folds each direction. The held-out source-side contrast is available as a predictor at test time, so this is not a new-metal or new-source lockbox.

| Direction | target mean only | unit-slope transfer | fitted-slope transfer |
|---|---:|---:|---:|
| Stamberga to Mowafy |0.36097268|1.40225623|0.40120795|
| Mowafy to Stamberga |1.22385881|1.40225623|1.30280645|

Both transfer models are worse than the target-medium mean in both directions. Result is a negative retrospective generalization screen, not a conclusion that all transferable extraction models must fail. Acid, diluent, modifier, feed and source co-vary; no isolated causal attribution.

## Gates

- Loading Jacobian and tracer-series test: BLOCKED in this panel, one nominal feed and LT level per source, no isolated perturbation series. Distribution-matrix rank is not loading-Jacobian rank.
- Absolute conditional coefficients / feedback and joint acid-loading fit: BLOCKED in this panel. No measured acid or water loading, no matched concentration/load curves, and 191 unknown phase ratios.
- Cross-source independent validation: BLOCKED for this already-used two-source panel. Held-out cells and metal contrasts do not create a new independent literature source.
- These gates apply only to the four inspected repository tables. Do not assume all other local training data are unavailable or have the same gaps. Third-party raw and processed directories may not be version controlled; do not redistribute them. Further audit the broader existing training manifests and concentration-series files rather than re-acquiring training sources as independent validation.
- No wet lab, HPC, main change, complete regression-suite run or independent agent review. The numerical audit function was executed on fetched data in a JavaScript runtime, and committed script and JSON were reread for exact text equality. No claim of independent Node/CI execution.

Reproduce from repository root: `node scripts/u388/u388_c20_existing_data.mjs`. Result JSON includes task-level outputs and input blob IDs. The committed standalone script prints the computed audit; source identity and limitations were added to the frozen JSON separately. The first-pass results were superseded by the censor-filtered 24-task revision.
