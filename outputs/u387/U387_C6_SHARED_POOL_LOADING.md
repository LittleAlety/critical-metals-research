# U387-C6 — Shared-pool cancellation and real-data conditional loading test

Date: 2026-12-09. Status: PROVEN (conditional theorem); DESCRIPTIVE_ONLY (data scenarios); independent review pending.

## New theorem: shared free ligand cancels from selectivity double differences

For a mixed-metal equilibrium in a single vessel per ligand L, assume D_M,L = K'_M,L f_L^n_L, with common free ligand f_L > 0 and the same ligand stoichiometry for every metal within that vessel. Then ln(D_M,L / D_N,L) = ln(K'_M,L / K'_N,L). Consequently the cross-ligand double difference is exactly invariant to ligand depletion, even if f differs arbitrarily between ligands, or n differs between ligands. In a complete matrix the loading term is a column offset and double centering annihilates it. This holds at any loading for which a positive free ligand exists. It does not require equal phase ratios between vessels. It fails for metal-specific stoichiometry, mixed species with metal-specific fractions, metal-specific activity changes, or separate metal vessels. This is a restriction on the earlier synthetic rank/reversal examples, which used independent cells, not shared pools.

## Frozen input
- outputs/u37/U37_DISTRIBUTION_MATRIX_WIDE.csv, blob 79e27df48bba93ccb0ca5a778b90e7370f87696f
- PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv, blob e843530f05faba18a9a6e1fde51204fb724b1f36
- outputs/u386/U386_CONDITION_LEDGER.md: Stamberga 0.5 mM each Ln, 0.1 M ligand, phase ratio UNKNOWN; Mowafy 5 mM feed, 0.1 M ligand, O/A 1:1.
- The Stamberga shared-pool interpretation and Mowafy single-metal interpretation are scenarios, not independently verified experimental vessel assignments. No missing phase ratio is imputed.
- U386 ledger marks Eu@DGA_3 censored but wide matrix contains 1.618; Eu-Gd retained only as flagged historical sensitivity, not an eligible uncensored comparison.

## Conditional inversion
For independent Mowafy cells at phi=1, C0=0.005 M, LT=0.1 M, pure n, x=1-n*0.05*D/(1+D), ln(xi)=ln(D)-n ln(x). No fitting or optimization. Stamberga shared-pool double difference unchanged. Sign convention follows U386: RT ln[(D_M,L2/D_M,L1)/(D_N,L2/D_N,L1)], RT at 298.15 K; this is the negative of U387's -RT Omega convention.

|Pair|Stamberga observed|Mowafy observed|Mowafy corrected n=2|n=3|Residual n=2|n=3|
|---|---:|---:|---:|---:|---:|---:|
|Nd-Gd|3.8529|-2.5345|-2.6647|-2.8353|6.5177|6.6882|
|Sm-Gd|3.2307|-1.8504|-1.9426|-2.0650|5.1734|5.2958|
|Eu-Gd|-3.0424|-0.7068|-0.7393|-0.7829|-2.3030|-2.2595|
|La-Lu|4.6863|-0.0354|-0.0499|-0.0674|4.7362|4.7537|
|Nd-Dy|5.4797|-1.1853|-1.2633|-1.3635|6.7430|6.8432|

Units kJ/mol. All four historical flips remain in both pure stoichiometry scenarios. This does not exclude variable stoichiometry, other activity mechanisms, or alternative vessel assignments. No statistical confidence intervals claimed. The U386 14–21% depletion figures were mass-balance scenarios, not direct measurements; even large depletion does not imply metal-dependent selectivity correction in a shared pool.

## Reproduction
Read the two CSV files above. Stamberga columns DGA_1 and DGA_3 are log10 D; Mowafy normalized_ligand TODGA and DMDODGA are raw D. For each pair apply the equations above. No censored value is imputed. Next: verify vessel assignments from original methods, resolve Eu inconsistency, and independently audit source transcriptions.
