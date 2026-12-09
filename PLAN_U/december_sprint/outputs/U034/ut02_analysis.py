import sys
sys.stdout.reconfigure(encoding='utf-8')

import csv
import numpy as np
import os
from collections import defaultdict

# ========================================
# UT02: Low-dimensional curve analysis
# ========================================

METAL_ORDER = ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu']

def load_liu2022_data():
    """Liu 2022: 14 metals x 2 ligands (LI/LII)"""
    data = defaultdict(dict)
    source = 'Liu2022'
    with open(r'F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D\normalized\li_lii_table1.csv', 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            metal = row['metal']
            data[('LI', source)][metal] = float(row['logD_LI'])
            data[('LII', source)][metal] = float(row['logD_LII'])
    return data, source

def load_flores2022_data():
    """Flores 2022: 14 metals x 3 ligands (TODGA, DMDODGA, DEHPDGA)"""
    data = defaultdict(dict)
    source = 'Flores2022'
    with open(r'F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_E\g99_osti_dga\fig2_logD.csv', 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            ligand = row['ligand']
            metal = row['element']
            logD = float(row['logD'])
            data[(ligand, source)][metal] = logD
    return data, source

def load_stamberga2020_data():
    """Stamberga 2020: 8 metals x 15 ligands (Table 1)"""
    data = defaultdict(dict)
    source = 'Stamberga2020'
    with open(r'F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_E\g12_stamberga2020\stamberga2020_table1_15_DGA.csv', 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            abbrev = row['abbrev'] if row['abbrev'] else f"L{row['no']}"
            for metal, col in [('La', 'D_La'), ('Sm', 'D_Sm')]:
                if row[col]:
                    try:
                        D = float(row[col])
                        if D > 0:
                            data[(abbrev, source)][metal] = np.log10(D)
                    except:
                        pass
    return data, source

# Collect all data
print("=== Collecting Data for UT02 ===")

all_data = {}
sources = {}

d, s = load_liu2022_data()
all_data.update(d)
sources[s] = list(d.keys())
print(f"Liu2022: {len(d)} curves (14 metals x 2 ligands)")

d, s = load_flores2022_data()
all_data.update(d)
sources[s] = list(d.keys())
print(f"Flores2022: {len(d)} curves (14 metals x 3 ligands)")

d, s = load_stamberga2020_data()
print(f"Stamberga2020: {len(d)} curves (only La, Sm - insufficient for curve analysis)")
# Note: Stamberga only has La, Sm

print(f"\nTotal curves: {len(all_data)}")
print("\nSources breakdown:")
for src, curves in sources.items():
    print(f"  {src}: {len(curves)} curves")

# ========================================
# Prepare matrix for SVD
# ========================================
print("\n=== Preparing SVD Matrix ===")

# Find metals common to all complete curves
complete_curves = [(k, v) for k, v in all_data.items() if len(v) >= 14]
print(f"Curves with >=14 metals: {len(complete_curves)}")

# Get intersection of metals
metal_sets = [set(v.keys()) for _, v in complete_curves]
common_metals = set.intersection(*metal_sets) if metal_sets else set()
print(f"Common metals across all curves: {sorted(common_metals)}")

metals = [m for m in METAL_ORDER if m in common_metals]
print(f"Using {len(metals)} metals: {metals}")

if len(metals) < 5:
    print("ERROR: Not enough common metals")
    sys.exit(1)

# Build matrix
matrix = []
curve_labels = []
for (ligand, src), values in complete_curves:
    row = []
    for m in metals:
        if m in values:
            row.append(values[m])
        else:
            row.append(np.nan)
    if not any(np.isnan(row)):
        matrix.append(row)
        curve_labels.append(f"{ligand}_{src}")

X = np.array(matrix)
print(f"\nMatrix shape: {X.shape}")
print(f"Curves: {curve_labels}")

# ========================================
# Standardize: subtract mean
# ========================================
X_centered = X - np.mean(X, axis=1, keepdims=True)

# ========================================
# SVD
# ========================================
print("\n=== SVD Analysis ===")
U, s, Vt = np.linalg.svd(X_centered, full_matrices=False)

total_var = np.sum(s**2)
explained_var = [(s_i**2 / total_var) * 100 for s_i in s]
cumsum_var = np.cumsum(explained_var)

print("Singular values and explained variance:")
for i in range(min(5, len(s))):
    print(f"  Component {i+1}: singular={s[i]:.4f}, var={explained_var[i]:.1f}%, cumsum={cumsum_var[i]:.1f}%")

# ========================================
# Reconstruction RMSE
# ========================================
def reconstruction_rmse(X, U, s, Vt, k):
    U_k = U[:, :k]
    s_k = np.diag(s[:k])
    Vt_k = Vt[:k, :]
    X_recon = U_k @ s_k @ Vt_k + np.mean(X, axis=1, keepdims=True)
    return np.sqrt(np.mean((X - X_recon)**2))

print("\n=== Reconstruction RMSE ===")
for k in [1, 2, 3]:
    if k <= len(s):
        rmse = reconstruction_rmse(X, U, s, Vt, k)
        print(f"  k={k}: RMSE={rmse:.4f}")

# ========================================
# Leave-one-source-out holdout
# ========================================
print("\n=== Leave-one-source-out Holdout ===")

from itertools import combinations

sources_dict = {}
for idx, label in enumerate(curve_labels):
    src = label.split('_')[-1]
    if src not in sources_dict:
        sources_dict[src] = []
    sources_dict[src].append(idx)

print(f"Source groups: {sources_dict}")

holdout_results = []
for held_out_src, held_indices in sources_dict.items():
    train_indices = [i for i in range(len(curve_labels)) if i not in held_indices]
    
    if len(train_indices) < 2:
        print(f"  Skipping {held_out_src}: only {len(train_indices)} training samples")
        continue
    
    # Training matrix
    X_train = X_centered[train_indices]
    U_train, s_train, Vt_train = np.linalg.svd(X_train, full_matrices=False)
    
    # Reconstruction error on held-out curves
    for k in [1, 2, 3]:
        U_k = U_train[:, :k]
        s_k = np.diag(s_train[:k])
        Vt_k = Vt_train[:k, :]
        X_pred = U_k @ s_k @ Vt_k + np.mean(X_train, axis=1, keepdims=True)
        
        for held_idx in held_indices:
            true_curve = X[held_idx]
            pred_curve = np.mean(X_pred, axis=0)  # Average prediction
            rmse = np.sqrt(np.mean((true_curve - pred_curve)**2))
            holdout_results.append({
                'held_out_source': held_out_src,
                'held_out_curve': curve_labels[held_idx],
                'k': k,
                'rmse': rmse
            })
    
    print(f"  {held_out_src}: {len(train_indices)} train, {len(held_indices)} held")
    for k in [1, 2, 3]:
        k_results = [r for r in holdout_results if r['held_out_source'] == held_out_src and r['k'] == k]
        avg_rmse = np.mean([r['rmse'] for r in k_results])
        print(f"    k={k}: avg RMSE={avg_rmse:.4f}")

# ========================================
# Save holdout results
# ========================================
output_dir = r'F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_U\december_sprint\outputs\U034'

with open(os.path.join(output_dir, 'ut02_holdout.csv'), 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=['held_out_source', 'held_out_curve', 'k', 'rmse'])
    writer.writeheader()
    writer.writerows(holdout_results)

print(f"\nSaved: ut02_holdout.csv")
