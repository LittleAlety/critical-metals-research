# U394-A03 — Two-phase inventories, distribution ratios and separation factors

Date: 2026-12-11
Branch: `research/u388-independent-parameters`

## Objective

Extend the single-phase multi-reservoir equilibrium model to two liquid phases, with explicit aqueous/organic volumes, fixed conditional free-component partition coefficients, phase-specific complex formation constants, global component conservation, and derived metal distribution ratios.

## Equations

For component (j), impose a conditional free-component partition relation:

\[
a_{j,o}=K_j a_{j,a}.
\]

For each phase (p\in\{a,o\}), species concentrations are calculated from phase-specific conditional formation constants and activity coefficients:

\[
c_{s,p}=\frac{\beta_{s,p}}{\gamma_{s,p}}
\prod_j a_{j,p}^{\nu_{sj}},
\qquad
c_{j,p}^{free}=\frac{a_{j,p}}{\gamma_{j,p}}.
\]

Global component inventory is:

\[
n_{j,T}=V_a\left(c_{j,a}^{free}+\sum_s\nu_{sj}c_{s,a}\right)
+V_o\left(c_{j,o}^{free}+\sum_s\nu_{sj}c_{s,o}\right).
\]

The metal distribution ratio is computed from total metal concentration in each phase, including all modeled complexes:

\[
D_M=\frac{C_{M,o}^{total}}{C_{M,a}^{total}},
\qquad
\alpha_{La/Pr}=\frac{D_{La}}{D_{Pr}}.
\]

The unknowns are the aqueous log activities; organic log activities follow from the imposed (K_j). The global balance Jacobian is the phase-volume-weighted sum of the two phase susceptibility matrices.

## Actual validation

Added:
- `scripts/u394/u394_a03_two_phase_partition.mjs`
- `outputs/u394/U394_A03_TWO_PHASE_VALIDATION.json`

GitHub Actions run `48817651561` completed successfully, including all U393 checks and U394-A01/A02/A03.

Synthetic test conditions:
- (V_a=0.70\,L), (V_o=0.30\,L), (V_o/V_a=0.4286).
- Aqueous Davies coefficients evaluated at fixed (I=0.15\,M); organic coefficients set to one.
- Fixed free-component partition coefficients and phase-specific complex formation constants.

Results:
- Newton convergence: 7 iterations.
- Maximum global component inventory residual: (7.36\times10^{-14}\,mol).
- Analytic Jacobian vs central finite-difference maximum absolute error: (1.80\times10^{-11}).
- Jacobian asymmetry: zero.
- (D_{La}=1.747\times10^{-4}), (D_{Pr}=1.269\times10^{-4}), and (α_{La/Pr}=1.377).

The very small D values are an outcome of arbitrary synthetic partition and formation parameters. They are not estimates for TODGA or any real solvent-extraction system.

## Limitations

- No experimental parameter fit.
- Free-component partition coefficients are fixed inputs rather than molecularly predicted.
- No explicit nitrate/counterion balances or electroneutrality.
- No aqueous hydrolysis or complete aqueous speciation.
- Ionic strength is fixed externally; Davies coefficients are not self-consistent with the solved composition.
- Organic activity coefficients are unity and do not represent a validated organic-phase activity model.
- Third-phase formation, phase disengagement and loading-dependent phase behavior are omitted.

## Next

U394-A04 should add explicit counterions/nitrate and charge balance, followed by aqueous hydrolysis and nitrate-complex speciation. Only then should the model be used to compare acid/water mechanisms against the Baldwin data. A condition-matched cross-source validation remains essential.

## Classification

`U394_A03_TWO_PHASE_BALANCES_AND_D_OBSERVABLES_VALIDATED_SYNTHETICALLY; REAL_EXTRACTION_PREDICTION_NOT_ESTABLISHED`.
