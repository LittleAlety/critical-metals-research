import pandas as pd
import numpy as np

# Load D16
xlsx_path = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\datasets\raw\D16\au2c00122_si_002.xlsx"
df_train = pd.read_excel(xlsx_path, sheet_name='training set')
df_val = pd.read_excel(xlsx_path, sheet_name='validation set')
df_all = pd.concat([df_train, df_val], ignore_index=True)

# Clean column names
df_all.columns = [c.strip() for c in df_all.columns]

# Sample 10 random rows
np.random.seed(42)
sample_idx = np.random.choice(df_all.index, size=10, replace=False)
sample = df_all.iloc[sample_idx].copy()

# For each sample row, extract key fields
sample_meta = []
for i, row in sample.iterrows():
    ref = row.get('reference', 'N/A')
    ln_cc = row.get('Ln c.c./mM', 'N/A')
    logd = row.get('log_D', 'N/A')
    atomic_num = row.get('Atomic Number_metal', 'N/A')
    acid = row.get('acid c.c./M', 'N/A')
    temp = row.get('temperature', 'N/A')
    ligand_cc = row.get('ligand c.c./mM', 'N/A')
    sol_a = row.get('volume ratio of solvent a', 'N/A')
    sol_b = row.get('volume ratio of solvent b', 'N/A')
    aicd = row.get('aicd dipole', 'N/A')
    ecfp1 = row.get('ECFP-1', 'N/A')
    
    sample_meta.append({
        'row_index': i,
        'reference': ref,
        'atomic_number': atomic_num,
        'Ln_conc_mM': ln_cc,
        'log_D': logd,
        'acid_M': acid,
        'temp_K': temp,
        'ligand_conc_mM': ligand_cc,
        'solvent_a_ratio': sol_a,
        'solvent_b_ratio': sol_b,
        'aicd_dipole': aicd,
        'ECFP_1': ecfp1
    })

# Load PAIRS_REBUILT
pairs = pd.read_csv(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c211\PAIRS_REBUILT.csv")

# Map row index to measurement ID
def row_to_measurement_id(row_idx):
    if row_idx < 1085:
        return f"D16_train_{row_idx:04d}"
    else:
        return f"D16_val_{row_idx-1085:04d}"

# For each sample, find matching pairs
for sm in sample_meta:
    mid = row_to_measurement_id(sm['row_index'])
    sm['measurement_id'] = mid
    mask = (pairs['measurement_id_A'] == mid) | (pairs['measurement_id_B'] == mid)
    matching_pairs = pairs[mask]
    sm['n_pairs'] = len(matching_pairs)
    sm['pair_details'] = []
    for _, p in matching_pairs.iterrows():
        other = p['metal_B'] if p['measurement_id_A'] == mid else p['metal_A']
        sm['pair_details'].append({
            'pair_id': p['pair_id'],
            'direction': p['direction'],
            'other_metal': other,
            'logD_A': p['logD_A'],
            'logD_B': p['logD_B'],
            'log_alpha': p['log_alpha_A_over_B'],
            'tier': p['pair_tier'],
            'phase_ratio_O_A': p['phase_ratio_O_A'],
            'solvent_a_ratio': p['solvent_a_ratio'],
            'solvent_b_ratio': p['solvent_b_ratio'],
            'ln_conc_mM': p['ln_conc_mM'],
            'aicd_dipole': p['aicd_dipole']
        })

# Print detailed results
for sm in sample_meta:
    print(f"\n=== Row {sm['row_index']} (ID: {sm['measurement_id']}) ===")
    print(f"  Raw: ref={sm['reference']}, metal(Z={sm['atomic_number']}), Ln={sm['Ln_conc_mM']}, "
          f"logD={sm['log_D']}, acid={sm['acid_M']}, T={sm['temp_K']}, L={sm['ligand_conc_mM']}, "
          f"a={sm['solvent_a_ratio']}, b={sm['solvent_b_ratio']}, aicd={sm['aicd_dipole']}, ECFP1={sm['ECFP_1']}")
    print(f"  Pairs in PAIRS_REBUILT: {sm['n_pairs']}")
    for pd_ in sm['pair_details'][:5]:
        print(f"    {pd_['pair_id']}: {pd_['direction']}, other={pd_['other_metal']}, "
              f"logA={pd_['logD_A']:.4f}, logB={pd_['logD_B']:.4f}, alpha={pd_['log_alpha']:.4f}, "
              f"tier={pd_['tier']}, O/A={pd_['phase_ratio_O_A']}, a={pd_['solvent_a_ratio']}, "
              f"b={pd_['solvent_b_ratio']}, Ln={pd_['ln_conc_mM']}, aicd={pd_['aicd_dipole']}")
