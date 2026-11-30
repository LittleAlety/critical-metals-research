#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
C217 模型阶梯：B0 + B1 + B2（leave-one-source-group-out）
"""
import os
import sys
import json
import csv
import hashlib
import statistics
from pathlib import Path
from collections import defaultdict

import numpy as np
import openpyxl
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor

os.environ['PYTHONIOENCODING'] = 'utf-8'

BASE = Path('F:/偷偷做点东西/Critical-Metals-Research-v0.2')
PAIRS_CSV = BASE / 'outputs/c211/PAIRS_REBUILT.csv'
XLSX = BASE / 'datasets/raw/D16/au2c00122_si_002.xlsx'
OUT_DIR = BASE / 'outputs/c217'
OUT_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================
# 1. 加载数据
# ============================================================
print("=== Loading data ===")
pairs = []
with open(PAIRS_CSV, 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row['pair_tier'].strip() == 'STRICT_SINGLE_PROXY':
            pairs.append(row)

print(f"STRICT_SINGLE_PROXY pairs: {len(pairs)}")

# 提取目标：signed logα（按原子序数升序，A/B 方向固定）
# metal_A 和 metal_B 是字符串，需要确保方向正确
# 在 C211 中，log_alpha_A_over_B 已经是按 A/B 计算的
# 我们需要确保 A 是原子序数较小的金属
# 从数据看，metal_A 和 metal_B 已经是按原子序数升序排列的

atomic_numbers = {
    'La': 57, 'Ce': 58, 'Pr': 59, 'Nd': 60, 'Pm': 61,
    'Sm': 62, 'Eu': 63, 'Gd': 64, 'Tb': 65, 'Dy': 66,
    'Ho': 67, 'Er': 68, 'Tm': 69, 'Yb': 70, 'Lu': 71
}

y = []
for p in pairs:
    # log_alpha_A_over_B 已经是按 A/B 计算的
    # 如果 metal_A 原子序数 > metal_B，说明方向反了，需要取反
    z_a = atomic_numbers.get(p['metal_A'], 0)
    z_b = atomic_numbers.get(p['metal_B'], 0)
    log_alpha = float(p['log_alpha_A_over_B'])
    if z_a > z_b:
        log_alpha = -log_alpha
    y.append(log_alpha)

y = np.array(y)

# 构建 reference 列表
refs = [p['reference'] for p in pairs]
unique_refs = sorted(set(refs))
print(f"Unique references: {len(unique_refs)}")

# ============================================================
# 2. 构建特征
# ============================================================
print()
print("=== Building features ===")

# B0: 常数基线（无特征）
X_b0 = np.ones((len(pairs), 1))

# B1: 条件-only 特征
condition_features = []
for p in pairs:
    features = [
        float(p['acid_M']),
        float(p['temperature_K']),
        float(p['ligand_conc_mM']),
        float(p['solvent_a_ratio']),
        float(p['solvent_b_ratio']),
        float(p['ln_conc_mM']) if p['ln_conc_mM'] else 0.0,  # 金属浓度（可能为0占位）
    ]
    condition_features.append(features)

X_b1 = np.array(condition_features)
feature_names_b1 = ['acid_M', 'temperature_K', 'ligand_conc_mM', 'solvent_a_ratio', 'solvent_b_ratio', 'ln_conc_mM']

# B2: 结构-only 特征（从 xlsx 加载配体描述符）
print("Loading ligand descriptors from xlsx...")
wb = openpyxl.load_workbook(XLSX, data_only=True)

# 读取配体描述符
def read_ligand_descriptors(ws):
    hdr = [cell.value for cell in ws[1]]
    ecfp_idx = [i for i, h in enumerate(hdr)
                if isinstance(h, str) and h.startswith('ECFP-') and h[5:].isdigit()
                and 1 <= int(h[5:]) <= 2048]
    
    ligands = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        bits = ['1' if row[i] else '0' for i in ecfp_idx]
        fp = hashlib.sha256(''.join(bits).encode()).hexdigest()[:12]
        
        # 提取 RDKit 描述符
        descriptors = {}
        for i, h in enumerate(hdr):
            if h in ['fr_amide', 'fr_ether', 'NumRotatableBonds', 'MolWt', 
                     'NumHDonors', 'NumHAcceptors', 'TPSA', 'MolLogP',
                     'NumAromaticRings', 'RingCount', 'HeavyAtomCount']:
                val = row[i]
                if val is not None:
                    try:
                        descriptors[h] = float(val)
                    except (ValueError, TypeError):
                        descriptors[h] = 0.0
        
        if fp not in ligands and descriptors:
            ligands[fp] = descriptors
    return ligands

ligands_train = read_ligand_descriptors(wb['training set'])
ligands_val = read_ligand_descriptors(wb['validation set'])
ligands = {**ligands_train, **ligands_val}
print(f"Unique ligands with descriptors: {len(ligands)}")

# 为每个 pair 构建结构特征
structure_feature_names = ['fr_amide', 'fr_ether', 'NumRotatableBonds', 'MolWt',
                           'NumHDonors', 'NumHAcceptors', 'TPSA', 'MolLogP',
                           'NumAromaticRings', 'RingCount', 'HeavyAtomCount']

structure_features = []
for p in pairs:
    fp = p['ligand_fp']
    if fp in ligands:
        desc = ligands[fp]
        features = [desc.get(name, 0.0) for name in structure_feature_names]
    else:
        features = [0.0] * len(structure_feature_names)
    structure_features.append(features)

X_b2 = np.array(structure_features)

# 合并 B3 特征（结构 + 条件）
X_b3 = np.hstack([X_b2, X_b1])

print(f"Feature dimensions:")
print(f"  B0: {X_b0.shape}")
print(f"  B1: {X_b1.shape}")
print(f"  B2: {X_b2.shape}")
print(f"  B3: {X_b3.shape}")

# ============================================================
# 3. 留出切分：leave-one-source-group-out
# ============================================================
print()
print("=== Splits ===")

# 按 reference 分组
ref_to_indices = defaultdict(list)
for i, p in enumerate(pairs):
    ref_to_indices[p['reference']].append(i)

# 也按 condition_id 分组（用于 leave-one-series-out）
cond_to_indices = defaultdict(list)
for i, p in enumerate(pairs):
    cond_to_indices[p['condition_id']].append(i)

# 按 ligand family 分组（基于 ligand_fp 的 ECFP 类别）
# 这里先用 ligand_fp 作为 family ID
fp_to_indices = defaultdict(list)
for i, p in enumerate(pairs):
    fp_to_indices[p['ligand_fp']].append(i)

print(f"References: {len(ref_to_indices)}")
print(f"Conditions: {len(cond_to_indices)}")
print(f"Ligand fingerprints: {len(fp_to_indices)}")

# ============================================================
# 4. 评估函数
# ============================================================
def evaluate_model(y_true, y_pred):
    """计算评估指标"""
    residuals = y_true - y_pred
    mae = np.mean(np.abs(residuals))
    rmse = np.sqrt(np.mean(residuals**2))
    bias = np.mean(residuals)
    
    # 方向准确率（预测符号与真实符号一致）
    direction_true = np.sign(y_true)
    direction_pred = np.sign(y_pred)
    direction_acc = np.mean(direction_true == direction_pred)
    
    return {
        'MAE': float(mae),
        'RMSE': float(rmse),
        'Bias': float(bias),
        'direction_acc': float(direction_acc)
    }

# ============================================================
# 5. 模型训练与评估
# ============================================================
print()
print("=== Training B0, B1, B2 (leave-one-source-group-out) ===")

# 结果存储
results = []

for model_name, X in [('B0', X_b0), ('B1', X_b1), ('B2', X_b2)]:
    print(f"\n--- {model_name} ---")
    
    fold_results = []
    for ref in unique_refs:
        test_idx = ref_to_indices[ref]
        train_idx = [i for i in range(len(pairs)) if refs[i] != ref]
        
        X_train, X_test = X[train_idx], X[test_idx]
        y_train, y_test = y[train_idx], y[test_idx]
        
        # B0: 常数基线（训练集均值）
        if model_name == 'B0':
            y_pred = np.full(len(y_test), np.mean(y_train))
        else:
            # 标准化（只在训练集拟合）
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train)
            X_test_scaled = scaler.transform(X_test)
            
            # Ridge 回归
            model = Ridge(alpha=1.0)
            model.fit(X_train_scaled, y_train)
            y_pred = model.predict(X_test_scaled)
        
        metrics = evaluate_model(y_test, y_pred)
        metrics['reference'] = ref
        metrics['n_train'] = len(y_train)
        metrics['n_test'] = len(y_test)
        fold_results.append(metrics)
    
    # 汇总
    all_mae = [r['MAE'] for r in fold_results]
    all_rmse = [r['RMSE'] for r in fold_results]
    all_bias = [r['Bias'] for r in fold_results]
    all_dir_acc = [r['direction_acc'] for r in fold_results]
    
    summary = {
        'model': model_name,
        'n_sources': len(unique_refs),
        'n_pairs': len(pairs),
        'MAE_mean': float(np.mean(all_mae)),
        'MAE_std': float(np.std(all_mae)),
        'RMSE_mean': float(np.mean(all_rmse)),
        'RMSE_std': float(np.std(all_rmse)),
        'Bias_mean': float(np.mean(all_bias)),
        'Bias_std': float(np.std(all_bias)),
        'direction_acc_mean': float(np.mean(all_dir_acc)),
        'direction_acc_std': float(np.std(all_dir_acc)),
    }
    
    results.append(summary)
    
    print(f"Sources: {len(unique_refs)}, Pairs: {len(pairs)}")
    print(f"MAE: {summary['MAE_mean']:.4f} ± {summary['MAE_std']:.4f}")
    print(f"RMSE: {summary['RMSE_mean']:.4f} ± {summary['RMSE_std']:.4f}")
    print(f"Bias: {summary['Bias_mean']:.4f} ± {summary['Bias_std']:.4f}")
    print(f"Direction Acc: {summary['direction_acc_mean']:.4f} ± {summary['direction_acc_std']:.4f}")

# ============================================================
# 6. 保存结果
# ============================================================
print()
print("=== Saving results ===")

with open(OUT_DIR / 'MODEL_LADDER.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['model_id', 'features', 'split', 'MAE', 'RMSE', 'Bias', 
                     'direction_acc', 'PI_coverage', 'rejection_rate', 'AD_coverage',
                     'n_train', 'n_test', 'note'])
    for r in results:
        writer.writerow([
            r['model'],
            'mean' if r['model'] == 'B0' else ('condition' if r['model'] == 'B1' else 'structure'),
            'leave-one-source-group-out',
            f"{r['MAE_mean']:.4f}",
            f"{r['RMSE_mean']:.4f}",
            f"{r['Bias_mean']:.4f}",
            f"{r['direction_acc_mean']:.4f}",
            'N/A',  # PI_coverage
            'N/A',  # rejection_rate
            'N/A',  # AD_coverage
            r['n_sources'],  # n_train (sources)
            r['n_pairs'],  # n_test (pairs)
            'First iteration'
        ])

with open(OUT_DIR / 'SPLIT_RESULTS.json', 'w', encoding='utf-8') as f:
    json.dump({
        'split': 'leave-one-source-group-out',
        'n_sources': len(unique_refs),
        'n_pairs': len(pairs),
        'models': results
    }, f, indent=2, ensure_ascii=False)

print("Files saved:")
print(f"  MODEL_LADDER.csv")
print(f"  SPLIT_RESULTS.json")
print()
print("Done.")
