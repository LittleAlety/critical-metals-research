# UT07 — What counts as a real cross-metal response matrix

Target: `J_ij = d ln(D_i) / d M_j,T`, with rows as measured responses for metal i and columns as independent perturbations of feed metal j.

Minimum acceptable published design:
1. Mixed-metal system with at least three tracked lanthanides.
2. One metal initial feed concentration varied across multiple levels.
3. Other metal feeds fixed or independently measured well enough to adjust.
4. Extractant concentration, aqueous acidity, ionic strength, phase ratio, temperature and protocol fixed or explicitly measured.
5. D for every tracked metal measured at every perturbation level.
6. Enough independent perturbation directions for the intended rank test.
7. Uncertainty and replication available.

Not sufficient: total REE feed scaled together; varying ligand concentration; varying A/O; varying pH/nitrate; single-metal saturation; simulated Jacobian; process stream tables without equilibrium contact data.

Use central differences only for symmetric local perturbations. Report J, covariance, singular values, sigma2/sigma1 and all 2x2 minors. Failure to reject rank one is not proof of exact rank one.
