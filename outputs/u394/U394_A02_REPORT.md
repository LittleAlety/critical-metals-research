# U394-A02 — Fixed activity-coefficient hook and conditional Davies validation

Date: 2026-12-11
Branch: `research/u388-independent-parameters`

## Purpose

Add an explicit activity-coefficient layer to the U394 multi-reservoir equilibrium solver without incorrectly claiming a self-consistent nonideal solution. This first extension treats activity coefficients as fixed conditional inputs during each equilibrium solve.

## Formulation

For component (j), (a_j=\gamma_j c_j/c^\circ), and for complex (s), (a_s=\gamma_s c_s/c^\circ). With conditional thermodynamic formation constant:

\[
\beta_s=\frac{a_s}{\prod_j a_j^{\nu_{sj}}},
\qquad
c_s/c^\circ=\frac{\beta_s\prod_j a_j^{\nu_{sj}}}{\gamma_s}.
\]

For fixed activity coefficients, component balances are:

\[
T_j=\frac{a_j}{\gamma_j}+\sum_s\nu_{sj}
\frac{\beta_s\prod_k a_k^{\nu_{sk}}}{\gamma_s}.
\]

Using log activities (x_j=\ln a_j), the conditional susceptibility is:

\[
J_{jk}=\delta_{jk}\frac{a_j}{\gamma_j}
+\sum_s\nu_{sj}\nu_{sk}c_s.
\]

It remains symmetric positive definite under positive gamma, beta and free activities. This statement is conditional on gamma being fixed. If gamma depends on composition, the derivative of the activity-coefficient model must be included; otherwise the apparent reciprocity/PSD property is not a valid full nonideal-system result.

## Activity model used for the test

The Davies equation was implemented as a hook:

\[
\log_{10}\gamma_i=-0.509z_i^2
\left(\frac{\sqrt I}{1+\sqrt I}-0.3I\right).
\]

A synthetic ionic strength (I=0.15\,\mathrm M) was supplied externally. Component and complex charge numbers are computed from their stoichiometric charge sums. At (I=0), all gamma values equal one and the solver exactly recovers the ideal result.

## Actual remote validation

Added:
- `scripts/u394/u394_a02_fixed_activity_coefficients.mjs`
- `outputs/u394/U394_A02_FIXED_GAMMA_VALIDATION.json`

GitHub Actions run `48817122529` completed successfully. The new A02 step and all preceding U393/A01 steps passed.

Numerical results:
- Ideal-limit maximum activity/species-concentration difference: exactly 0.
- Fixed-gamma solve: 4 Newton iterations.
- Maximum mass-balance residual: (1.42\times10^{-14}\,\mathrm M).
- Analytic Jacobian vs central finite-difference maximum absolute error: (1.22\times10^{-11}).
- Jacobian asymmetry: 0.
- Cholesky positive-definiteness: PASS.

## Limitations and safeguards

- Synthetic totals and formation constants only; no experimental parameter fit.
- Ionic strength is fixed externally and is not updated from the solved species concentrations.
- Davies is an approximate aqueous electrolyte model; it is not a validated activity model for concentrated organic extraction phases.
- The current component list is a reduced conditional model and does not yet enforce electroneutrality through explicit counterion balances.
- No aqueous hydrolysis, nitrate speciation, phase transfer, phase volumes or third-phase formation are included.
- Do not interpret the fixed-gamma response matrix as the full composition-dependent nonideal susceptibility.

## Next

U394-A03 will add two-phase component balances and explicit distribution-ratio observables. U394-A04 will then add aqueous speciation and charge-balanced counterion bookkeeping. A self-consistent ionic-strength model should be added only after an excess-Gibbs/activity formulation and its derivatives are specified.

## Classification

`U394_A02_FIXED_GAMMA_HOOK_VALIDATED_SYNTHETICALLY; SELF_CONSISTENT_NONIDEAL_MODEL_OPEN`.
