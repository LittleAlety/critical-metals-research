# U394-A05 — Full implicit response including activity-coefficient feedback

Date: 2026-12-11
Branch: `research/u388-independent-parameters`

## Objective

U394-A04 solved the Davies ionic-strength closure self-consistently, but its reported susceptibility was conditional at fixed ionic strength. A05 derives the augmented Jacobian that includes the dependence of all activity coefficients on ionic strength and differentiates the closure equation itself.

## Augmented system

Let (x_j=\ln a_j), (F_j(x,I,T)=C_j(x,I)-T_j), and:

\[
G_I(x,I)=I_{calc}(x,I)-I=0.
\]

The coupled Jacobian is:

\[
\mathcal J=
\begin{pmatrix}
\partial F/\partial x & \partial F/\partial I\\
\partial G_I/\partial x & \partial G_I/\partial I
\end{pmatrix}.
\]

For the Davies model:

\[
\ln\gamma_i=-A z_i^2\ln(10)
\left[\frac{\sqrt I}{1+\sqrt I}-0.3I\right],
\]

\[
\frac{d\ln\gamma_i}{dI}
=-A z_i^2\ln(10)
\left[\frac{1}{2\sqrt I(1+\sqrt I)^2}-0.3\right].
\]

These derivatives provide the (I)-column of the component balances and the ionic-strength closure row. The full sensitivity to analytical inventories follows from:

\[
\mathcal J
\begin{pmatrix}
dx/dT_k\\dI/dT_k
\end{pmatrix}
=
\begin{pmatrix}
e_k\\0
\end{pmatrix}.
\]

## Actual remote validation

Added:
- `scripts/u394/u394_a05_full_implicit_activity_response.mjs`
- `outputs/u394/U394_A05_FULL_IMPLICIT_RESPONSE.json`

GitHub Actions run `48819160677` completed successfully. All prior U393/U394 checks and the new A05 test passed.

Results:
- Self-consistent ionic strength: (0.2987030019\,M).
- Outer fixed-point iterations: 42.
- Maximum component mass-balance residual: (2.20\times10^{-14}\,M).
- Ionic-strength residual: (1.84\times10^{-14}\,M).
- Full augmented analytic Jacobian vs central finite difference: (3.75\times10^{-11}).
- Analytic inventory sensitivity vs independently re-solved finite perturbations: maximum absolute difference (2.28\times10^{-6}).
- Charge balance reconstructed from free ions and complexes agrees with the analytical inventory to approximately (6.0\times10^{-14}\,eq\,L^{-1}).

## Interpretation

This closes an important mathematical gap: the total response now accounts for (d\gamma/dI) and the self-consistent ionic-strength constraint, rather than treating ionic strength as an external fixed parameter.

The augmented Jacobian is not the same as the fixed-I susceptibility matrix. Its lower-right block includes the derivative of the ionic-strength closure; the resulting full system is generally not symmetric in these coordinates. The relevant validation is agreement with the full perturbed re-solve, not an assumed symmetry.

## Limitations

- Synthetic totals, species and formation constants only.
- Davies is an approximate aqueous activity model, particularly uncertain for highly charged complexes.
- No organic phase or solvent-specific nonideality.
- No parameter fitting, experimental uncertainty propagation, or cross-source validation.
- The result validates differentiation of the chosen model, not the physical adequacy of that model for TODGA extraction.

## Next

U394-A06 should couple this aqueous speciation model to the organic phase using electrochemical-potential equality and a Donnan/interfacial potential, with electroneutrality in each phase. This avoids independently imposing arbitrary partition coefficients for charged species.

## Classification

`U394_A05_FULL_IMPLICIT_DGAMMA_DI_VALIDATED_SYNTHETICALLY; PHYSICAL_ACTIVITY_MODEL_AND_TWO_PHASE_ELECTRONEUTRALITY_OPEN`.
