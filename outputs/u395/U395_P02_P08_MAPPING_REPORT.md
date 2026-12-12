# U395 P02–P08 — physical parameter mapping completion audit

Date: 2026-12-13. All numeric source inputs are existing repository transcriptions, not newly digitized raw data. P02–P06 establish conditional mathematics or synthetic diagnostics; P07 is a real-source conditional prediction test. P08 remains blocked by missing matched external calibration.

## P02 — water concentration, activity and chemical potential
Use a common pure-water reference at fixed T,p: mu_W = mu_W^* + RT ln a_W; equality of water chemical potential between equilibrated phases implies equality of water activities on that reference, not equality of concentrations. Aqueous ln a_W = -M_W phi_osm sum_i nu_i m_i (stoichiometric molal osmotic coefficient convention; M_W in kg/mol). A mixed-electrolyte activity model must supply phi_osm, actual equilibrium molalities and consistent speciation. Organic total water = free water + water in every species, not a_W. A candidate aqueous calibration is the published eNRTL HNO3–NaNO3–H2O model (ScienceDirect PII S0378381215002149); coefficients and validated applicability to lanthanide-containing solutions have not been recovered. No numerical water activity is assigned to Baldwin.

For a conditional organic metal ensemble Z_W=sum_h K_h a_W^h, d ln Z_W/d ln a_W = E[h], and d² ln Z_W/d(ln a_W)² = Var(h). The actual D response subtracts the aqueous ensemble's response. To show the identifiability issue even if the measured excess-water proxy were a true mean, construct two synthetic distributions with the same mean and normalized Z=1 at reference activity ratio 1: adjacent integers floor(h),ceil(h) and wide support 0,8. These are counterexamples, not proposed real structures. For Gd the means agree at 5.07422, but curvature is 0.06871 vs 14.84605. A hypothetical change in activity ratio to 0.8 gives ln Z changes -1.13067 vs -0.75049. Across six metals the same ambiguity holds. Hence neither curvature nor finite response can be recovered from one mean even with a known reference activity. Independent water activity perturbations are required.

## P03 — acid competition and free ligand
For Woodhead's published acid species c_ij=beta_ij q^i L^j, define A=sum i*c, T=L+sum j*c, J_LL=L+sum j²*c, B=sum i*j*c, Q=sum i²*c. At fixed T:
d ln L/d ln q=-B/J_LL,
d A/d ln q=Q-B²/J_LL >= 0.
This is the Schur complement of the ideal conditional susceptibility, by Cauchy–Schwarz. Reproduced on 58 Woodhead rows: acid RMSE relative 0.0994276, constrained acid susceptibility 0.009534–0.283258 M, unconstrained 0.012222–2.361127 M; relative reduction 12.26–89.12%, max finite-difference error 9.89e-12 M. These are model-derived, not independent measured derivatives or universally applicable parameters.
McLachlan et al. 2016 DOI 10.1080/07366299.2016.1156414 explicitly studied TODGA/TBP acid loading and modeled their mixture using the constituent extractant models. Nobley 2025 DOI 10.1039/d5ra06417a uses McLachlan acid extraction data to correct total TODGA to free TODGA. We confirmed the source relationship in the published text/abstract but did not recover McLachlan numerical parameters or row data; it is not independent validation of Nobley's corrected free-ligand values. Do not copy Woodhead betas into TBP systems.

## P04 — inner/outer-shell ensemble and TBP exchange
D=Z_o/Z_a times consistent free-metal partition/standard-state factors. Each phase partition sum includes all admissible inner/outer shell species, with log-partition derivatives equal to stoichiometric means and Hessians equal to covariances. For two organic states L3 and L2B (B=TBP), at fixed other activities, p=L2B fraction, d ln Z_o/d ln a_L=3-p, d ln Z_o/d ln a_B=p, and p/(1-p)=K_ex*a_B/a_L when the conditional coefficient convention is consistent. With nonideal species, concentration and activity ratios differ.
The reported unmodified regression slope 3.25 is outside the ideal two-state envelope. Under an illustrative common additive slope offset inferred from the unmodified slope, apparent fractions would be 0.39 and 0.72 for 0.25 and 1 M TBP, with reported-error rectangles [0.29,0.49] and [0.59,0.85]. Using the reported conditional exchange coefficient 0.752 yields implied activity ratios 0.850 and 3.419. These are conditional sensitivity calculations, NOT species fractions or independent validation. Regressions average over varying free ligand and modifier activities; common offset is unverified. Need local slopes or spectroscopic fractions at known activities.

## P05 — medium transfer free energy
With identical reaction stoichiometry, standard states and T, delta ln K = -(DeltaG_transfer(complex) - sum_j nu_j DeltaG_transfer(component_j))/(RT). For the charge-balanced neutral reaction this cycle does not depend on an arbitrary single-ion electrostatic reference. A transfer term cannot be set to zero because two papers both use TODGA. Numeric synthetic cycle closure is exactly zero in dimensionless energy units. No measured transfer free energies recovered. Conditional activity-scale gauge: x->x+t and ln K_s->ln K_s-nu_s dot t leaves all modeled species weights identical; tested max difference 8.88e-16. Fixed free component species must retain appropriate standard-state/concentration conversions if they are included. This is an observational reparameterization, not a change to physical water chemical potential with a fixed pure-water reference.

## P06 — null space and minimum calibration
For an illustrative response design y_rs = alpha_r + b_H x_H,rs + b_W x_W,rs, when x_H,x_W are constant within each source, both slope columns are in the source-intercept span. For three sources and five coefficients, numerical rank 3, nullity 2. One independent within-source perturbation gives rank 4; two independent perturbations give rank 5. More generally rank = number of nonempty source intercepts + rank of the within-source centered activity columns. This is a structural illustration, not a real-data mechanistic Fisher matrix. Independent changes of known activities, matched reference states and aqueous/organic response measurements are necessary. Unknown calibration scale and reference transfer offsets introduce additional invariances; fixing a gauge is not independent chemical calibration.

## P07 — real-source model test with anchored held-element response
20 Baldwin paired observations, 4 elements. For each element subtract ln D at its lowest metal loading, leaving 16 response differences. For each fold train shared slopes only on three elements and use one observed D anchor on the held element. Predictions of the remaining points are conditional on measured organic metal loading and (for water models) measured held-out water. Not a prospective prediction of equilibrium D or zero-shot element transfer. Same anchor error is shared within each element; no iid confidence interval is claimed.

| model | training log RMSE | anchored held-element log RMSE |
|---|---:|---:|
| linear loading | 0.155525 | 0.179175 |
| depletion, free exponent | 0.388789 | 0.414954 |
| depletion, restricted exponent [1.5,3] | 0.505836 | 0.505836 |
| water concentration proxy | 0.301480 | 0.418095 |
| linear loading + water | 0.142848 | 0.273593 |
| depletion + water | 0.192678 | 0.292004 |

The linear-loading + water model decreases training RMSE 8.15% but increases anchored held-element RMSE 52.70% versus linear loading alone. The common restricted depletion exponent lands on 1.5 in all folds; it does not transfer across elements well. The free exponent fit 1.14508 is outside the restricted model bound. The prior P01 counterexample remains. Water concentration is not water activity, and loading is endogenous. This is evidence against using a single global water-concentration correction for this dataset, not against water participating chemically. No independent source-level replication.

## P08 — independent transfer gate
Baldwin DOI 10.1021/acscentsci.8b00223 provides water concentration and approximate digitized D at one nitrate-background condition; Woodhead DOI 10.1080/07366299.2019.1625201 provides acid-only observations; Nobley provides summary slope constraints and a conditional exchange coefficient. Neither an external matched water activity/D series nor a numerical medium transfer calibration was recovered. McLachlan DOI above and the aqueous eNRTL source are candidate calibrations, not new raw rows. A full independent prediction is therefore BLOCKED, not passed. No arbitrary pooling or invented observations. A10 SI recovery remains open.

## Verdict
P02: conditional map and nonidentifiability proof complete; actual a_W calibration open.
P03: conditional acid competition verified on source model; cross-medium calibration open.
P04: ensemble/competition identities complete; actual fraction inference open.
P05: transfer cycle and gauge complete; measured transfer parameters open.
P06: design theorem and synthetic rank diagnostics complete; actual joint physical parameter identification open.
P07: conditional held-element tests executed; no complete coupled physical fit.
P08: independent matched validation blocked.
Overall PARTIALLY_SUPPORTED. Mathematical unification is established under stated assumptions; universal numerical coefficients not established. No new experimental evidence or new raw SI data. All analyses restricted to equilibrium theory and existing research data.

Reproduce: node scripts/u395/u395_p02_p08_mapping_audit.mjs
Results: outputs/u395/U395_P02_P08_MAPPING_AUDIT.json
