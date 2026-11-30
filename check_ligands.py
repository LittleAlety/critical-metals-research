import pandas as pd

pairs = pd.read_csv(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c211\PAIRS_REBUILT.csv")

# Check the 2 specific ligands
lig1 = pairs[pairs['ligand_fp'] == 'ec1adc5f521d']
lig2 = pairs[pairs['ligand_fp'] == 'ed8887c3f199']

print("Ligand ec1adc5f521d (should be ether):")
print(f"  Total pairs: {len(lig1)}")
print(f"  References: {sorted(lig1['reference'].unique())}")
print(f"  fr_ether from C215: 1 (per user)")

print("\nLigand ed8887c3f199 (should be no-ether):")
print(f"  Total pairs: {len(lig2)}")
print(f"  References: {sorted(lig2['reference'].unique())}")
print(f"  fr_ether from C215: 0 (per user)")

# Check if both are in ref=5
lig1_ref5 = lig1[lig1['reference'] == 5]
lig2_ref5 = lig2[lig2['reference'] == 5]
print(f"\nIn ref=5:")
print(f"  ec1adc5f521d pairs: {len(lig1_ref5)}")
print(f"  ed8887c3f199 pairs: {len(lig2_ref5)}")

# The user said these are the 2 ligands in ref=5
# But my D16 check showed ref=5 has fr_ether=0
# This suggests the C215 v2 might have updated the fr_ether values
# or the ligand-to-fr_ether mapping changed

print("\n" + "="*50)
print("KEY QUESTION")
print("="*50)
print("Does ref=5 contain BOTH ligands?")
print(f"  ec1adc5f521d in ref=5: {len(lig1_ref5) > 0}")
print(f"  ed8887c3f199 in ref=5: {len(lig2_ref5) > 0}")
