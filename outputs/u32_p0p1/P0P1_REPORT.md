# U3.2 P0/P1 immediate research package (2026-12-08)

Status: PARTIAL EXECUTION; exploratory statistical evidence only. Baseline branch commit d2a5dbcffc85e8a4823334ab293635c4bea986c9. No DFT, MD, HPC, or main-branch changes.

## Scope and data discipline

This package separates ligand-order slopes (d log D / d log[L]) from acid-order slopes (d log D / d log[acid]); they are not pooled. A slope is an apparent response exponent and is not automatically a coordination number. Source rows with unresolved conditions remain quarantined. Cross-paper rows are not treated as independent replicates merely because they have different data rows.

The 92 records cover six papers: Liu 2022 (14 Ln slopes), Mowafy 2021 (4 Ln slopes), Zhao 2025 (12 rows quarantined for a condition-field conflict), Tokheim 2020 (7 Eu ligand slopes + 6 acid-range slopes), Ravi 2013 (3 Am slopes), Kajan 2021 (46 Eu/Am slopes across all 23 diluents).

## P0 — Mowafy 2014 recovery

The original 7-page primary PDF has now been supplied and verified (DOI 10.1016/j.seppur.2014.03.005; SHA-256 02257dfdea533f993c577e194fdb257fa34cdf91c7f3820f2dd77939f66210fb). Printed p.20 Table 1 was transcribed as a separate 10-ligand × 8-lanthanide matrix (80 D values). Printed p.22 Table 2 yielded nine author-reported TDDGA ligand-order slopes; Figs.5–7 were digitized from the PDF vector marker paths (41 points: La 15, Nd 14, Eu 12).

**Important source-level issue:** all-marker OLS slopes from the digitized figures are 0.45–1.29 lower than the corresponding Table 2 slopes. The article says Table 2 values were derived from Figs.5–7, but the displayed full-range marker fits do not reproduce them. Table 2 and figure-derived slopes are therefore kept as separate endpoints and quarantined from pooled slope analysis pending reconciliation. At 1 M HNO3 only, the authors state the slope may be interpreted as stoichiometric under their assumptions; 3/5 M remain apparent slopes.

The separate Table 1 matrix shows positive Ln atomic-number rank trends for all 10 DGA ligands (Spearman rho 0.881–1.000); pairwise ligand-profile mean rho 0.9275. A descriptive logD decomposition assigns 79.1% to metal, 14.1% to ligand and 6.8% to residual ligand×metal interaction. No replicate SD/SE is provided, so no inferential statistics are claimed.

The missing-source blocker is closed; the figure/table reconciliation remains open. Derived files and reproducible scripts are in outputs/u32_p0p1/mowafy2014/. The copyrighted PDF itself is not copied into the repository.

## P1 — within-source interactions and curvature

### Liu 2022 LII: apparent ligand-order exponent is not constant across Ln

From Fig.4 regression equations (public full article PDF, printed p.792), 14 slopes span 1.8423–3.1698. Group means: La–Pr 1.8875 (3 metals); Nd 2.8625 (single metal); Sm–Lu 3.0624 (10 metals). A single linear trend against Z has training RMSE 0.2969; a three-band descriptive step model (La–Pr / Nd / Sm–Lu) has training RMSE 0.0706, but the singleton Nd band makes honest leave-one-out validation of that step model impossible. A separate leave-one-metal-out comparison gives RMSE: Z linear 0.3503, Z quadratic 0.2408, radius linear 0.3154, radius quadratic 0.2231, radius cubic 0.3290. A fixed four-bump tetrad template added to radius-quadratic gives 0.1899 (14.9% lower than radius-quadratic), but the template is exploratory and was not pre-registered for this slope series. CN-VIII radius and Z are strongly collinear; neither identifies a unique physical cause. The Shannon values are effective ionic radii from the author-maintained Shannon web table documented in chemistry/notes/shannon_radii.md, not a direct transcription from the 1976 PDF; CN VIII is a solid-state descriptor, not measured solution coordination. Do not infer a discrete physical coordination-state transition solely from this pattern.

### Cross-source check: metal trend is condition/ligand dependent

For four common metals, Liu2022 LII minus Mowafy2021 DiBD2DGA slope differences are La −0.258, Pr −0.212, Nd +0.723, Dy +0.089. The similar La/Pr and Dy values but large Nd discrepancy show that a universal n(Z) curve is not reproduced across these two studies. This is not a matched-condition validation: ligands, acid, diluent and fixed acidity differ or are incompletely reported. It is a useful contradiction to a universal metal-only law.

### Kajan 2021: metal × diluent-family pattern, with a concentration-window confound

For the same TODGA at 4 M HNO3, the full Table 3 provides 23 diluents (46 paired Eu/Am slopes): five alkanes, six primary alcohols, six secondary alcohols and six secondary ketones. Mean n(Eu)−n(Am): alkanes 0.020; primary alcohols 0.468; secondary alcohols 0.353; secondary ketones 0.480. This is a strong reported metal×diluent-family pattern. However, concentration designs differ by family: alkanes use 1/2/5 mmol L−1 TODGA, while the polar diluents use 5/20/40 mmol L−1. The class contrast is therefore confounded with the ligand-concentration window and cannot be interpreted as a causal diluent-only effect without common-range refitting. No population p-value is claimed. The source's Table 3 reports uncertainties as two standard deviations. Full 23-diluent values are transcribed in kajan2021_table3_full.csv from https://doi.org/10.1039/D1RA07534A.

### Mowafy 2021: metal dependence, but no universal atomic-number law

DiBD2DGA slopes: La 2.10±0.13, Pr 2.17±0.11, Nd 2.14±0.12, Dy 2.82±0.15. Mean La/Pr/Nd = 2.137; Dy is 0.683 higher. The paper's Fig.8 caption does not state numeric HCl molarity; retain as HCl-medium only. This resembles a light/heavy contrast but does not match Liu2022 exactly (Liu2022 Nd already 2.8625), so the pattern is not universal across ligands/conditions.

### Tokheim 2020: acid response depends on ligand

For Eu, reported logD-vs-log[HNO3] slopes rise from low to high acid by 1.1 (DOpyrDGA), 2.2 (DOpipDGA), and 5.4 (DOmorDGA). These are acid-order slopes, not ligand-order n. The large DOmorDGA response is source-attributed to acid-induced structural change/aggregation; retain this as the authors' interpretation, not an independently established mechanism. Table 2 ligand-order n for Eu across seven ligands ranges 2.93–3.36 (mean 3.159).

### Zhao 2025: condition-conflicted; quarantined

Twelve alpha/beta branch slopes are preserved, but not used in primary pooled inference: the repository condition record lists a fixed [L]=0.02 M while the reported result is a ligand-concentration slope. The exact concentration range/condition needs source-level reconciliation. Descriptively, alpha-minus-beta slope difference is +0.55 for La and close to zero for the other five metals; this could be a metal×branch interaction, but the condition conflict blocks inference.

### Ravi 2013: actinide comparator only

Am slopes: DHDODGA 4; D2DODGA 3; D3DODGA 3. Useful evidence that ligand structure changes apparent slope, but Am is not Ln, and the fixed acid molarity of the Fig.5 slope fit is not recorded in current evidence. Not pooled with Ln rows.

## P1 design identifiability audit

The 86 ligand-order rows were analyzed separately from the six acid-order rows. A reference-coded one-hot model with source, metal, ligand, acid, acid molarity, diluent, temperature and endpoint has 66 columns, rank 51 and nullity 15. The source+metal+ligand model has 33 columns, rank 29 and nullity 4. Adding acid and diluent has 64 columns, rank 51 and nullity 13. This confirms structural aliasing; interaction terms are even less estimable. Reproduce with p1_design_audit.cjs. See P1_EXECUTION_REPORT.md.

## Global model identifiability

A global model such as n = mu + metal + ligand + acid + diluent + interactions is not identifiable from this assembled database: source panels are incomplete, factor combinations are not crossed, and some source conditions are unknown or quarantined. Estimable now are within-source contrasts: Kajan metal×diluent, Tokheim ligand×acid segment, and Zhao metal×branch (after condition repair). Cross-source validation is not a valid held-out test until at least one ligand/metal/acid/diluent combination is replicated across independent source groups under matching conditions.

## Reproducibility

- slope_response_dataset.csv: normalized 68-row table, including quarantined records and explicit missingness.
- source_condition_matrix.csv: source-level design coverage.
- analysis.json: results and input blob hashes.
- screen.cjs: Node.js >=18 reproducibility script. Run from repository root: node outputs/u32_p0p1/screen.cjs.
- mowafy2014_pending_extraction_template.csv: empty numeric slots for the missing original table/figures; deliberately no guessed values.

Core checks enforced in script: 68 total rows, 14 Liu slopes, 11 Kajan diluents, Kajan exact permutation p<0.01, and separation of acid-order from ligand-order responses. Global manifest/evidence-ledger integration is deferred until reviewer verification and P0 source restoration.
