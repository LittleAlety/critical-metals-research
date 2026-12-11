# U393 online execution record — C1.7 and C2 source recovery

Date: 2026-12-11
Repository: LittleAlety/critical-metals-research
Target branch: research/u388-independent-parameters

## Verified online commits

- Finite-step method script: `7cf2fb155f54093d4476c9082abd044ce2da1981`
- This record: `451d2446c7dd3b21235498115eb96bbb5b71ab11`
- Baldwin Table S4 transcription: `0046926be001ed3ea5ac7cb2d212de986d40b499`
- Baldwin descriptive analysis script: `274e8b5160d978555b2aa45751e6ec0b66149e54`
- Baldwin analysis JSON: `bc783a07057cee29805e16f2c24c188b9c97c4f0`

The branch `research/u388-independent-parameters` was confirmed to exist. The scripts and reports were fetched back from GitHub after creation. No main-branch merge was performed.

## C1.7: finite-step rank method

Added `scripts/u393/u393_c17_finite_step_rank.mjs`.

The script imports the existing stable conditional solver, computes four-metal response matrices using central differences at h and h/2, applies Richardson extrapolation, estimates singular values using a symmetric Jacobi eigensolver, constructs an explicit two-state rank-2 example, and runs seeded Gaussian-noise sensitivity trials.

Independent Python numerical cross-check of the same synthetic equations and parameter values:
- Relative second singular value at h=0.08: 1.0140e-8.
- Relative second singular value at h=0.04: 2.5337e-9.
- Relative second singular value after Richardson extrapolation: approximately 2.76e-12.
- Maximum absolute difference between Richardson-extrapolated and analytic local rank-one matrices: 1.996e-9.
- Explicit two-state matrix singular values: 5.91608, 4.12311, 5.36e-16, 1.75e-16 (rank 2).
- Synthetic Gaussian noise demonstration, 500 replicates per level, 2% relative singular-value cutoff: false rank>1 frequency 0/500 at sigma=0, 1e-5 and 1e-4; 179/500 at sigma=1e-3 (35.8%).

These are synthetic-method results, not experimental hypothesis tests. The Node.js script was fetched from GitHub but was not executed in GitHub Actions or a remote shell during this session. The Python check is independent and does not certify Node.js runtime compatibility. The 2% cutoff is illustrative and must not be used as a universal experimental threshold.

## C2.2: Baldwin 2018 source recovery and analysis

Recovered the original supporting-information Table S4 for:
Baldwin et al., “Outer-Sphere Water Clusters Tune the Lanthanide Selectivity of Diglycolamides,” ACS Central Science (2018), DOI 10.1021/acscentsci.8b00223.

Source: https://pubs.acs.org/doi/suppl/10.1021/acscentsci.8b00223/suppl_file/oc8b00223_si_001.pdf

Transcribed 29 lanthanide-loading observations plus two blank/baseline rows into:
- `data/transcribed/baldwin2018_table_s4_water_loading.csv`

Added reproducible descriptive analysis:
- `scripts/u393/u393_c22_baldwin_water_descriptive.mjs`
- `outputs/u393/U393_C22_BALDWIN_TABLE_S4_DESCRIPTIVE.json`

The analysis conditions on the 0.25 M TODGA blank water concentration 0.046 M and fits the descriptive relation:
`W_org = 0.046 + h_element * [Ln]_org`
with unweighted least squares, separately by element. This is a loading-response slope, not a coordination number, equilibrium constant or distribution ratio.

Results (h in mol water per mol organic-phase Ln):
- La: n=6, h=1.8926, RMSE=0.01207 M.
- Pr: n=6, h=2.6038, RMSE=0.00899 M.
- Sm: n=4, h=4.2992, RMSE=0.00560 M.
- Gd: n=4, h=4.7374, RMSE=0.00414 M.
- Dy: n=4, h=4.5080, RMSE=0.00209 M.
- Tm: n=5, h=4.4829, RMSE=0.00093 M.

A single pooled slope is 2.5099 and gives RMSE 0.02552 M; six element-specific slopes reduce the in-sample RMSE to 0.00737 M. The light-element pooled slope (La/Pr/Sm) is 2.3362; the heavy-element pooled slope (Gd/Dy/Tm) is 4.5764. This supports a descriptive increase in water-loading response from light to middle lanthanides and an approximate heavy-element plateau in this specific 0.25 M TODGA / 0.5 M NaNO3 condition block. It does not establish distinct stoichiometric water coordination or prove causality.

The source paper states that Figure 3a omits error bars. The table concentrations are rounded. Therefore these regressions are unweighted descriptive fits; inferential confidence intervals and formal model selection are not claimed. The leave-one-out errors in the JSON are within-element predictive diagnostics, not external validation.

## C2.1: Woodhead 2019 acid-loading source recovery

Recovered the author manuscript and full Supporting Information tables for:
Woodhead et al., “Nitric Acid Extraction into a TODGA Solvent Modified with 1-Octanol,” Solvent Extraction and Ion Exchange 37 (2019), DOI 10.1080/07366299.2019.1625201.

Public manuscript/appendix: https://publikationen.bibliothek.kit.edu/1000096463/80255065

The appendix contains Table SI 2 with equilibrium aqueous and organic HNO3 concentrations, TODGA concentration, mass balance, D, fit-inclusion flags and estimated error for the TODGA/Exxsol D80 condition block. It distinguishes Series 1, 2, 3 and 4; Series 3 is explicitly excluded due to systematic offset, low-acidity points are excluded from fitting, and some rows are excluded for poor mass balance or late receipt. Conditions differ between series (ambient 20–25 °C, 20±0.5 °C, and 22±1 °C). These blocks must not be blindly pooled.

The paper reports a published model with acid/TODGA adduct stoichiometries including 4:1, 3:1, 2:1, 1:1 and 2:2, and gives fitted constants in Table 3: beta41=9.056e-7, beta31=9.009e-5, beta21=0.02193, beta11=0.4482, beta22=0.4987. The reported fitted-data RMSE is 9.9% overall, with larger relative error at low aqueous acidity. This is a literature-reported fit, not a new independent reproduction.

The full Table SI 2 has been located in the public manuscript, but has not yet been transcribed into the repository or independently refitted in this session. Therefore C2.1 remains source-recovered but fit-pending.

## C3: independent partition and separation-factor prediction

Not closed. Baldwin Table S4 contains water and organic lanthanide loading but is not itself a complete partition-ratio dataset. The Baldwin article discusses D for La, Pr, Sm and Gd, but the exact row-level D observations have not yet been transcribed and audited here; Dy and Tm aqueous concentrations were below detection in the concentrated series, preventing direct D calculation in that regime. The Woodhead table concerns nitric-acid distribution, not lanthanide distribution ratios. It cannot serve as the target labels for lanthanide separation-factor prediction.

No cross-source or held-out prediction is claimed. C3 requires row-level metal D_i data, matched acid/TODGA/temperature/phase-ratio conditions, and a declared treatment of censored values.

## Reproducibility

From repository root:
```bash
node scripts/u393/u393_c17_finite_step_rank.mjs
node scripts/u393/u393_c22_baldwin_water_descriptive.mjs
```

The Baldwin CSV, script and JSON were committed and fetched back from GitHub. The Node.js scripts have not been executed remotely in this session; Python independently reproduced the reported Baldwin regressions and finite-step numerical cross-check. Full repository regression tests have not been run.

## Scientific status

- C1.7: method implemented and independently cross-checked in Python; JavaScript execution and calibrated experimental noise test pending.
- C2.2: Baldwin raw Table S4 transcribed and descriptive loading slopes computed.
- C2.1: Woodhead raw table located; transcription and independent parameter refit pending.
- C3: not completed; no new independent Ln distribution/separation-factor prediction.

Classification:
`BALDWIN_SOURCE_RECOVERED_AND_DESCRIPTIVELY_ANALYZED; WOODHEAD_SOURCE_RECOVERED_FIT_PENDING; FINITE_STEP_RANK_METHOD_ADDED; C3_BLOCKED_ON_ROW_LEVEL_METAL_D_DATA`.
