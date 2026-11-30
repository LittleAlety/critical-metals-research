import pandas as pd
import hashlib

# Load D16
xlsx = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\datasets\raw\D16\au2c00122_si_002.xlsx"
df_train = pd.read_excel(xlsx, sheet_name='training set')
df_val = pd.read_excel(xlsx, sheet_name='validation set')
df = pd.concat([df_train, df_val], ignore_index=True)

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

print("=" * 70)
print("LIGAND IDENTIFICATION")
print("=" * 70)

for fp in ref5['ligand_fp'].unique():
    sub = ref5[ref5['ligand_fp'] == fp].iloc[0]
    print(f"\nLigand {fp}:")
    print(f"  fr_ether: {sub['fr_ether']}")
    print(f"  fr_amide: {sub['fr_amide']}")
    print(f"  MolWt: {sub['MolWt']}")
    print(f"  NumRotatableBonds: {sub['NumRotatableBonds']}")
    print(f"  log_D sample (La): {ref5[(ref5['ligand_fp']==fp) & (ref5['Atomic Number_metal ']==57)]['log_D'].iloc[0]}")

print("\n" + "=" * 70)
print("CORRECT LIGAND MAPPING")
print("=" * 70)
print("""
From the data:
- Ligand with fr_ether=1 is ec1adc5f521d (MW=312.369, rot=6)
- Ligand with fr_ether=0 is ed8887c3f199 (MW=282.343, rot=4)

Lead's LA_DELTA_BY_METAL.csv shows:
- ether logD values are POSITIVE (e.g., La: 0.845)
- noether logD values are NEGATIVE (e.g., La: -1.824)
- delta = ether - noether = POSITIVE

This means:
- ec1adc5f521d (fr_ether=1) has HIGHER logD (ether)
- ed8887c3f199 (fr_ether=0) has LOWER logD (noether)

So the assignment is:
- ec1adc5f521d = "ether" ligand (positive logD values)
- ed8887c3f199 = "noether" ligand (negative logD values)

But wait, logD is log10(D), so:
- positive logD means D > 1 (favors organic phase)
- negative logD means D < 1 (favors aqueous phase)

The "ether" ligand (fr_ether=1) has D >> 1
The "noether" ligand (fr_ether=0) has D << 1

This is the expected pattern if "ether" is more extracting.
""")

# Check log_D by ligand
print("\n" + "=" * 70)
print("LOG_D BY LIGAND (for La)")
print("=" * 70)

for fp in ref5['ligand_fp'].unique():
    sub = ref5[(ref5['ligand_fp'] == fp) & (ref5['Atomic Number_metal '] == 57)]
    fe = sub['fr_ether'].iloc[0]
    logd = sub['log_D'].iloc[0]
    print(f"{fp} (fr_ether={fe}): logD(La) = {logd:.6f}")
