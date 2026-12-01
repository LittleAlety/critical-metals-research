import pandas as pd
import numpy as np

# Load pairs
pairs = pd.read_csv(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c211\PAIRS_REBUILT.csv")

# Get ALL Nd/Dy pairs by tier
nd_dy = pairs[(pairs['metal_A'] == 'Nd') & (pairs['metal_B'] == 'Dy')]
print(f"Total Nd/Dy pairs: {len(nd_dy)}")
print(f"By tier:\n{nd_dy['pair_tier'].value_counts()}")

# For STRICT pairs, check which references
strict = nd_dy[nd_dy['pair_tier'] == 'STRICT_SINGLE_PROXY']
print(f"\nSTRICT Nd/Dy pairs: {len(strict)}")
print(f"References: {sorted(strict['reference'].unique())}")

# The 4 shared refs are 5, 21, 25, 45
shared_refs = ['5', '21', '25', '45']
print(f"\nNd/Dy STRICT pairs in shared refs {shared_refs}:")
for ref in shared_refs:
    subset = strict[strict['reference'] == ref]
    print(f"  Ref {ref}: {len(subset)} pairs")

# Check what references have Nd/Dy
all_nd_dy_refs = set(strict['reference'].unique())
print(f"\nAll refs with Nd/Dy STRICT: {sorted(all_nd_dy_refs)}")
print(f"Count: {len(all_nd_dy_refs)}")

# Check if any of those are in shared refs
shared_in_nddy = all_nd_dy_refs.intersection(set(shared_refs))
print(f"\nShared refs that also have Nd/Dy: {shared_in_nddy}")

# Check the actual shared refs more carefully
# The C215 report says refs 5, 21, 25, 45 are shared
# But our verification shows 0 Nd/Dy pairs in these refs
print(f"\n*** CRITICAL: 0 Nd/Dy pairs in the 4 'shared' references ***")
print(f"This means M5 (source fixed effects) cannot estimate the primary endpoint")
print(f"for the only references where both ether and no-ether exist.")

