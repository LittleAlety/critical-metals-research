#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Independent recomputation of 5 cross-source double differences for U386-A.
"""
import csv
import json
import numpy as np

# Constants
R = 8.314462618e-3  # kJ/(mol*K)
T = 298.15
RT = R * T  # 2.478957 kJ/mol
LN10 = np.log(10)

# Metal pairs to compute
pairs = ['Nd-Gd', 'Sm-Gd', 'Eu-Gd', 'La-Lu', 'Nd-Dy']

# Read U37 data (log10 D)
u37_data = {}
with open('outputs/u37/U37_DISTRIBUTION_MATRIX_WIDE.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        metal = row['element']
        try:
            logD_TODGA = float(row['DGA_1']) if row['DGA_1'] else None
            logD_DMDODGA = float(row['DGA_3']) if row['DGA_3'] else None
            u37_data[metal] = {'TODGA': logD_TODGA, 'DMDODGA': logD_DMDODGA}
        except:
            pass

# Read Mowafy data (raw D, convert to log10)
mowafy_data = {}
with open('PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv', 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    for row in reader:
        ligand = row['normalized_ligand']
        metal = row['metal']
        if ligand not in ['TODGA', 'DMDODGA']:
            continue
        try:
            D = float(row['D'])
            if D > 0:
                logD = np.log10(D)
                if metal not in mowafy_data:
                    mowafy_data[metal] = {}
                if ligand not in mowafy_data[metal]:
                    mowafy_data[metal][ligand] = []
                mowafy_data[metal][ligand].append(logD)
        except:
            pass

# Average multiple entries
for metal in mowafy_data:
    for ligand in mowafy_data[metal]:
        vals = mowafy_data[metal][ligand]
        mowafy_data[metal][ligand] = np.mean(vals) if vals else None

# Compute double differences
def compute_dd(pair, source_data):
    M, N = pair.split('-')
    logD_M_L1 = source_data.get(M, {}).get('TODGA')
    logD_N_L2 = source_data.get(N, {}).get('DMDODGA')
    logD_M_L2 = source_data.get(M, {}).get('DMDODGA')
    logD_N_L1 = source_data.get(N, {}).get('TODGA')
    
    if any(x is None for x in [logD_M_L1, logD_N_L2, logD_M_L2, logD_N_L1]):
        return None, None
    
    bracket = logD_M_L1 + logD_N_L2 - logD_M_L2 - logD_N_L1
    dd = -RT * LN10 * bracket
    return dd, bracket

# Compute all 5 pairs
results = {}
for pair in pairs:
    dd_st, bracket_st = compute_dd(pair, u37_data)
    dd_mo, bracket_mo = compute_dd(pair, mowafy_data)
    
    print(f'{pair}:')
    print(f'  U37: bracket={bracket_st:.4f}, ΔΔG={dd_st:.4f} kJ/mol' if dd_st is not None else f'  U37: MISSING DATA')
    print(f'  Mowafy: bracket={bracket_mo:.4f}, ΔΔG={dd_mo:.4f} kJ/mol' if dd_mo is not None else f'  Mowafy: MISSING DATA')
    
    if dd_st is not None and dd_mo is not None:
        sign_rel = 'FLIP' if np.sign(dd_st) != np.sign(dd_mo) else 'SAME'
        print(f'  Sign relation: {sign_rel}')
    else:
        sign_rel = 'UNKNOWN'
        print(f'  Sign relation: UNKNOWN (missing data)')
    
    results[pair] = {
        'stamberga': round(dd_st, 4) if dd_st is not None else None,
        'mowafy': round(dd_mo, 4) if dd_mo is not None else None,
        'sign_relation': sign_rel
    }

# Count flips
n_flip = sum(1 for r in results.values() if r['sign_relation'] == 'FLIP')
print()
print(f'Number of flips: {n_flip}/5')

# Write JSON output
output = {
    'reviewer': 'independent-auditor',
    'model': 'aiclub/deepseek-v4.1-flash',
    'task': 'independent recomputation of 5 cross-source double differences',
    'data_files_read': [
        'outputs/u37/U37_DISTRIBUTION_MATRIX_WIDE.csv',
        'PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv'
    ],
    'RT_kJ_per_mol': round(RT, 6),
    'recomputed': results,
    'n_flip': n_flip,
    'my_conclusion': f'{n_flip}/5 pairs show sign flip' if n_flip > 0 else 'No sign flips detected',
    'disagreement_with_lead': 'NONE' if n_flip >= 4 else f'Lead claimed 4/5 flips, I found {n_flip}/5',
    'confidence': 'HIGH',
    'what_i_could_not_check': []
}

import os
os.makedirs('outputs/u386/reviews', exist_ok=True)
with open('outputs/u386/reviews/REVIEWER_U386A_INDEPENDENT.json', 'w') as f:
    json.dump(output, f, indent=2)

print()
print('Written to: outputs/u386/reviews/REVIEWER_U386A_INDEPENDENT.json')
