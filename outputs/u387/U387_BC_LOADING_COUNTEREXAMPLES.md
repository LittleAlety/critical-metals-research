# U387-B/C — Loading-only counterexamples and rigorous bound

Scope: ideal conditional single-species extraction, independent metal/ligand cells, fixed stoichiometry n, no acid/water competition. Synthetic, not experimental evidence.

Let x=Lf/LT, lambda=C0/(phi LT), xi=K' LT^n. Then x+n lambda phi D/(1+phi D)=1 and D=xi x^n. The left side is strictly increasing in x, from 0 to at least 1 on [0,1], so the root is unique. For n lambda<1, 1-n lambda <= x <=1. For four cells with common n and lambda, Omega_loading=n log(x12*x21/(x11*x22)), hence |Omega_loading| <= -2n log(1-n lambda). For unequal lambda, use the larger of the two diagonal sums of -n log(1-n lambda_ij). This is a conservative bound, not a tight attainable maximum. For two conditions sharing the same intrinsic Omega, |Omega_obs,A-Omega_obs,B| <= B_A+B_B. No finite bound of this form for n lambda>=1.

Weak loading: x=1-n lambda p+O(lambda^2), p=phi xi/(1+phi xi); log D=log xi-n^2 lambda p+O(lambda^2). Even additive log xi can yield nonadditive p. For phi=1, xi rows [0.1,1,10], [1,10,100], [10,100,1000], the anchored 2x2 interaction minor of p is nonzero (the exact entries are rational). Thus the interaction determinant has a nonzero coefficient at order lambda^2, proving rank 2 for sufficiently small positive lambda although intrinsic centered rank is zero. Anchored differences and double centering have equal rank.

Executed JavaScript numerical results (u387_bc_synthetic.cjs):
lambda | anchored interaction determinant
0 | -3.944304526105059e-31
0.001 | -8.756424737293585e-6
0.01 | -0.0009070995231643191
0.07 | -0.04702815498317585

For xi=[[1,10],[0.1,0.9]], n=3, phi=1, Omega=log D12-log D11-log D22+log D21:
lambda=0: +0.10536051565782678
lambda=0.07: +0.01455862852336276
lambda=0.2: -0.2846466477263241

1000 seeded synthetic single-species cases: maximum absolute normalized ligand residual 4.440892098500626e-16. This validates the separate JS implementation, not the repository Python solver. No independent reviewer or full regression tests performed.

At lambda=0.07, n=3 the conservative bound is -6 log(0.79)=1.4143 in natural-log units (about 3.51 kJ/mol at 298.15 K). This is an illustrative scenario, not a verified source-specific parameter. Actual U386 pairs require raw D, C0, phase ratio, stoichiometry and single/mixed-metal protocol before any exclusion claim.

Audit finding: existing equilibrium.py rejects zero metal loading, rejects zero species constants (so pure ML2/ML3 cannot be represented directly by its contiguous list), and does not enforce integer stoichiometry. These remain open issues; no silent changes to baseline solver.

Verdict: rank emergence PROVEN within stated weak-loading model; loading-only reversal COMPUTATIONALLY_SUPPORTED in synthetic scenario; real U386 mechanism NOT_TESTED.