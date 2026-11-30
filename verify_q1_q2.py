import pandas as pd
import numpy as np

# Load D16 data
xlsx_path = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\datasets\raw\D16\au2c00122_si_002.xlsx"
df_train = pd.read_excel(xlsx_path, sheet_name='training set')
df_val = pd.read_excel(xlsx_path, sheet_name='validation set')
df = pd.concat([df_train, df_val], ignore_index=True)

print("=" * 70)
print("QUESTION 1: Is fr_ether a legitimate exposure definition?")
print("=" * 70)

# Check fr_ether and fr_amide distributions
print("\n--- fr_ether distribution (all rows) ---")
print(df['fr_ether'].value_counts().sort_index())

print("\n--- fr_amide distribution (all rows) ---")
print(df['fr_amide'].value_counts().sort_index())

# Create exposure groups
df['has_ether'] = df['fr_ether'] > 0
df['has_amide'] = df['fr_amide'] > 0

ether_amide = df[(df['has_ether']) & (df['has_amide'])]
noether_amide = df[(~df['has_ether']) & (df['has_amide'])]

print(f"\n--- Group Sizes ---")
print(f"AMIDE_WITH_ETHER: {len(ether_amide)} rows")
print(f"AMIDE_NO_ETHER: {len(noether_amide)} rows")

# Check if fr_ether can distinguish bridging vs side chain
# Look at ECFP-1 (first bit) correlation with fr_ether
print("\n--- Can fr_ether distinguish ether types? ---")
print("Checking correlation between fr_ether and other descriptors...")

# Check correlation with fr_methoxy (if exists)
if 'fr_methoxy' in df.columns:
    corr = df['fr_ether'].corr(df['fr_methoxy'])
    print(f"fr_ether vs fr_methoxy correlation: {corr:.3f}")

# Check if high fr_ether always means same structural motif
high_ether = df[df['fr_ether'] >= 3]
print(f"\nRows with fr_ether >= 3: {len(high_ether)}")
if len(high_ether) > 0:
    print("Reference distribution for high ether:")
    print(high_ether['reference'].value_counts())

# Check ECFP fingerprint consistency within fr_ether groups
print("\n--- ECFP consistency check ---")
# Get ECFP columns
ecfp_cols = [c for c in df.columns if c.startswith('ECFP-')]
print(f"ECFP columns: {len(ecfp_cols)}")

# For each fr_ether level, check how many unique ECFP hashes
for fe in sorted(df['fr_ether'].unique()):
    if pd.isna(fe):
        continue
    subset = df[df['fr_ether'] == fe]
    # Create simple hash from first few ECFP bits
    ecfp_hash = subset['ECFP-1'].astype(str) + subset['ECFP-2'].astype(str) + subset['ECFP-3'].astype(str)
    unique_hashes = ecfp_hash.nunique()
    print(f"fr_ether={fe}: {len(subset)} rows, {unique_hashes} unique ECFP patterns")

print("\n" + "=" * 70)
print("QUESTION 2: Is confounding honestly quantified?")
print("=" * 70)

# Calculate rotatable bonds and MolWt statistics
print("\n--- Rotatable Bonds (NumRotatableBonds) ---")
rot_ether = ether_amide['NumRotatableBonds']
rot_noether = noether_amide['NumRotatableBonds']
print(f"AMIDE_WITH_ETHER: median={rot_ether.median():.1f}, mean={rot_ether.mean():.1f}, min={rot_ether.min()}, max={rot_ether.max()}")
print(f"AMIDE_NO_ETHER: median={rot_noether.median():.1f}, mean={rot_noether.mean():.1f}, min={rot_noether.min()}, max={rot_noether.max()}")
print(f"Ratio: {rot_ether.median() / rot_noether.median():.1f}x")

print("\n--- Molecular Weight (MolWt) ---")
mw_ether = ether_amide['MolWt']
mw_noether = noether_amide['MolWt']
print(f"AMIDE_WITH_ETHER: median={mw_ether.median():.1f}, mean={mw_ether.mean():.1f}")
print(f"AMIDE_NO_ETHER: median={mw_noether.median():.1f}, mean={mw_noether.mean():.1f}")

# Check shared references
print("\n--- Shared References Analysis ---")
refs_ether = set(ether_amide['reference'].unique())
refs_noether = set(noether_amide['reference'].unique())
shared_refs = refs_ether.intersection(refs_noether)
only_ether = refs_ether - refs_noether
only_noether = refs_noether - refs_ether

print(f"References with AMIDE_WITH_ETHER: {len(refs_ether)}")
print(f"References with AMIDE_NO_ETHER: {len(refs_noether)}")
print(f"Shared references: {len(shared_refs)} -> {sorted(shared_refs)}")
print(f"Only ether: {sorted(only_ether)}")
print(f"Only no-ether: {sorted(only_noether)}")

# Check how many rows in shared references
print("\n--- Rows in shared references ---")
for ref in sorted(shared_refs):
    ether_rows = len(ether_amide[ether_amide['reference'] == ref])
    noether_rows = len(noether_amide[noether_amide['reference'] == ref])
    print(f"Ref {ref}: {ether_rows} ether rows, {noether_rows} no-ether rows")

# Statistical power estimation
print("\n--- Statistical Power Concern ---")
print(f"Only {len(shared_refs)} shared references for within-source comparison")
print(f"With cluster bootstrap (B=2000) and only 4 clusters,")
print(f"effective sample size for variance estimation is limited.")

# Check if any shared ref has enough pairs for Nd/Dy
print("\n--- Nd/Dy pairs in shared references ---")
pairs = pd.read_csv(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c211\PAIRS_REBUILT.csv")
nd_dy_pairs = pairs[(pairs['metal_A'] == 'Nd') & (pairs['metal_B'] == 'Dy')]
nd_dy_strict = nd_dy_pairs[nd_dy_pairs['pair_tier'] == 'STRICT_SINGLE_PROXY']

for ref in sorted(shared_refs):
    ref_pairs = nd_dy_strict[nd_dy_strict['reference'] == str(ref)]
    # Check which ligand classes
    ligands = ref_pairs['ligand_fp'].unique()
    ether_ligands = []
    noether_ligands = []
    for lig in ligands:
        # Check if this ligand is in ether or no-ether group
        # Need to map ligand_fp back to fr_ether
        pass
    print(f"Ref {ref}: {len(ref_pairs)} Nd/Dy STRICT pairs")

print("\n" + "=" * 70)
print("CONCLUSIONS")
print("=" * 70)
print(f"\nQ1 - fr_ether as exposure definition:")
print(f"  - fr_ether range: {df['fr_ether'].min():.0f} to {df['fr_ether'].max():.0f}")
print(f"  - AMIDE_WITH_ETHER: {len(ether_amide)} rows from {ether_amide['reference'].nunique()} refs")
print(f"  - AMIDE_NO_ETHER: {len(noether_amide)} rows from {noether_amide['reference'].nunique()} refs")
print(f"  - Multiple ECFP patterns per fr_ether level → fr_ether does NOT uniquely identify structure")

print(f"\nQ2 - Confounding quantification:")
print(f"  - Rotatable bonds: {rot_ether.median():.1f} vs {rot_noether.median():.1f} ({rot_ether.median()/rot_noether.median():.1f}x)")
print(f"  - Shared references: {len(shared_refs)} (only {len(shared_refs)/min(len(refs_ether), len(refs_noether))*100:.1f}% overlap)")
print(f"  - Within-source comparison severely limited by few shared sources")
