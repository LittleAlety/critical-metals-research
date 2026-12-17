# U388 B1/B2 audited reanalysis — 2026-12-10

Status: SYNTHETIC_ONLY; B1 reanalysis and B2 screening executed locally (Python/NumPy 2.3.5/SciPy 1.17.0), not independent reviewer certification or experimental validation. No changes to main.

## Audit and provenance

- B0 exact remote blob f07eaf2ce73290a6cdf06004350946af1434a793: 800/800 original checks passed; max mass balance residual 3.3306690738754696e-16 M.
- Original B1 test blob 909a7dcb862c2c23ac3061ad331df02caf9c92ce: 1/2 passed; D values differed by 1.3818635125062428e-10, failing a fixed-decimal check with default Brent tolerance. Tightened reference root xtol to 1e-14, relative comparison 1e-11 (absolute 1e-12), blind starting coefficients 1e4 and explicit optimizer success assertion. Fixed test blob 542b7c43875c22519ca7ead5bc20883d3628e313: 2/2 passed, remote verified against executed local blob.
- Legacy B1 full Monte Carlo timed out locally; reconstructed legacy source hash did not match remote. Do not certify legacy results. New executed B1 reanalysis supersedes all old numeric results; new B2 vectorized bisection and analytic Jacobian tested against independent Brent solver.
- B2 audited runner blob 117b168e1a379b5af7da9a25bc42d1c7dc5165bf; B1 reanalysis blob 62f6dde50ec40f9c5ef3ff131a73163980d0c823; both remote blobs match executed local blobs.
- For x=L_f in M, D=sum k_n x^n, k_n in M^-n; equivalently dimensionless activity x/c° with converted coefficients. Do not interpret these conditional coefficients as standard-state formation constants.
- Root uniqueness: with N=sum n t_n, M2=sum n² t_n, q=1+phi D, F_x=1+C(M2 q-phi N²)/(x q²)>0 for positive x, by Cauchy-Schwarz. This holds for the declared positive-coefficient proportional-acid model, not arbitrary loading-dependent acid speciation.
- Independent root max logD difference 1.4033219031261979e-13; analytic vs central finite difference max Jacobian error 9.628647046344696e-10; zero-loading gauge equivalence max logD error 8.881784197001252e-16. B2 uses two starts independent of truth, filters unsuccessful/nonfinite fits, flags near-bound estimates; optimizer success does not certify global optimality.

## B1 superseding results

At f=0, truth k=(2000,20000,100000), logD SD=0.02. Noiseless recovery <1e-5 relative error for all three designs. Twenty noise replicates per design, 60 total; all reported starts succeeded. Conditions evaluated at same truth rather than mixing noisy and noiseless fits.

| design | N | Jacobian condition | one noisy k2,k3,k4 | lnD RMSE |
|---|---:|---:|---|---:|
| broad |72|12.696705|1956.9174,20589.8312,97689.5085|0.02040085|
| narrow |24|394.539801|3093.4364,0.0000400494,191421.6479|0.02118411|
| fixed LT |18|118.549496|2662.2266,0.0000161791,241995.7316|0.02483700|

Broad 20-replicate medians: 1994.7375,20004.2487,100144.8062. Quantiles 2.5/97.5%: [1916.4839,18710.5830,96559.2733] and [2071.5633,21408.4011,103908.4466]. Narrow and fixed designs can have excellent residuals and practically zero k3 despite nonzero truth. Near-zero estimates need not hit the artificial optimizer lower bound. BIC (known sigma) M234 first, 87.7451 vs next M24 743.5190. These are simulation quantiles, not calibrated confidence intervals.

## B2-C2/D/E: nonlinear nuisance refitting

True f=.2; known Gaussian logD SD=.02; fixed f grid 0..0.6 step .02; reoptimize log-k at each grid point. Full f fit constrained 0..0.8. Grid threshold delta RSS/sigma² <= 3.841459 is exploratory nominal chi-square reference, not calibrated interval, especially invalid as a regular confidence argument for structurally unidentified or boundary parameters.

| design | N | fitted f | accepted grid points | free RMSE | f=0 refitted RMSE |
|---|---:|---:|---|---:|---:|
| zero load |18|0.05804849 (arbitrary)|all 31|0.02447418|0.02447418|
| low 0.2–2 mM |72|0.18921294|0.14,0.16,0.18,0.20,0.22,0.24|0.01968805|0.02361240|
| wide 0.2–20 mM |72|0.19298101|0.20 only|0.01774575|0.10240739|

The wide grid is too coarse to determine endpoints; refine around the optimum and calibrate coverage. The arbitrary zero-load fitted f is not a meaningful estimate. All profile starts succeeded. With f free, seven species sets compared on another common noisy wide dataset: M234 RMSE .0194220, M24 .0823292, M23 .1088039, M3 .1893593, M34 .1893593, M2 .5314772, M4 .7835669; known-noise BIC M234 85.0054 vs M24 1232.8862. BIC is a descriptive ranking; nonregular nested boundaries and unknown experimental noise require separate calibration.

## B2-A/B: stress screen

Three coefficient sets: baseline, k3 reduced 100x, k4 reduced 100x. Five noise levels .005,.01,.02,.05,.1; five replicates each, 75 fits; all starts succeeded. Not a power analysis. Median absolute relative errors (%), ordered k2/k3/k4:

| sigma | baseline | weak k3 | weak k4 |
|---|---|---|---|
| .005 |0.52/0.63/0.73|0.55/8.26/0.98|0.51/0.66/33.83|
| .01 |0.32/0.90/1.60|0.18/35.88/0.12|0.66/0.88/46.48|
| .02 |0.82/3.66/1.91|1.17/100.00/2.04|1.29/2.53/204.34|
| .05 |6.69/5.29/10.34|3.96/262.66/6.41|0.59/3.46/100.00|
| .1 |5.22/6.78/13.40|3.98/142.56/4.06|3.80/6.21/142.22|

At .02, weak k3 had 3/5 near-bound fits, weak k4 1/5. Small response errors do not certify minor species. Coefficient reduction is not identical to a fixed population fraction; actual fractions vary with ligand concentration.

## B2-G: design compression

Greedy local D-opt selection on baseline 72-condition candidate pool; no repeated rows; scores based on regularized information matrix with 1e-8 diagonal. Retained nuisance-adjusted acid information relative to corresponding full design:

| n | baseline | weak k3 | weak k4 |
|---:|---:|---:|---:|
|12|43.06%|37.95%|44.32%|
|18|58.73%|52.16%|60.35%|
|24|71.56%|66.65%|73.52%|

This is a local greedy design, not globally or robustly optimal; information metric is for f only, not guaranteed joint coefficient precision. No third-phase or loading feasibility constraints included. Full selected rows are emitted by runner.

## B3 data recovery

Priority source DOI 10.1039/D5RA06417A, https://pubs.rsc.org/en/content/articlelanding/2025/ra/d5ra06417a ; the paper's data availability statement says equilibrium distribution ratios and rate data are in supplementary information. PMC12624398 is another access route. RSC article endpoint was inaccessible in the current web tool and PMC HTML returned browser verification; no supplementary table bytes or numeric coordinates recovered. DOI 10.1039/D5RA06672G remains second candidate. No experimental fits; do not combine unlike acid/modifier conditions. Require original SI file, table/row provenance, total ligand, C0, phase ratio, acid/modifier block, D uncertainty, and independent acid loading constraints before B3.

## Reproduce

Run from repository root:
```sh
python scripts/u388/u388_b0_forward.py
python -m unittest discover -s tests -p test_u388_b1_recovery.py -v
python scripts/u388/u388_b2_audited.py > b2_results.json
python scripts/u388/u388_b1_reanalysis.py > b1_reanalysis.json
```

Remaining: independent reviewer (not performed), profile endpoint refinement and coverage calibration, held-out condition prediction, larger simulation matrix including weak k2 and unknown/loading-dependent acid binding, robust design with physical constraints, full repository regression suite, and original experimental data. B1 reanalysis validated for declared synthetic benchmark only; B2-A/B/C2/D/G screening executed but not final validation. No HPC needed.
