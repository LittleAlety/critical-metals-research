# U396 — 20-loop adaptive research audit (2026-12-14)

## New primary-source recovery and scope
Baldwin et al. DOI 10.1021/acscentsci.8b00223, SI https://s3-eu-west-1.amazonaws.com/pstorage-acs-6854636/11984150/oc8b00223_si_001.pdf .
Visually checked SI S3 Table S1, S4 methods, S5 Table S3 and uncertainties, S6 SE1, S7 Table S4 against page images. Newly transcribed S1: 30 rows (29 metal and one Na blank). S4: 31 existing rows, 29 metal, two blanks; all displayed values match the previously transcribed values by visual review. Nonradioactive extractions used equal nominal volumes, 21 C; metal and water analytical uncertainty estimated 2%, Na 7%, analyses in duplicate (not independent extraction replicates). S4 nitrate and water/nitrate columns are calculated, not independently measured. Source figure 2b has NOT been independently re-digitized this round. No PDF binary checksum available. No experimental or procurement work.

Nobley DOI 10.1039/d5ra06417a: main article Table 3 limiting free-TODGA kinetic slopes verified; forward and reverse fits in different ligand regimes, not matched derivatives. SI still not retrieved. Source link https://pmc.ncbi.nlm.nih.gov/articles/PMC12624398/ . Woodhead source DOI 10.1080/07366299.2019.1625201, existing CSV only.

## 20 sequential feedback steps
1. Join S1/S4: 29/29 exact sample matches; blank not in S1 retained separately.
2. Initial nitrate variation: NaNO3 0–0.5 M, nominal nitrate 0.516–0.841 M; prior fixed-background simplification invalid.
3. Nominal aqueous equilibrium nitrate 0.489–0.610 M; ionic strength proxy 0.501–1.219 M. Assumes neutral metal nitrate extraction, negligible Na transfer, fixed volumes, complete dissociation; not activities.
4. Legacy D closure: 11/20 absolute errors >10%, 6/20 >20%, max 45.76% (nominal feed vs M*(1+1/D)). Cannot distinguish digitization, nominal-feed deviations, volume or analytical errors. Do not blame original measurements.
5. Conditional mass-derived D bounds: measured M ±2% plus 0.0005 M rounding; nominal C0 ±2% illustrative (not reported); legacy D ±5.8% illustrative. 10/20 legacy values incompatible with intervals; 16/29 mass-derived upper bounds unbounded.
6. Subtraction conditioning: 15/29 nominal residual aqueous M <= numerical zero; do not impute D or detection limits. Amplification C0/(C0-M).
7. Re-test P01 restricted endpoint envelope: only La disjoint using D intervals and fixed central M for envelope; not independent definitive falsification.
8. Ideal nitrate cubic sensitivity: La endpoint factor 1.773, Pr 1.237. Motivates correction; no claim of calibrated activity law.
9. Shared loading support 0.007–0.016 M; interpolate directly measured W at 0.014 M.
10. S4 calculated nitrate differs from 3M by at most 0.001 M; water/nitrate reproduction discrepancy max 0.0771 (rounding and baseline assumptions). Do not treat derived columns as independent.
11. W(Gd)-W(La) at 0.014 M = 0.024643 M, illustrative W-only envelope [0.019776,0.029510] M. M fixed, not a confidence interval or causal effect.
12. Pooled versus light/heavy group water-loading fit with fixed 0.046 M baseline: leave-element RMSE 0.032854 vs 0.025666 M. Grouping informed by source; exploratory, not independent confirmation.
13. Add nominal nitrate-by-loading interaction: LOEO RMSE 0.029532 M, between pooled/grouped. Cannot isolate causal salt or water effect.
14. Correct endpoint envelope by ideal nitrate cubic factor: zero disjoint among six elements under conditional bounds (many unbounded), so earlier P01 3/4 rejection is not independently confirmed. Not proof the restricted model holds; M rounding in envelope, unknown activities and other terms remain.
15. Forward fit measured organic metal M using nominal C0, two-phase equal volume, L proxy 0.25-3M, D=exp(k_el)*(L/0.25)^n*(N_aq/0.5)^p; solve M=(C0-M)D. La/Pr only, shared n, separate k, weighted residual by 0.02M+0.0005 (illustrative scale), compare held highest loading per element. n=3,p=0: 0.016558 M RMSE; n=3,p=3: 0.012455; free n,p=3: 0.003066 (training n=1.1, heldout training n=1.3). Only two held-out points; model exponent is effective response, NOT ligand stoichiometry; no independent source prediction. Grid n=0.5–4 by 0.1 and bounded one-dimensional minimization; no confidence intervals.
16. S3 Na tracer: 9 separate samples, 37–57 micromolar organic Na, DNa 7.3e-5–1.13e-4. Negligible compared with 0.5 M feed under those conditions; not a paired per-row correction.
17. Woodhead train-only leave-series fits (58 published-fit rows, three series). Positive coefficients, fixed published aqueous gamma function; generic initializations independent of held series, unweighted log SSE, bounded coordinate search. One 1:1 species LO-series log RMSE 0.547137; four acid occupancies on one ligand 0.127432; published five-species architecture refit 0.122290. Training RMSE 0.541555, 0.106529, 0.092244. Not a formal global optimizer or fair comparison to full-data published constants; no transfer of fitted parameters.
18. Four-state ln beta(3,1) varies -21.5625 to -8.94649 across folds; similar fit scores do not identify species weights. No profile interval inferred.
19. Nobley kinetic limiting slope mismatch: subtracting forward low-L and reverse high-L slopes gives unmodified DHOA block 6.11 vs equilibrium 3.33; TBP block 6.04 vs 3.25. These are unlike conditions, NOT detailed-balance violations. Need matched raw D and rates.
20. Evidence decision: quarantine legacy digitized D, reopen dependent quantitative claims, retain source-verified direct W data and conditional mathematical identities. Reprioritize direct figure re-digitization and aqueous equilibrium metal values, independent activity calibration and source-held-out validation.

## Explicit supersession
U393 C3 D-water regression, U394 A07/A11–15 D-based quantitative analyses, and U395 P01/P07 endpoint and predictive conclusions are PROVISIONAL_DIGITIZATION_RECHECK_REQUIRED. Retain historical artifacts for traceability; do not use their numeric D-based results as certified evidence. Previous claims of fixed nitrate medium across all Baldwin samples are corrected. S4 measured water results remain descriptive. P01 model-derived Woodhead response identities unaffected. U395 mathematical identities remain conditional, not physical numerical universal parameters. P08 remains blocked. No new independently validated formation constants.

## Reproduction
node scripts/u396/u396_loop01_10_source_audit.mjs
node scripts/u396/u396_loop11_20_followup.mjs
Second script consumes first result; CI reproduces first before checking second. All 20 numbered steps are sequential calculations/audit decisions, not 20 independent experiments. The first ten led to revised follow-up work rather than repeating old D fit. No cross-source blind prediction established.
