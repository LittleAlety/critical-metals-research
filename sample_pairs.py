import pandas as pd
import numpy as np

pairs = pd.read_csv(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c211\PAIRS_REBUILT.csv")

# Sample 5 pairs (stratified by tier)
np.random.seed(123)
tiers = pairs['pair_tier'].unique()
sampled = []
for tier in tiers:
    tier_df = pairs[pairs['pair_tier'] == tier]
    n = min(2, len(tier_df))
    sampled.append(tier_df.sample(n=n, random_state=123))
    
sample_pairs = pd.concat(sampled).sample(5, random_state=456).reset_index(drop=True)

print("=== 5 Sampled Pairs ===")
for i, row in sample_pairs.iterrows():
    print(f"\nPair {i+1}: {row['pair_id']}")
    print(f"  Tier: {row['pair_tier']}")
    print(f"  Direction: {row['direction']} (metal_A={row['metal_A']}, metal_B={row['metal_B']})")
    print(f"  logD_A: {row['logD_A']:.6f}, logD_B: {row['logD_B']:.6f}")
    print(f"  log_alpha_A_over_B: {row['log_alpha_A_over_B']:.6f}")
    print(f"  abs_log_alpha: {row['abs_log_alpha']:.6f}")
    print(f"  phase_ratio_O_A: {row['phase_ratio_O_A']} (should be empty per C210 fix)")
    print(f"  solvent_a_ratio: {row['solvent_a_ratio']}, solvent_b_ratio: {row['solvent_b_ratio']}")
    print(f"  solvent_a_name: {row['solvent_a_name']}, solvent_b_name: {row['solvent_b_name']}")
    print(f"  ln_conc_mM: {row['ln_conc_mM']}, aicd_dipole: {row['aicd_dipole']}")
    print(f"  measurement_id_A: {row['measurement_id_A']}, measurement_id_B: {row['measurement_id_B']}")
    print(f"  n_rows_A: {row['n_rows_A']}, n_rows_B: {row['n_rows_B']}")
    print(f"  reference: {row['reference']}, condition_id: {row['condition_id']}")
    
    # Verify log_alpha calculation
    expected_alpha = row['logD_A'] - row['logD_B']
    actual_alpha = row['log_alpha_A_over_B']
    match = abs(expected_alpha - actual_alpha) < 0.0001
    print(f"  log_alpha verification: expected={expected_alpha:.6f}, actual={actual_alpha:.6f}, match={match}")
    
    # Verify metal order (should be atomic number ascending)
    # Check direction field format
    direction = row['direction']
    parts = direction.split('/')
    if len(parts) == 2:
        print(f"  Direction format: '{direction}' (A={parts[0]}, B={parts[1]})")
    else:
        print(f"  Direction format UNEXPECTED: '{direction}'")
