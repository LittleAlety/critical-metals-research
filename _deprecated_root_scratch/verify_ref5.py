import pandas as pd
import numpy as np

pairs = pd.read_csv(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c211\PAIRS_REBUILT.csv")

print("=" * 70)
print("REF=5 DETAILED VERIFICATION")
print("=" * 70)

ref5 = pairs[pairs['reference'] == 5]
print(f"\nRef 5 total pairs: {len(ref5)}")
print(f"Ref 5 pair tiers:\n{ref5['pair_tier'].value_counts()}")

nd_dy_ref5 = ref5[(ref5['metal_A'] == 'Nd') & (ref5['metal_B'] == 'Dy')]
print(f"\nRef 5 Nd/Dy pairs: {len(nd_dy_ref5)}")
if len(nd_dy_ref5) > 0:
    print(nd_dy_ref5[['pair_id', 'ligand_fp', 'pair_tier', 'log_alpha_A_over_B']])

print("\n--- Ligand analysis in ref=5 ---")
ligand_counts = ref5['ligand_fp'].value_counts()
print(f"Ligands in ref=5:\n{ligand_counts}")

for lig in ref5['ligand_fp'].unique():
    lig_data = ref5[ref5['ligand_fp'] == lig]
    nd_dy = lig_data[(lig_data['metal_A'] == 'Nd') & (lig_data['metal_B'] == 'Dy')]
    print(f"\nLigand {lig}:")
    print(f"  Total pairs: {len(lig_data)}")
    print(f"  Nd/Dy pairs: {len(nd_dy)}")
    if len(nd_dy) > 0:
        print(f"  Nd/Dy log_alpha: {nd_dy['log_alpha_A_over_B'].values}")
        print(f"  Nd/Dy tier: {list(nd_dy['pair_tier'])}")

print("\n" + "=" * 70)
print("Q2 RE-ANALYSIS: Valid independent units for ref=5")
print("=" * 70)

ligand1 = ref5[ref5['ligand_fp'] == 'ec1adc5f521d']
ligand2 = ref5[ref5['ligand_fp'] == 'ed8887c3f199']

print(f"\nLigand 1 (ether): {len(ligand1)} pairs")
print(f"Ligand 2 (no-ether): {len(ligand2)} pairs")

# Option A: 2-ligand sign test
sign1 = np.sign(ligand1['log_alpha_A_over_B'].median())
sign2 = np.sign(ligand2['log_alpha_A_over_B'].median())
print(f"\nOption A: 2-ligand sign test")
print(f"  Ligand 1 median sign: {sign1:.0f}")
print(f"  Ligand 2 median sign: {sign2:.0f}")

# Option B: 14-metal paired comparison
print(f"\nOption B: 14-metal paired comparison")
metals = ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu']
metal_signs = []
for metal in metals:
    l1_metal = ligand1[(ligand1['metal_A'] == metal) | (ligand1['metal_B'] == metal)]
    l2_metal = ligand2[(ligand2['metal_A'] == metal) | (ligand2['metal_B'] == metal)]
    if len(l1_metal) > 0 and len(l2_metal) > 0:
        s1 = np.sign(l1_metal['log_alpha_A_over_B'].median())
        s2 = np.sign(l2_metal['log_alpha_A_over_B'].median())
        metal_signs.append((metal, s1, s2))
        
print("Metal-by-metal sign comparison:")
for metal, s1, s2 in metal_signs:
    match = "SAME" if s1 == s2 else "DIFF"
    print(f"  {metal}: L1={s1:.0f}, L2={s2:.0f} [{match}]")

print(f"\nTotal metals compared: {len(metal_signs)}")
print(f"Same direction: {sum(1 for _, s1, s2 in metal_signs if s1 == s2)}")
print(f"Different direction: {sum(1 for _, s1, s2 in metal_signs if s1 != s2)}")
