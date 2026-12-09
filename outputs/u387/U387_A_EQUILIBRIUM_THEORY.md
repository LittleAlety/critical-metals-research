# U387-A — Self-consistent finite-loading equilibrium model

## Purpose

This module tests whether finite ligand loading can alter the observed extraction response even when the underlying conditional extraction law is simple. It is a synthetic mechanistic model only; it is not a fit to the Stamberga or Mowafy data.

## Single-species model

For one extracted species with conditional law

`D = K' L_f^n`

and phase ratio `phi = V_org/V_aq`, the aqueous and organic metal concentrations are

`C_aq = C_0/(1+phi D)`

`C_org = D C_aq`.

If `L_T` is the analytical total ligand concentration, ligand conservation gives

`L_T = L_f + n C_org`.

The implemented solver finds the root of

`f(L_f)=L_f+n C_0 K' L_f^n/(1+phi K' L_f^n)-L_T`.

For positive parameters, `f(0)=-L_T<0` and `f(L_T)>=0`. The derivative is positive, so the physical root is unique under this model.

## Multispecies model

For `D = sum_n K'_n L_f^n`, the same conservation law becomes

`L_T = L_f + C_org sum_n n K'_n L_f^n / D`.

The implementation computes species contributions, fractions, mean extracted stoichiometry and normalized conservation residual.

## Scope

Supported:
- finite ligand loading;
- one or more extracted species;
- single-metal batch equilibrium;
- exact ligand and metal balances under constant phase volumes.

Not supported:
- activity coefficients;
- acid or water adducts;
- aggregation;
- kinetic limitations;
- volume change;
- experimental parameter estimation.

## Acceptance targets

- non-negative concentrations;
- normalized ligand residual below 1e-10 in ordinary test ranges;
- infinite-dilution trend recovered as metal loading tends to zero;
- single-species and multispecies results agree when only one constant is supplied.

## Scientific interpretation

A successful conservation solver does not show that finite loading explains the U3.86 cross-source sign reversals. It only supplies the missing forward model needed to test that hypothesis quantitatively.
