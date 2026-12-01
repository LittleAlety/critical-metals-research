import pandas as pd

# 1. Verify C210 R-01 fix: phase_ratio_O_A should be empty
pairs = pd.read_csv(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c211\PAIRS_REBUILT.csv")
non_empty_o_a = pairs['phase_ratio_O_A'].notna().sum()
print(f"R-01 check: phase_ratio_O_A non-empty count = {non_empty_o_a} (should be 0)")

# 2. Verify C210 R-04 fix: ECFP should use range(0,2048)
# Check that ECFP-1 is included in the fingerprint
# We can check by seeing if ligand_fp has the right length
pairs['fp_len'] = pairs['ligand_fp'].str.len()
print(f"\nR-04 check: ligand_fp length distribution:")
print(pairs['fp_len'].value_counts().sort_index())

# 3. Check for C4 constraint violations in LIGAND_IDENTITY_REGISTRY
registry = pd.read_csv(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c214\LIGAND_IDENTITY_REGISTRY.csv")
print(f"\nC4 constraint check (PROPRIETARY_BLEND/ISOMER_MIXTURE must have no SMILES):")
for status in ['PROPRIETARY_BLEND', 'ISOMER_MIXTURE']:
    subset = registry[registry['composition_status'] == status]
    for _, row in subset.iterrows():
        has_smiles = (pd.notna(row['canonical_smiles']) and str(row['canonical_smiles']).strip() != '') or \
                     (pd.notna(row['isomeric_smiles']) and str(row['isomeric_smiles']).strip() != '')
        print(f"  {row['ligand_id']} ({status}): SMILES={has_smiles}")

# 4. Check for new issues
# Check if any pair has phase_ratio_O_A filled in (shouldn't)
print(f"\nNew issue check 1: Any pairs with non-empty phase_ratio_O_A? {non_empty_o_a > 0}")

# Check if any ligand has both composition_status=UNKNOWN and SMILES filled
unknown_with_smiles = registry[(registry['composition_status'] == 'UNKNOWN') & 
                               ((registry['canonical_smiles'].notna()) | (registry['isomeric_smiles'].notna()))]
print(f"New issue check 2: UNKNOWN ligands with SMILES: {len(unknown_with_smiles)}")
for _, row in unknown_with_smiles.iterrows():
    print(f"  {row['ligand_id']}")

# Check if any SINGLE_COMPOUND lacks SMILES
single_no_smiles = registry[(registry['composition_status'] == 'SINGLE_COMPOUND') & 
                            ((registry['canonical_smiles'].isna()) | (registry['canonical_smiles'] == ''))]
print(f"New issue check 3: SINGLE_COMPOUND without SMILES: {len(single_no_smiles)}")
for _, row in single_no_smiles.iterrows():
    print(f"  {row['ligand_id']}")

# Check METADATA_MATCHED pairs - are they properly documented?
meta_matched = pairs[pairs['pair_tier'] == 'METADATA_MATCHED']
print(f"\nMETADATA_MATCHED pairs: {len(meta_matched)}")
print(f"Unique solvent_a_name in METADATA_MATCHED: {meta_matched['solvent_a_name'].unique()}")
print(f"Unique solvent_b_name in METADATA_MATCHED: {meta_matched['solvent_b_name'].unique()}")
