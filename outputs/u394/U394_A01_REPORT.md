# U394-A01 — Ideal multi-reservoir equilibrium and reciprocal response

Date: 2026-12-11
Branch: `research/u388-independent-parameters`

## Objective

Extend the earlier single-free-ligand conditional solver into a general multi-reservoir equilibrium framework with explicit free ligand, acid, water and multiple metal components. The first implementation is intentionally an ideal synthetic model. It is a numerical/theoretical framework, not a TODGA parameter fit.

## Model

Let components be (j \in \{L,H,W,La,Pr\}), with log activities (x_j=\ln a_j). For species (s), let (\nu_{sj}\geq0) be its stoichiometric vector and (\beta_s>0) its conditional formation coefficient:

\[
c_s=\beta_s\exp(\boldsymbol\nu_s^T\mathbf x).
\]

Under the ideal conditional approximation (free concentration equals activity), component balances are:

\[
T_j=a_j+\sum_s\nu_{sj}c_s.
\]

Define (F_j(\mathbf x)=a_j+\sum_s\nu_{sj}c_s-T_j). The Jacobian/susceptibility is:

\[
J_{jk}=\frac{\partial F_j}{\partial x_k}
=\delta_{jk}a_j+\sum_s\nu_{sj}\nu_{sk}c_s.
\]

Therefore:

\[
\mathbf J=\operatorname{diag}(\mathbf a)+
\sum_s c_s\boldsymbol\nu_s\boldsymbol\nu_s^T.
\]

For strictly positive free activities and nonnegative species concentrations, this matrix is symmetric positive definite. Thus local cross-responses obey a reciprocal relation:

\[
\frac{\partial T_j}{\partial\ln a_k}
=
\frac{\partial T_k}{\partial\ln a_j}.
\]

This is the appropriate ideal conditional thermodynamic-potential result. It does not automatically carry over to nonideal activity models, unmodelled direct terms, or inconsistent condition constraints.

## Numerical implementation

Added:
- `scripts/u394/u394_a01_multireservoir_equilibrium.mjs`
- `outputs/u394/U394_A01_MULTIRESERVOIR_SYNTHETIC_VALIDATION.json`

The solver uses damped Newton iteration in log-activity coordinates, with the analytic symmetric Jacobian. It checks the Jacobian against central finite differences, mass balance, symmetry and positive definiteness via Cholesky.

## Synthetic validation

Five components and seven species were used, including acid–ligand adducts, La/Pr ligand complexes with different outer-sphere water stoichiometries, and a ligand–water associate.

Results:
- Newton convergence: 4 iterations.
- Maximum absolute component mass-balance residual: (1.23\times10^{-14}).
- Analytic Jacobian vs central finite-difference maximum absolute error: (1.71\times10^{-11}).
- Jacobian asymmetry: 0.
- Cholesky positive-definiteness check: PASS.

## Scientific limitations

- All totals and formation coefficients are synthetic.
- Activities are equated with free concentrations; no Pitzer/SIT or other activity-coefficient model.
- Aqueous metal speciation, nitrate balance, phase-volume/dilution corrections, third-phase formation and nonideal organic-phase interactions are omitted.
- The result does not establish that water co-extraction causes lanthanide selectivity.
- Real parameter fitting remains blocked by the lack of condition-matched, identifiable data containing acid, water and metal partition/load observations.

## Next U394 tasks

1. Add general nonnegative stoichiometric validation and multiple roots/conditioning diagnostics.
2. Add activity-coefficient hooks and phase-specific mass balances without pretending missing activity data are known.
3. Derive partition-ratio and separation-factor observables, including aqueous speciation.
4. Construct nested ligand-only / ligand+acid / ligand+water / ligand+acid+water model comparisons.
5. Use profile likelihood and Jacobian singular values to mark non-identifiable parameter combinations.
6. Fit only condition blocks with sufficient independent variation; otherwise report NOT_IDENTIFIABLE.

## Classification

`U394_A01_SYNTHETIC_MULTIRESERVOIR_SOLVER_VALIDATED; REAL_SYSTEM_NOT_FITTED`.
