# U389.1: concentration-response shape constraints and source lineage

Verdict: PARTIALLY_SUPPORTED; 20 task records, 19 executed with results and one blocked (independent experimental validation/absolute mechanistic fitting). Existing transcriptions only. No new primary experimental data, no third-party raw redistribution, no physical-descriptor fit.

## Data admission

Recovered 73 previously digitized absolute-D rows from two representations of Gergoric Fig.3 and 25 printed Table 2 cells (50 SF values across Dy/Nd and Dy/Pr). The 73 point IDs and metal labels reconcile; maximum |log10(D)-stored logD| 4.8971e-5, concentration rounding difference 4.6063e-5 M. All 73 raw hash fields blank and solvent labels UNASSIGNED in the B table. Do not infer labels from SF and then use SF as independent validation. Nd/Dy have five points per nominal level; Pr has 5,5,5,4,4, hence no label-invariant matched-set trajectory inference for its final two levels. Fig.3 and Table 2 are one paper, not independent experiments for the purpose of evidence count. Twenty overlapping SF values match between the full and subset transcriptions; one uncertainty absent in subset. All input blobs frozen in the results JSON. Original PDFs were not re-read in this increment.

## Shape theorems

If the two metals share a common free ligand coordinate x>0 and have positive constant coefficients for the same two distinct exponents p<q, their SF is R=(a+b t)/(c+d t), t=x^(q-p). Its derivative in t has constant sign (bc-ad)/(c+d t)^2. Thus R is monotone or constant along any monotone x path. A robust peak/trough rejects this joint assumption set, not the existence of two species per se. Under the previously declared fixed-acid, fixed-feed positive-coefficient shared-pool mass balance, x increases with total ligand. Variable acid binding, medium activities, additional complexes, changing feed, or distinct pools can invalidate the hypotheses.

For three consecutive exponents, remove the common power: R=(a0+a1 x+a2 x^2)/(b0+b1 x+b2 x^2), all b>0 and a>0. Derivative numerator is (a1 b0-a0 b1)+2(a2 b0-a0 b2)x+(a2 b1-a1 b2)x^2. The signs are those of r1-r0,r2-r0,r2-r1 for rj=aj/bj. Transitivity forbids two sign changes, so Descartes' rule gives at most one positive root unless derivative is identically zero. 27 coefficient ratio orderings including ties checked by code. Applies to consecutive exponents and positive coefficients, not arbitrary multistate models.

The logarithmic derivative d ln R/d ln x is the difference of two weighted mean exponents. For M23, |d ln R/d ln x|<=1; for M234 <=2. Under x proportional to nominal total ligand within a solvent, these bound measured nominal secants. Without that proportionality, use |Delta ln R| <= (q-p)|Delta ln x|; do not interpret total-ligand slopes as measured microscopic stoichiometry.

## Actual results

Using the printed plus/minus values as hypothetical simultaneous error envelopes (not calibrated confidence intervals), Toluene has a robust peak at 0.05 M for both SF pairs. Dy/Nd rises 14.0±0.7 to 18.4±0.3 then falls to 14.2±0.2 at 0.1 M; Dy/Pr rises 13.2±0.4 to 20.0±0.8 then falls to 15.8±0.6. No other solvent/pair has a certified peak/trough under this envelope. M23 monotonicity fails in 2/10 series under monotone shared x. No robust double turning point detected for M234 (not proof of M234). Across 40 adjacent nominal secants, 10 violate the M23 magnitude bound after allowing the envelopes, none violate M234; these magnitude results require proportional x. Largest required free-ligand ratio for a nominal doubling is 3.075 (1-octanol Dy/Pr, 0.05–0.10 M). No independent x measurement.

## Label-invariant absolute-D screen

Average log10 D over the five unlabeled points per concentration (geometric mean D), only interpret trajectories if the complete set truly contains one observation from each of the same five solvents. Nominal slopes for Nd: 2.3014,3.3537,2.1954,0.3660; Dy: 1.6966,2.5777,1.0033,-0.0475. The high-concentration flattening does not rely on solvent label assignment, but does depend on correct set membership/digitization. Positive log-polynomial response is convex in log free ligand; nominal total ligand is only a proxy. Maximum midpoint chord excess: Nd .27535 log10, Dy .23698 log10; uniform perturbations of .137675 and .11849 log10 respectively can remove each largest local excess. This is not strong proof of a physical plateau.

Capacity bound: for fixed a=1-f>0 per solvent and metal-binding B<=Bmax, x2>=a L2-Bmax and x1<=a L1. With monotone x and all exponents >=nmin, D2/D1 >= (x2/x1)^nmin. Hence Bmax/a>= L2-L1 (D2/D1)^(1/nmin). If the same five solvents are represented at both levels, at least one solvent has log D ratio no larger than the difference of group means. Conservative use of minimum digitized high L and maximum low L yields the reported lower bound on the maximum Bmax/a among solvents, not an estimated capacity. At 0.2–0.4 M, nmin=2, bounds for Nd/Dy are .15891/.20106 M without y perturbation, .13116/.17709 M with ±.05 log10 per point, 0/.04818 M with ±.25. True total feed including competing matrix metals and acid-loading fraction not verified; do not reject finite-load mechanism on these bounds alone. With negative exact observed change, monotone model is already inconsistent if all assumptions hold. No use of Pr incomplete groups.

## Held-out concentration benchmark

Five folds, hold entire nominal concentration out for all solvents; fit only on other four levels. 25 predictions per SF pair and model; unweighted ln SF RMSE. Ratio model c+ln(1+aL)-ln(1+bL) evaluated on fixed 50x50 nonnegative grid, intercept profiled; this is a constrained shape proxy, not an absolute-k fit. All models same folds.

| response | mean | common slope | solvent slopes | M23 fractional |
|---|---:|---:|---:|---:|
| Dy/Nd |1.175973|0.566866|0.782086|0.660301|
| Dy/Pr |1.219396|0.536061|0.710788|0.640896|

Common slope is best overall. M23 proxy improves interior interpolation relative to common slope (.376477 vs .478225; .382385 vs .452279), but endpoint errors worsen (.936692 vs .678450; .898634 vs .641537). Boundary grid fits 20/25 and 15/25, not certified global continuous optima. No mechanism inference from predictive gain.

## Source lineage

The prior Liu table and extracted Table 1 duplicate all 28 D values and all 28 printed uncertainty entries: retain one representation, do not count as replication. Another historical OSTI figure file (resin context) is unexpectedly close to Stamberga matrix for mapped ligands: TODGA 13/14 within .05 log10, RMSE .066218; DMDODGA 6/13 within .05, RMSE .073899 after excluding the existing Eu censor conflict. Flag for primary figure/source lineage review, not declared duplicate or independent. Data similarity cannot establish same experimental lineage; the media and measurement definitions may differ.

## Reproduction and limitations

Run node scripts/u389/u389_concentration_shape_audit.mjs from repository root. The authored numerical function was executed on fetched repository content in JS runtime; exact committed script and frozen JSON were reread. First attempted run produced 19 task entries and was stopped by count assertion before writes; added explicit CV denominator check and reran 20 tasks. No full regression suite, independent reviewer, HPC, main modification or PR merge. No original-file hash verification for digitization, no independent source lockbox, no absolute coefficients or acid feedback fitted. Next gate: source lineage confirmation and joint fit of both SF ratios with common three-metal response model, allowing physically constrained free ligand and error covariance; avoid fitting the two ratios as independent experiments.
