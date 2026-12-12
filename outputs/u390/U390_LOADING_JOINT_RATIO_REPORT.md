# U390.1 — source-conditioned loading and joint three-metal ratio audit

Verdict: MECHANISMALLY REINTERPRETED; not a fitted or independently validated equilibrium model.

## Primary-source correction

Gergoric et al. (2017), DOI 10.1007/s40831-017-0122-8, reports the Fig.3/Table 2 experiments at 25 ± 1 °C, 3.1 M HNO3, 4000 mg/L dissolved magnet powder, O:A=1:1, TODGA=0.01, 0.05, 0.1, 0.2, 0.4 M, organic pre-equilibration with an equal volume of 3.1 M HNO3, 50 min contact and triplicates (reported ±1 SD). The Table 2 caption says only 0.01, 0.05 and 0.1 M, while its body contains five concentrations through 0.4 M and the methods section also lists all five. The body and methods agree; retain a source-caption inconsistency flag.

The authors explicitly say lower TODGA concentration led to organic-phase saturation, precluding conventional slope analysis because metal concentration was not negligible relative to TODGA. They further attribute low-concentration extraction to an ion-exchange mechanism in which Dy substitutes for Nd in the organic phase. These primary-source statements change the interpretation of U389: its M23/M234 derivative constraints remain mathematically correct under their stated assumptions, but the 10/40 nominal-concentration M23 slope violations are not evidence for additional stoichiometries in this loaded, mechanism-changing system. They show the simple fixed-coefficient, common-free-ligand solvation model is inadequate here.

## Feed and ligand loading

Table 1 mass fractions were applied directly to the reported 4.000 g/L dissolved-powder loading (sum of listed composition=95.96 wt%; not renormalized). Estimated feed: Nd 7.0382 mM, Pr 0.74375 mM, Dy 0.26585 mM, total REE 8.0478 mM; Fe 43.7568 mM. These are composition-derived estimates, not direct ICP feed measurements at the extraction step.

| TODGA / M | TODGA / total REE | ideal Ln capacity at 1:2 / mM | at 1:3 / mM |
|---:|---:|---:|---:|
| 0.01 | 1.243 | 5.00 | 3.33 |
| 0.05 | 6.213 | 25.00 | 16.67 |
| 0.10 | 12.426 | 50.00 | 33.33 |
| 0.20 | 24.852 | 100.00 | 66.67 |
| 0.40 | 49.703 | 200.00 | 133.33 |

The ideal ligand-demand threshold for complexing all estimated REEs would be 0.01610 M at 1:2 and 0.02414 M at 1:3. Thus the tested 0.01 M condition lies below both ideal capacities; 0.05 M lies above both. This is a stoichiometric upper-bound diagnostic only. It ignores acid uptake, activity coefficients, competing metals, incomplete extraction, mixed stoichiometries and organic-phase nonideality; it is not a measured loading capacity or a fitted transition concentration.

## Joint three-metal decomposition

At every solvent/concentration condition:

SF(Dy/Pr)/SF(Dy/Nd) = D_Nd/D_Pr.

The common Dy numerator cancels exactly. Define H=sqrt(SF(Dy/Nd)·SF(Dy/Pr)) and Q=SF(Dy/Pr)/SF(Dy/Nd). Then log10(H)=log10(Dy D / geometric-mean light-REE D), while log10(Q)=log10(D_Nd/D_Pr). The two published SF curves must therefore not be counted as two independent demonstrations of a Dy response.

The 25 derived Q values have conservative rectangular intervals formed as [(SF_DyPr−err_Pr)/(SF_DyNd+err_Nd), (SF_DyPr+err_Pr)/(SF_DyNd−err_Nd)]. This treats each published ±1 SD as a hard interval endpoint, not a confidence interval, and does not assume a covariance. Eleven of 25 intervals exclude Q=1: seven imply D_Nd>D_Pr, four imply D_Pr>D_Nd. This is a conservative sign screen, not formal significance testing.

Toluene is especially informative: log10 H spans 0.9308 while log10 Q spans 0.0719. The two Dy/light-REE separation-factor curves peak at 0.05 M, but their common heavy-versus-light component varies far more than the Nd/Pr contrast. Thus the paired peak is not two independent effects; it is mainly a shared Dy-versus-light-REE signal. Cyclohexanone has the largest concentration range in the Nd/Pr contrast, consistent with a distinct solvent-specific contribution, but not proof of a particular complex.

## Absolute-D provenance gate

The 73 existing Fig.3 digitized D values were rechecked. Their diluent labels remain UNASSIGNED and all raw source hash fields are blank. No label was inferred from the SF table, and these points were not used for solvent-specific equilibrium fitting. Fig.3 and Table 2 are from the same paper, not independent validation datasets.

## Model consequence

The next physically meaningful model must include (i) competitive metal loading, (ii) ligand mass balance, (iii) acid co-extraction/acid-loaded ligand, (iv) a low-ligand ion-exchange contribution or explicit mechanism switch, and (v) solvent-dependent activity/partition terms. A schematic balance is:

L_T = L_f + Σ_i Σ_s ν_s C_{i,s}^{org} + ν_H C_{HNO3·L}^{org} + L_{other},

with O:A=1, C_{i}^{org}=C_{i,T}D_i/(1+D_i), and D_i depending on free ligand activity, nitrate activity, metal identity, solvent and loading. Current data do not identify these terms separately: only two pairwise ratios are tabulated, the absolute-D points are unlabeled, and no equilibrium free-ligand or acid-loaded ligand measurement is available. Do not fit absolute equilibrium constants from this dataset.

## Hypothetical discriminating design (not an execution task)

Project scope is data/computation only; no wet-lab work, synthesis, purchasing or third-party experiments are authorized. The following is a paper-only design specification to identify what future published data would be useful; it is not a recommendation to perform experiments in this project.

Keep 3.1 M HNO3, 25 ± 1 °C, O:A=1, 50 min, pre-equilibration and triplicate protocol fixed. Cross a TODGA grid concentrated around the ideal loading boundary (0.008, 0.012, 0.016, 0.020, 0.024, 0.030, 0.040, 0.050 M) with independently varied total REE feed (0.25×, 0.5×, 1×, 2×). Run both a Nd/Dy/Pr model solution and real magnet leachate. Measure all three metal D values directly, not only SF; measure equilibrium aqueous acidity and organic acid loading; retain replicate-level values and covariance. Include solvent blanks and a ligand-free control. If the selectivity transition shifts with total REE feed at fixed TODGA, loading/exchange is implicated; if it remains tied to free-ligand activity and acid conditions, a speciation/solvation transition becomes more plausible. The nominal 0.016–0.024 M bracket is a design prior, not a guaranteed transition.

## Reproduction and limitations

Run node scripts/u390/u390_loading_joint_ratio_audit.mjs from repository root. Inputs are existing repository CSVs; no raw third-party data are redistributed. This script performs data validation and deterministic calculations only. It does not fit a thermodynamic model, estimate p-values, infer unknown diluent labels or claim independent replication. The web-cited primary source is the open-access Gergoric et al. article; cite the published version, DOI above.
