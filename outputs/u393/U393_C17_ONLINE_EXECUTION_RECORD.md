# U393-C1.7 online execution record

Date: 2026-12-11
Repository: LittleAlety/critical-metals-research
Target branch: research/u388-independent-parameters

## Scope and evidence discipline

This work advances the finite-step/rank issue with a reproducible Node.js script. It does **not** claim that the complete C1.7-C3 programme is closed. The GitHub connector exposed branch search and file fetch/create operations, but no repository tree listing or arbitrary branch code-search operation. The known branch was confirmed to exist. The C1.2 solver and C1.6 rank-validation script were fetched from that branch.

The following targeted candidate paths were checked and returned 404 on the target branch:
- data/raw/woodhead_2019.csv
- data/processed/woodhead_2019.csv
- outputs/u391/woodhead_2019_raw.csv
- data/raw/baldwin_2018.csv
- data/processed/baldwin_2018.csv
- outputs/u391/baldwin_2018_raw.csv
- outputs/u391/U391_B8_WOODHEAD_DATA.csv
- outputs/u391/U391_B8_BALDWIN_DATA.csv
- outputs/u391/WOODHEAD_2019_DATA.json
- outputs/u391/BALDWIN_2018_DATA.json

These misses do not prove that no relevant data exist elsewhere in the repository. They mean that this online session could not locate the source tables with the available repository operations. No acid-loading or water-loading parameter fit, partition-coefficient fit, or separation-factor prediction is reported. The prior 27-row and 29-row counts are not substituted for source-level measurements.

## C1.7.1-C1.7.2: finite-step rank and Richardson analysis

Added:
- `scripts/u393/u393_c17_finite_step_rank.mjs`

The script imports the existing stable solver, forms a four-metal/three-state synthetic conditional system, computes central-difference response matrices at h and h/2, applies Richardson extrapolation, computes singular values with a symmetric Jacobi eigensolver, constructs an explicit rank-two response example, and performs seeded Gaussian-noise sensitivity trials.

The mathematical distinction is:
- Local Jacobian of a one-internal-state model: rank <= 1.
- Finite-amplitude secants: not the same object as the local Jacobian; curvature can produce a small apparent second singular value.
- Measured response matrix: additionally contains measurement and finite-difference noise.

For central differences, the leading truncation error is O(h^2). Richardson extrapolation
`R_ext = (4 R(h/2) - R(h))/3`
cancels that leading term when the response is sufficiently smooth.

## Independent numerical cross-check

The same synthetic equations and parameter values were independently evaluated in Python (not by executing the committed Node.js script). Results:
- At h=0.08, relative second singular value: 1.0140e-8.
- At h=0.04, relative second singular value: 2.5337e-9.
- After Richardson extrapolation, relative second singular value: approximately 2.76e-12.
- Richardson matrix vs analytic local rank-one matrix: maximum absolute difference 1.996e-9.
- Explicit two-state construction singular values: 5.91608, 4.12311, 5.36e-16, 1.75e-16; numerical rank 2.
- Gaussian-noise demonstration, 500 replicates per level, rank cutoff 2% of the leading singular value: false rank>1 frequency 0/500 at sigma=0, 1e-5, and 1e-4; 179/500 at sigma=1e-3 (35.8%).

The noise experiment is synthetic and uses an illustrative threshold. It is not a calibrated experimental hypothesis test. The committed Node.js entry point has not been executed in this session because no remote shell/Actions dispatch capability was exposed. The independent Python cross-check does not certify JavaScript runtime compatibility.

## C1.7.3: statistical interpretation

Do not select a fixed universal threshold for sigma_2/sigma_1. The threshold must be calibrated against:
1. replicate measurement covariance;
2. uncertainty propagation through the finite-difference stencil;
3. perturbation-size convergence;
4. bootstrap or parametric-bootstrap null distributions under the fitted one-state model.

The noise demonstration shows why: a fixed 2% cutoff can have a substantial false-positive rate when the noise scale becomes large relative to the leading response.

## C2: experimental parameter inversion status

Woodhead acid-loading and Baldwin water-loading fits remain blocked in this execution. The stable solver treats acid and water as fixed conditional reservoirs; it does not close their mass balances or activities. The identified data paths were not found, and no source-level measurement table with the required units, conditions, uncertainties, and independent replicate structure was available through the exposed operations.

Do not fit the previously reported inventory inequalities as if they were equilibrium constants or distribution ratios. Required inputs for a defensible fit include, at minimum:
- per-observation initial and equilibrium phase concentrations;
- phase volumes/phase ratio and temperature;
- acid and water analytical concentrations or activities;
- ligand concentration and identity;
- source DOI/table/page and transcription provenance;
- measurement uncertainty or a clearly declared error model.

Woodhead and Baldwin must remain separate condition blocks. A combined fit is not justified merely because both involve TODGA.

## C3: independent prediction status

No independent distribution-ratio or separation-factor prediction is claimed. Such predictions require independently measured partition data and a parameter set identifiable without using the held-out condition/source. The current loading constraints are not substitutes for D_i or alpha_ij.

## Reproducibility and remaining checks

Run from repository root:
```bash
node scripts/u393/u393_c17_finite_step_rank.mjs
```

The script has been fetched back from GitHub after creation, confirming its remote content and blob SHA. It has not been run by GitHub Actions in this session. Full repository tests have not been run.

## Scientific classification

`FINITE_STEP_RANK_METHOD_ADDED; INDEPENDENT_PYTHON_CROSSCHECK; C2_C3_BLOCKED_BY_SOURCE_DATA_AND_RUNTIME_ACCESS`

This is a methods milestone, not a unified extraction theory validation. The next action is to obtain/locate the source tables and make the Node.js script executable in the repository CI, then fit each experimental source independently with explicit identifiability and held-out prediction checks.
