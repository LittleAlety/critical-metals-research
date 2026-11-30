import pandas as pd

xlsx = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\datasets\raw\D16\au2c00122_si_002.xlsx"
df_train = pd.read_excel(xlsx, sheet_name='training set')
df_val = pd.read_excel(xlsx, sheet_name='validation set')
df = pd.concat([df_train, df_val], ignore_index=True)

print("=" * 70)
print("Q3: H2 NOT_TESTABLE — is 8 classes insufficient?")
print("=" * 70)

# fr_ether distribution by ECFP-1 class
ecfp_fp = df.groupby('ECFP-1')['fr_ether'].first().sort_index()
print("\nfr_ether class distribution (by ECFP-1):")
for fp, fe in ecfp_fp.items():
    count = len(df[df['ECFP-1'] == fp])
    print(f"  ECFP-1={fp}: fr_ether={fe}, rows={count}")

# Summary
print("\n--- Summary ---")
print(f"Total classes: {len(ecfp_fp)}")
print(f"Classes with fr_ether=0: {(ecfp_fp==0).sum()}")
print(f"Classes with fr_ether=1: {(ecfp_fp==1).sum()}")
print(f"Classes with fr_ether>=2: {(ecfp_fp>=2).sum()}")
print(f"Total rows in fr_ether>=2 classes: {ecfp_fp[ecfp_fp>=2].index.map(lambda x: len(df[df['ECFP-1']==x])).sum()}")

# For H2 trend test, we need classes with fr_ether >= 2
# Check if they have enough pairs
pairs = pd.read_csv(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c211\PAIRS_REBUILT.csv")
high_ether_fps = ecfp_fp[ecfp_fp >= 2].index.tolist()
print(f"\n--- Pair coverage for high fr_ether classes ---")
for fp in high_ether_fps:
    fp_pairs = pairs[pairs['ligand_fp'] == str(fp)]
    print(f"ECFP-1={fp} (fr_ether>=2): {len(fp_pairs)} pairs")
