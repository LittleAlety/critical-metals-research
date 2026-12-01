import pandas as pd
import numpy as np

# Load pairs
pairs = pd.read_csv(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c211\PAIRS_REBUILT.csv")

# Get Nd/Dy pairs
nd_dy = pairs[(pairs['metal_A'] == 'Nd') & (pairs['metal_B'] == 'Dy')]
print(f"Total Nd/Dy pairs: {len(nd_dy)}")
print(f"By tier:\n{nd_dy['pair_tier'].value_counts()}")

# Check which references have Nd/Dy
print(f"\nReferences with Nd/Dy: {sorted(nd_dy['reference'].unique())}")
print(f"Total references with Nd/Dy: {nd_dy['reference'].nunique()}")

# Check shared references with ether groups
shared_refs = [5, 21, 25, 45]
for ref in shared_refs:
    ref_pairs = nd_dy[nd_dy['reference'] == str(ref)]
    print(f"Ref {ref}: {len(ref_pairs)} Nd/Dy pairs")

# Check direction by reference for STRICT pairs
strict_nd_dy = nd_dy[nd_dy['pair_tier'] == 'STRICT_SINGLE_PROXY']
print(f"\nSTRICT_SINGLE_PROXY Nd/Dy: {len(strict_nd_dy)} pairs")
print(f"References: {sorted(strict_nd_dy['reference'].unique())}")
print(f"Unique refs: {strict_nd_dy['reference'].nunique()}")

# Check direction sign distribution
strict_nd_dy['direction_sign'] = np.sign(strict_nd_dy['log_alpha_A_over_B'])
sign_by_ref = strict_nd_dy.groupby('reference')['direction_sign'].first()
print(f"\nDirection by reference (first pair per ref):")
for ref, sign in sign_by_ref.items():
    direction = "Nd>Dy (negative)" if sign < 0 else "Nd<Dy (positive)"
    print(f"  Ref {ref}: {direction} (sign={sign:.0f})")

# Check if any shared ref has both ether and no-ether Nd/Dy pairs
print(f"\n--- Ether/no-ether split for Nd/Dy in shared refs ---")
for ref in shared_refs:
    ref_pairs = strict_nd_dy[strict_nd_dy['reference'] == str(ref)]
    if len(ref_pairs) == 0:
        print(f"Ref {ref}: 0 Nd/Dy pairs")
        continue
    
    # Check ligand types
    for _, p in ref_pairs.iterrows():
        ligand_fp = p['ligand_fp']
        # We can't easily map back, but we can note the pair exists
        print(f"  Ref {ref}: pair {p['pair_id']}, log_alpha={p['log_alpha_A_over_B']:.4f}, ligand_fp={ligand_fp}")

