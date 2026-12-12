# U393 completion status — 2026-12-11

Repository: `LittleAlety/critical-metals-research`
Branch: `research/u388-independent-parameters`
Scope: computational and literature-data research only. No wet-lab work, synthesis, procurement, or third-party experiments.

## Executive status

The immediate C1.7/C2/C3 work has been advanced with source recovery, reproducible scripts, results, and a corrected numerical-rank implementation. This is **not** a claim that the unified extraction theory is established.

| Work package | Current status | Evidence |
|---|---|---|
| C1.7 finite-step rank | COMPLETE for synthetic method validation; stable SVD fix tested in Node | `scripts/u393/u393_c17_finite_step_rank.mjs`; `outputs/u393/U393_C17_FINITE_STEP_RANK_NODE_RUN.json` |
| C2.1 Woodhead acid loading | Published model reproduced; independent refit/LOSO performed, but refit did not improve held-out prediction | `outputs/u393/U393_C21_WOODHEAD_MODEL_REPRODUCTION.json`; `outputs/u393/U393_C21_WOODHEAD_LEAVE_SERIES_OUT_REFIT.json` |
| C2.2 Baldwin water loading | Raw SI table transcribed; per-element and pre-specified light/heavy grouped loading models evaluated with leave-one-element-out | `outputs/u393/U393_C22_BALDWIN_TABLE_S4_DESCRIPTIVE.json`; `outputs/u393/U393_C22_BALDWIN_GROUPED_LOEO.json` |
| C3.1 concentrated-system Ln D | Figure 2b digitized and paired with Table S4 water loading; uncertainty recorded | `outputs/u393/U393_C31_BALDWIN_D_WATER_PAIRED_DIGITIZATION.json` |
| C3.2 water-only quantitative prediction | TESTED AND WEAK: LOEO misses Sm/Gd by about +28%/−29% | C31 JSON |
| C3.3 cross-source prediction | OPEN; no matched independent acid/water/metal dataset yet | Evidence gap below |
| Coupled acid–water–metal model | OPEN; current solver has acid/water as conditional reservoirs | C1.7 report and current solver |

## Corrected C1.7 result

The initial SVD implementation used the eigenvalues of A^T A. This squares the condition number and creates a numerical floor for small singular values. The implementation was replaced with a one-sided Jacobi SVD.

Node v22.16.0 run in an isolated mirror of the fetched solver/script:
- Relative second singular value at h=0.08: 1.01405e-8.
- At h/2: 2.53468e-9 (ratio 0.24997, consistent with O(h^2)).
- Richardson extrapolated: 2.77205e-12.
- Analytic-vs-extrapolated max absolute difference: 1.99544e-9.
- Explicit rank-two construction recovered rank 2.
- At noise sigma=0.001, the illustrative 2% singular-value cutoff produced rank>1 in 31% of 500 null simulations.

The noise threshold is illustrative, not calibrated to experimental error. The run was not a full repository checkout or GitHub Actions CI run.

## Woodhead C2.1: key negative result

The published 5-beta acid-adduct model reproduces the paper's reported overall error (9.943% vs 9.9%). Re-estimating the five positive beta constants with the paper's gamma_s correlation fixed lowered weighted training SSE, but held-out-series relative RMSE worsened in all three folds:
- holdout Series 1: 11.70% → 12.30%;
- holdout Series 2: 2.78% → 6.37%;
- holdout Series 4: 10.61% → 21.29%.

The published parameters are therefore retained as the stronger transfer baseline among the tested models. This is within-paper leave-series-out, not external-source validation. The Woodhead system concerns nitric acid distribution, not lanthanide D.

## Baldwin C2.2/C3.1: matched same-source D and water evidence

Baldwin 2018 SI Table S4 has 29 lanthanide water-loading observations plus baseline records. The article Figure 2b plots D for La, Pr, Sm and Gd versus organic-phase metal concentration. The digitized D points were paired with the Table S4 points using matching organic metal concentrations.

At common organic [Ln] = 0.014 M, approximate figure-derived D and interpolated H2O/NO3 are (corrected natural-log interpolation):
- La: D≈6.432; H2O/NO3≈1.109.
- Pr: D≈13.038; H2O/NO3≈1.244.
- Sm: D≈26.180; H2O/NO3≈1.490.
- Gd: D≈113.258; H2O/NO3≈1.664.

Approximate separation factors relative to La: Pr/La≈2.03, Sm/La≈4.07, Gd/La≈17.61. Figure digitization has estimated ±2 px vertical point-picking uncertainty, about ±5.8% in D. Dy and Tm aqueous concentrations were below detection; they are censored, not zero.

The monotone within-source ordering is consistent with the paper's reported correlation. But a simple water/nitrate-only model fails leave-one-element-out prediction (log-RMSE≈0.498; Sm overpredicted ≈76.5%, Gd underpredicted ≈54.8%). Water co-extraction is associated with selectivity, but it is not a validated stand-alone quantitative predictor and no causal claim is made.

## Remaining blockers

1. No condition-matched external dataset yet contains row-level lanthanide D plus organic water loading/acid loading, phase ratio, temperature and uncertainties.
2. Baldwin Figure 2b D is figure-digitized, not a tabulated raw D series; point-picking uncertainty must be propagated in any further fit.
3. Baldwin Dy/Tm D values are censored by aqueous ICP-OES detection limits.
4. Woodhead is an acid-distribution dataset and cannot be treated as lanthanide D.
5. The existing conditional solver does not yet close acid and water mass balances or calculate their activities; a coupled multi-reservoir solver must be implemented and independently tested before interpreting the response rank as a chemical-state count.
6. The current C31 data provide within-source association, not independent source validation.

## Next stage

Proceed to U394 in this order:
1. Implement coupled ligand/acid/water mass balances with explicit phase volumes and a documented activity approximation.
2. Derive the full implicit Jacobian and compare analytic derivatives with multi-scale finite differences.
3. Fit nested models (ligand-only; ligand+acid; ligand+water; ligand+acid+water) only where the source has sufficient independent condition variation.
4. Use profile likelihood/SVD to flag non-identifiable parameter combinations; do not report point estimates for unidentifiable constants.
5. Use Baldwin Figure 2b/Table S4 as a within-source holdout benchmark, not as external validation.
6. Search and audit an independent source with matched metal D and water/acid loading before any cross-source claim.
7. Keep all source-condition blocks separate unless their comparability is demonstrated.

## Reproducibility commands

```bash
node scripts/u393/u393_c17_finite_step_rank.mjs
node scripts/u393/u393_c21_woodhead_published_model_reproduction.mjs
node scripts/u393/u393_c21_woodhead_leave_series_out_refit.mjs
node scripts/u393/u393_c22_baldwin_water_descriptive.mjs
node scripts/u393/u393_c22_baldwin_grouped_heldout_element.mjs
node scripts/u393/u393_c31_baldwin_distribution_water_pairing.mjs
```

All third-party datasets remain attributed to their original sources. This repository stores the permitted transcription/derived data and provenance, not the copyrighted full papers.

## Final scientific classification

`C1.7_METHOD_VALIDATED_SYNTHETICALLY; C2.1_PUBLISHED_MODEL_REPRODUCED_AND_REFIT_NOT_PREDICTIVE; C2.2_WATER_LOADING_DESCRIPTIVE_WITH_GROUPED_LOEO; C3.1_D_RECOVERED_BY_FIGURE_DIGITIZATION; C3.2_WATER_ONLY_PREDICTOR_WEAK; C3.3_CROSS_SOURCE_VALIDATION_OPEN; UNIFIED_THEORY_NOT_YET_ESTABLISHED`.


## GitHub Actions validation — 2026-12-11

Added `.github/workflows/u393-validation.yml` to run all six U393 scripts on research-branch pushes and PRs to main. The first remote GitHub Actions run completed successfully:
- Workflow: `U393 research validation`
- Run ID: `48806876517`
- Commit: `57981317b9bdf42bc7b0853fd5e7754c2fca95a3`
- Job: `u393-node-validation`
- Conclusion: `success`
- All eleven steps passed in the latest run: C1.7 stable SVD; Woodhead published reproduction and refit; Baldwin water loading, grouped LOEO and D-water pairing; U394-A01 multi-reservoir solver; U394-A02 fixed-gamma activity hook; U394-A03 two-phase partition solver.

This is the first actual GitHub-hosted execution of the committed Node scripts, replacing the earlier local-mirror-only status. It is a targeted U393 workflow, not the repository's full test suite.


## U394-A02/A03 follow-on completion — 2026-12-11

- **A02 fixed activity coefficients:** Added a Davies activity-coefficient hook at externally fixed (I=0.15\,M). Ideal limit is recovered exactly; mass-balance residual (1.42\times10^{-14}\,M); analytic/finite-difference Jacobian error (1.22\times10^{-11}); symmetric and positive definite. This is fixed-gamma conditional validation, not self-consistent nonideal thermodynamics.
- **A03 two-phase model:** Added phase volumes, fixed free-component partition coefficients, phase-specific formation constants, global inventories, total-metal (D), and α. Seven Newton iterations; maximum global inventory residual (7.36\times10^{-14}\,mol); Jacobian error (1.80\times10^{-11}). Synthetic outputs (D_{La}=1.747\times10^{-4}), (D_{Pr}=1.269\times10^{-4}), α=1.377 are software-validation results only.
- GitHub Actions run `48817651561` completed successfully with all 9 research checks passing.
- Reports/results: `outputs/u394/U394_A02_REPORT.md`, `outputs/u394/U394_A02_FIXED_GAMMA_VALIDATION.json`, `outputs/u394/U394_A03_REPORT.md`, `outputs/u394/U394_A03_TWO_PHASE_VALIDATION.json`.


## U394-A04 charge-balanced aqueous speciation — 2026-12-11

Added a synthetic aqueous speciation solver with explicit (H^+), (NO_3^-), (Na^+), La and Pr nitrate complexes, acid/ligand association, and a self-consistent Davies ionic-strength outer loop.

Corrected fixture after CI caught an initial charge-balance mismatch (the nitrate inventory was corrected from 0.20 M to 0.26 M; the test was not weakened).

Successful remote run: `48818451266`.
- Self-consistent (I=0.2987030\,M), 36 outer iterations.
- Ionic-strength fixed-point residual (2.23\times10^{-13}\,M).
- Maximum component mass-balance residual (3.47\times10^{-17}\,M).
- Charge-balance reconstruction error (5.55\times10^{-17}\,eq\,L^{-1}).
- Conditional fixed-I Jacobian vs finite-difference error (2.20\times10^{-11}).

The full response derivative including (d\gamma/dI) remains open. All species constants and totals are synthetic; this is not an experimental fit or validated TODGA model.

Latest U394 references:
- `outputs/u394/U394_A02_REPORT.md`
- `outputs/u394/U394_A03_REPORT.md`
- `outputs/u394/U394_A04_REPORT.md`


## U394-A05 full implicit response — 2026-12-11

Added the augmented Jacobian for the coupled component-balance and ionic-strength closure equations. The derivation includes (d\ln\gamma_i/dI), the ionic-strength closure row, and the implicit sensitivity of all log activities and ionic strength to each analytical component inventory.

Successful GitHub Actions run: `48819160677`.
- (I=0.2987030019\,M); 42 outer iterations.
- Maximum mass-balance residual (2.20\times10^{-14}\,M).
- Ionic-strength closure residual (1.84\times10^{-14}\,M).
- Augmented analytic Jacobian vs central finite difference: (3.75\times10^{-11}).
- Full inventory sensitivity vs independent re-solved perturbations: maximum absolute difference (2.28\times10^{-6}).

The augmented Jacobian is not assumed symmetric. This closes the mathematical derivative gap for the chosen Davies model, but not the physical-model validity gap. Species, constants and totals remain synthetic.

Current U394 status:
- A01 ideal multi-reservoir balance: synthetic validation passed.
- A02 fixed-gamma activity hook: synthetic validation passed.
- A03 two-phase global balances and D observables: synthetic validation passed.
- A04 charge-balanced nitrate speciation and self-consistent ionic strength: synthetic validation passed.
- A05 full implicit (d\gamma/dI) response: synthetic validation passed.
- A06 electrochemical two-phase charge balance: synthetic validation passed; physical parameterization remains open.

All 13 workflow steps (six U393 and seven U394) pass in run `48821513081`.


## U394-A06 electrochemical two-phase charge balance — 2026-12-11

Added electrochemical-potential partition relations with a shared dimensionless Donnan potential ψ, global component balances, aqueous electroneutrality, and self-consistent aqueous ionic strength. Global inventory electroneutrality plus component conservation makes organic-phase charge balance a dependent check.

Successful GitHub Actions run: `48819725853`.
- ψ = 0.3124703.
- Aqueous ionic strength = 0.3941369 M (34 outer iterations).
- Global inventory residual = (9.68\times10^{-13}\,M).
- Aqueous charge residual = (3.56\times10^{-12}\,eq\,L^{-1}).
- Organic charge residual = (7.24\times10^{-17}\,eq\,L^{-1}).
- Electrochemical partition relation residual = (8.33\times10^{-16}).
- Analytic augmented Jacobian vs finite difference = (3.29\times10^{-11}).
- Synthetic (D_{La}=2.93\times10^{-5}), (D_{Pr}=2.00\times10^{-5}), α=1.469.

The low D values are consequences of arbitrary synthetic parameters and are not experimental predictions. Aqueous Davies activity and organic ideality remain approximations; hydrolysis and competing anions remain incomplete.

Latest A06 artifacts:
- `scripts/u394/u394_a06_two_phase_electrochemical_balance.mjs`
- `outputs/u394/U394_A06_REPORT.md`
- `outputs/u394/U394_A06_ELECTROCHEMICAL_TWO_PHASE_VALIDATION.json`

U394-A01 through A06 are now software-validated on synthetic systems. The next decisive step is condition-matched real-data parameterization and identifiability testing, not further synthetic model complexity for its own sake.


## U394-A07 Baldwin design identifiability — 2026-12-11

Added a source-conditioned design matrix for the 20 digitized Baldwin Figure 2b D points paired with directly measured organic water concentrations from SI Table S4. The derived water-per-nitrate quantity was not used as an independent predictor.

Successful GitHub Actions run: `48821513081`.
- 20 observations; La/Pr/Sm/Gd.
- 12-column descriptive design: numerical rank 12; nonzero singular-value condition number 28.22.
- Adding a separate acid effect creates an exact structural null direction because acid is fixed across the source block; smallest singular value (9.98\times10^{-17}).
- Direct organic metal loading and direct organic water concentration are strongly correlated: Pearson (r=0.9334).

Interpretation: Baldwin supports within-source descriptive D/loading/water shape analysis, but cannot identify an acid-response coefficient. It also cannot independently separate loading and water effects from this single loading series. No coefficients were fitted and no causal effect is claimed.

Artifacts:
- `scripts/u394/u394_a07_baldwin_design_identifiability.mjs`
- `outputs/u394/U394_A07_BALDWIN_DESIGN_IDENTIFIABILITY.json`
- `outputs/u394/U394_A07_REPORT.md`

Current U394 status: A01–A06 synthetic equilibrium/speciation/two-phase software checks pass; A07 adds a real-source design identifiability gate. The scientific bottleneck is now independent condition variation and source-supported parameters, not additional synthetic solver complexity.


## U394-A08 independent Nobley–Jensen 2025 source audit — 2026-12-11

Recovered the main-article summary slope tables from Nobley & Jensen, RSC Advances 2025, DOI `10.1039/d5ra06417a`, CC BY-NC 3.0. This is an independent Nd/TODGA/n-dodecane source with DHOA/TBP modifiers and an acid-variation block.

Key constraints:
- DHOA D-vs-TODGA slopes: 3.33±0.05 (unmodified), 3.23±0.09 (0.25 M), 3.41±0.14 (1.0 M); changes are small relative to combined reported uncertainties.
- TBP free-TODGA slopes: 3.25±0.05 (unmodified), 2.86±0.05 (0.25 M), 2.53±0.08 (1.0 M), consistent with a distinct coordination effect.
- The article reports the exchange Nd(TODGA)3(NO3)3 + TBP ⇌ Nd(TODGA)2(TBP)(NO3)3 + TODGA with K=0.752±0.043.
- Acid dependence spans 0.20–3.0 M HNO3 at 0.10 M TODGA, but modified-phase organic acid/free-extractant composition is not available in the main text.
- The article says raw equilibrium D/rate data are in SI; SI PDF was not recovered in this pass. Only summary slope tables are transcribed.
- No directly measured organic water-loading series is provided in the transcribed tables; this source cannot validate the water term.

Successful GitHub Actions run: `48822794779`; all 14 workflow steps (six U393 + eight U394) passed.

Artifacts:
- `data/transcribed/nobley2025_table1_slopes.csv`
- `data/transcribed/nobley2025_table2_slopes.csv`
- `scripts/u394/u394_a08_nobley2025_source_conditioned_slopes.mjs`
- `outputs/u394/U394_A08_NOBLEY2025_SOURCE_AUDIT.json`
- `outputs/u394/U394_A08_REPORT.md`

Scientific classification: independent acid/ligand/modifier constraints recovered; water-coextraction cross-validation remains open.


## Final U393/U394 workflow verification — 2026-12-11

Latest remote GitHub Actions run `48823577096` completed successfully: all 14 research checks passed (six U393 and eight U394). This run includes the A08 source audit and the final evidence/decision/project-state updates.

Operational note: the two Nobley summary CSVs were briefly created on the default branch after a missing branch argument; they were immediately deleted and verified absent from main. The intended files exist on the research branch. The default branch's current file tree does not contain these transcriptions; the create/delete commits remain in its history and are not rewritten.


## U394-A09 official SI locator — 2026-12-12

The official PMC full-text page identifies the Nobley–Jensen SI as `RA-015-D5RA06417A-s001.pdf` (PMC12624398; publisher listing 273 KB, PMC listing 266 KB). The article's data statement says equilibrium D and kinetic rate data are in the SI.

The exact PMC file URL is recorded in `data/source_manifests/nobley2025_si_retrieval_manifest.json`. Available binary retrieval attempts returned access/target-unreachable errors; no SI PDF bytes or raw values have been extracted. This is a locator recovery, not raw-data recovery.

Added:
- `data/source_manifests/nobley2025_si_retrieval_manifest.json`
- `outputs/u394/U394_A09_REPORT.md`
- `scripts/u394/u394_a09_si_locator_provenance_gate.mjs`

A09 adds a CI guard that checks the official locator and explicitly asserts that the binary/raw data are not yet claimed as retrieved.
