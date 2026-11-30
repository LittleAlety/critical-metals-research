import pandas as pd
import numpy as np

# Load D16 data
xlsx_path = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\datasets\raw\D16\au2c00122_si_002.xlsx"
df_train = pd.read_excel(xlsx_path, sheet_name='training set')
df_val = pd.read_excel(xlsx_path, sheet_name='validation set')
df = pd.concat([df_train, df_val], ignore_index=True)

print("=" * 70)
print("DEEP DIVE: Can fr_ether distinguish structural motifs?")
print("=" * 70)

# Check available ether-related descriptors
ether_descs = [c for c in df.columns if 'ether' in c.lower() or 'fr_' in c.lower() and 'O' in c]
print(f"\nEther-related columns: {ether_descs}")

# Check fr_ether vs other fragment descriptors
print("\n--- fr_ether correlation matrix ---")
fr_cols = [c for c in df.columns if c.startswith('fr_')]
fr_corr = df[fr_cols].corr()['fr_ether'].sort_values(ascending=False)
print("Top correlations with fr_ether:")
print(fr_corr.head(10))

# Check if fr_ether correlates with rotatable bonds
print(f"\nfr_ether vs NumRotatableBonds correlation: {df['fr_ether'].corr(df['NumRotatableBonds']):.3f}")
print(f"fr_ether vs MolWt correlation: {df['fr_ether'].corr(df['MolWt']):.3f}")

# Check ECFP patterns for fr_ether=0 vs fr_ether=1
print("\n--- ECFP fingerprint consistency ---")
# Get all ECFP columns
ecfp_cols = [c for c in df.columns if c.startswith('ECFP-')]
print(f"Total ECFP bits: {len(ecfp_cols)}")

# For fr_ether=0 group, check how many unique ECFP patterns
fe0 = df[df['fr_ether'] == 0]
fe1 = df[df['fr_ether'] > 0]

# Create hash from first 20 ECFP bits
def ecfp_hash(df_subset, n_bits=20):
    cols = ecfp_cols[:n_bits]
    return df_subset[cols].apply(lambda row: ''.join(row.astype(str)), axis=1)

hash0 = ecfp_hash(fe0).nunique()
hash1 = ecfp_hash(fe1).nunique()
print(f"fr_ether=0: {len(fe0)} rows, {hash0} unique ECFP-1..20 patterns")
print(f"fr_ether>0: {len(fe1)} rows, {hash1} unique ECFP-1..20 patterns")

# Check if any single ECFP class spans both ether groups
print("\n--- ECFP class cross-contamination ---")
ecfp_hashes = df.groupby('ECFP-1').apply(
    lambda g: pd.Series({
        'n_rows': len(g),
        'has_ether': (g['fr_ether'] > 0).any(),
        'has_no_ether': (g['fr_ether'] == 0).any(),
        'n_refs': g['reference'].nunique()
    })
)
cross_contam = ecfp_hashes[(ecfp_hashes['has_ether']) & (ecfp_hashes['has_no_ether'])]
print(f"ECFP classes with BOTH ether and no-ether rows: {len(cross_contam)}")
print(cross_contam.head(10))

print("\n" + "=" * 70)
print("KEY FINDING")
print("=" * 70)
print(f"fr_ether is a COUNT descriptor (0-6 ether atoms), not a binary structural flag")
print(f"It correlates with rotatable bonds: {df['fr_ether'].corr(df['NumRotatableBonds']):.3f}")
print(f"This means fr_ether captures molecular flexibility, not just ether presence")
print(f"Any 'ether effect' estimate will be confounded with flexibility")
