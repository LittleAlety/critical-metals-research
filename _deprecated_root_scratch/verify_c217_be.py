import pandas as pd
import numpy as np
import hashlib

print("=" * 70)
print("TASK B: Verify 14 delta_m values")
print("=" * 70)

# Load D16 and compute ligand_fp
xlsx = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\datasets\raw\D16\au2c00122_si_002.xlsx"
df_train = pd.read_excel(xlsx, sheet_name='training set')
df_val = pd.read_excel(xlsx, sheet_name='validation set')
df = pd.concat([df_train, df_val], ignore_index=True)

def fp_hash(row):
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

df['ligand_fp'] = df.apply(fp_hash, axis=1)

# Filter ref=5
ref5 = df[df['reference'] == 5].copy()

# Get the two ligands
lig1_fp = 'ec1adc5f521d'  # ether
lig2_fp = 'ed8887c3f199'  # no-ether

lig1_data = ref5[ref5['ligand_fp'] == lig1_fp]
lig2_data = ref5[ref5['ligand_fp'] == lig2_fp]

print(f"\nLigand 1 (ether): {len(lig1_data)} rows")
print(f"Ligand 2 (no-ether): {len(lig2_data)} rows")

# Get logD per metal
metals = ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu']

print(f"\n--- Calculated delta_m (ether - noether) ---")
deltas = []
for metal in metals:
    # Find logD for this metal in each ligand
    # In D16, metal is identified by Atomic Number column
    # La=57, Ce=58, ..., Lu=71
    atomic_nums = {'La': 57, 'Ce': 58, 'Pr': 59, 'Nd': 60, 'Sm': 62, 
                   'Eu': 63, 'Gd': 64, 'Tb': 65, 'Dy': 66, 'Ho': 67, 
                   'Er': 68, 'Tm': 69, 'Yb': 70, 'Lu': 71}
    
    lig1_metal = lig1_data[lig1_data['Atomic Number_metal '] == atomic_nums[metal]]
    lig2_metal = lig2_data[lig2_data['Atomic Number_metal '] == atomic_nums[metal]]
    
    if len(lig1_metal) > 0 and len(lig2_metal) > 0:
        logd1 = lig1_metal['log_D'].median()
        logd2 = lig2_metal['log_D'].median()
        delta = logd1 - logd2
        deltas.append((metal, logd1, logd2, delta))
        print(f"{metal}: ether={logd1:.6f}, noether={logd2:.6f}, delta={delta:.6f}")

print(f"\nTotal metals with data: {len(deltas)}")

# Compare with Lead's reported values
print("\n--- Comparison with Lead's LA_DELTA_BY_METAL.csv ---")
lead_deltas = {
    'La': 2.669007, 'Ce': 2.60206, 'Pr': 2.653213, 'Nd': 2.945642,
    'Sm': 3.552842, 'Eu': 3.90309, 'Gd': 3.951695, 'Tb': 4.318759,
    'Dy': 4.730487, 'Ho': 4.948847, 'Er': 5.09691, 'Tm': 4.208276,
    'Yb': 5.342423, 'Lu': 5.720159
}

print(f"Metal | My delta | Lead's delta | Match?")
all_match = True
for metal, my_logd1, my_logd2, my_delta in deltas:
    lead_delta = lead_deltas.get(metal, None)
    if lead_delta:
        match = abs(my_delta - lead_delta) < 0.001
        status = "OK" if match else "MISMATCH"
        if not match:
            all_match = False
        print(f"{metal:4s} | {my_delta:8.4f} | {lead_delta:10.4f} | {status}")

print(f"\nAll deltas match Lead's values: {all_match}")

print("\n" + "=" * 70)
print("TASK E: Identify the 6 opposite-direction pairs")
print("=" * 70)

# Load LA_SINGLE_SOURCE.csv
la_ss = pd.read_csv(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c217\LA_SINGLE_SOURCE.csv")

# Find pairs where ether_more_negative == False
opposite = la_ss[la_ss['ether_more_negative'] == False]
print(f"\nPairs where ether is NOT more negative: {len(opposite)} pairs")
print(opposite[['metal_A', 'metal_B', 'delta_logalpha_ether_minus_noether']])

# Analyze patterns
print("\n--- Pattern analysis ---")
print("Atomic numbers: La=57, Ce=58, Pr=59, Nd=60, Sm=62, Eu=63, Gd=64, Tb=65, Dy=66, Ho=67, Er=68, Tm=69, Yb=70, Lu=71")
atomic_nums = {'La': 57, 'Ce': 58, 'Pr': 59, 'Nd': 60, 'Sm': 62, 'Eu': 63, 'Gd': 64, 'Tb': 65, 'Dy': 66, 'Ho': 67, 'Er': 68, 'Tm': 69, 'Yb': 70, 'Lu': 71}

for _, row in opposite.iterrows():
    a, b = row['metal_A'], row['metal_B']
    z_a, z_b = atomic_nums[a], atomic_nums[b]
    print(f"  {a}/{b}: Z={z_a}/{z_b}, delta_Z={abs(z_b-z_a)}, logalpha={row['delta_logalpha_ether_minus_noether']:.4f}")

