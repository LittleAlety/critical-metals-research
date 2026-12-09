# U3.2 P1 execution report — design audit and condition repair

Date: 2026-12-09
Branch: research/u32-tetrad-curvature-20261208
Baseline: d2a5dbcffc85e8a4823334ab293635c4bea986c9

## Executive outcome

P1 advanced with source-level verification, common-support analysis, and explicit design-rank diagnostics. The most important result is a correction to the interpretation of the Kajan2021 data: its solvent-family slope contrast is not separable from its TODGA concentration window. The 46 Kajan rows are now explicitly tagged RANGE_CONDITIONAL_NO_COMMON_INTERVAL; the remaining 46 rows are tagged NOT_APPLICABLE. The Zhao2025 12-row panel remains quarantined because Fig.6's independent variable is not verified. A near-matched 2020 DMDODGA paper has been identified as the highest-priority cross-source replication candidate, but its metal-specific slope table still needs extraction.

No DFT, MD, HPC or new chemistry calculations were started. No evidence gate was unlocked. No changes to main.

## P1-A — Kajan2021 common-support refit

Verified source: https://doi.org/10.1039/D1RA07534A.
At 4 M HNO3 and 298 ± 0.2 K, the source used TODGA concentrations 1/2/5 mmol L−1 for alkanes and 5/20/40 mmol L−1 for primary alcohols, secondary alcohols and secondary ketones. The common set is only {5 mmol L−1}; there is no shared interval from which to estimate a common-range slope. The public article's Table 3 provides slopes, not raw D points for each concentration. The authors further caution that the apparent stoichiometry is valid only within the tested concentration range because co-extracted H2O/HNO3/NO3− may bind free TODGA.

Consequently, the previously observed family means (alkane 0.020; primary alcohol 0.468; secondary alcohol 0.353; secondary ketone 0.480 for n(Eu)−n(Am)) are descriptive, range-conditional contrasts only. They do not establish a causal diluent-family effect. No p-value is reported. See KAJAN2021_COMMON_RANGE_AUDIT.md.

## P1-B — Zhao2025 condition audit

Verified DOI and article identity: https://doi.org/10.1016/j.net.2024.103379. The article studies alpha- and beta-branched asymmetric DGAs in 40/60 octanol/kerosene. The repository Fig.6 transcription currently carries [HNO3]=3 M and [L]=0.02 M while treating the fitted slopes as ligand-order exponents. A fixed ligand concentration is incompatible with a slope d(logD)/d(log[L]). The KCI page PDF download control was successfully opened in a live browser, but the PDF URL/page text was not available to the current extraction channel. Thus the Fig.6 axis and corresponding methods paragraph remain unverified. All 12 values stay quarantined. See ZHAO2025_CONDITION_AUDIT.md.

## P1-C — global model identifiability

Analyzed 86 ligand-order records separately from six acid-order records. A reference-coded one-hot design matrix with source, metal, ligand, acid, acid molarity, diluent, temperature and endpoint has 66 columns, rank 51 and nullity 15. The reduced source+metal+ligand matrix has 33 columns, rank 29 and nullity 4. Adding acid and diluent gives 64 columns, rank 51 and nullity 13. Missing metadata was retained as an explicit MISSING level.

This is a structural identifiability result: source, ligand, acid, diluent and temperature are not sufficiently crossed. Adding interaction terms cannot resolve the aliases and will increase the number of unsupported parameters. A pooled global meta-regression is therefore not defensible from the current 86 rows. Within-source contrasts remain usable if their own experimental ranges and endpoints are respected. Reproduce with p1_design_audit.cjs.

## P1-D — cross-source validation search

Highest-priority candidate: Liu et al. 2020, DOI 10.1007/s10967-020-07242-1. It studies 14 Ln with DMDODGA in 40/60 1-octanol/kerosene and varies aqueous acidity, extractant concentration and temperature. It may be a near-matched replication of part of the Liu2022 panel, but it is from the same author group and the numeric Ln-specific slope values and exact condition grid have not yet been recovered. An EBSCO full-text route was found but is login-gated; public metadata pages expose no numeric slope table. It is therefore not independent external validation at this stage.

Mowafy2021 Figure 8 is now source-verified as logD vs log[DiBD2DGA] over 0.02–0.1 M, 2 M HCl, 75/25 n-dodecane/n-octanol, 25±0.5 °C; the paper's conclusion explicitly identifies the 2 M HCl slope series. The four values are La 2.10±0.13, Pr 2.17±0.11, Nd 2.14±0.12, Dy 2.82±0.15. It shares La/Pr/Nd/Dy with Liu2022 but uses a different ligand and acid/diluent system. Across the four common metals, Liu2022 vs Mowafy2021 has Pearson r=0.613 and Spearman ρ=0.800 (n=4); the paired differences Liu−Mowafy are La −0.258, Pr −0.212, Nd +0.723, Dy +0.089. This is a weakly encouraging rank-order resemblance but the Nd discrepancy and unmatched ligand/acid/diluent prevent a validation claim. Zhao2025 shares six Ln and a similar 40/60 octanol/kerosene diluent but remains quarantined. See P1_CROSS_SOURCE_VALIDATION_REGISTER.csv.

## Revised P1 decision

- No pooled meta-regression.
- No causal solvent-family coefficient from Kajan2021.
- No use of Zhao2025 slope rows until Fig.6's independent variable is verified.
- Prioritize recovery of Liu2020 raw slope/condition table; it is the closest available near-match.
- Next experiment design should include at least two common TODGA concentrations across every diluent family, with raw distribution ratios and replicate-level uncertainty; include matched acid, temperature and water/nitrate loading.
