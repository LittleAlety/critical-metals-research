# U394-A06 — Electrochemical two-phase balance with Donnan potential

Date: 2026-12-11
Branch: `research/u388-independent-parameters`

## Objective

Replace the independent fixed partition relations for charged species in A03 with electrochemical-potential equality. The organic and aqueous free-component activities are linked by a common dimensionless phase-potential difference:

\[
\ln a_{j,o}=\ln a_{j,a}+\ln K_j-z_j\psi,
\qquad
\psi=\frac{F(\phi_o-\phi_a)}{RT}
\]

(up to the adopted sign convention for the standard-state partition coefficient). Neutral components are unaffected by the Donnan term.

The unknowns are the aqueous log activities and ψ. Global component inventories are conserved, and aqueous electroneutrality is imposed. Since the overall analytical inventory is electroneutral and all species conserve component charge, global mass balance plus aqueous electroneutrality implies organic-phase electroneutrality.

## Equations and Jacobian

For phase (p), component totals (C_{j,p}) are formed from free components and all phase-specific complexes. Global balance:

\[
T_j=V_aC_{j,a}+V_oC_{j,o}.
\]

Aqueous charge balance:

\[
Q_a=\sum_jz_jc_{j,a}^{free}+\sum_sz_sc_{s,a}=0.
\]

The global-balance derivatives with respect to aqueous log activities and ψ are:

\[
\frac{\partial T}{\partial x_a}=V_aJ_a+V_oJ_o,
\qquad
\frac{\partial T}{\partial\psi}=-V_oJ_o\mathbf z.
\]

The charge row is (\partial Q_a/\partial x_a=\mathbf z^TJ_a), with zero direct ψ derivative. The aqueous ionic strength is closed by an outer iteration using the Davies model.

## Actual remote validation

Added:
- `scripts/u394/u394_a06_two_phase_electrochemical_balance.mjs`
- `outputs/u394/U394_A06_ELECTROCHEMICAL_TWO_PHASE_VALIDATION.json`

GitHub Actions run `48819725853` completed successfully. All 13 workflow checks (six U393 and seven U394) passed.

Results:
- (V_a=0.70\,L), (V_o=0.30\,L).
- Dimensionless Donnan potential: ψ = 0.3124703.
- Self-consistent aqueous ionic strength: (0.3941369\,M), 34 outer iterations.
- Global component inventory maximum residual: (9.68\times10^{-13}\,M).
- Aqueous charge residual: (3.56\times10^{-12}\,eq\,L^{-1}).
- Organic charge residual: (7.24\times10^{-17}\,eq\,L^{-1}).
- Electrochemical partition relation residual: (8.33\times10^{-16}).
- Analytic augmented Jacobian vs central finite difference: (3.29\times10^{-11}).
- Synthetic (D_{La}=2.93\times10^{-5}), (D_{Pr}=2.00\times10^{-5}), and α=1.469.

The very low D values are determined by arbitrary synthetic standard-state partition coefficients and formation constants. They are not experimental predictions.

## Limitations

- All component totals, partition coefficients and formation constants are synthetic.
- The Donnan potential is a simplified electrochemical partition term; no interfacial potential measurement or independent standard-state calibration is available.
- Aqueous Davies activity coefficients are self-consistent with aqueous ionic strength, but the model is approximate near the upper end of its range and for highly charged complexes.
- Organic activity coefficients are set to unity.
- No aqueous hydrolysis or competing anions other than nitrate.
- No comparison to Baldwin or another independent experimental dataset.

## Interpretation

A06 removes a structural inconsistency in A03: charged species are no longer assigned independent phase partition coefficients without accounting for electrochemical potential. The model now enforces global inventories and phase electroneutrality simultaneously in the synthetic test.

It does not yet establish a physical extraction model. The next requirement is to replace synthetic constants with source-supported values and add the missing hydrolysis/ligand/nitrate competition while maintaining identifiable parameter blocks.

## Classification

`U394_A06_DONNAN_ELECTROCHEMICAL_TWO_PHASE_BALANCE_VALIDATED_SYNTHETICALLY; REAL_PARAMETERIZATION_OPEN`.
