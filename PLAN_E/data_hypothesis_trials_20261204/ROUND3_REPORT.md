# T13–T18 — radius and primary-literature data trials
Data reference c1be97e61559f042ee10fc7cb27d24f200f06c6c; existing research branch, no canonical verdict changes. Directly computed in JS with shape assertions. Node replay provided, not independently run. Uploaded papers used for numerical facts and source locators only, no PDFs redistributed.

## T13 H06 radius audit
Repository chemistry/notes/shannon_radii.md already contains the correct CN VI/VIII/IX ionic radii. The SHANNON8 dictionary in scripts/pe_g62_zhao_anchor.py is inconsistent with it for 15/15 ions. Exact matching and unmatched values are in results. This is a targeted audit: inspected the reference note, c217 and four named scripts; GitHub code searches returned no hits even for known names, so cannot certify repository-wide coverage. Fixed La/Eu/Yb anchor on LI experimental logD, 11 holdouts, exact radius values, quadratic Lagrange interpolation in 1/r or Z:
- old: RMSE 0.2291
- cn6: RMSE 0.1203
- cn8: RMSE 0.1328
- cn9: RMSE 0.1277
- Z: RMSE 0.1350
No energy enters any arm. CN is a descriptor choice, not actual solution speciation. Do not silently replace source; audit dependencies and rerun before updating conclusions.

## T14 uncertainty/ratio closure
Chen 2020 Table1 (DOI 10.1016/j.ica.2020.119928), 28 SF, 56 ordered triples. Ratio closure q=SF(b/a)*SF(c/b)/SF(c/a); all use same reported matrix, not independent experiments. 56/56 have 1 within conservative propagated printed +/- endpoints; max absolute point deviation from 1 0.68%. No CI interpretation, no covariance available. Closure checks arithmetic consistency only.

## T15 donor atom comparison
Shimojo 2022 Fig3 has unequal pHeq 3.5(S), 1.9(O), O data from ref6; 2024 O ligand has 5 vol% octanol, S does not. pKa measured for soluble diethyl analogues (3.71±.06 vs 3.54±.03), not dioctyl ligand. Difference 0.17 with endpoint range 0.0800 to 0.2600. 2024 Table1 14 Ln pH50 range 3.36–3.64; using source reported approximate slope 3, model logD=3(pH-pH50), gives SF(Lu/La)=0.2188, SF(Pr/Lu)=6.9183. Derived not measured SF; no pH50 uncertainty; no isolated O/S effect established. Distinguish acidic DGAA from neutral DGA.

## T16 H11 medium and structure
An 2024 printed text p7194, TEHDGA, 3 M acid. Extraction fractions E converted to odds E/(1-E) (proportional to D under equal volume factor). Both salt and acid counterions change, not a single isolated variable. Integer percentage rounding sensitivity ±0.5 percentage points only, not experimental error.
- La nitrate/chloride odds fold 20.5833
- Nd nitrate/chloride odds fold 28.7778
- Dy nitrate/chloride odds fold 87.4198
- Nd/La SF chloride 1.8791 nitrate 2.6272 ratio 1.3981 rounding endpoints 1.1264–1.7238
- Dy/La SF chloride 7.0274 nitrate 29.8462 ratio 4.2471 rounding endpoints 3.0989–5.9289
- Dy/Nd SF chloride 3.7397 nitrate 11.3604 ratio 3.0378 rounding endpoints 2.3112–4.0939
Do not count as new independent source if already in SAFE/An SI.

## T17 H13 aqueous masking
Nomizu supplied manuscript p12, 13 batch D under 30 mM aqueous DOODA(C2)/1 M HNO3 and 0.1 M TODGA/n-dodecane; baseline Gd/La 14.2 from p9. Gd/La=205.3333, enhancement 14.4601; Sm/Nd=5.8155; Dy/Nd=56.6845. Observed element sequence has 2 local declines. In the separate DOODA(C8)/DGA masking series, reported Gd/Lu 0.834 baseline vs 5.5–9 TMDGA and 18–23 TEDGA (ranges not full tables). Apparent constants Tables3/4 not included in supplied manuscript; do not infer. Multistage resolutions below 1.5, don't conflate batch SF with process resolution. 10/15 min shaking reported 1-sigma data: CV ratios in output; not independent repeat count known.

## T18 H08 slope differences
Mowafy Table2 p22 TDDGA/toluene, La/Nd/Eu at 1,3,5 M HNO3. 9 slopes recovered, 9 pairwise concentration derivatives. The Nd/La and Eu/La delta_n change sign at 5 M; Eu/Nd changes sign as well. Model-predicted SF multiplier for 10x concentration is 10^delta_n, not experimental endpoint; fit range and missing uncertainties restrict inference. No literal coordination number or formal hypothesis upgrade.

## Scope
No new independent experimental count certified; source-lineage dedup pending. Do not train on derived SF triangles or model values as independent labels. No HPC or wet lab. Targeted audit, no full repo gate or main merge.