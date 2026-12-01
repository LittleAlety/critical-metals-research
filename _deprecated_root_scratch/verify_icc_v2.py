import pandas as pd
import numpy as np

print("=" * 70)
print("TASK B: ICC 独立复算 (使用 pair-level 数据)")
print("=" * 70)

# Load PAIRS_REBUILT
pairs = pd.read_csv(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c211\PAIRS_REBUILT.csv")

# Filter for Nd/Dy and AMIDE classes
nd_dy = pairs[(pairs['metal_A'] == 'Nd') & (pairs['metal_B'] == 'Dy')]
print(f"\nTotal Nd/Dy pairs: {len(nd_dy)}")

# Get ligand info from C215 scripts or compute
# For now, use the known ligands from L-A
# We need to identify which pairs are AMIDE_WITH_ETHER and AMIDE_NO_ETHER

# First, let's get all unique ligand_fp
print(f"Unique ligand_fp in Nd/Dy: {nd_dy['ligand_fp'].nunique()}")

# We know from L-A that ec1adc5f521d is ether and ed8887c3f199 is no-ether
# But for L-B/L-C we need to use fr_ether/fr_amide from the ligand registry

# For now, let's check what references have Nd/Dy pairs
print(f"\nReferences with Nd/Dy: {sorted(nd_dy['reference'].unique())}")
print(f"Total references: {nd_dy['reference'].nunique()}")

# Filter for STRICT_SINGLE_PROXY
nd_dy_strict = nd_dy[nd_dy['pair_tier'] == 'STRICT_SINGLE_PROXY']
print(f"\nSTRICT_SINGLE_PROXY Nd/Dy: {len(nd_dy_strict)}")
print(f"References: {sorted(nd_dy_strict['reference'].unique())}")

# Get the two specific ligands from L-A
ether_ligand = 'ec1adc5f521d'
noether_ligand = 'ed8887c3f199'

# For L-B, we need to compute source-level log_alpha
# This means for each reference, compute mean log_alpha across all pairs
ref_log_alpha = nd_dy_strict.groupby('reference')['log_alpha_A_over_B'].mean()
print(f"\nSource-level mean log_alpha (from {len(ref_log_alpha)} refs):")
for ref, val in ref_log_alpha.items():
    print(f"  ref={ref}: {val:.4f}")

# Calculate ICC using pair-level data
print("\n" + "=" * 70)
print("ICC from pair-level data")
print("=" * 70)

# For each reference, get all log_alpha values
ref_data = nd_dy_strict.groupby('reference')['log_alpha_A_over_B'].apply(list).to_dict()

print(f"\nReferences with data: {len(ref_data)}")
print(f"Pairs per reference: {[len(v) for v in ref_data.values()]}")

# Calculate ICC using one-way random effects ANOVA
# ICC = (MS_between - MS_within) / (MS_between + (n0 - 1) * MS_within)

n_per_group = [len(v) for v in ref_data.values()]
k = len(ref_data)
N = sum(n_per_group)

print(f"\nSample sizes:")
print(f"n per group: {n_per_group}")
print(f"k: {k}, N: {N}")

# Overall mean
overall_mean = nd_dy_strict['log_alpha_A_over_B'].mean()
print(f"Overall mean: {overall_mean:.6f}")

# SS_between
ss_between = 0
for ref, values in ref_data.items():
    ni = len(values)
    group_mean = np.mean(values)
    ss_between += ni * (group_mean - overall_mean)**2
df_between = k - 1
ms_between = ss_between / df_between

print(f"\nSS_between: {ss_between:.6f}")
print(f"MS_between: {ms_between:.6f}")

# SS_within
ss_within = 0
for ref, values in ref_data.items():
    group_mean = np.mean(values)
    for v in values:
        ss_within += (v - group_mean)**2
df_within = N - k
ms_within = ss_within / df_within if df_within > 0 else 0

print(f"SS_within: {ss_within:.6f}")
print(f"MS_within: {ms_within:.6f}")

# n0 for non-balanced design
sum_ni_sq = sum([n**2 for n in n_per_group])
n0 = (N**2 - sum_ni_sq) / ((k-1) * N) if k > 1 else N
print(f"\nn0 (effective sample size): {n0:.4f}")

# Variance components
var_between = (ms_between - ms_within) / n0
var_within = ms_within

print(f"\nvar_between: {var_between:.6f}")
print(f"var_within: {var_within:.6f}")

# ICC
icc = var_between / (var_between + var_within) if (var_between + var_within) > 0 else 0
print(f"\nICC = {icc:.6f}")

# Reconstruction check
sample_var = nd_dy_strict['log_alpha_A_over_B'].var(ddof=1)
recon = var_between + var_within
rel_error = abs(recon - sample_var) / sample_var if sample_var > 0 else 0

print(f"\nSample variance: {sample_var:.6f}")
print(f"Reconstruction: {recon:.6f}")
print(f"Relative error: {rel_error*100:.2f}%")

# Compare with JSON
json_icc = 0.7832405611964941
print(f"\nMy ICC: {icc:.6f}")
print(f"JSON ICC: {json_icc:.6f}")
print(f"Match: {abs(icc - json_icc) < 0.001}")
