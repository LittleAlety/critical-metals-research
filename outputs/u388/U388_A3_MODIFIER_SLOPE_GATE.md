# U388-A3 — Matched modifier equilibrium slope constraints

2026-12-10. Source: Nobley & Jensen, DOI 10.1039/D5RA06417A, https://pmc.ncbi.nlm.nih.gov/articles/PMC12624398/ Tables 1–2 and 4. Unmodified data reused from DOI 10.1039/D5RA06672G; not an independent replication. Nd, TODGA 0.06–0.40 M total, 0.50 M HNO3, n-dodecane, nominal initial Nd 4.90 mM. DHOA and TBP series are distinct medium blocks. Reported errors are ±2 sigma from weighted regressions.

## Interval compatibility screen (not likelihood or species identification)
For fixed positive coefficients and free ligand activity, local log slope lies in convex hull of exponents. Weighted regression slope also lies in that hull for positive weights: it is a weighted average of pairwise secant slopes with weights proportional to w_i w_j (x_i-x_j)^2. Screen assumes reported free concentration is proportional to activity within each block. A model is compatible if its slope hull intersects reported interval.

| Block | Reported slope | Compatible models |
|---|---|---|
| unmodified | 3.33 ± 0.05 | M34, M234 |
| DHOA 0.25 M | 3.23 ± 0.09 | M34, M234 |
| DHOA 1 M | 3.41 ± 0.14 | M34, M234 |
| unmodified TBP comparison | 3.25 ± 0.05 | M34, M234 |
| TBP 0.25 M | 2.86 ± 0.05 | M23, M234 |
| TBP 1 M | 2.53 ± 0.08 | M23, M234 |
| TBP 0.25 M low | 2.43 ± 0.13 | M23, M234 |
| TBP 0.25 M high | 2.90 ± 0.06 | M23, M234 |
| TBP 1 M low | 2.00 ± 0.12 | M2, M23, M234 |
| TBP 1 M high | 2.57 ± 0.14 | M23, M234 |

M234 denotes positive mixture with exponent hull [2,4]; intersection is necessary only. Pure M3/M4 and M23 incompatible with unmodified slopes; M34 incompatible with TBP global slopes. A universal fixed 3/4 exponent family cannot explain all modifier blocks under stated assumptions. TBP low/high slopes are consistent with increasing effective exponent, but shared data and uncertain activity correction preclude independent significance claims. DHOA and TBP free-ligand correction protocols differ; unmodified reference 3.33 vs 3.25 must not be averaged or counted twice. Spectroscopy in the paper supports TBP changing the coordination environment; slope alone does not identify structure.

## New acid-response constraints
Table 4 corrected nitrate slopes (low/high, ±2 sigma): unmodified 3.03±0.08 / 6.91±0.39; TBP 0.25 M 2.96±0.40 / 6.53±0.10; TBP 1 M 2.71±0.07 / 5.74±0.22. These are along a coupled acid/activity path, not independent partial derivatives. Under authors' 3+2m interpretation, high-region effective m = 1.955±0.195, 1.765±0.050, 1.370±0.110. Low-region 1 M TBP interval excludes 3; do not silently round to 3. Investigate correction and model discrepancy.

## Status
Ten slope summaries and six nitrate slopes recovered, zero raw figure coordinates. No absolute K recovery: multiplying all coefficients by a common positive factor preserves slopes. No independent reviewer, no repository regression tests. This is a conditional model exclusion screen, not a causal explanation of U386 reversals. Next recover Fig 1/7 and SI S2 with original uncertainty and free ligand correction. No main modification.
