# U387-C — Initial interaction-reversal theory note

For metals M,N and ligands L1,L2 define

`Omega = ln D(M,L2) - ln D(M,L1) - ln D(N,L2) + ln D(N,L1)`.

The sign of `Omega` is invariant to changing the logarithm base, but reversing the metal order or ligand order changes the sign consistently. Therefore all comparisons must preserve a fixed ordering.

For a single species with common stoichiometry n:

`D = K' L_f^n`

the observed interaction can be written as an intrinsic term plus a loading term:

`Omega_obs = Omega_K + n[ln Lf(M,L2)-ln Lf(M,L1)-ln Lf(N,L2)+ln Lf(N,L1)]`.

The loading term is not an independent free parameter: each `Lf` is constrained by the same mass-balance equations. This is important because arbitrarily assigning four free-ligand values can create impossible reversal examples.

For multiple species:

`D = sum_n K'_n L_f^n`

the decomposition adds a species-composition term, but the exact split depends on the chosen reference state. If multiple mechanisms are added sequentially, the attribution can be path-dependent. Any mechanistic contribution table must therefore record the order of counterfactual additions or use a symmetric allocation rule as a descriptive summary.

## Immediate test

For each U3.86 pair:

1. Use the observed sign and magnitude of the interaction as the target.
2. Use physically bounded loading parameters.
3. Solve the mass balance rather than setting free ligand independently.
4. Determine whether a sign reversal is mathematically feasible.
5. If feasible, report the minimum loading scale found.
6. If infeasible under a declared bound, report the bound and the assumptions that make it valid.

No causal attribution is allowed from this theory note alone.
