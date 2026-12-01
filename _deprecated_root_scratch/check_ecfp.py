import pandas as pd

# Load pairs
pairs = pd.read_csv(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c211\PAIRS_REBUILT.csv")

print("PAIRS ligand_fp sample:")
print(pairs['ligand_fp'].unique()[:10])
print(f"Total unique: {pairs['ligand_fp'].nunique()}")

# Load D16
df_train = pd.read_excel(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\datasets\raw\D16\au2c00122_si_002.xlsx", sheet_name='training set')
df_val = pd.read_excel(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\datasets\raw\D16\au2c00122_si_002.xlsx", sheet_name='validation set')
df = pd.concat([df_train, df_val], ignore_index=True)

print("\nD16 columns related to ECFP:")
print([c for c in df.columns if 'ECFP' in c][:10])
print(f"ECFP-1 unique: {df['ECFP-1'].nunique()}")

# Check fr_ether distribution
print("\nfr_ether distribution in D16:")
print(df['fr_ether'].value_counts().sort_index())

# Check by reference 5
ref5 = df[df['reference'] == 5]
print(f"\nRef 5 fr_ether: {ref5['fr_ether'].iloc[0] if len(ref5) > 0 else 'N/A'}")
print(f"Ref 5 unique rows: {len(ref5)}")

# The issue is that ECFP-1=0 means ECFP-1 bit is 0
# But ligand_fp in PAIRS is a hash of all 2048 bits
# Let me check if there are multiple ECFP-1 values
print(f"\nRef 5 unique ECFP-1: {ref5['ECFP-1'].unique()}")
