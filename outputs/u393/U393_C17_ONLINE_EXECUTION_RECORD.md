# U393 online execution record — C1.7, C2 and C3 status

Date: 2026-12-11
Repository: LittleAlety/critical-metals-research
Target branch: research/u388-independent-parameters

## Verified GitHub commits

- Finite-step rank method: `7cf2fb155f54093d4476c9082abd044ce2da1981`
- Initial execution record: `451d2446c7dd3b21235498115eb96bbb5b71ab11`
- Baldwin Table S4 transcription: `0046926be001ed3ea5ac7cb2d212de986d40b499`
- Baldwin descriptive analysis: `274e8b5160d978555b2aa45751e6ec0b66149e54`
- Baldwin results: `bc783a07057cee29805e16f2c24c188b9c97c4f0`
- Woodhead Table SI2 transcription: `b216dfd9849d4670bfb604eaa23c9e30defa36e9`
- Woodhead published-model reproduction script: `1e9193e732b0bce84b9987e224d39c3c213336aa`
- Woodhead reproduction results: `e1daece88dd30d01e7f96915a3a05452869bca55`

Branch `research/u388-independent-parameters` was confirmed to exist. New files were fetched back from GitHub after creation. No main-branch merge was performed.

## C1.7: finite-step rank method

Added `scripts/u393/u393_c17_finite_step_rank.mjs`.

It builds a four-metal/three-state synthetic conditional system, computes central-difference response matrices at h and h/2, applies Richardson extrapolation, computes singular values with a symmetric Jacobi eigensolver, constructs an explicit rank-two example, and runs seeded Gaussian-noise sensitivity trials.

Independent Python numerical cross-check of the same equations and parameters:
- Relative second singular value at h=0.08: 1.0140e-8.
- At h=0.04: 2.5337e-9.
- After Richardson extrapolation: approximately 2.76e-12.
- Maximum absolute difference between Richardson-extrapolated and analytic local rank-one matrices: 1.996e-9.
- Explicit two-state matrix singular values: 5.91608, 4.12311, 5.36e-16, 1.75e-16 (rank 2).
- Synthetic noise experiment, 500 replicates/level, illustrative 2% relative singular-value cutoff: false rank>1 frequency 0/500 at sigma=0, 1e-5 and 1e-4; 179/500 at sigma=1e-3 (35.8%).

These are synthetic-method results, not experimental hypothesis tests. The committed Node.js entry point has not been executed as a repository command in this session. The Python cross-check does not certify Node.js runtime compatibility. The 2% cutoff is illustrative, not a universal experimental threshold.

## C2.2: Baldwin 2018 water-loading source and analysis

Recovered Baldwin et al., “Outer-Sphere Water Clusters Tune the Lanthanide Selectivity of Diglycolamides,” ACS Central Science (2018), DOI 10.1021/acscentsci.8b00223, Supporting Information Table S4.

Original SI:
https://pubs.acs.org/doi/suppl/10.1021/acscentsci.8b00223/suppl_file/oc8b00223_si_001.pdf

Transcribed 29 lanthanide-loading observations plus two baseline rows:
- `data/transcribed/baldwin2018_table_s4_water_loading.csv`

Added:
- `scripts/u393/u393_c22_baldwin_water_descriptive.mjs`
- `outputs/u393/U393_C22_BALDWIN_TABLE_S4_DESCRIPTIVE.json`

Conditioning on the 0.25 M TODGA blank water concentration 0.046 M, unweighted per-element descriptive fits of `W_org = 0.046 + h_element [Ln]_org` give h (mol water/mol Ln):
- La: n=6, h=1.8926, RMSE=0.01207 M.
- Pr: n=6, h=2.6038, RMSE=0.00899 M.
- Sm: n=4, h=4.2992, RMSE=0.00560 M.
- Gd: n=4, h=4.7374, RMSE=0.00414 M.
- Dy: n=4, h=4.5080, RMSE=0.00209 M.
- Tm: n=5, h=4.4829, RMSE=0.00093 M.

A single pooled slope is 2.5099 (RMSE 0.02552 M); six element-specific slopes give in-sample RMSE 0.00737 M. Light La/Pr/Sm pooled slope is 2.3362; heavy Gd/Dy/Tm pooled slope is 4.5764. This supports a descriptive rise from light to middle lanthanides and an approximate heavy-element plateau in this particular 0.25 M TODGA / 0.5 M NaNO3 condition block. It does not establish coordination numbers, equilibrium constants, or causality. Table S4 values are rounded and the paper's Figure 3a omits error bars; no inferential confidence intervals are claimed.

## C2.1: Woodhead 2019 acid-loading source and published-model reproduction

Recovered the author manuscript and Table SI2 for Woodhead et al., “Nitric Acid Extraction into a TODGA Solvent Modified with 1-Octanol,” Solvent Extraction and Ion Exchange 37 (2019), DOI 10.1080/07366299.2019.1625201.

Public author manuscript and appendix:
https://publikationen.bibliothek.kit.edu/1000096463/80255065

Transcribed all 74 Table SI2 rows, including series, initial/equilibrium aqueous acid, equilibrium organic acid, mass balance, D, fit inclusion flag and reported estimated error:
- `data/transcribed/woodhead2019_table_si2_todga_exxsol_d80.csv`

Online audit of the transcription:
- 74 rows total.
- 58 rows marked “Used in Fitting”.
- Series 1: 30 rows, 19 included.
- Series 2: 13 rows, 12 included.
- Series 3: 4 rows, all excluded due to systematic offset.
- Series 4: 27 rows, all included.
- Maximum absolute discrepancy between tabulated D and [HNO3]org,eq/[HNO3]aq,eq: 3.55e-4, consistent with displayed rounding.

Reproduced the paper's published conditional acid-adduct model using its published Table 3 constants, not a new fit:
- beta41=9.056e-7
- beta31=9.009e-5
- beta21=0.02193
- beta11=0.4482
- beta22=0.4987
- gamma_s coefficients A=0.108, B=0.5962, C=0.6100, D=0.1131, E=-0.002716.

Added:
- `scripts/u393/u393_c21_woodhead_published_model_reproduction.mjs`
- `outputs/u393/U393_C21_WOODHEAD_MODEL_REPRODUCTION.json`

The published-parameter model was evaluated against the 58 rows marked for fitting:
- Overall relative RMSE: 9.943% (paper reports 9.9%).
- Equilibrium aqueous acidity <1.5 M: 17.075% (paper reports 17%).
- Equilibrium aqueous acidity >=1.5 M: 5.625% (paper reports 5.6%).

This close numerical reproduction supports the transcription and implementation of the published model. It is **not** an independent parameter fit, and it does not validate the model outside the original TODGA/Exxsol D80 condition block. Series have different temperature/experimental blocks and the paper's inclusion flags were preserved.

## C3: independent metal partition and separation-factor prediction

Not completed. Baldwin Table S4 provides organic water and lanthanide loading, not a complete row-level metal distribution-ratio matrix. The article describes distribution data for La, Pr, Sm and Gd, but exact raw D rows have not yet been transcribed and audited here; Dy and Tm aqueous concentrations were below detection in the concentrated series, preventing direct D calculation in that regime. Woodhead Table SI2 is nitric-acid distribution, not lanthanide distribution.

No independent lanthanide D_i or separation-factor prediction is claimed. C3 requires row-level metal D data with matched acid/TODGA/temperature/phase-ratio conditions and an explicit treatment of censored observations.

## Reproducibility and execution status

Repository-root commands:
```bash
node scripts/u393/u393_c17_finite_step_rank.mjs
node scripts/u393/u393_c22_baldwin_water_descriptive.mjs
node scripts/u393/u393_c21_woodhead_published_model_reproduction.mjs
```

The source tables, scripts and JSON outputs were committed and fetched back from GitHub. The underlying Baldwin regressions and Woodhead published-model reproduction were independently evaluated in the available JavaScript/Python analysis runtimes, but the committed Node.js entry points were not run from a checked-out repository, and full repository regression tests were not run.

## Scientific classification

`C1.7_METHOD_ADDED_WITH_INDEPENDENT_NUMERICAL_CROSSCHECK; C2.2_BALDWIN_SOURCE_TRANSCRIBED_AND_DESCRIPTIVELY_ANALYZED; C2.1_WOODHEAD_PUBLISHED_MODEL_REPRODUCED; C3_PENDING_ROW_LEVEL_LANTHANIDE_D_DATA`.

This is substantial progress in C1/C2, but **not completion of all C tasks**. The remaining decisive gap is C3: independently measured lanthanide partition ratios and separation factors, with condition-matched validation.


---

# U393-C1.7/C2/C3 completion audit — 2026-12-11

## C1.7: corrected numerical-rank implementation and actual Node execution

The original finite-step script's singular-value routine formed A^T A and diagonalized that Gram matrix. This squares the condition number and creates a numerical floor for very small singular values. That defect was discovered when the fetched script was executed under Node.js v22.16.0 in an isolated local mirror.

Correction:
- Replaced the Gram-matrix eigensolver with a one-sided Jacobi SVD.
- Added assertions for O(h^2) second-singular-value convergence, Richardson cancellation, analytic/finite-difference consistency, and an explicit rank-two response.
- Recorded the run in `outputs/u393/U393_C17_FINITE_STEP_RANK_NODE_RUN.json`.

Actual Node output:
- Relative sigma2(h): 1.01405e-8.
- Relative sigma2(h/2): 2.53468e-9; ratio 0.24997, consistent with O(h^2).
- Relative sigma2(Richardson): 2.77205e-12.
- Richardson matrix vs analytic matrix maximum absolute error: 1.99544e-9.
- Explicit two-state matrix numerical rank: 2.
- Noise demo (500 replicates per level; illustrative 2% cutoff): false rank-2 fraction 0 at sigma=0, 1e-5, 1e-4; 0.31 at sigma=1e-3.

The updated script passed its assertions in Node v22.16.0. This was an isolated mirror containing the exact fetched solver and script source, not a full git checkout or GitHub Actions run. The noise demonstration is not a calibrated experimental type-I error analysis.

## C2.1: Woodhead independent parameter refit and leave-series-out test

Added:
- `scripts/u393/u393_c21_woodhead_leave_series_out_refit.mjs`
- `outputs/u393/U393_C21_WOODHEAD_LEAVE_SERIES_OUT_REFIT.json`

The five positive beta constants were refitted in log space, with the published gamma_s correlation fixed and the row-specific published estimated relative standard deviations used to standardize log residuals. Series 3 remains excluded as specified by the paper.

Three leave-one-series-out folds were evaluated:
- Hold out Series 1: refitting improves training relative RMSE 8.96% to 7.97%, but worsens held-out relative RMSE 11.70% to 12.30%.
- Hold out Series 2: refitting worsens training relative RMSE 11.07% to 12.48% and held-out relative RMSE 2.78% to 6.37%.
- Hold out Series 4: refitting worsens training relative RMSE 9.32% to 12.30% and held-out relative RMSE 10.61% to 21.29%.

Interpretation: minimizing the heteroscedastic weighted objective lowers weighted training SSE, but does not improve held-out series prediction in any fold. The published parameter set remains the better transfer baseline among the tested choices. This is a negative but useful result: the data do not support freely re-estimating the five constants as a more predictive model. It is not an external-source validation; the series are from one paper and have different temperature/lab conditions.

## C2.2: Baldwin pre-specified light/heavy grouped loading model

Added:
- `scripts/u393/u393_c22_baldwin_grouped_heldout_element.mjs`
- `outputs/u393/U393_C22_BALDWIN_GROUPED_LOEO.json`

With the published Gd breakpoint used to define light (La/Pr/Sm) and middle-heavy (Gd/Dy/Tm) groups, fixed-baseline slope estimates are:
- pooled: 2.5099;
- light group: 2.3362;
- middle-heavy group: 4.5764.

Leave-one-element-out RMSE improves from 0.03285 M (one pooled slope) to 0.02567 M (two groups), a descriptive 21.9% reduction. This is still one condition block, six elements and rounded data; it is not evidence for a specific coordination number or causal water mechanism.

## C3.1: Baldwin concentrated-system D data recovered by digitization

The main article's Figure 2b contains D versus equilibrium organic metal concentration for La, Pr, Sm and Gd. The SI Table S4 provides matched organic metal concentrations and water/nitrate values for the same loading series. The figure was manually digitized and paired by matching the organic metal concentration points.

Added:
- `data/transcribed/baldwin2018_figure2b_distribution_digitized.csv`
- `scripts/u393/u393_c31_baldwin_distribution_water_pairing.mjs`
- `outputs/u393/U393_C31_BALDWIN_D_WATER_PAIRED_DIGITIZATION.json`

Digitization calibration: image 552x825 px; plot x-axis 0–0.1 M; log10(D) axis −1 to 3; estimated point-center uncertainty ±2 vertical pixels, corresponding to approximately ±5.8% in D. This is figure-derived approximate data, not a raw tabulated D dataset.

At common [Ln]_org = 0.014 M, log-linear interpolation across the measured concentration range gives:
- La: D ≈ 2.244; H2O/NO3 ≈ 1.109.
- Pr: D ≈ 3.050; H2O/NO3 ≈ 1.244.
- Sm: D ≈ 4.129; H2O/NO3 ≈ 1.490.
- Gd: D ≈ 7.800; H2O/NO3 ≈ 1.664.

Relative to La, digitized separation factors are approximately Pr/La=1.36, Sm/La=1.84 and Gd/La=3.48. D and water/nitrate are monotonically ordered across these four elements (Spearman rho=1), consistent with the paper's qualitative observation.

However, a simple one-variable model ln(D)=a+b(H2O/NO3) gives poor leave-one-element-out prediction (log-RMSE=0.216): held-out Sm is overpredicted by about 28%, and Gd is underpredicted by about 29%. Thus water co-extraction is associated with selectivity but is not, by itself, a validated quantitative predictor. Inner-sphere binding/ionic-radius contributions, nonlinearity, or other metal-specific terms remain necessary candidates.

Limitations:
- Only four elements have measurable concentrated-system D; Dy/Tm aqueous concentrations were below detection and are censored, not zero.
- D is digitized from the plotted figure and carries about ±5.8% point-picking uncertainty.
- This is within-source association and leave-one-element-out interpolation, not leave-source validation.
- No causal claim that co-extracted water drives D is justified.

## Overall C1.7–C3 status

- C1.7: finite-step SVD method corrected and Node-executed in an isolated mirror; noise threshold remains illustrative.
- C2.1: published acid model reproduced; new refits fail to improve held-out series performance.
- C2.2: original water-loading table analyzed; grouped LOEO modestly improves descriptive prediction.
- C3.1: concentrated-system D digitized and paired with water loading; simple water-only quantitative prediction fails on Sm/Gd leave-one-element-out.
- C3.2/C3.3: independent cross-source prediction and full acid-water-metal mechanistic model remain open.

Scientific classification:
`C1.7_METHOD_NODE_VALIDATED_AFTER_STABLE_SVD_FIX; C2.1_PUBLISHED_MODEL_REPRODUCED_BUT_REFIT_NOT_PREDICTIVE; C2.2_GROUPED_LOADING_DESCRIPTIVE_LOEO; C3_WITHIN_SOURCE_D_RECOVERED_AND_WATER_ONLY_MODEL_WEAK`.

This closes the immediate methods and source-recovery tasks but does not establish the unified theory. The next decisive step is a condition-matched, cross-source model with identifiable acid/water/metal terms, while preserving the demonstrated failure of a water-only predictor as a constraint.


## Post-run correction: C3 digitized-D interpolation (2026-12-11)

A local Node execution of the committed C31 script exposed an error in the earlier result JSON: the first calculation regressed `log10(D)` but exponentiated with `exp()` rather than `10**()`. The C31 script itself uses natural logarithms and was correct; the previous JSON values and associated separation factors were not.

The corrected natural-log regression gives D at [Ln]org = 0.014 M:
- La: 6.432
- Pr: 13.038
- Sm: 26.180
- Gd: 113.258

Corrected relative separation factors: Pr/La=2.027, Sm/La=4.070, Gd/La=17.608.

The corrected water/nitrate-only leave-one-element-out test is worse:
- La: −11.3%
- Pr: −14.5%
- Sm: +76.5%
- Gd: −54.8%
- log-RMSE = 0.498.

The JSON result was corrected and the C31 script's Node execution was checked against these values. This correction strengthens the conclusion that water/nitrate alone is not a quantitative predictor. Earlier D estimates (La 2.244, Pr 3.050, Sm 4.129, Gd 7.800) and earlier LOEO errors are superseded and must not be cited.


## GitHub Actions validation — 2026-12-11

Added `.github/workflows/u393-validation.yml` to run all six U393 scripts on research-branch pushes and PRs to main. The first remote GitHub Actions run completed successfully:
- Workflow: `U393 research validation`
- Run ID: `48806876517`
- Commit: `57981317b9bdf42bc7b0853fd5e7754c2fca95a3`
- Job: `u393-node-validation`
- Conclusion: `success`
- All six steps passed: C1.7 stable SVD; Woodhead published reproduction; Woodhead leave-series-out refit; Baldwin water loading; Baldwin grouped LOEO; Baldwin D-water pairing.

This is the first actual GitHub-hosted execution of the committed Node scripts, replacing the earlier local-mirror-only status. It is a targeted U393 workflow, not the repository's full test suite.
