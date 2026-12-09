# U386-C Design Matrix Identifiability Analysis

**Date**: 2026-12-09  
**Agent**: Agent A · PLAN U 3.2

---

## 1. Condition Blocks

| Source | Acid | Acid_M | Anion | Diluent | Modifier | Ligand_M | Metal Loading | Temp | Contact |
|--------|------|--------|-------|----------|----------|----------|---------------|------|---------|
| S1 Stamberga2020 | HCl | 3.0 | Cl- | Isopar L | 30 vol% Exxal 13 | 0.1 | 0.5 mM each Ln | 25°C | 60 min |
| S0 Mowafy2014 | HNO3 | 1.5 | NO3- | toluene | none reported | 0.1 | 5 mM | 25±0.5°C | 15 min |

## 2. Design Matrix Z (2 x 12)

| Descriptor | S1 | S0 |
|------------|----|----|
| acid_HCl | 1 | 0 |
| acid_HNO3 | 0 | 1 |
| acid_M | 3.0 | 1.5 |
| log10_acid_M | 0.477 | 0.176 |
| anion_Cl | 1 | 0 |
| anion_NO3 | 0 | 1 |
| diluent_IsoparL | 1 | 0 |
| diluent_toluene | 0 | 1 |
| has_modifier | 1 | 0 |
| ligand_M | 0.1 | 0.1 |
| metal_loading_mM | 0.5 | 5.0 |
| log10_metal_loading | -0.301 | 0.699 |
| temperature_C | 25 | 25 |
| contact_min | 60 | 15 |

**Note**: `acid_HCl` and `acid_HNO3` are perfectly collinear (sum=1). Same for anion and diluent dummies.

## 3. Rank Analysis

| Metric | Value |
|--------|-------|
| n_blocks | 2 |
| n_descriptors | 14 |
| Rank | 2 |
| Effective rank | 2 |
| Condition number | 4.10e+00 |
| Degrees of freedom | 0 |

### Singular Values
- σ_0 = 69.515639 (σ/σ₀ = 1.00e+00)
- σ_1 = 16.939120 (σ/σ₀ = 2.44e-01)

### Perfectly Collinear Columns
- `ligand_M` <-> `temperature_C`: ratio=0.004000

## 4. Synthetic Parameter Recovery

**Model**: ΔΔG_s = β₀ + β_acid·z_acid + β_diluent·z_diluent + ...

**Result**: 
- Can recover β uniquely: False
- Demonstration: Beta1=[-0.08091425109620509, 0.08713157492455495, -0.11204539090178053, -0.023262800275753552, -0.08091425109620456, 0.08713157492455542, -0.08091425109620456, 0.08713157492455542, -0.08091425109620456, 0.0006217323828350873, 0.3952007490746748, 0.0852599739594654, 0.1554330957087715, -3.5478814419039426], Beta2=[0.44834856081943897, 0.5254381808245029, -1.8136680140661838, -0.5840829985918046, -1.1038894703620565, 0.43719724494843865, -0.9990824255488436, -1.289353788982127, 1.3745904188939213, -0.22258714425398246, 0.6367485914399309, -1.3113985907288643, 0.2529063336131162, -3.5083297266506284], max_diff=1.701623, pred_diff=2.84e-14
- Parameter correlation: None

## 5. Conclusions

### Acid Effect Identifiability
**Answer**: NO  
**Reason**: ratio=0.004000

### Diluent Effect Identifiability  
**Answer**: NO  
**Reason**: ratio=0.004000

### Minimum Independent Sources Needed
**3**

With only 2 blocks and 14 descriptors, the degrees of freedom is 0. 
Acid identity and diluent identity are **perfectly confounded** because both change simultaneously between S1 and S0.

To separate acid and diluent effects, we need at least 3 blocks where:
- One block varies acid while holding diluent constant, OR
- One block varies diluent while holding acid constant

## 6. Files Generated

- `U386_DESIGN_IDENTIFIABILITY.md` (this report)
- `U386_SYNTHETIC_RECOVERY.json` (machine-readable results)
- `u386_design_identifiability.py` (executable script)

---

*Analysis completed: 2026-12-09T19:19:21+08:00*
