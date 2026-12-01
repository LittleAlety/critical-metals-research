import pandas as pd
import numpy as np

print("=" * 70)
print("TASK B: ICC 独立复算")
print("=" * 70)

# Load LB_SOURCE_LEVEL.csv for source-level data
lb_data = pd.read_csv(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c217\LB_SOURCE_LEVEL.csv")

print(f"\nData loaded: {len(lb_data)} sources")
print(f"Columns: {list(lb_data.columns)}")

# Check the data
print(f"\n--- Sample data ---")
print(lb_data.head(3))

# Get the log_alpha values and group by reference
ref_data = lb_data.groupby('reference')['mean_log_alpha'].apply(list).to_dict()
print(f"\nReferences: {list(ref_data.keys())}")
print(f"Total sources: {len(ref_data)}")

# Calculate ICC using one-way random effects ANOVA
# ICC = (MS_between - MS_within) / (MS_between + (n0 - 1) * MS_within)
# where n0 = (1/(k-1)) * (N - sum(ni^2)/N)

# For non-balanced design
n_per_group = [len(v) for v in ref_data.values()]
k = len(ref_data)  # number of groups
N = sum(n_per_group)  # total observations

print(f"\n--- Sample sizes ---")
print(f"n per group: {n_per_group}")
print(f"k (groups): {k}")
print(f"N (total): {N}")

# Calculate n0 for non-balanced design
# n0 = (N^2 - sum(ni^2)) / ((k-1) * N)
sum_ni_sq = sum([n**2 for n in n_per_group])
n0 = (N**2 - sum_ni_sq) / ((k-1) * N) if k > 1 else N
print(f"sum(ni^2): {sum_ni_sq}")
print(f"n0 (effective sample size): {n0:.4f}")

# Calculate means
overall_mean = np.mean([v for lst in ref_data.values() for v in lst])
print(f"\nOverall mean log_alpha: {overall_mean:.6f}")

# Calculate MS_between (Mean Square Between)
ss_between = 0
for ref, values in ref_data.items():
    ni = len(values)
    group_mean = np.mean(values)
    ss_between += ni * (group_mean - overall_mean)**2
df_between = k - 1
ms_between = ss_between / df_between if df_between > 0 else 0

print(f"\n--- Between-group variance ---")
print(f"SS_between: {ss_between:.6f}")
print(f"df_between: {df_between}")
print(f"MS_between: {ms_between:.6f}")

# Calculate MS_within (Mean Square Within)
ss_within = 0
for ref, values in ref_data.items():
    group_mean = np.mean(values)
    for v in values:
        ss_within += (v - group_mean)**2
df_within = N - k
ms_within = ss_within / df_within if df_within > 0 else 0

print(f"\n--- Within-group variance ---")
print(f"SS_within: {ss_within:.6f}")
print(f"df_within: {df_within}")
print(f"MS_within: {ms_within:.6f}")

# Calculate variance components
# var_between = (MS_between - MS_within) / n0
# var_within = MS_within
var_between = (ms_between - ms_within) / n0
var_within = ms_within

print(f"\n--- Variance components ---")
print(f"var_between: {var_between:.6f}")
print(f"var_within: {var_within:.6f}")

# Calculate ICC
if var_between + var_within > 0:
    icc = var_between / (var_between + var_within)
else:
    icc = 0

print(f"\n--- ICC calculation ---")
print(f"ICC = var_between / (var_between + var_within)")
print(f"ICC = {var_between:.6f} / ({var_between:.6f} + {var_within:.6f})")
print(f"ICC = {icc:.6f}")

# Compare with LB_RESULT.json
json_icc = 0.7832405611964941
print(f"\n--- Comparison with LB_RESULT.json ---")
print(f"My ICC: {icc:.6f}")
print(f"JSON ICC: {json_icc:.6f}")
print(f"Difference: {abs(icc - json_icc):.6f}")

if abs(icc - json_icc) < 0.001:
    print("\n✅ ICC calculation MATCHES LB_RESULT.json")
else:
    print("\n❌ ICC calculation DOES NOT MATCH")
    print(f"Expected MS_between: 1.822251")
    print(f"Expected MS_within: 0.154054")
    print(f"Expected n0: 2.996791")
    
    # Try with the expected values
    exp_ms_b = 1.8222513552578832
    exp_ms_w = 0.15405425233720363
    exp_n0 = 2.996791443850267
    
    exp_var_b = (exp_ms_b - exp_ms_w) / exp_n0
    exp_var_w = exp_ms_w
    exp_icc = exp_var_b / (exp_var_b + exp_var_w)
    
    print(f"\nWith expected values:")
    print(f"var_between: {exp_var_b:.6f}")
    print(f"var_within: {exp_var_w:.6f}")
    print(f"ICC: {exp_icc:.6f}")
    print(f"Matches JSON: {abs(exp_icc - json_icc) < 0.0001}")

# Check the reconstruction
sample_var = np.var([v for lst in ref_data.values() for v in lst], ddof=1)
reconstruction = var_between + var_within
rel_error = abs(reconstruction - sample_var) / sample_var if sample_var > 0 else 0

print(f"\n--- Variance reconstruction check ---")
print(f"Sample variance: {sample_var:.6f}")
print(f"Reconstruction (var_b + var_w): {reconstruction:.6f}")
print(f"Relative error: {rel_error*100:.2f}%")

if rel_error < 0.10:
    print("✅ Assertion passes: relative error < 10%")
else:
    print("❌ Assertion fails: relative error >= 10%")

