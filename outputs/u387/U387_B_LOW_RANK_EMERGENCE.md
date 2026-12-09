# U387-B — Initial low-rank emergence theory note

## Scope

This is a theory note, not an experimental result. The goal is to determine whether a low-rank intrinsic conditional-constant surface can produce a higher-rank observed logD surface after finite-loading equilibrium is solved self-consistently.

## Minimal mechanism

Assume a single extracted species with

`D_{M,L}=K'_{M,L}L_{f,M,L}^{n}`

and a separable intrinsic constant surface

`log K'_{M,L}=alpha_M+beta_L`

which has no metal–ligand interaction after double centering.

The finite-loading map is implicit:

`L_T=L_f+n C_{0,M} D/(1+phi D)`.

Because the map depends nonlinearly on `K'`, `C_0`, `L_T`, and `phi`, the observed `log D` surface need not preserve the rank of the intrinsic `log K'` surface.

## What is established now

- The conservation map is nonlinear.
- A rank-preserving conclusion cannot be assumed from the intrinsic factorization alone.
- Any rank-emergence claim must be demonstrated with an explicit parameter set and a defined interaction matrix.
- The relevant object is the centered interaction matrix, not the raw logD matrix.
- Missing cells and censoring cannot be replaced by zeros before SVD.

## Required next computation

1. Generate a rank-0 or rank-1 `log K'` surface.
2. Solve the finite-loading equilibrium for every metal–ligand cell.
3. Center the resulting logD matrix.
4. Report singular values and effective rank under zero noise and controlled noise.
5. Compare with the infinite-dilution control.
6. Repeat over metal loading and phase-ratio grids.
7. Attempt inverse recovery of `K'` from the observed D matrix.

## Non-claim

This note does not yet prove that finite loading generated the U3.86 Rank2/3 result. It defines the forward test needed to evaluate that hypothesis.
