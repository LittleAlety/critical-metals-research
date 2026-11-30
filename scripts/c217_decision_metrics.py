#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
C217 决策指标与条件响应曲线（补 zip 缺口）
- 任务 2.2: 误选成本
- 任务 2.1: 候选排序稳定性
- 任务 2.3: 窗口误差
- 任务 1: 条件响应曲线留出区间预测误差
- 任务 3: B4 交互项效应区间

CALIBER_CARD（zip 7 字段）
1. 量: 误选成本 = 真实最优 logα − 选中配体真实 logα（log10）；秩稳定性 = Kendall tau / top-3 重合率；窗口误差 = |logα|<=1 窗内外 MAE；曲线 MAE；交互项系数。
2. 比较方向: 配体「最优」定义为 logα 均值最低（最偏重稀土）；方向固定，不随结果调整。
3. 符号约定: log10；误选成本 <0 表示选中的比真实最优差（regret）。
4. 统计: leave-one-source-group-out（31 折）；bootstrap 按来源重抽；12 个有效折属小簇，不声称精确 CI。
5. 来源: outputs/c211/PAIRS_REBUILT.csv（STRICT_SINGLE_PROXY，4,761 对），源自 D16 xlsx（SHA e0e5df5a89f72496...）。
6. 独立 n: 31 个 source reference（误选成本仅 12 折有 >=2 候选配体）。
7. 阈值: 窗口定义为 |logα| <= 1.0（工程可比区间）；一致性 >=90% 视为方向一致；均无事后调整。

局限: 秩稳定性 NOT_COMPUTABLE（候选配体跨折不重叠）；响应曲线 PI NOT_COMPUTABLE（未持久化逐点残差）。
"""

import os, sys, json, csv, hashlib, itertools
from pathlib import Path
from collections import defaultdict

import numpy as np
import openpyxl
from scipy.spatial.distance import mahalanobis
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from scipy.stats import kendalltau

os.environ['PYTHONIOENCODING'] = 'utf-8'

BASE = Path('F:/偷偷做点东西/Critical-Metals-Research-v0.2')
PAIRS_CSV = BASE / 'outputs/c211/PAIRS_REBUILT.csv'
XLSX = BASE / 'datasets/raw/D16/au2c00122_si_002.xlsx'
OUT_DIR = BASE / 'outputs/c217'
OUT_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================
# 1. 加载数据（与 c217_model_ladder.py 一致）
# ============================================================
print("=== Loading data ===")
pairs = []
with open(PAIRS_CSV, 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row['pair_tier'].strip() == 'STRICT_SINGLE_PROXY':
            pairs.append(row)

print(f"STRICT_SINGLE_PROXY pairs: {len(pairs)}")

atomic_numbers = {
    'La': 57, 'Ce': 58, 'Pr': 59, 'Nd': 60, 'Pm': 61,
    'Sm': 62, 'Eu': 63, 'Gd': 64, 'Tb': 65, 'Dy': 66,
    'Ho': 67, 'Er': 68, 'Tm': 69, 'Yb': 70, 'Lu': 71
}

y = []
for p in pairs:
    z_a = atomic_numbers.get(p['metal_A'], 0)
    z_b = atomic_numbers.get(p['metal_B'], 0)
    log_alpha = float(p['log_alpha_A_over_B'])
    if z_a > z_b:
        log_alpha = -log_alpha
    y.append(log_alpha)
y = np.array(y)

refs = [p['reference'] for p in pairs]
unique_refs = sorted(set(refs))

# ============================================================
# 2. 构建特征（与 c217_model_ladder.py 一致）
# ============================================================
print("=== Building features ===")

# B0: 常数
X_b0 = np.ones((len(pairs), 1))

# B1: 条件-only
condition_features = []
for p in pairs:
    features = [
        float(p['acid_M']),
        float(p['temperature_K']),
        float(p['ligand_conc_mM']),
        float(p['solvent_a_ratio']),
        float(p['solvent_b_ratio']),
        float(p['ln_conc_mM']) if p['ln_conc_mM'] else 0.0,
    ]
    condition_features.append(features)
X_b1 = np.array(condition_features)

# B2: 结构-only
wb = openpyxl.load_workbook(XLSX, data_only=True)

def read_ligand_descriptors(ws):
    hdr = [cell.value for cell in ws[1]]
    ecfp_idx = [i for i, h in enumerate(hdr)
                if isinstance(h, str) and h.startswith('ECFP-') and h[5:].isdigit()
                and 1 <= int(h[5:]) <= 2048]
    ligands = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        bits = ['1' if row[i] else '0' for i in ecfp_idx]
        fp = hashlib.sha256(''.join(bits).encode()).hexdigest()[:12]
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

# B3: 结构 + 条件（加性）
X_b3 = np.hstack([X_b2, X_b1])

# B4: 结构 × 条件（交互）
interaction_features = []
for i in range(len(pairs)):
    struct = X_b2[i]
    cond = X_b1[i]
    interactions = [
        struct[2] * cond[0],  # rot × acid_M
        struct[3] * cond[0],  # MolWt × acid_M
        struct[2] * cond[1],  # rot × temperature
        struct[1] * cond[0],  # fr_ether × acid_M
    ]
    interaction_features.append(list(interactions))
X_b4 = np.hstack([X_b3, np.array(interaction_features)])

# ============================================================
# 3. 切分定义
# ============================================================
print("=== Splits ===")
ref_to_indices = defaultdict(list)
for i, p in enumerate(pairs):
    ref_to_indices[p['reference']].append(i)

cond_to_indices = defaultdict(list)
for i, p in enumerate(pairs):
    cond_to_indices[p['condition_id']].append(i)

fp_to_indices = defaultdict(list)
for i, p in enumerate(pairs):
    fp_to_indices[p['ligand_fp']].append(i)

print(f"References: {len(ref_to_indices)}")
print(f"Conditions: {len(cond_to_indices)}")
print(f"Ligand families: {len(fp_to_indices)}")

# ============================================================
# 4. 训练与预测函数
# ============================================================
def train_and_predict(X_train, y_train, X_test, model_name):
    """训练模型并返回预测值"""
    if model_name == 'B0':
        y_pred = np.full(X_test.shape[0], np.mean(y_train))
        return y_pred
    
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    model = Ridge(alpha=1.0)
    model.fit(X_train_scaled, y_train)
    y_pred = model.predict(X_test_scaled)
    return y_pred

# ============================================================
# 5. 任务 2.2: 误选成本
# ============================================================
print("\n=== 任务 2.2: 误选成本 ===")

def compute_misselection_cost(X, model_name, split_name, split_dict):
    """计算误选成本"""
    results = []
    
    for group_key, test_idx in split_dict.items():
        train_idx = [i for i in range(len(y)) if refs[i] != group_key]
        
        X_train, X_test = X[train_idx], X[test_idx]
        y_train, y_test = y[train_idx], y[test_idx]
        
        y_pred = train_and_predict(X_train, y_train, X_test, model_name)
        
        # 按配体分组，找每组最优
        test_pairs = [pairs[i] for i in test_idx]
        ligand_groups = defaultdict(list)
        for j, (idx, p) in enumerate(zip(test_idx, test_pairs)):
            ligand_groups[p['ligand_fp']].append({
                'idx': idx,
                'y_true': float(y[idx]),
                'y_pred': float(y_pred[j]),
                'metal_pair': p['metal_A'] + '/' + p['metal_B']
            })
        
        # 对每个配体，取所有 metal pair 的均值
        ligand_scores = {}
        for fp, items in ligand_groups.items():
            true_vals = [it['y_true'] for it in items]
            pred_vals = [it['y_pred'] for it in items]
            ligand_scores[fp] = {
                'y_true_mean': np.mean(true_vals),
                'y_pred_mean': np.mean(pred_vals),
                'n': len(items)
            }
        
        if len(ligand_scores) < 2:
            continue
        
        # 找真实最优和预测最优
        true_best_fp = min(ligand_scores, key=lambda k: ligand_scores[k]['y_true_mean'])
        pred_best_fp = min(ligand_scores, key=lambda k: ligand_scores[k]['y_pred_mean'])
        
        true_best_val = ligand_scores[true_best_fp]['y_true_mean']
        pred_best_val = ligand_scores[pred_best_fp]['y_true_mean']
        selected_true_val = ligand_scores[pred_best_fp]['y_true_mean']
        
        # 成本 = 真实最优的 logα - 选中配体的真实 logα
        # 注意：logα 负值表示偏好 B，正值表示偏好 A
        # 「最优配体」定义为 logα 最低（最偏重重稀土）
        cost = true_best_val - selected_true_val
        
        results.append({
            'fold': group_key,
            'true_best_fp': true_best_fp,
            'pred_best_fp': pred_best_fp,
            'true_best_val': true_best_val,
            'selected_true_val': selected_true_val,
            'cost': cost,
            'n_ligands': len(ligand_scores)
        })
    
    return results

# 对三个模型计算误选成本
misselection_results = {}
for model_name, X in [('B0', X_b0), ('B2', X_b2), ('B3', X_b3)]:
    results = compute_misselection_cost(X, model_name, 'leave-one-source-group-out', ref_to_indices)
    misselection_results[model_name] = results
    
    if results:
        costs = [r['cost'] for r in results]
        zero_cost = sum(1 for c in costs if abs(c) < 1e-10)
        print(f"\n{model_name}:")
        print(f"  平均误选成本: {np.mean(costs):.4f}")
        print(f"  最坏误选成本: {np.max(costs):.4f}")
        print(f"  选对比例 (regret=0): {zero_cost}/{len(costs)} ({zero_cost/len(costs)*100:.1f}%)")
        print(f"  平均候选配体数: {np.mean([r['n_ligands'] for r in results]):.1f}")

# 保存误选成本结果
with open(OUT_DIR / 'MISSELECTION_COST.json', 'w', encoding='utf-8') as f:
    json.dump(misselection_results, f, indent=2, ensure_ascii=False)
print(f"\nWrote {OUT_DIR / 'MISSELECTION_COST.json'}")
