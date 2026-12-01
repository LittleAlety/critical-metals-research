import pandas as pd
import numpy as np

registry = pd.read_csv(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c214\LIGAND_IDENTITY_REGISTRY.csv")

print(f"Total ligands: {len(registry)}")
print(f"Composition status counts:\n{registry['composition_status'].value_counts()}")
print(f"Identity status counts:\n{registry['identity_status'].value_counts()}")

# Sample 3 D16 anonymous + 2 named
d16_anon = registry[registry['source_asset'] == 'D16_JACS_Au_2022_SI']
named = registry[registry['source_asset'] != 'D16_JACS_Au_2022_SI']

np.random.seed(42)
sample_d16 = d16_anon.sample(min(3, len(d16_anon)), random_state=42)
sample_named = named.sample(min(2, len(named)), random_state=42)
sample_ligands = pd.concat([sample_d16, sample_named]).reset_index(drop=True)

print("\n=== 5 Sampled Ligand Identities ===")
for i, row in sample_ligands.iterrows():
    print(f"\n{i+1}. {row['ligand_id']}")
    print(f"   Name: {row['name']}")
    print(f"   CAS: {row['cas']}")
    print(f"   SMILES canonical: {row['canonical_smiles']}")
    print(f"   SMILES isomeric: {row['isomeric_smiles']}")
    print(f"   InChIKey: {row['inchi_key']}")
    print(f"   MW: {row['molecular_weight']}")
    print(f"   composition_status: {row['composition_status']}")
    print(f"   identity_status: {row['identity_status']}")
    print(f"   source_asset: {row['source_asset']}")
    print(f"   evidence: {row['evidence'][:200]}...")
    print(f"   note: {row['note'][:200]}...")
    
    # C4 constraint check: PROPRIETARY_BLEND and ISOMER_MIXTURE must have no SMILES
    if row['composition_status'] in ['PROPRIETARY_BLEND', 'ISOMER_MIXTURE']:
        has_smiles = (pd.notna(row['canonical_smiles']) and str(row['canonical_smiles']).strip() != '') or \
                     (pd.notna(row['isomeric_smiles']) and str(row['isomeric_smiles']).strip() != '')
        if has_smiles:
            print(f"   *** C4 VIOLATION: {row['composition_status']} has SMILES! ***")
        else:
            print(f"   C4 OK: no SMILES for {row['composition_status']}")
    elif row['composition_status'] == 'SINGLE_COMPOUND':
        has_smiles = (pd.notna(row['canonical_smiles']) and str(row['canonical_smiles']).strip() != '')
        if not has_smiles:
            print(f"   *** C4 ISSUE: SINGLE_COMPOUND should have SMILES but doesn't ***")
        else:
            print(f"   C4 OK: SINGLE_COMPOUND has SMILES")
