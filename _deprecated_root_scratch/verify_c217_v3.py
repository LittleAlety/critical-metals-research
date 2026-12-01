import pandas as pd
import numpy as np
import hashlib

print("=" * 70)
print("TASK A: Condition Consistency Verification")
print("=" * 70)

# Load D16
xlsx = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\datasets\raw\D16\au2c00122_si_002.xlsx"
df_train = pd.read_excel(xlsx, sheet_name='training set')
df_val = pd.read_excel(xlsx, sheet_name='validation set')
df = pd.concat([df_train, df_val], ignore_index=True)

# Filter ref=5
ref5 = df[df['reference'] == 5].copy()
print(f"\nRef 5 total rows: {len(ref5)}")

# Compute ligand_fp hash using same method as C211
def fp_hash(row):
    """ECFP-1..ECFP-2048 = index 0..2047（修正 P04 的 off-by-one）。"""
    ecfp_cols = [c for c in row.index if c.startswith('ECFP-')]
    bits = []
    for i in range(0, 2048):
        col = f"ECFP-{i+1}"
        try:
            v = float(row[col])
            bits.append("1" if v > 0 else "0")
        except (TypeError, ValueError):
            bits.append("0")
    return hashlib.sha256("".join(bits).encode()).hexdigest()[:12]

ref5['ligand_fp'] = ref5.apply(fp_hash, axis=1)
print(f"\nUnique ligand_fp in ref=5: {ref5['ligand_fp'].unique()}")

# Check conditions per ligand
for fp in ref5['ligand_fp'].unique():
    sub = ref5[ref5['ligand_fp'] == fp]
    print(f"\nLigand {fp}: {len(sub)} rows")
    print(f"  ligand c.c./mM: {sub['ligand c.c./mM'].unique()}")
    print(f"  acid c.c./M: {sub['acid c.c./M'].unique()}")
    print(f"  temperature: {sub['temperature'].unique()}")
    print(f"  solvent a/b: {sub['volume ratio of solvent a'].unique()} / {sub['volume ratio of solvent b'].unique()}")
    print(f"  aicd dipole: {sub['aicd dipole'].unique()}")
    print(f"  Ln c.c./mM: {sub['Ln c.c./mM'].unique()}")
    print(f"  fr_ether: {sub['fr_ether'].unique()}")
    print(f"  fr_amide: {sub['fr_amide'].unique()}")
    print(f"  MolWt: {sub['MolWt'].unique()}")
    print(f"  NumRotatableBonds: {sub['NumRotatableBonds'].unique()}")
    print(f"  NumHeteroatoms: {sub['NumHeteroatoms'].unique()}")
    print(f"  HeavyAtomCount: {sub['HeavyAtomCount'].unique()}")

# THE KEY CHECK: Are conditions truly identical?
print("\n" + "=" * 50)
print("TASK A VERDICT: Are conditions truly identical?")
print("=" * 50)

# Check if ALL condition columns are identical across ligands
condition_cols = ['ligand c.c./mM', 'acid c.c./M', 'temperature', 
                  'volume ratio of solvent a', 'volume ratio of solvent b',
                  'aicd dipole']

all_same = True
for col in condition_cols:
    unique_vals = ref5[col].unique()
    if len(unique_vals) > 1:
        print(f"  ❌ {col}: {len(unique_vals)} different values: {unique_vals}")
        all_same = False
    else:
        print(f"  ✅ {col}: {unique_vals[0]} (identical)")

if all_same:
    print("\n✅ TASK A: All condition columns are IDENTICAL across ligands in ref=5")
else:
    print("\n❌ TASK A: Some conditions differ")

print("\n" + "=" * 70)
print("TASK C: Structural Difference Verification")
print("=" * 70)

# Get the two ligands
ligands = []
for fp in ref5['ligand_fp'].unique():
    sub = ref5[ref5['ligand_fp'] == fp].iloc[0]
    ligands.append({
        'fp': fp,
        'MolWt': sub['MolWt'],
        'HeavyAtomCount': sub['HeavyAtomCount'],
        'NumHeteroatoms': sub['NumHeteroatoms'],
        'NumRotatableBonds': sub['NumRotatableBonds'],
        'fr_ether': sub['fr_ether'],
        'fr_amide': sub['fr_amide']
    })

print(f"\nTwo ligands in ref=5:")
for i, lig in enumerate(ligands):
    ether_status = "(含醚)" if lig['fr_ether'] > 0 else "(无醚)"
    print(f"  {i+1}. {lig['fp']} {ether_status}:")
    print(f"      MW={lig['MolWt']:.3f}, HA={lig['HeavyAtomCount']}, Het={lig['NumHeteroatoms']}, rot={lig['NumRotatableBonds']}, fr_ether={lig['fr_ether']}, fr_amide={lig['fr_amide']}")

if len(ligands) == 2:
    # Identify which is ether vs no-ether
    ether_lig = [l for l in ligands if l['fr_ether'] > 0][0]
    noether_lig = [l for l in ligands if l['fr_ether'] == 0][0]
    
    print(f"\n--- Detailed Comparison ---")
    print(f"含醚配体:  MW={ether_lig['MolWt']:.3f}, HA={ether_lig['HeavyAtomCount']}, Het={ether_lig['NumHeteroatoms']}, rot={ether_lig['NumRotatableBonds']}")
    print(f"无醚配体:  MW={noether_lig['MolWt']:.3f}, HA={noether_lig['HeavyAtomCount']}, Het={noether_lig['NumHeteroatoms']}, rot={noether_lig['NumRotatableBonds']}")
    
    mw_diff = ether_lig['MolWt'] - noether_lig['MolWt']
    ha_diff = ether_lig['HeavyAtomCount'] - noether_lig['HeavyAtomCount']
    het_diff = ether_lig['NumHeteroatoms'] - noether_lig['NumHeteroatoms']
    rot_diff = ether_lig['NumRotatableBonds'] - noether_lig['NumRotatableBonds']
    
    print(f"\nDifferences (含醚 - 无醚):")
    print(f"  MW: +{mw_diff:.3f}")
    print(f"  HeavyAtomCount: +{ha_diff}")
    print(f"  NumHeteroatoms: +{het_diff}")
    print(f"  NumRotatableBonds: +{rot_diff}")
    
    # Chemical interpretation
    print(f"\n--- Chemical Interpretation ---")
    print(f"MW difference = +{mw_diff:.3f}")
    print(f"  Expected for -CH2-O- INSERTION: 12.011 (C) + 2*1.008 (H) + 15.999 (O) = 30.026")
    print(f"  Expected for -CH2- -> -O- REPLACEMENT: 15.999 (O) - (12.011+2*1.008) (CH2) = +1.972")
    print(f"  Observed: +{mw_diff:.3f}")
    
    match_insertion = abs(mw_diff - 30.026) < 0.5
    match_replacement = abs(mw_diff - 1.972) < 0.5
    
    if match_insertion:
        print(f"  -> ✅ MATCHES -CH2-O- INSERTION (+30.026)")
    elif match_replacement:
        print(f"  -> ❌ MATCHES -CH2- -> -O- REPLACEMENT (+1.972)")
    else:
        print(f"  -> ⚠️ NEITHER interpretation fits (diff too large)")
    
    # Check heteroatoms
    print(f"\nNumHeteroatoms diff: +{het_diff}")
    if het_diff == 1:
        print(f"  -> +1 heteroatom (O), consistent with insertion of -O- unit")
    
    # Check rotatable bonds
    print(f"\nNumRotatableBonds diff: +{rot_diff}")
    if rot_diff == 2:
        print(f"  -> +2 rotatable bonds, consistent with -CH2-O- insertion:")
        print(f"      -CH2- adds 1 rotatable bond (C-C)")
        print(f"      -O- in chain adds 1 rotatable bond (C-O)")
    
    # Summary
    print(f"\n" + "=" * 50)
    print(f"TASK C VERDICT: Structural Interpretation")
    print(f"=" * 50)
    if match_insertion and het_diff == 1 and rot_diff == 2:
        print(f"✅ Lead's interpretation is SUPPORTED:")
        print(f"   MW +30.026 ≈ -CH2-O- insertion")
        print(f"   Heavy atoms +2 (C + O)")
        print(f"   Heteroatoms +1 (O)")
        print(f"   Rotatable bonds +2 (C-C + C-O)")
    else:
        print(f"⚠️ Lead's interpretation is PARTIALLY SUPPORTED:")
        print(f"   Need to check individual mismatches")

