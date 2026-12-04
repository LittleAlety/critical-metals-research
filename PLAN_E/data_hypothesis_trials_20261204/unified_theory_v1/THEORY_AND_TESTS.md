# PLAN E unified theory v1 — coupled partition-function framework and falsification pilot

Pinned input c318471a3eb649789c34d6b044cc0912deec9e06; five source families (Liu2020/2022 grouped), 15 curves. Only 4 straight-chain Mowafy ligands chosen for identity clarity, Chen Y excluded because not Ln. All datasets reused; no independent experiment count added. No claim of novel thermodynamics or completed mechanism. Input snapshots contain transformations from existing D/SF records; original file blob hashes recorded. Numerical evaluation actually run; supplied Node replay not independently executed.

## 1. Thermodynamic hypothesis and exact conditional identities
For a fixed equilibrium state, define conditional phase binding polynomials Q_p(m)=sum_s nu_m,s exp[-G°_p,s/(RT)] product_k a_k^(n_p,s,k), using a common reference for the metal, dimensionless activities and consistent standard states. For dilute independent single-metal species, D_m = K_ref,m Q_org(m)/Q_aq(m) (concentration/activity conversion included in K_ref or conditional coefficients). In concentrated/aggregated systems, activity coefficients and mass balance must be solved self-consistently; multinuclear species require metal-activity-dependent terms; third phase requires explicit extra phase. Do not assume free and total ligand equivalent.
Then log SF(j/i)=log(K_ref,j/K_ref,i)+log[Q_org(j)/Q_org(i)]-log[Q_aq(j)/Q_aq(i)]. Natural-log derivative with respect to an independently varied reservoir ln activity equals difference of phase-weighted stoichiometric means under fixed coefficients. The second derivative is difference of covariances of species stoichiometries under same conditions. Across metals, derivative of ln SF is difference of their derivative responses. Apparent slopes along total concentration or varying acid follow chain rule; not literal coordination counts.
G° can be defined by a consistent thermodynamic cycle: aqueous desolvation/complexation, inner coordination plus conformational deformation, organic transfer and outer-shell interactions. Their individual contributions are reference/path dependent; logD alone identifies only total apparent free energy, not independent terms. Literature basis: Baldwin DOI 10.1021/acscentsci.8b00223; Liu DOI 10.1039/d1ra07020g; Nomizu uploaded manuscript; review https://www.sciencedirect.com/science/article/pii/S0010854523000607.

## 2. Nested empirical nulls
U0 logD(m,c)=A(c)+B(m) predicts zero metal×condition difference-in-differences. U1 logD(m,c)=A(c)+S(c)F(m) predicts invariant normalized shape f(m)=[logD_m-logD_La]/[logD_Lu-logD_La]. U2 empirical smooth two-coordinate projection logD=A+S*x+C*x*(1-x), x normalized inverse CN8 radius. Coefficient C represents net curvature, NOT separately water/strain/speciation. Piecewise linear three-anchor is a negative-control approximation with same anchor information. A flexible model does not establish mechanism. Further state variables can only be added if independently observed and linked to same experimental condition, with blocked external prediction.

## 3. Direct contrast and shape null test
Liu LI/LII and PM24 modifier conditions: 14/21 contrasts exclude zero using conservative printed endpoints. 6/14 normalized-shape contrasts have disjoint endpoint ranges. Bounds are conservative arithmetic sensitivity, not confidence intervals, no independence across cells. PM24 SF chain vs direct Lu/La closure endpoint overlap 7/7. Direction/scale null can be contradicted for particular contrasts without claiming population-level statistical significance. Liu cross-batch lineage and modifiers all from one PM source; no independent causal fractions.

## 4. Cross-source prediction: held-out entire source family
14 curves in 4 families share La, Nd, Eu, Lu. Fix La/Lu anchors for scaled template and inverse-radius baseline, hold out Nd/Eu. Template trained on other source families only, equally weighted by family. Unscaled template needs La only; comparison to it has unequal anchor budget. No hyperparameter search. All scores in log10 D-ratio units; source-equal mean MAE and sqrt(mean source MSE).
| Model | MAE | RMSE |
|---|---:|---:|
| unscaled | 0.5747 | 0.6855 |
| scaled | 0.1797 | 0.2353 |
| radius2 | 0.2654 | 0.3448 |
This is conditional reconstruction with target anchors, not blind prediction of new extractant. Held-out sources only four, preselected published curves, no formal inference or model selection. Source families are pragmatic clusters, not proven independent labs.

## 5. Test of curvature: same target-metal holdouts
15 curves in 5 sources; La/Eu/Lu anchors (Chen La/Eu/Yb); predict all other measured Ln, Pm/Y excluded; compare two-anchor radius line vs three-anchor quadratic and piecewise. Extra Eu anchor makes this a calibration-information test, not equal-budget evidence against two-anchor model.
| Model | MAE | RMSE |
|---|---:|---:|
| radius2 | 0.2467 | 0.2938 |
| quad3 | 0.1098 | 0.1534 |
| piece3 | 0.1321 | 0.1622 |
Nd-only sensitivity (15 target cells; equalizes test metal identity):
| Model | MAE | RMSE |
|---|---:|---:|
| radius2 | 0.2109 | 0.2355 |
| quad3 | 0.1765 | 0.2384 |
| piece3 | 0.1680 | 0.1962 |
No actual shape mechanism assignment. Report all arms even if simpler performs better. Before confirmatory test, freeze protocol and use new source, no re-tuning.

## 6. Strong-evidence gate
G1 necessary nonseparability: matched intervention contrast excluding zero under declared experimental uncertainty, replicate with independent source/batch. Current candidate evidence, not statistical confirmation. G2 predictive transfer: pre-register source-blocked folds and baseline, independently acquire at least several full curves with uncertainty; compare equal information models; report all source deltas and paired cluster uncertainty if clusters sufficient. G3 mechanism: same condition metal SF plus independently measured free ligand/aqueous masking/organic water/acid/aggregation and speciation or deformation energy, test intervention derivative and held-out conditions. Do not use derived SF/target-derived state variables as features. Each H01–H17 maps to a term or observable; not 17 unrelated hypotheses. Current limits: no full state measurement, no external confirmatory lockbox, no formal hypothesis upgrades; no HPC or wet experiments.
