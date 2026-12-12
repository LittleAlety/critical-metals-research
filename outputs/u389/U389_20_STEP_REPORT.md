# U3.89 — 20-step retrospective response-model benchmark

Verdict: PARTIALLY_SUPPORTED (descriptive existing-data prediction only). Twenty tasks executed: 19 with numeric, analytic, or audit results, one explicitly blocked. No new experimental source. Existing C20 censor gate excludes DGA_3|Eu before every analysis; no original tables are redistributed. All errors use natural-log distribution ratio. The source paths and blob identities are frozen in U389_20_STEP_RESULTS.json.

## Predictive hypotheses

H389-1: regularized low-rank interactions improve predictions versus additive and rectangle baselines in a matched within-source holdout. Outcome: source-dependent, not universal.
H389-2: simple metal-series trends improve prediction when a whole metal is held out. Outcome: descriptive support for these two panels only; atomic number is not a mechanism.
H389-3: a simple calibrated ligand contrast transfers between media. Outcome: negative in both directions, even with two metals held out.
H389-4: fixed-level distribution measurements identify free ligand stoichiometry. Outcome: structurally confounded under unconstrained intercepts/interactions; no fit attempted.

## Matched five-fold interpolation

Fold = (ligand_index+2*metal_index)%5; all held-out cells have both entities in training. Inner three-fold tuning for each rank and lambda in {0.03,0.3,3}; outer labels are not used for hyperparameter or rank selection. Two deterministic starts for ranks 1/2, alternating ridge regression, training-only global mean, fixed objective, checked nonincrease at each sweep. Rank-specific results and inner-selected rank reported separately. Same outer folds for rectangle median, ligand mean and all rank models. All 265 cells predicted once per model. First iteration cap 160 flagged 68/300 selected fit starts as nonconverged; increased to 800 and recomputed. Final 4/300 inner fits hit cap, 0/30 outer fits did; those finite inner iterates were retained in tuning, so results remain provisional; no claim of global optimality.

| model | Stamberga n=185 RMSE | Mowafy n=80 RMSE |
|---|---:|---:|
| ligand mean |2.105839|0.691454|
| additive rank 0 |0.792036|0.236825|
| rectangle median |0.633117|0.235506|
| rank 1 |0.672802|0.280338|
| rank 2 |0.432162|0.252371|
| inner-selected rank |0.432162|0.258574|

Rank 2 vs additive: -45.44% in Stamberga, +6.56% in Mowafy (worse). Rank 2 vs rectangle: -31.74% in Stamberga; no gain in Mowafy. This is a static matrix interpolation experiment, not a loading-response Jacobian measurement, and the latent coordinates are nonunique. Do not equate rank 2 with two species or two physical mechanisms.

## Whole-metal and whole-ligand holdout

Whole-metal holdout fits each ligand's training-only linear/quadratic atomic-number trend with fixed ridge slope penalty 0.1, no tuning against the held-out metal. Atomic number is known covariate, not a thermodynamic descriptor fit. Same denominator for three variants.

| source | mean | linear | quadratic | quadratic terminal-metal RMSE | quadratic interior RMSE |
|---|---:|---:|---:|---:|---:|
| Stamberga |2.224115|0.955713|0.623044|1.203661|0.454906|
| Mowafy |0.749083|0.325695|0.289121|0.375388|0.253934|

Terminal-metal means first/last observed element in each panel, not necessarily outside the periodic table. Edge subset n=27/20; interior n=158/60. Whole-ligand holdout only has a metal-mean cold-start baseline (RMSE 2.309284 and 0.359578). No structure-conditioned new-ligand prediction established. Cell-interpolation and whole-entity prediction must not be mixed.

## Cross-medium transfer and robust signs

Seven common uncensored metals, two previously mapped ligands. Exhaustive leave-two-metal-out (21 overlapping folds, 42 predictions/direction), calibration on other five metals. Source contrast for the held-out metals is available as predictor. Not DOI lockbox. Ridge slope penalty fixed 0.3.

| direction | target mean | unit slope + intercept | ridge slope + intercept |
|---|---:|---:|---:|
| Stamberga to Mowafy |0.366093|1.422147|0.416806|
| Mowafy to Stamberga |1.241219|1.422147|1.288997|

Neither transfer beats mean. Across media the centered ligand contrast difference RMS is 1.201934 ln units; no causal assignment to acid, modifier, or diluent. Four-cell double contrasts have adversarial absolute error <=4 epsilon if each logD cell has error <=epsilon. Of 14 observed sign flips, guaranteed flips under this hypothetical error model are 14,13,10,6,1 at epsilon=.001,.01,.05,.1,.2 respectively. These are deterministic sensitivity bounds, not experimental error bars or significance tests. Pair/fold dependencies prohibit treating the comparisons as independent observations.

## Identifiability and next gate

At a fixed common free ligand x within a ligand-medium block, n ln x can be absorbed into a free block intercept if n is shared, or into an unconstrained metal-specific interaction if n varies. Hence this decomposition cannot identify physical n from such data. Need independent variation/observations and independently constrained terms. The two already-used panels cannot validate an unseen DOI; broader local training inventory remains incomplete. Repository state records other potential concentration series and earlier quality problems, but the present run did not recover or fit those additional inputs. No wet lab, HPC, complete repository regression suite or independent agent review. Actual execution used JS on fetched repository data; the standalone Node entrypoint was not independently executed in CI.

Reproduce from repository root: `node scripts/u389/u389_nested_real_data.mjs`. The frozen JSON includes all 20 task results. The first-pass numeric results were replaced by the audited 800-iteration rerun. 
