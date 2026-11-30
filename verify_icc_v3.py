import pandas as pd
import numpy as np
import hashlib

print("=" * 70)
print("TASK B: ICC 独立复算 (仅 AMIDE 配体)")
print("=" * 70)

# Load D16 to get fr_amide/fr_ether for each ligand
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

# Get ligand classification
ligand_info = df.groupby('ligand_fp').apply(
    lambda g: pd.Series({
        'fr_ether': g['fr_ether'].iloc[0],
        'fr_amide': g['fr_amide'].iloc[0],
        'class': 'AMIDE_WITH_ETHER' if g['fr_ether'].iloc[0] > 0 and g['fr_amide'].iloc[0] > 0 
                 else ('AMIDE_NO_ETHER' if g['fr_ether'].iloc[0] == 0 and g['fr_amide'].iloc[0] > 0 
                       else 'OTHER')
    })
).to_dict('index')

print(f"AMIDE_WITH_ETHER: {sum(1 for v in ligand_info.values() if v['class'] == 'AMIDE_WITH_ETHER')}")
print(f"AMIDE_NO_ETHER: {sum(1 for v in ligand_info.values() if v['class'] == 'AMIDE_NO_ETHER')}")

# Load PAIRS_REBUILT
pairs = pd.read_csv(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c211\PAIRS_REBUILT.csv")

# Add ligand classification
pairs['ligand_class'] = pairs['ligand_fp'].map(
    lambda fp: ligand_info.get(fp, {}).get('class', 'UNKNOWN')
)

# Filter for Nd/Dy and AMIDE classes
nd_dy = pairs[(pairs['metal_A'] == 'Nd') & (pairs['metal_B'] == 'Dy')]
nd_dy_amide = nd_dy[nd_dy['ligand_class'].isin(['AMIDE_WITH_ETHER', 'AMIDE_NO_ETHER'])]

print(f"\nNd/Dy AMIDE pairs: {len(nd_dy_amide)}")
print(f"  STRICT_SINGLE_PROXY: {len(nd_dy_amide[nd_dy_amide['pair_tier'] == 'STRICT_SINGLE_PROXY'])}")

# Filter for STRICT_SINGLE_PROXY
nd_dy_strict = nd_dy_amide[nd_dy_amide['pair_tier'] == 'STRICT_SINGLE_PROXY']
print(f"\nSTRICT_SINGLE_PROXY Nd/Dy AMIDE: {len(nd_dy_strict)}")
print(f"References: {len(nd_dy_strict['reference'].unique())}")

# Group by reference
ref_data = nd_dy_strict.groupby('reference')['log_alpha_A_over_B'].apply(list).to_dict()

print(f"\nSources with data: {len(ref_data)}")

# Calculate ICC
n_per_group = [len(v) for v in ref_data.values()]
k = len(ref_data)
N = sum(n_per_group)

print(f"n per group: {n_per_group}")
print(f"k: {k}, N: {N}")

# Overall mean
overall_mean = nd_dy_strict['log_alpha_A_over_B'].mean()

# SS_between
ss_between = 0
for ref, values in ref_data.items():
    ni = len(values)
    group_mean = np.mean(values)
    ss_between += ni * (group_mean - overall_mean)**2
df_between = k - 1
ms_between = ss_between / df_between

# SS_within
ss_within = 0
for ref, values in ref_data.items():
    group_mean = np.mean(values)
    for v in values:
        ss_within += (v - group_mean)**2
df_within = N - k
ms_within = ss_within / df_within

# n0
sum_ni_sq = sum([n**2 for n in n_per_group])
n0 = (N**2 - sum_ni_sq) / ((k-1) * N) if k > 1 else N

# Variance components
var_between = (ms_between - ms_within) / n0
var_within = ms_within

# ICC
icc = var_between / (var_between + var_within) if (var_between + var_within) > 0 else 0

print(f"\n--- Results ---")
print(f"MS_between: {ms_between:.6f}")
print(f"MS_within: {ms_within:.6f}")
print(f"n0: {n0:.6f}")
print(f"var_between: {var_between:.6f}")
print(f"var_within: {var_within:.6f}")
print(f"ICC: {icc:.6f}")

# Compare with JSON
json_icc = 0.783241
print(f"\nJSON ICC: {json_icc:.6f}")
print(f"Difference: {abs(icc - json_icc):.6f}")
print(f"Match: {abs(icc - json_icc) < 0.05}")

# Reconstruction
sample_var = nd_dy_strict['log_alpha_A_over_B'].var(ddof=1)
recon = var_between + var_within
rel_error = abs(recon - sample_var) / sample_var if sample_var > 0 else 0
print(f"\nReconstruction error: {rel_error*100:.2f}%")

# Compare with JSON values
print(f"\n--- Comparison with JSON ---")
json_vals = {
    'ms_between': 1.822251,
    'ms_within': 0.154054,
    'n0': 2.996791,
    'var_between': 0.556661,
    'var_within': 0.154054,
    'icc': 0.783241
}
print(f"My MS_between: {ms_between:.6f} | JSON: {json_vals['ms_between']:.6f}")
print(f"My MS_within: {ms_within:.6f} | JSON: {json_vals['ms_within']:.6f}")
print(f"My n0: {n0:.6f} | JSON: {json_vals['n0']:.6f}")
print(f"My var_between: {var_between:.6f} | JSON: {json_vals['var_between']:.6f}")
print(f"My var_within: {var_within:.6f} | JSON: {json_vals['var_within']:.6f}")

# Try with exact JSON values
exp_var_b = (json_vals['ms_between'] - json_vals['ms_within']) / json_vals['n0']
exp_var_w = json_vals['ms_within']
exp_icc = exp_var_b / (exp_var_b + exp_var_w)
print(f"\nWith JSON inputs: ICC = {exp_icc:.6f}")
print(f"Matches JSON output: {abs(exp_icc - json_vals['icc']) < 0.0001}")
