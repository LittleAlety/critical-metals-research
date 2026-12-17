# U388-A0 — Independent conditional constants: exact interval and falsification gate

## Baseline audit (2026-12-10)
PR #3 remains open. Its description is stale (42 evidence entries, 42/44 PASS); COMPLETION_REPORT.md §15 states 46 entries and 45/45 PASS, whereas earlier sections retain historical counts. NEXT_STAGE_PLAN.md still calls E/F missing. Do not overwrite historical records or merge PR #3. Freeze this discrepancy until CSV and manifest reconciliation.

## New analytical result
For independent single-metal extraction, fixed conditional concentration constant K', positive LT, phase ratio phi=Vorg/Vaq, initial aqueous metal C0, and known stoichiometry n>0:
x=Lf/LT=1-n*C0/(phi*LT)*phi*D/(1+phi*D).
Define xi=K' LT^n, lambda=C0/(phi LT). Then ln xi=ln D-n ln x.
If n lambda<1, 0 <= ln xi-ln D <= -n ln(1-n lambda).
This is a one-cell bound, not a four-cell interaction bound. It follows directly from 0<=phi D/(1+phi D)<=1 and monotonicity of -ln x. It does not require a fitted K'. It is conditional on the single-species model, no additional ligand sinks, and fixed medium. Low metal loading alone does not establish those conditions.

For a desired worst-case natural-log error epsilon, a sufficient design is lambda <= (1-exp(-epsilon/n))/n. At epsilon=0.1, n=2 gives 0.0243853; n=3 gives 0.0109280. At epsilon=0.01, n=3 gives 0.00110926. Thus lambda<=1e-6 is not necessary for this specific error guarantee. At LT=0.1 M and phi=1 the n=3, epsilon=0.01 design allows C0<=0.110926 mM.

## Independent concentration series test
Use dimensionless l=Lf/c_ref with c_ref=1 M. Under fixed medium, D=k2*l^2+k3*l^3, so D/l^2=k2+k3*l. Two distinct positive free ligand concentrations identify the two coefficients in exact arithmetic; at least three are needed for a residual check, and replicates for experimental uncertainty. Nonnegative coefficients are required. Total ligand cannot substitute for free ligand without a justified bound or measured speciation. A low-load observation used to estimate a constant must not also be counted as an independent prediction test. Spectroscopic binding constants are not automatically extraction constants.

## Rank inference gate
Use a fitted rank-one-plus-main-effects null with measurement-error model and identical missingness, refitting every bootstrap draw. Pure iid noise alone tests rank zero, not rank one versus two. Freeze held-out entries and ensure row/column factors are identifiable from training entries; entire unseen rows/columns require external descriptors or calibration observations. No significance claim without a justified noise model.

## Evidence
Algebraic results: PROVEN under stated model. No experimental parameters recovered here. No repository test suite or independent reviewer run. Next: recover original concentration series, phase ratios, ligand sinks and uncertainties; separate calibration from high-load prediction.
