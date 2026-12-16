# U397 — fifty-loop adaptive follow-up (2026-12-14)

## Scope and evidence levels
50 sequential analyses and decision checkpoints were executed in five ten-loop blocks. They are not 50 independent experiments, 50 new sources, or 50 independently validated mechanisms. Inputs are existing U396 Baldwin S1/S4 transcriptions and quarantined D values (closure audit only), Woodhead 58 published-fit and 16 excluded rows, Nobley Tables 1–2. No new raw numeric experimental data or SI binaries recovered. Baldwin original paper (DOI 10.1021/acscentsci.8b00223, https://pmc.ncbi.nlm.nih.gov/articles/PMC6026780/) reconfirms that Dy/Tm aqueous concentrations were undetectable; previous figure digitization remains unverified. Nobley (DOI 10.1039/d5ra06417a, https://pmc.ncbi.nlm.nih.gov/articles/PMC12624398/) confirms Table 2 slopes, spectral exchange model and McLachlan acid correction. McLachlan DOI 10.1080/07366299.2016.1156414 is located, numerical data not recovered. Candidate thesis and main PDF retrieval did not succeed; no PDF page claimed inspected in U397. No wet experiment, procurement, or third-party experimental work.

## 50-step execution and feedback
| Loop | Analysis | Decision for subsequent work |
|---|---|---|
| 01 | legacy D implied phase ratio | test whether a common volume correction could explain discrepancies |
| 02 | common volume adjustment | check transfer of volume adjustment across elements |
| 03 | leave-element phase ratio correction | avoid treating fitted volume ratios as actual volumes |
| 04 | phase-volume uncertainty screen | vary nominal feed error as a separate nuisance |
| 05 | feed sensitivity at equal nominal volume | estimate required feed correction rather than declare transcription wrong |
| 06 | minimum nominal feed correction under measurement bounds | check alternative x-axis interpretation using initial vs equilibrium loading |
| 07 | forward closure rather than inverse D comparison | audit rounding-driven partial identification directly from measured M |
| 08 | conservative D bounds with feed and phase ratio variation | retain direct M as fit target |
| 09 | nominal nitrate bounds under same nuisance assumptions | screen whether phase ratio uncertainty alters water comparison |
| 10 | common metal loading support with measurement envelopes | proceed to forward fits and matched-loading water models; no reinstatement of legacy D |
| 11 | joint exponent and nitrate profile | test whether a mechanistic exponent survives nitrate uncertainty |
| 12 | fixed exponent competing models | test association as alternative to small empirical exponent |
| 13 | monomer-dimer depletion bridge | screen consumption stoichiometry separately from response exponent |
| 14 | ligand inventory stoichiometry sensitivity | separate physical inventory coefficient from effective response |
| 15 | phase ratio sensitivity of direct M model | vary nominal feed scale |
| 16 | nominal feed concentration sensitivity | check loss dependence |
| 17 | weighted vs unweighted concentration fit | test generalization across loading rather than only terminal points |
| 18 | leave-one-concentration-out | audit local response parameter collinearity |
| 19 | conditional local exponent sensitivity | retain predictive response, not microscopic stoichiometry |
| 20 | forward model evidence decision | use direct W data to examine whether hydration is separable from loading/element |
| 21 | matched-load water trend across common support | evaluate interpolation under horizontal concentration uncertainty |
| 22 | matched-loading interpolation uncertainty | test atomic-number structure |
| 23 | smooth element-response alternatives | avoid fixing the plateau at Gd if that was chosen from the source |
| 24 | plateau breakpoint sensitivity | exclude unidentifiable training designs before selecting breakpoint |
| 25 | training-only plateau breakpoint selection | screen water blank and weighting |
| 26 | water blank and loss sensitivity | remove large La/Pr loading leverage |
| 27 | restricted loading support transfer | evaluate highest-loading extrapolation |
| 28 | highest-loading held-out water prediction | examine whether salt interaction adds independent predictive information |
| 29 | within-design nitrate interaction identifiability | select evidence-level interpretation |
| 30 | water model evidence decision | test acid species model predictive identifiability and cross-medium limitations |
| 31 | published acid residual uncertainty screen | check high-occupancy model requirement |
| 32 | acid capacity by series and uncertainty | derive and verify analytic parameter derivatives for fitting |
| 33 | analytic acid parameter Jacobian | use derivatives for damped train-only optimization |
| 34 | nested acid architecture with analytic optimizer | test whether omitted weakly identified species changes predictions |
| 35 | error-weighted acid architecture sensitivity | separate calibration from high/low acid extrapolation |
| 36 | acid concentration block extrapolation | inspect rejected observations instead of silently treating them as training |
| 37 | published-excluded data stress test | profile weak acid-occupancy coefficient |
| 38 | conditional log-beta31 profile | compare species distributions despite macroscopic predictive similarity |
| 39 | species-vs-observable cross-fold stability | do not transfer microstate constants without calibration |
| 40 | acid evidence gate | use independent source slope constraints and profile boundary follow-up |
| 41 | expanded nitrate exponent profile | test cutoff sensitivity of prediction rather than interpret large p as stoichiometry |
| 42 | nitrate exponent cutoff stress | compare association hypothesis at the expanded p bound |
| 43 | fixed ML3 association with enlarged nitrate range | quantify conditional profile correlation after eliminating element intercepts |
| 44 | profiled local forward response sensitivity | test whether fixed two/three ligand mass-action species can reproduce M without an effective inventory exponent |
| 45 | consistent two/three species inventory forward model | use Nobley only as separately conditioned slope and spectral constraints |
| 46 | TBP within-source curvature contrast | test sign of modifier effect with reported uncertainty without assuming independence |
| 47 | modifier-specific equilibrium slope contrast | test the two-state exchange model under deliberately naive initial-activity map |
| 48 | exchange model initial-concentration secant sensitivity | bound required activity correction rather than infer species populations |
| 49 | conditional exchange activity sensitivity | summarize transfer gates without borrowing unverified data |
| 50 | cross-source evidence decision | no certified universal numerical model; preserve source-specific models and request raw source only if needed |

## Main results and limitations
- 01–10: In the conditional equal-initial-aqueous-volume closure equation C0=M*(phi+1/D), individual implied phi ranges 0.957–2.664. A single optimized coefficient 1.109 reduces relative closure RMSE only 0.1973 to 0.1769. It is a diagnostic coefficient, not a measured volume ratio. Under measurement envelopes, nominal feed adjustment down to -42.63% required; varying assumed phi 0.90–1.10 does not restore full compatibility. With assumed ±5% C0 and phi uncertainty, 20/29 D upper limits are unbounded. Both uncertainty envelopes are sensitivity scenarios, not confidence intervals. Preserve legacy D quarantine. Conservative common M support 0.00764–0.01518 M; 0.014 M remains within support.
- 11–20: Forward model uses 12 La/Pr nominal-feed and measured organic metal points. Fixed three-ligand inventory coefficient, concentration-based nitrate proxy, separate element intercepts; fit uses illustrative weighting 0.02M+0.0005. Bisection and bounded grid/one-dimensional minimization. n=1.3,p=6 best on original grid (p at boundary); highest-loading holdout RMSE 0.000348 M for two points. Leave-one-concentration-out RMSE 0.000713 M on coarser grid, p=6 in all folds. Different inventory coefficient and monomer-dimer reservoirs compared; these are restricted candidate architectures, not measured association constants.
- 21–30: At matched M=0.014 M, Gd minus La organic water difference remains 0.01458–0.03491 M under corner sensitivity in both measured concentrations. This is not a confidence interval, and nominal salt differences and chemical state are not independently controlled. Using all 29 measured W values, continuous Z ramp-to-Gd plateau (source-informed breakpoint) LOEO 0.008872 M vs pooled 0.032854 M and binary groups 0.025666 M; training-only breakpoint selection 0.011128 M. Breakpoint Z=59 is rank deficient in La-held fold, explicitly excluded from training-only selection when not identifiable. Same plateau has highest-loading held-out RMSE 0.020611 M. Salt interaction improves training but degrades full LOEO (0.011486) and high-load extrapolation (0.050850); coefficient reverses from -4.315 to +98.773 after M<=0.025 selection. No causal salt or water activity coefficient is identified. All water models use measured M, hence conditional response, not prospective feed-to-W prediction.
- 31–40: Analytic Jacobian 290 comparisons max error 3.72e-11. Woodhead acid ratio A/T>2 in 13/58, 12/58 after reported error subtraction, conditionally inconsistent with at most two acid units per ligand if all organic acid is ligand-bound. Train-only multistart damped optimizer, bounded log coefficients; not guaranteed global optimum. Omit (3,1) from five-species architecture: leave-series log RMSE 0.118635 vs full 0.122290, weighted sensitivity 0.132381 vs 0.144818. Low/high acid block extrapolation favors simpler 1/2/4 occupancies; no model universally best. Weak ln beta31 profile at -25 increases unweighted log SSE only 0.024674 from 0.493519. At 8 M H and 0.2 M total ligand, full-model folds predict acid 0.49961–0.52877 M, while (3,1) acid fraction 0.13557–0.60951. These are model-dependent fold ranges, not confidence intervals or observed species. 16 excluded points remain excluded from fitting; their error is a stress diagnostic, not fair external validation.
- 41–45: Expanding p grid to 16 gives full-data optimum at n=1.3,p=6 (grid spacing p=2,n=0.2), but training without terminal two points chooses p=10 when allowed, held RMSE worsens to 0.001942 M. Fixed three-ligand monomer-dimer alternative can also give low holdout error 0.001072 M, conditional p at 16 boundary. Consistent two/three species mass-action inventory model with no association gives holdout RMSE 0.005276 M. Projected local n/p sensitivity correlation -0.683 after intercept removal; no physical stoichiometry or unique mechanism is identified. All holdouts share source and conditions; no independent confirmation.
- 46–49: TBP high-minus-low regression slope differences +0.47 and +0.57 have conservative arithmetic uncertainty rectangles [0.28,0.66] and [0.31,0.83]. DHOA overall slope differences versus its own baseline cross zero; TBP differences do not. The source reports ±2 sigma on regression slopes; rectangles not formal simultaneous CI. Two-state spectral fitted conditional exchange coefficient 0.752±0.043; naive initial concentration-as-activity secant model with common slope offset fails (interval [0.355,0.300]), whereas a hypothetical TBP activity scale 0.5 makes common offset feasible for 3/9 scenarios. Neither assumption calibrated; no speciation fit or physical rejection. Do not conflate initial concentrations, corrected free concentrations, activities, regression and secants.
- 50: P08 cross-source validation remains BLOCKED. Existing direct W evidence, conditional acid models, source-conditioned modifier contrasts remain useful. U396 legacy D quarantine unchanged. No new numerical universal equilibrium constant. Scientific verdict PARTIALLY_SUPPORTED.

## Reproducibility
Five scripts in scripts/u397/u397_loop01_10.mjs through u397_loop41_50.mjs. Five corresponding JSON results in outputs/u397. Later blocks use previous U396 and/or U397 results. Verify input blobs, check all 50 loop IDs and reproduce key metrics in CI. The exploratory optimizer coordinates are not scientific truth; comparisons must be scoped to stable metrics, with explicit tolerances. Historical calculations remain preserved, not silently overwritten.

## Next priority
Recover directly measured equilibrium aqueous metal and independent activity calibration; obtain McLachlan and Nobley SI numeric tables if possible. Compare matched observables under a justified activity/medium map. Do not turn post hoc cutoff tuning into blind validation.
