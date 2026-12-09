# P1 — Kajan 2021 common-concentration audit

Source: Kajan et al., RSC Advances 11 (2021), 36707–36718. DOI: https://doi.org/10.1039/D1RA07534A. Full text: https://pubs.rsc.org/en/content/articlehtml/2021/ra/d1ra07534a.

## Verified experimental design

- All stoichiometry experiments: 4 mol L−1 HNO3 and 298 ± 0.2 K.
- Alkane diluents: TODGA = 1, 2, 5 mmol L−1.
- Primary alcohols, secondary alcohols, and secondary ketones: TODGA = 5, 20, 40 mmol L−1.
- Table 3 reports log–log slope values for Eu(III) and Am(III); its caption says uncertainties are two standard deviations and Pearson R > 0.99.
- The article explicitly cautions that apparent stoichiometry is valid only within the tested concentration range because water, nitric acid and nitrate transferred to the organic phase may bind free TODGA.

## Common-support calculation

The concentration sets are {1, 2, 5} mmol L−1 and {5, 20, 40} mmol L−1. Their intersection is {5} mmol L−1, a single shared point. There is no common interval with two or more distinct concentrations, so a common-range log–log slope cannot be re-fitted from these designs. The public article presents Table 3 slopes but no per-diluent raw D-versus-[TODGA] points in the accessible text.

## Reclassification

The 46 Eu/Am slope rows remain useful as within-source, range-conditional apparent response summaries. They are not evidence for a causal solvent-family effect independent of concentration range, and no class-level p-value is reported. The previously computed family means are descriptive only:
- alkane: mean n(Eu)−n(Am) = 0.020 (5 diluents)
- primary alcohol: 0.468 (6)
- secondary alcohol: 0.353 (6)
- secondary ketone: 0.480 (6)

The polar-vs-alkane contrast is confounded with the different TODGA concentration window. The exact common-support refit is mathematically unavailable from the published slope table. Required for continuation: raw distribution ratios at at least two shared TODGA concentrations for each diluent, preferably with replicate-level uncertainty; otherwise a new common-range experiment is needed.

## Consequence for the unified model

Do not encode diluent family as an isolated causal coefficient using these slopes. Encode the result as a source- and concentration-window-conditional response. Treat possible free-ligand depletion/association as a mechanistic nuisance term to be measured, not assumed away.
