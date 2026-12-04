# PLAN E T07–T12: data-only hypothesis trials, round 2

Main data reference 1e71b679a22dc64b1ea7a222000336d36087afcb. Research branch remains based on 39e8e8799a5011cc8599d3c7f5e6d85f9fce7854; new input snapshots pin the newer main commit. No changes to raw, canonical verdicts or main. All numeric results computed in JS; the Node script is supplied for independent replay, not claimed independently executed. Local v8 water/DLS source hashes checked; copied subsets preserve record IDs, historical transcription is not new primary audit.

## T07 H06 — radius baseline audit and incremental information
Existing scripts/pe_g62_zhao_anchor.py calls a mixed-CN radius table Shannon8 (La=1.216, Pr=1.028, Lu=.861). Uniform trivalent CN8: La=1.160, Pr=1.126, Lu=.977, Virginia Energy Table 1 (Shannon 1976), https://www.energy.virginia.gov/geology/REE.shtml. Three La/Eu/Yb experimental logD labels train, same eleven experimental labels test for all arms. Original anchor calculation does not use DFT energy, bond lengths or MBO as predictors. It is a radius-only interpolation, not DFT incremental validation.
- old_radius_quad: holdout RMSE 0.2292 logD
- CN8_linear: holdout RMSE 0.2502 logD
- CN8_quad: holdout RMSE 0.1328 logD
- Z_linear: holdout RMSE 0.3130 logD
- Z_quad: holdout RMSE 0.1350 logD
Old-radius fit uses rounded archived inv_r; approximate replay, not exact reproduction of original script. Corrected CN8 is reference descriptor, not assertion that actual solution coordination is VIII. Only 3 preorganization energies; radius+energy+intercept saturates all 3 points and all 11 holdouts lack energy. Incremental predictive effect NOT_IDENTIFIABLE; no H06 upgrade. MBO percentage vs logD fold difference cannot prove missing mechanism.

## T08 H09 — Gd/Eu uncertainty sensitivity
- LI: Gd/Eu 1.5859, printed endpoint range [1.5783, 1.5934], equal opposing fractional perturbation threshold 22.66%.
- LII: Gd/Eu 0.7933, printed endpoint range [0.7555, 0.8334], equal opposing fractional perturbation threshold 11.53%.
TODGA Mowafy 0.854 (threshold 7.89%), Chen 1.20 (threshold 9.09% if equal opposing D errors). No actual error estimates for this cross-source comparison available in selected inputs; threshold hypothetical. Printed ± semantics and covariance unknown, no significance or unique mechanistic attribution.

## T09 H10 — water vs metal loading
Baldwin SI S4 31 rows (2 baseline, 29 loaded); six metal series share loading interval 0.007–0.016 M. Linear interpolation at 0.01 M only inside observed support:
- La: n=6, water 0.0760 M (interpolated), within-series water-vs-loading slope 1.6230 mol/mol.
- Pr: n=6, water 0.0777 M (interpolated), within-series water-vs-loading slope 2.3936 mol/mol.
- Sm: n=4, water 0.0839 M (interpolated), within-series water-vs-loading slope 4.9144 mol/mol.
- Gd: n=4, water 0.0890 M (observed), within-series water-vs-loading slope 5.2755 mol/mol.
- Dy: n=4, water 0.0894 M (interpolated), within-series water-vs-loading slope 4.7887 mol/mol.
- Tm: n=5, water 0.0897 M (interpolated), within-series water-vs-loading slope 4.6390 mol/mol.
No D/SF on same records, cannot estimate water–selectivity effect. Loading-matched comparisons may still differ in acid/other conditions; water includes all organic water, not inner-sphere count. No independent uncertainty.

## T10 H12/H17 — aggregation and loading
Dhawa 2024 Tables 5–7, acidic diglycolamic acids, 18 nominal matched acid/ligand conditions; 5 two-peak spectra; 6 Nd load <0.5 mM, never imputed as 0.5. Relative to acid-equilibrated no-metal Zavg, 10 conditions all loaded peaks larger, 3 all smaller, 5 straddle. No averaging peaks without weights; cannot infer aggregation number from size. Data give joint equilibrium aqueous acid, Nd loading and DLS, not organic acid loading or SF. Woodhead neutral TODGA cannot join with acidic ligands. H17 unresolved.

## T11 H03 — overall level vs curve shape
Flores 2022, shared 13/14 metals within same nominal conditions, source Fig2 L1. For delta=logD_A-logD_B, mean delta is level offset; RMS(delta-mean) is shape difference, identity mean(delta^2)=mean(delta)^2+mean(centered^2).
- DEHPDGA/TODGA, n=14: offset 1.0372, centered RMS 0.4409, descriptive centered squared fraction 15.3%.
- DMDODGA/TODGA, n=13: offset 1.1217, centered RMS 0.4534, descriptive centered squared fraction 14.0%.
- DMDODGA/DEHPDGA, n=13: offset 0.0832, centered RMS 0.1995, descriptive centered squared fraction 85.2%.
Not explained variance or causal structural decomposition; ligand identity and all structural attributes confounded. Cannot establish sterics as independent factor.

## T12 H16 — crossing under printed uncertainty
Liu 2022 Table1 LI/LII (LI recycled from 2020), 14 metals. logD contrast interval by opposite endpoint perturbations. Robust sign brackets: [{"left":"Ce","right":"Pr","Z":[58,59]}]; unresolved signs 0. No continuous crossing estimate; no statistical confidence. Need matched second full isomer curve under changed single condition. Keep verdicts unchanged.

## Merge gate
Review radius correction across all repository consumers; replace old radius table only through correction ledger and rerun affected analyses. Require independent source audit and full manifest/DECISIONS/ledger/link checks before merging. No new independent experiments, no HPC, no wet lab.
