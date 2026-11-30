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
ref5 = df[df['reference'] == 5].copy()
print(f"\nRef 5 total rows: {len(ref5)}")

# Compute ligand_fp hash (same as C211)
ecfp_cols = [c for c in ref5.columns if c.startswith('ECFP-')]
print(f"ECFP columns: {len(ecfp_cols)}")

def compute_fp_hash(row):
    bits = "".join(str(int(float(row[c]))) for c in ecfp_cols)
    return hex(int(bits, 2))[2:].zfill(256)[:12]  # 12-char hex like C211

ref5['ligand_fp'] = ref5.apply(compute_fp_hash, axis=1)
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
    print(f"  {i+1}. {lig['fp']}: MW={lig['MolWt']:.3f}, HA={lig['HeavyAtomCount']}, Het={lig['NumHeteroatoms']}, rot={lig['NumRotatableBonds']}, fr_ether={lig['fr_ether']}, fr_amide={lig['fr_amide']}")

if len(ligands) == 2:
    mw_diff = ligands[0]['MolWt'] - ligands[1]['MolWt']
    ha_diff = ligands[0]['HeavyAtomCount'] - ligands[1]['HeavyAtomCount']
    het_diff = ligands[0]['NumHeteroatoms'] - ligands[1]['NumHeteroatoms']
    rot_diff = ligands[0]['NumRotatableBonds'] - ligands[1]['NumRotatableBonds']
    
    print(f"\nDifferences (Ligand 1 - Ligand 2):")
    print(f"  MW: {mw_diff:.3f}")
    print(f"  HeavyAtomCount: {ha_diff}")
    print(f"  NumHeteroatoms: {het_diff}")
    print(f"  NumRotatableBonds: {rot_diff}")
    
    # Chemical formulas
    print(f"\n--- Chemical Interpretation ---")
    print(f"MW diff = {mw_diff:.3f}")
    print(f"  -CH2-O- insertion: 12.011 + 2*1.008 + 15.999 = 30.026")
    print(f"  -CH2- -> -O- replacement: 15.999 - (12.011 + 2*1.008) = 15.999 - 14.027 = +1.972")
    print(f"  Observed: {mw_diff:.3f}")
    
    if abs(mw_diff - 30.026) < 0.1:
        print(f"  -> MATCHES -CH2-O- INSERTION (30.026)")
    elif abs(mw_diff - 1.972) < 0.1:
        print(f"  -> MATCHES -CH2- -> -O- REPLACEMENT (1.972)")
    else:
        print(f"  -> NEITHER interpretation fits perfectly")
    
    # Check heteroatoms
    print(f"\n  NumHeteroatoms diff: {het_diff}")
    if het_diff == 1:
        print(f"  -> +1 heteroatom (O), consistent with insertion of -O-")
    
    # Check rotatable bonds
    print(f"\n  NumRotatableBonds diff: {rot_diff}")
    if rot_diff == 2:
        print(f"  -> +2 rotatable bonds, consistent with -CH2-O- insertion (adds 2 bonds: C-O and C-C)")

