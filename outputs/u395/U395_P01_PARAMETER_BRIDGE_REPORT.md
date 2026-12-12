# U395-P01 — physical parameter bridge: shared response identities, conditional source parameters

Date: 2026-12-13. Research branch only. No new experimental data, no new standard-state formation constants.

## Sources and observable map

- Woodhead et al. 2019, DOI 10.1080/07366299.2019.1625201: unmodified TODGA/Exxsol D80 Table SI2 and published acid adduct parameters. 58 included acid rows. This is not a metal distribution dataset.
- Baldwin et al. 2018, DOI 10.1021/acscentsci.8b00223: 0.25 M TODGA/n-dodecane, dilute acid (0.001 M HNO3) and nitrate background, 29 organic water observations and 20 previously digitized D points. The SI's excess-water calculation assumes three TODGA per metal and proportional water associated with remaining ligand.
- Nobley & Jensen 2025, DOI 10.1039/d5ra06417a: Nd, n-dodecane, 0.50 M HNO3 ligand series, DHOA/TBP modifications. Table 2 published regressions against corrected free TODGA; equation 10 spectroscopic exchange coefficient 0.752 +/- 0.043. The paper corrects free TODGA using separate acid extraction data (McLachlan et al.); this is not an independent direct free-activity measurement. Raw SI remains unrecovered.

## Thermodynamic bridge

Use common dimensionless activity coordinates x_j=ln(a_j), consistently defined standard states and phase transfer conventions. For an ideal conditional species ensemble at fixed temperature, medium and activity-coefficient parameters, write c_s=K_s exp(nu_s^T x). Include free species. Then C_j=sum_s nu_sj c_s and J_jk=sum_s nu_sj nu_sk c_s. The Jacobian is symmetric PSD and the derivative of C_j with respect to x_k; charge/phase constraints and composition-dependent coefficients must be handled by full implicit differentiation. Neutral component coordinates or a consistent electrochemical gauge are required.

For each metal i, D_i=C_i,o/C_i,a; its activity response is
R_ij = d ln D_i/d x_j = J^o_ij/C_i,o - J^a_ij/C_i,a
when the two conditional phase activity coordinates vary together with fixed transfer offsets. Equivalently the response is the difference of stoichiometric moments per metal. Along an experimental control u, chain rule gives d ln D_i/du = R_i dx/du + direct medium-dependence terms. This is not generally equal to a coordination number. In particular, for the water coordinate, the phase moment J_iW/C_i equals (d C_W/d x_i)/C_i by reciprocity. Baldwin observes total water along a finite loading trajectory, not that partial derivative. Water activity, aqueous contribution, ligand depletion and other responses must be accounted for.

A useful common parameterization is log K_is(source)=log K_is(reference)+delta_is(source), with matched stoichiometry, standard states and temperature corrections. Without independent transfer information, shift log K(reference) by t and subtract t from all delta(source): the model predictions do not change. Similarly x_L -> x_L+t and log K_s -> log K_s - nu_sL*t leave conditional species weights invariant, with corresponding activity-concentration conversion. Fixing a reference removes a mathematical gauge, not the missing chemical calibration. Thus no numerical global standard-state K or water binding free energy follows from adding three source likelihoods.

## Acid block: acid molecules are not ligand equivalents

For Woodhead's published species (i acid, j ligand), q=(gamma_s H)^2, c_ij=beta_ij q^i L^j:
A=sum i c_ij, U_H=sum j c_ij, T=L+U_H,
J_LL=L+sum j^2 c_ij, J_Lq=sum i*j c_ij.
At fixed q, d ln L/d ln T=T/J_LL. At fixed T, d ln L/d ln q=-J_Lq/J_LL. Both are analytic derivatives of the same balance, not fitted new parameters. Under this species list only, A/4 <= U_H <= min(A,T). This bound does not apply if free organic acid or additional species contribute.

Computed on the 58 source rows: predicted acid relative RMSE 0.0994276; model-derived free ligand fraction 0.001061–0.885358; d ln L/d ln T 0.755568–0.998022; d ln L/d ln q -2.751589 to -0.125136; maximum analytic/FD elasticity error 4.0e-11; max balance residual 1.11e-16 M. Thirty measured A/T ratios exceed unity. These are model-conditional derivatives for Woodhead, not a transfer of its beta constants to other media.

## Baldwin bridge falsification: restricted shared architecture

Consider a deliberately restricted hypothesis: one ML3 metal state, fixed nonligand activities, fixed aqueous metal speciation and activity coefficients, and only positive linear/quadratic ligand-reservoir terms, T-3M=a L+b L^2, a>0,b>=0. It includes the Woodhead ligand-reservoir polynomial *shape* but does not transfer its coefficients. With D=K L^3, the elasticity with respect to T-3M lies in [1.5,3], so for two increasing metal loads the D ratio must lie in [r^3,r^1.5] where r=(T-3M_hi)/(T-3M_lo). The unknown K and reservoir coefficients cancel from the bound. For each element use the lowest and highest measured M of the repository's digitized D table, T=0.25 M. No fitting to the endpoints. Approximate digitization sensitivity treats each D as within +/-5.8% (illustrative bound, not a confidence interval); log ratio uncertainty +/-ln(1.058/0.942). Does not cover systematic digitization/calibration, M rounding, phase composition uncertainty or changing ligand stoichiometry.

| Ln | observed D_hi/D_lo | allowed ratio | effective exponent | within envelope after illustrative D sensitivity |
|---|---:|---:|---:|---|
| La | 0.10879 | 0.000509–0.02256 | 0.878 | no |
| Pr | 0.15672 | 0.004747–0.06890 | 1.039 | no |
| Sm | 0.49559 | 0.44628–0.66804 | 2.610 | yes |
| Gd | 0.49559 | 0.58018–0.76170 | 3.868 | no |

Minimum omitted signed log response needed to reach the envelope even after the illustrative D bound: La +1.4573, Pr +0.7057, Sm 0, Gd -0.0415. The sign contrasts are for different loading intervals, not proof of opposite derivatives at matched conditions. At least one restricted assumption fails for 3/4 elements, on the existing digitized transcriptions. This cannot identify which assumption fails (higher association, variable speciation, activity coefficients, nitrate/water feedback, data error, etc.). Do not treat this as an independently verified external data test or assign the residual to water.

The baseline-adjusted water excess per metal [W-W0(1-3M/T)]/M is descriptive. For W0=0.046 M, element mean ratios are La 2.917, Pr 3.443, Sm 4.602, Gd 5.074, Dy 4.941, Tm 4.995. Repeating at 0.047 M gives 2.857, 3.385, 4.538, 4.981, 4.844, 4.901. Plateau ordering persists descriptively. This quantity subtracts a model-dependent baseline; it is not d ln D/d ln a_W and cannot calibrate water-binding constants without an activity map and independent partial responses.

## Nobley slope screen

For a fixed other-activity ideal 2/3 ligand ensemble D=A L^2+B L^3 (positive A,B), d ln D/d ln L is in [2,3]. Positive-weight linear regression over exact log values has the same secant-slope envelope. The unmodified 3.25 +/- 0.05 (reported 2 sigma) is outside it, leaving at least +0.20 beyond the upper bound under the assumed exact model. This is not proof of a fourth inner-sphere ligand; other activity changes, free-ligand corrections, additional outer-sphere species or model error may contribute. TBP slopes 2.86 +/- 0.05 and 2.53 +/- 0.08 lie within the envelope, but cannot directly identify TBP fractions absent control of those other terms. The spectroscopic exchange ratio at matched activities is K_ex*a_TBP/a_L, with phase-specific species activity coefficients if interpreted as concentration ratios. Do not map regression slopes to exchange constants or assume measured total TBP equals its free activity.

## Verdict and next mapping gate

Common identities (conservation, stoichiometry, response moments and conditional derivative chains) established. Restricted ligand-depletion bridge rejected for three Baldwin elements under stated assumptions; this is a meaningful falsification, not an arbitrary empirical source correction. Source-specific parameter map partially resolved, absolute K and water activity coupling NOT_IDENTIFIABLE. Prior C3.3/A15 cross-source blind validation remains open. Next target is a matched independent acid/ligand/water activity calibration (including McLachlan TODGA/TBP acid speciation, direct water activity or independent water perturbation, aqueous nitrate/free-metal corrections), then test source-transfer offsets rather than arbitrarily constrain them to zero.

Artifacts: scripts/u395/u395_p01_parameter_bridge_audit.mjs; outputs/u395/U395_P01_PARAMETER_BRIDGE_AUDIT.json. All fits/ratios are deterministic arithmetic on existing repository CSVs. Source transcriptions are not newly re-digitized or verified against original page images in P01.
