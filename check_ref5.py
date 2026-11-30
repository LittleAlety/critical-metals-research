import pandas as pd

# Load pairs and check structure
pairs = pd.read_csv(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c211\PAIRS_REBUILT.csv")

print("PAIRS columns:", list(pairs.columns))
print("\nReference column type:", pairs['reference'].dtype)
print("Reference values sample:", pairs['reference'].unique()[:10])

# Check ref=5
print("\n" + "="*50)
print("Checking ref=5")
print("="*50)

# Try both '5' and 5
ref5_str = pairs[pairs['reference'] == '5']
ref5_int = pairs[pairs['reference'] == 5]
print(f"Reference as string '5': {len(ref5_str)} pairs")
print(f"Reference as int 5: {len(ref5_int)} pairs")

if len(ref5_str) > 0:
    print("\nRef 5 pairs (string):")
    print(ref5_str[['pair_id', 'metal_A', 'metal_B', 'ligand_fp', 'pair_tier']].head(20))
    
if len(ref5_int) > 0:
    print("\nRef 5 pairs (int):")
    print(ref5_int[['pair_id', 'metal_A', 'metal_B', 'ligand_fp', 'pair_tier']].head(20))

# Check unique references with pairs
print("\n" + "="*50)
print("Unique references with pairs:")
print(pairs['reference'].value_counts().sort_index().head(10))
