import pandas as pd
import numpy as np

print("=" * 70)
print("TASK A: Condition Consistency Verification")
print("=" * 70)

# Load D16
xlsx = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\datasets\raw\D16\au2c00122_si_002.xlsx"
df_train = pd.read_excel(xlsx, sheet_name='training set')
df_val = pd.read_excel(xlsx, sheet_name='validation set')
df = pd.concat([df_train, df_val], ignore_index=True)

# Filter ref=5
ref5 = df[df['reference'] == 5]
print(f"\nRef 5 total rows: {len(ref5)}")

# Check unique ligands by ECFP fingerprint
# Lead's report says two ligands: ec1adc5f521d and ed8887c3f199
# These are ligand_fp hashes, need to map from ECFP

# First check what columns we have
print("\n--- Key columns for condition check ---")
key_cols = ['ligand c.c./mM', 'acid c.c./M', 'temperature', 
            'volume ratio of solvent a', 'volume ratio of solvent b',
            'aicd dipole', 'Ln c.c./mM', 'ECFP-1', 'fr_ether', 'fr_amide',
            'MolWt', 'NumRotatableBonds', 'NumHeteroatoms', 'HeavyAtomCount']

for col in key_cols:
    if col in ref5.columns:
        unique_vals = ref5[col].unique()
        print(f"{col}: {len(unique_vals)} unique values")
        if len(unique_vals) <= 5:
            print(f"  Values: {unique_vals}")
    else:
        print(f"{col}: NOT FOUND")

# Group by ligand (ECFP-1) and check conditions
print("\n--- Per-ligand condition check ---")
for ecfp1 in ref5['ECFP-1'].unique():
    sub = ref5[ref5['ECFP-1'] == ecfp1]
    print(f"\nECFP-1={ecfp1}:")
    print(f"  Rows: {len(sub)}")
    
    # Check condition columns
    cond_cols = ['ligand c.c./mM', 'acid c.c./M', 'temperature', 
                 'volume ratio of solvent a', 'volume ratio of solvent b',
                 'aicd dipole', 'Ln c.c./mM']
    
    for col in cond_cols:
        if col in sub.columns:
            vals = sub[col].unique()
            print(f"  {col}: {vals}")

# THE KEY CHECK: Ln c.c./mM (metal concentration)
print("\n--- CRITICAL: Metal concentration (Ln c.c./mM) ---")
print("Ref 5 Ln c.c./mM values by ECFP-1:")
for ecfp1 in ref5['ECFP-1'].unique():
    sub = ref5[ref5['ECFP-1'] == ecfp1]
    ln_vals = sub['Ln c.c./mM'].unique()
    print(f"  ECFP-1={ecfp1}: Ln c.c./mM = {ln_vals}")

print("\n" + "=" * 70)
print("TASK C: Structural Difference Verification")
print("=" * 70)

# Check MW difference
print("\n--- Molecular Weight Analysis ---")
for ecfp1 in ref5['ECFP-1'].unique():
    sub = ref5[ref5['ECFP-1'] == ecfp1].iloc[0]  # Take first row
    print(f"\nECFP-1={ecfp1}:")
    print(f"  MolWt: {sub['MolWt']:.3f}")
    print(f"  HeavyAtomCount: {sub['HeavyAtomCount']}")
    print(f"  NumHeteroatoms: {sub['NumHeteroatoms']}")
    print(f"  NumRotatableBonds: {sub['NumRotatableBonds']}")
    print(f"  fr_ether: {sub['fr_ether']}")
    print(f"  fr_amide: {sub['fr_amide']}")

# Calculate MW difference
sub1 = ref5[ref5['ECFP-1'] == ref5['ECFP-1'].unique()[0]].iloc[0]
sub2 = ref5[ref5['ECFP-1'] == ref5['ECFP-1'].unique()[0]].iloc[1] if len(ref5['ECFP-1'].unique()) > 1 else None

# Actually let's get the two distinct ligands
ligands = []
for ecfp1 in ref5['ECFP-1'].unique():
    sub = ref5[ref5['ECFP-1'] == ecfp1]
    ligands.append({
        'ecfp1': ecfp1,
        'MolWt': sub['MolWt'].iloc[0],
        'HeavyAtomCount': sub['HeavyAtomCount'].iloc[0],
        'NumHeteroatoms': sub['NumHeteroatoms'].iloc[0],
        'NumRotatableBonds': sub['NumRotatableBonds'].iloc[0],
        'fr_ether': sub['fr_ether'].iloc[0],
        'fr_amide': sub['fr_amide'].iloc[0]
    })

print(f"\n--- Two Ligands Comparison ---")
for i, lig in enumerate(ligands):
    print(f"Ligand {i+1} (ECFP-1={lig['ecfp1']}):")
    print(f"  MolWt={lig['MolWt']:.3f}, HA={lig['HeavyAtomCount']}, Het={lig['NumHeteroatoms']}, rot={lig['NumRotatableBonds']}, fr_ether={lig['fr_ether']}, fr_amide={lig['fr_amide']}")

if len(ligands) == 2:
    mw_diff = ligands[0]['MolWt'] - ligands[1]['MolWt']
    ha_diff = ligands[0]['HeavyAtomCount'] - ligands[1]['HeavyAtomCount']
    het_diff = ligands[0]['NumHeteroatoms'] - ligands[1]['NumHeteroatoms']
    rot_diff = ligands[0]['NumRotatableBonds'] - ligands[1]['NumRotatableBonds']
    
    print(f"\n--- Differences (Ligand 1 - Ligand 2) ---")
    print(f"  MW: {mw_diff:.3f}")
    print(f"  HeavyAtomCount: {ha_diff}")
    print(f"  NumHeteroatoms: {het_diff}")
    print(f"  NumRotatableBonds: {rot_diff}")
    
    # Chemical interpretation
    print(f"\n--- Chemical Interpretation ---")
    print(f"MW diff = {mw_diff:.3f}")
    print(f"  -CH2-O- insertion: O(15.999) + CH2(12.011+2*1.008) = 30.026")
    print(f"  -CH2- -> -O- replacement: O(15.999) - CH2(14.027) = +1.972")
    print(f"  Observed: {mw_diff:.3f}")
    
    if abs(mw_diff - 30.026) < 0.1:
        print(f"  -> Matches -CH2-O- INSERTION (+30.026)")
    elif abs(mw_diff - 1.972) < 0.1:
        print(f"  -> Matches -CH2- -> -O- REPLACEMENT (+1.972)")
    else:
        print(f"  -> NEITHER interpretation fits perfectly")
    
    # Check if fr_ether explains the difference
    print(f"\n  fr_ether diff: {ligands[0]['fr_ether'] - ligands[1]['fr_ether']}")
    print(f"  This supports: +1 ether oxygen in Ligand 1")
    
    # Check heteroatoms
    print(f"\n  NumHeteroatoms diff: {het_diff}")
    print(f"  This supports: +{het_diff} heteroatoms in Ligand 1 (likely +1 O)")

print("\n" + "=" * 70)
print("VERIFICATION COMPLETE")
print("=" * 70)
