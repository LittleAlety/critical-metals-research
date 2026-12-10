> **SUPERSEDED / PROVISIONAL HISTORICAL RECORD:** The numerical results and PASS decision below are not the frozen output of the current runner. Use [U388_B1_B2_AUDITED_REANALYSIS.md](U388_B1_B2_AUDITED_REANALYSIS.md) and `scripts/u388/u388_b1_reanalysis.py` instead. The legacy runner timed out during the current audit; its original unit test also failed before the precision fix. Historical content is retained for traceability.

# U388-B1 — Synthetic parameter recovery and identifiability stress test

**Status:** computationally supported for the declared synthetic benchmark only.  
**Data provenance:** all observations in this work package are synthetic. No literature coordinates or experimental measurements were used.

## Question

Can the U388-B0 finite-loading forward model recover positive conditional coefficients for an M2/M3/M4 mixture from total ligand concentration, initial metal concentration, phase ratio, and observed distribution ratio? Which design variables carry the most information?

## Model

```
D = k2*l_f^2 + k3*l_f^3 + k4*l_f^4
L_T = l_f + C0*(2*k2*l_f^2 + 3*k3*l_f^3 + 4*k4*l_f^4)/(1 + phi*D)
```

Standard concentration is 1 M. Acid-bound ligand is fixed at zero in this benchmark.

True synthetic coefficients:
- k2 = 2.0e3 M^-2
- k3 = 2.0e4 M^-3
- k4 = 1.0e5 M^-4

Noise is multiplicative lognormal: SD[ln D] = 0.02. Synthetic observations were generated with an independent scalar root implementation (SciPy brentq); fitting uses the repository U388-B0 bisection solver. This separates numerical implementations, but it remains a synthetic inverse-crime benchmark at the model-structure level.

## Main recovery result

Broad design: 72 conditions from LT = 0.06, 0.10, 0.16, 0.24, 0.32, 0.40 M; C0 = 0.2, 0.5, 1, 2 mM; phi = 0.5, 1, 2.

An exploratory fixed-seed noisy fit recovered:
- k2 = 2.0731e3 M^-2 (3.66% high)
- k3 = 1.9052e4 M^-3 (4.74% low)
- k4 = 1.0221e5 M^-4 (2.21% high)
- logD RMSE = 0.02031, consistent with the imposed 0.02 log-noise scale.

A separate 40-replicate exploratory Monte Carlo run on the same benchmark gave broad-design median estimates:
- k2 = 1.9957e3 M^-2
- k3 = 2.0157e4 M^-3
- k4 = 9.9583e4 M^-4

Relative median biases were -0.21%, +0.79%, and -0.42%, respectively. Empirical 2.5–97.5% quantiles:
- k2: 1.8961e3–2.0466e3
- k3: 1.9022e4–2.1717e4
- k4: 9.5840e4–1.0348e5

These are simulation quantiles, not experimental confidence intervals. The Monte Carlo prototype and the committed runner use fixed but not identical random streams; rerunning the committed script produces its own deterministic benchmark output.

## Design identifiability

Finite-difference Jacobian singular values for log-parameter sensitivities:

| Design | Observations | Singular values (descending) | Condition number |
|---|---:|---|---:|
| Broad LT span (0.06–0.40 M) | 72 | 4.938, 2.161, 0.389 | 12.70 |
| Narrow LT span (0.10–0.12 M) | 24 | 2.918, 0.216, 0.00740 | 394.54 |
| Fixed LT=0.10 M, vary C0 and phi | 18 | 2.576, 0.343, 0.0217 | 118.55 |

The broad ligand-concentration span is substantially better conditioned in this synthetic setup. Varying C0 and phase ratio at one LT does not replace a broad LT range for separating three coefficients. This is local sensitivity evidence for the specified parameter point and design, not a universal theorem that C0 never helps.

## Candidate-model comparison

On the same 72 noisy synthetic observations, BIC ranked the true M234 model first. Approximate logD RMSE:
- M234: 0.0203
- M24: 0.0594
- M34: 0.1036
- M23: 0.1107
- M3: 0.1116
- M4: 0.6706
- M2: 0.7061

This demonstrates discrimination under the chosen coefficient values, concentration range, and noise model. It does not establish that BIC will reliably identify species in real extraction systems.

## Reproducibility files

- `scripts/u388/u388_b1_recovery.py`: deterministic synthetic benchmark runner; emits JSON with coefficient recovery, Jacobian conditioning, candidate-model BIC, and Monte Carlo summaries.
- `tests/test_u388_b1_recovery.py`: two regression tests, including independent-generator/forward-solver agreement and noiseless coefficient recovery.

Run from repository root:
```bash
python scripts/u388/u388_b1_recovery.py
python -m unittest tests/test_u388_b1_recovery.py
```

## Important qualifications

1. The benchmark assumes the correct finite-loading mass-balance form and positive, constant coefficients.
2. Acid binding, nitrate co-extraction, activity coefficients, aggregation, phase nonideality, and uncertainty in phi are omitted.
3. Synthetic generator and fitted model share the same thermodynamic model structure; the independent root solver only checks numerical implementation, not structural truth.
4. The Monte Carlo results are exploratory; more replicates and profile-likelihood/bootstrap calibration are needed before using intervals for decisions.
5. A good synthetic recovery result is not evidence that a real TODGA system contains M2/M3/M4 species.

## Decision and next step

**U388-B1: PASS for the declared synthetic benchmark only.** Proceed to B2: profile likelihood and practical-identifiability mapping across coefficient ratios, noise levels, concentration spans, and model misspecification. Only after that should raw literature coordinates be fitted. No experimental parameter has been estimated in this work package.
