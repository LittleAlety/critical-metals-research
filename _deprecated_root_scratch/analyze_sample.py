import pandas as pd
import numpy as np

# Load D16
xlsx_path = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\datasets\raw\D16\au2c00122_si_002.xlsx"
df_train = pd.read_excel(xlsx_path, sheet_name='training set')
df_val = pd.read_excel(xlsx_path, sheet_name='validation set')
df_all = pd.concat([df_train, df_val], ignore_index=True)

# Get metal columns (they are separate columns for each metal)
metal_cols = [c for c in df_all.columns if c in ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu', 'Y']]
print(f"Metal columns found: {metal_cols}")

# Sample 10 rows
np.random.seed(42)
sample_idx = np.random.choice(df_all.index, size=10, replace=False)
sample = df_all.iloc[sample_idx].copy()

# For each sample row, identify which metal has a non-null logD
sample_meta = []
for i, row in sample.iterrows():
    ref = row.get('reference', 'N/A')
    ln_cc = row.get('Ln c.c./mM', 'N/A')
    logd_vals = {}
    for m in metal_cols:
        val = row.get(m)
        if pd.notna(val):
            logd_vals[m] = val
    
    sample_meta.append({
        'row_index': i,
        'reference': ref,
        'Ln_conc_mM': ln_cc,
        'acid_M': row.get('acid c.c./M', 'N/A'),
        'temp_K': row.get('temperature', 'N/A'),
        'ligand_conc_mM': row.get('ligand c.c./mM', 'N/A'),
        'solvent_a': row.get('volume ratio of solvent a', 'N/A'),
        'solvent_b': row.get('volume ratio of solvent b', 'N/A'),
        'logDs': logd_vals,
        'n_metals': len(logd_vals)
    })

for sm in sample_meta:
    print(f"\nRow {sm['row_index']}: ref={sm['reference']}, Ln={sm['Ln_conc_mM']}, "
          f"acid={sm['acid_M']}, T={sm['temp_K']}, L={sm['ligand_conc_mM']}, "
          f"a={sm['solvent_a']}, b={sm['solvent_b']}, metals={sm['n_metals']}")
    for m, v in sm['logDs'].items():
        print(f"  {m}: {v:.6f}")

# Now load PAIRS_REBUILT and find matching measurement IDs
pairs = pd.read_csv(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c211\PAIRS_REBUILT.csv")

# The measurement IDs in PAIRS are like D16_train_0000, D16_train_0001, D16_val_0000 etc
# We need to reconstruct from the original row index
# D16_train rows 0..1084, D16_val rows 1085..1201

def row_to_measurement_id(row_idx):
    if row_idx < 1085:
        return f"D16_train_{row_idx:04d}"
    else:
        return f"D16_val_{row_idx-1085:04d}"

for sm in sample_meta:
    mid = row_to_measurement_id(sm['row_index'])
    sm['measurement_id'] = mid
    # Find pairs containing this measurement
    mask = (pairs['measurement_id_A'] == mid) | (pairs['measurement_id_B'] == mid)
    matching_pairs = pairs[mask]
    sm['n_pairs'] = len(matching_pairs)
    sm['pair_details'] = []
    for _, p in matching_pairs.iterrows():
        sm['pair_details'].append({
            'pair_id': p['pair_id'],
            'direction': p['direction'],
            'other_metal': p['metal_B'] if p['measurement_id_A'] == mid else p['metal_A'],
            'logD_A': p['logD_A'],
            'logD_B': p['logD_B'],
            'log_alpha': p['log_alpha_A_over_B'],
            'tier': p['pair_tier']
        })

# Print detailed mapping
for sm in sample_meta:
    print(f"\n--- Row {sm['row_index']} (ID: {sm['measurement_id']}) ---")
    print(f"  Conditions: ref={sm['reference']}, Ln={sm['Ln_conc_mM']}, acid={sm['acid_M']}, "
          f"T={sm['temp_K']}, L={sm['ligand_conc_mM']}, a={sm['solvent_a']}, b={sm['solvent_b']}")
    print(f"  Raw logDs: {sm['logDs']}")
    print(f"  Pairs in PAIRS_REBUILT: {sm['n_pairs']}")
    for pd_ in sm['pair_details'][:5]:
        print(f"    {pd_['pair_id']}: {pd_['direction']}, other={pd_['other_metal']}, "
              f"logA={pd_['logD_A']:.4f}, logB={pd_['logD_B']:.4f}, alpha={pd_['log_alpha']:.4f}, tier={pd_['tier']}")
