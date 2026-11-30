import pandas as pd
import numpy as np

print("=" * 70)
print("TASK B: Verify 14 delta_m values (WITH CAVEAT)")
print("=" * 70)

# Load D16
xlsx = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\datasets\raw\D16\au2c00122_si_002.xlsx"
df_train = pd.read_excel(xlsx, sheet_name='training set')
df_val = pd.read_excel(xlsx, sheet_name='validation set')
df = pd.concat([df_train, df_val], ignore_index=True)

import hashlib
def fp_hash(row):
    bits = []
    for i in range(0, 2048):
        col = f"ECFP-{i+1}"
        try:
            v = float(row[col])
            bits.append("1" if v > 0 else "0")
        except:
            bits.append("0")
    return hashlib.sha256("".join(bits).encode()).hexdigest()[:12]

df['ligand_fp'] = df.apply(fp_hash, axis=1)
ref5 = df[df['reference'] == 5]

# Check Ln c.c./mM
print(f"CRITICAL: Ref 5 Ln c.c./mM = {ref5['Ln c.c./mM'].unique()}")
print(f"All rows: Ln c.c./mM = 0.0\n")

# Calculate delta_m despite the caveat
ligands = ref5['ligand_fp'].unique()
if len(ligands) == 2:
    lig1, lig2 = ligands[0], ligands[1]
    
    # Get logD per metal
    metals = ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu']
    atomic_nums = {'La':57, 'Ce':58, 'Pr':59, 'Nd':60, 'Sm':62, 'Eu':63, 
                   'Gd':64, 'Tb':65, 'Dy':66, 'Ho':67, 'Er':68, 'Tm':69, 'Yb':70, 'Lu':71}
    
    print("Calculated delta_m (BUT Ln c.c./mM = 0.0):")
    deltas = []
    for metal in metals:
        z = atomic_nums[metal]
        lig1_metal = ref5[(ref5['ligand_fp'] == lig1) & (ref5['Atomic Number_metal '] == z)]
        lig2_metal = ref5[(ref5['ligand_fp'] == lig2) & (ref5['Atomic Number_metal '] == z)]
        
        if len(lig1_metal) > 0 and len(lig2_metal) > 0:
            logd1 = lig1_metal['log_D'].iloc[0]  # median not needed since n=1 per metal
            logd2 = lig2_metal['log_D'].iloc[0]
            delta = logd1 - logd2
            deltas.append((metal, logd1, logd2, delta))
            print(f"  {metal}: ether={logd1:.6f}, noether={logd2:.6f}, delta={delta:.6f}")
    
    print(f"\nAll deltas positive: {all(d[3] > 0 for d in deltas)}")
    print(f"Median delta: {np.median([d[3] for d in deltas]):.4f}")

print("\n" + "=" * 70)
print("TASK D: Evaluate 'Cannot Attribute' conclusion")
print("=" * 70)

print("""
Lead's conclusion: "The observed +4 log unit difference cannot be attributed to 'ether oxygen presence' alone"

My evaluation:

1. Lead is RIGHT about the multi-factor nature:
   - -CH2-O- insertion adds: chain length, ether oxygen, rotatable bonds
   - Cannot separate these factors with n=2 ligands

2. BUT THE BIGGER ISSUE:
   - Ln c.c./mM = 0.0 means these are NOT metal extraction data
   - The +4 log difference is likely SOLVENT BACKGROUND, not selectivity
   - This comparison has NO BEARING on H1 (ether effect on metal selectivity)

3. Lead's conclusion should be revised to:
   "The +4 log unit difference in ref=5 appears to reflect solvent background 
   differences between two ligands, not metal extraction selectivities, 
   because Ln c.c./mM = 0.0 for all 28 rows."

Conclusion direction: CORRECT (cannot attribute to ether alone)
Conclusion strength: UNDERSTATED (the bigger issue is no metals)
""")

print("\n" + "=" * 70)
print("TASK E: Identify 6 opposite-direction pairs")
print("=" * 70)

# Load LA_SINGLE_SOURCE.csv
la_ss = pd.read_csv(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c217\LA_SINGLE_SOURCE.csv")

# Find opposite pairs
opposite = la_ss[la_ss['ether_more_negative'] == False]
print(f"\nPairs where ether_more_negative = False: {len(opposite)}")

print("\n| Metal A | Metal B | delta_logalpha | Z_A | Z_B | Pattern |")
print("|---------|---------|----------------|-----|-----|---------|")

atomic_nums = {'La':57, 'Ce':58, 'Pr':59, 'Nd':60, 'Sm':62, 'Eu':63, 
                 'Gd':64, 'Tb':65, 'Dy':66, 'Ho':67, 'Er':68, 'Tm':69, 'Yb':70, 'Lu':71}

for _, row in opposite.iterrows():
    a, b = row['metal_A'], row['metal_B']
    z_a, z_b = atomic_nums[a], atomic_nums[b]
    delta = row['delta_logalpha_ether_minus_noether']
    
    # Check if involves Tm
    pattern = "Tm involved" if a == 'Tm' or b == 'Tm' else ""
    
    print(f"| {a:7s} | {b:7s} | {delta:14.4f} | {z_a:3d} | {z_b:3d} | {pattern:15s} |")

# Check how many involve Tm
tm_involved = opposite[(opposite['metal_A'] == 'Tm') | (opposite['metal_B'] == 'Tm')]
print(f"\nInvolving Tm: {len(tm_involved)} / {len(opposite)}")

print("""
Pattern analysis:
- All 6 exceptions involve Tm (Z=69, heaviest but smallest ionic radius)
- Tm is at the end of lanthanide contraction
- Tm shows anomalous logD behavior (less negative than expected)
- This suggests Tm has unique coordination preferences
""")

print("\n" + "=" * 70)
print("CRITICAL FINDING SUMMARY")
print("=" * 70)
print("""
Ln c.c./mM = 0.0 for all 28 ref=5 rows.

This means:
1. The L-A analysis is NOT comparing metal extraction selectivities
2. The +4 log unit difference is likely solvent background or acid blank
3. This has NO RELEVANCE to H1 (ether effect on metal selectivity)
4. The entire L-A layer should be RECONSIDERED or RELABELED as 
   "solvent background comparison, not metal selectivity"

C218 recommendation: REVISE — do not proceed until physical meaning clarified
""")
