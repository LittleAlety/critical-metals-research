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
