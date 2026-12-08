# U3.2 supplementary tetrad / curvature screen

2026-12-08. Status **EXPLORATORY**. No G64 gate unlocked. Base d94a271476dde182a8948b4607818be96c137462. Branch-local supplemental work, no historical files changed.

## Results

Equal-weight curve mean of leave-one-metal-out log10 D MAE. Within-curve interpolation/extrapolation, not independent prediction. Z = atomic number; r = Shannon CN VIII radius. T = sum of four fixed positive parabolic bumps (centers Z=58.75,62.25,65.75,69.25; half-width 1.75), one common fitted amplitude. Not full RSPET or lambda-tau.

|Group|Curves|Z1|r1|Z2|r2|Z2T|r2T|r2T wins vs r2|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Mowafy|10|0.11846|0.09451|0.11298|0.11718|0.13146|0.13212|4/10|
|Liu|2|0.20078|0.15277|0.15267|0.15299|0.15035|0.15265|1/2|
|acid_digitized|3|0.20670|0.18718|0.12496|0.12486|0.12884|0.13021|1/3|
|historical_positive_control|2|0.11236|0.13290|0.12193|0.12680|0.05543|0.08208|2/2|

## Input discrepancy

79/80 raw vs normalized Mowafy logD values agree to rounding; TODGA/Nd raw 1.57 vs normalized 1.56 (DEC-1101 noted in raw table). All 80 Mowafy calculations use raw D; original files unchanged. TDDGA C12 numbers agree between table and article text (PLAN_E/g95_mowafy_t1/page3_raw.txt); not independent replication. Eight-metal Mowafy panel cannot yield complete tetrad contrasts. No Pm imputation.

## Sources and lineage

- Kawabe & Masuda (2001), https://doi.org/10.2343/geochemj.35.215, Table 1 p.217 (PDF page 3). 30 observations visually checked from screenshot. Peppard (1969) -> Masuda (1995) -> 2001 table; two systems, one historical lineage. A: 0.3 M H[DOP] benzene / 0.05 M HCl. B: 0.6 M DEH[ClMP] benzene / 11.4 M LiBr + 0.5 M HBr. Known positive controls, not independent blind verification. No PDF redistributed.
- Minami & Masuda (1997), https://geochemical-journal.jp/papers/view/944 : constrained quadratic tetrad approach.
- Anenburg & Williams, https://doi.org/10.1007/s11004-021-09959-5 : separate smooth shape and tetrad functions; simple chord deviations confounded by smooth curvature. This restricted common-amplitude template is NOT the full published method.
- Shannon (1976), https://doi.org/10.1107/S0567739476001551 ; CN VIII ionic radii from chemistry/notes/shannon_radii.md, descriptor only.
- Mowafy & Mohamed (2014), https://doi.org/10.1016/j.seppur.2014.03.005 : PLAN_E/g88_mowafy_audit/MOWAFY_AUDIT.md records Fig.5-7 TDDGA concentration scans for La, Nd, Eu, HNO3 1/3/5 M in toluene, 25±0.5 C. U062 candidate; curves not digitized or independently verified against axes yet.

## Limits and reproduction

Acid scans share Liu lineage; 3 M La digitization discrepancy retained, not independent evidence. Tetrad bow contrasts are descriptive, not significance tests. Model choice exploratory, errors unknown, no chemistry interpretation of coefficients. Two synthetic controls (zero and known amplitude) passed. Reproduce from repo root: node outputs/u32_tetrad_screen/screen.cjs > /tmp/tetrad.json ; analysis.json contains result plus baseline and source blob hashes. No HPC or chemistry computation. Global manifest and evidence ledger not updated pending integration.
