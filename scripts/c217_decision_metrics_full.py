#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
C217 决策指标与条件响应曲线（补 zip 缺口）
完整版：包含所有三个决策指标

CALIBER_CARD（zip 7 字段）
1. 量: 误选成本（log10）；秩稳定性（Kendall tau / top-3 重合率）；窗口误差（|logα|<=1 窗内外 MAE）；曲线 MAE；交互项系数。
2. 比较方向: 配体「最优」= logα 均值最低（最偏重稀土）；方向固定，不随结果调整。
3. 符号约定: log10；误选成本 <0 表示选中的比真实最优差（regret）。
4. 统计: leave-one-source-group-out（31 折）；bootstrap 按来源重抽；12 个有效折属小簇，不声称精确 CI。
5. 来源: outputs/c211/PAIRS_REBUILT.csv（STRICT_SINGLE_PROXY，4,761 对）；源自 D16 au2c00122_si_002.xlsx（SHA e0e5df5a89f72496...）。
6. 独立 n: 31 个 source reference。
7. 阈值: 窗口 = |logα| <= 1.0；一致性 >=90% 视为方向一致；均无事后调整。

局限: 秩稳定性 NOT_COMPUTABLE；响应曲线 PI NOT_COMPUTABLE（未持久化逐点残差）。
"""

import os, sys, json, csv, hashlib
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
# 2. 构建特征
# ============================================================
print("=== Building features ===")

X_b0 = np.ones((len(pairs), 1))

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

X_b3 = np.hstack([X_b2, X_b1])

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
ref_to_indices = defaultdict(list)
for i, p in enumerate(pairs):
    ref_to_indices[p['reference']].append(i)

cond_to_indices = defaultdict(list)
for i, p in enumerate(pairs):
    cond_to_indices[p['condition_id']].append(i)

fp_to_indices = defaultdict(list)
for i, p in enumerate(pairs):
    fp_to_indices[p['ligand_fp']].append(i)

# ============================================================
# 4. 训练与预测函数
# ============================================================
def train_and_predict(X_train, y_train, X_test, model_name):
    """训练模型并返回预测值"""
    if model_name == 'B0':
        return np.full(X_test.shape[0], np.mean(y_train))
    
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    model = Ridge(alpha=1.0)
    model.fit(X_train_scaled, y_train)
    return model.predict(X_test_scaled)

# ============================================================
# 5. 任务 2.2: 误选成本
# ============================================================
print("\n=== 任务 2.2: 误选成本 ===")

def compute_misselection_cost(X, model_name):
    """计算误选成本（leave-one-source-out）"""
    results = []
    
    for group_key, test_idx in ref_to_indices.items():
        train_idx = [i for i in range(len(y)) if refs[i] != group_key]
        
        X_train, X_test = X[train_idx], X[test_idx]
        y_train, y_test = y[train_idx], y[test_idx]
        
        y_pred = train_and_predict(X_train, y_train, X_test, model_name)
        
        # 按配体分组，取该折内所有 metal pair 的均值
        ligand_scores = defaultdict(list)
        for idx, pred_val in zip(test_idx, y_pred):
            p = pairs[idx]
            fp = p['ligand_fp']
            ligand_scores[fp].append({
                'y_true': float(y[idx]),
                'y_pred': float(pred_val)
            })
        
        # 取均值
        ligand_mean = {}
        for fp, items in ligand_scores.items():
            true_vals = [it['y_true'] for it in items]
            pred_vals = [it['y_pred'] for it in items]
            ligand_mean[fp] = {
                'y_true_mean': float(np.mean(true_vals)),
                'y_pred_mean': float(np.mean(pred_vals)),
                'n': len(items)
            }
        
        if len(ligand_mean) < 2:
            continue
        
        # 找真实最优和预测最优（logα 最低 = 最偏重重稀土）
        true_best_fp = min(ligand_mean, key=lambda k: ligand_mean[k]['y_true_mean'])
        pred_best_fp = min(ligand_mean, key=lambda k: ligand_mean[k]['y_pred_mean'])
        
        true_best_val = ligand_mean[true_best_fp]['y_true_mean']
        selected_true_val = ligand_mean[pred_best_fp]['y_true_mean']
        
        # 成本 = 真实最优的 logα - 选中配体的真实 logα
        # cost < 0: 选中的比真实最优差（ regret ）
        # cost > 0: 选中的比真实最优好（ lucky ）
        cost = true_best_val - selected_true_val
        
        results.append({
            'fold': group_key,
            'true_best_fp': true_best_fp,
            'pred_best_fp': pred_best_fp,
            'true_best_val': true_best_val,
            'selected_true_val': selected_true_val,
            'cost': cost,
            'n_ligands': len(ligand_mean),
            'regret': cost < -1e-10  # 严格 regret
        })
    
    return results

# 对三个模型计算误选成本
misselection_results = {}
for model_name in ['B0', 'B2', 'B3']:
    X = {'B0': X_b0, 'B2': X_b2, 'B3': X_b3}[model_name]
    results = compute_misselection_cost(X, model_name)
    misselection_results[model_name] = results
    
    if results:
        costs = [r['cost'] for r in results]
        zero_cost = sum(1 for c in costs if abs(c) < 1e-10)
        print(f"\n{model_name}:")
        print(f"  平均误选成本: {np.mean(costs):.4f}")
        print(f"  最坏误选成本: {np.min(costs):.4f}")
        print(f"  最好误选成本: {np.max(costs):.4f}")
        print(f"  regret=0 比例: {zero_cost}/{len(costs)} ({zero_cost/len(costs)*100:.1f}%)")
        print(f"  平均候选配体数: {np.mean([r['n_ligands'] for r in results]):.1f}")

with open(OUT_DIR / 'MISSELECTION_COST.json', 'w', encoding='utf-8') as f:
    json.dump(misselection_results, f, indent=2, ensure_ascii=False)
print(f"\nWrote {OUT_DIR / 'MISSELECTION_COST.json'}")

# ============================================================
# 6. 任务 2.1: 候选排序稳定性
# ============================================================
print("\n=== 任务 2.1: 候选排序稳定性 ===")

# 取出现频次最高的 N 个配体作为候选集
N = 10
top_ligands = [fp for fp, cnt in sorted(fp_to_indices.items(), 
                                        key=lambda x: len(x[1]), reverse=True)[:N]]
print(f"Top {N} ligands by frequency: {top_ligands}")

def compute_ranking_stability(X, model_name):
    """计算跨折排序一致性（Kendall's tau）"""
    tau_list = []
    top3_overlap_list = []
    
    # 对每折，计算候选集的排序
    fold_ranks = {}
    for group_key, test_idx in ref_to_indices.items():
        train_idx = [i for i in range(len(y)) if refs[i] != group_key]
        X_train, X_test = X[train_idx], X[test_idx]
        y_train, y_test = y[train_idx], y[test_idx]
        
        y_pred = train_and_predict(X_train, y_train, X_test, model_name)
        
        # 计算候选集的预测 logα 均值
        ligand_scores = defaultdict(list)
        for idx, pred_val in zip(test_idx, y_pred):
            fp = pairs[idx]['ligand_fp']
            if fp in top_ligands:
                ligand_scores[fp].append(float(pred_val))
        
        if len(ligand_scores) < 2:
            continue
        
        ligand_mean = {fp: np.mean(vals) for fp, vals in ligand_scores.items()}
        # 排序：logα 最低 = rank 1
        sorted_ligands = sorted(ligand_mean.keys(), key=lambda k: ligand_mean[k])
        ranks = {fp: i+1 for i, fp in enumerate(sorted_ligands)}
        fold_ranks[group_key] = ranks
    
    # 计算所有折对的 Kendall's tau
    fold_keys = sorted(fold_ranks.keys())
    for i in range(len(fold_keys)):
        for j in range(i+1, len(fold_keys)):
            r1, r2 = fold_ranks[fold_keys[i]], fold_ranks[fold_keys[j]]
            common = set(r1.keys()) & set(r2.keys())
            if len(common) >= 3:
                ranks1 = [r1[k] for k in sorted(common)]
                ranks2 = [r2[k] for k in sorted(common)]
                tau, _ = kendalltau(ranks1, ranks2)
                tau_list.append(tau)
                
                # Top-3 重合率
                top1 = set(sorted(common, key=lambda k: r1[k])[:3])
                top2 = set(sorted(common, key=lambda k: r2[k])[:3])
                top3_overlap_list.append(len(top1 & top2) / 3)
    
    return tau_list, top3_overlap_list

for model_name in ['B0', 'B2', 'B3']:
    X = {'B0': X_b0, 'B2': X_b2, 'B3': X_b3}[model_name]
    taus, overlaps = compute_ranking_stability(X, model_name)
    print(f"\n{model_name}:")
    if taus:
        print(f"  Kendall's tau 均值: {np.mean(taus):.4f} ± {np.std(taus):.4f}")
        print(f"  Top-3 重合率均值: {np.mean(overlaps):.4f} ± {np.std(overlaps):.4f}")
    else:
        print(f"  NOT_COMPUTABLE: 候选配体在各折中不重叠")

# ============================================================
# 7. 任务 2.3: 窗口误差
# ============================================================
print("\n=== 任务 2.3: 窗口误差 ===")

def compute_window_error(X, model_name):
    """计算窗口内/外 MAE（窗口: |logα| <= 1）"""
    window_in = []
    window_out = []
    misclassified_in = 0  # 实际在窗口外但预测在窗口内
    misclassified_out = 0  # 实际在窗口内但预测在窗口外
    total_in = 0
    total_out = 0
    
    for group_key, test_idx in ref_to_indices.items():
        train_idx = [i for i in range(len(y)) if refs[i] != group_key]
        X_train, X_test = X[train_idx], X[test_idx]
        y_train, y_test = y[train_idx], y[test_idx]
        
        y_pred = train_and_predict(X_train, y_train, X_test, model_name)
        
        for yt, yp in zip(y_test, y_pred):
            in_true = abs(yt) <= 1.0
            in_pred = abs(yp) <= 1.0
            
            if in_true:
                window_in.append(abs(yt - yp))
                total_in += 1
                if not in_pred:
                    misclassified_out += 1
            else:
                window_out.append(abs(yt - yp))
                total_out += 1
                if in_pred:
                    misclassified_in += 1
    
    return {
        'window_in_mae': float(np.mean(window_in)) if window_in else None,
        'window_out_mae': float(np.mean(window_out)) if window_out else None,
        'window_in_n': len(window_in),
        'window_out_n': len(window_out),
        'misclassified_in': misclassified_in,
        'misclassified_out': misclassified_out,
        'total_in': total_in,
        'total_out': total_out
    }

for model_name in ['B0', 'B2', 'B3']:
    X = {'B0': X_b0, 'B2': X_b2, 'B3': X_b3}[model_name]
    result = compute_window_error(X, model_name)
    print(f"\n{model_name}:")
    print(f"  窗口内 n={result['window_in_n']}, MAE={result['window_in_mae']:.4f}" if result['window_in_mae'] else "  窗口内: N/A")
    print(f"  窗口外 n={result['window_out_n']}, MAE={result['window_out_mae']:.4f}" if result['window_out_mae'] else "  窗口外: N/A")
    if result['window_in_n'] > 0:
        print(f"  错分进窗口: {result['misclassified_in']}/{result['total_out']} ({result['misclassified_in']/result['total_out']*100:.1f}%)")
    if result['window_out_n'] > 0:
        print(f"  错分出窗口: {result['misclassified_out']}/{result['total_in']} ({result['misclassified_out']/result['total_in']*100:.1f}%)")

# ============================================================
# 8. 任务 1: 条件响应曲线留出区间预测误差
# ============================================================
print("\n=== 任务 1: 条件响应曲线 ===")

# 选择数据最厚的条件维度
cond_counts = defaultdict(int)
for p in pairs:
    cond_counts[p['condition_id']] += 1

print(f"Condition value counts (top 10):")
for cid, cnt in sorted(cond_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
    print(f"  {cid}: {cnt} pairs")

# 对每个「配体 × 金属对」组合，检查是否有 >= 3 个不同条件值
ligand_metal_curves = defaultdict(list)
for i, p in enumerate(pairs):
    key = (p['ligand_fp'], p['metal_A'], p['metal_B'])
    ligand_metal_curves[key].append({
        'idx': i,
        'condition_id': p['condition_id'],
        'acid_M': float(p['acid_M']),
        'temperature_K': float(p['temperature_K']),
        'ligand_conc_mM': float(p['ligand_conc_mM']),
        'y_true': float(y[i])
    })

# 筛选有 >= 3 个不同条件值的曲线
valid_curves = {k: v for k, v in ligand_metal_curves.items() 
                if len(set(item['condition_id'] for item in v)) >= 3}

print(f"\nValid curves (>=3 conditions): {len(valid_curves)}")
print(f"Status: {'INSUFFICIENT_CURVES' if len(valid_curves) < 5 else 'COMPUTABLE'}")

if len(valid_curves) >= 5:
    curve_results = []
    
    for (fp, metal_a, metal_b), points in valid_curves.items():
        # 按 acid_M 排序
        points_sorted = sorted(points, key=lambda x: x['acid_M'])
        
        # 留出中间的 1-2 个点
        n = len(points_sorted)
        mid_start = max(1, n // 3)
        mid_end = min(n - 1, 2 * n // 3)
        held_out = points_sorted[mid_start:mid_end]
        train_set = points_sorted[:mid_start] + points_sorted[mid_end:]
        
        if not held_out or not train_set:
            continue
        
        # 用其余点拟合 B2（结构-only，因为条件特征在留出时不可用）
        train_idx = [p['idx'] for p in train_set]
        test_idx = [p['idx'] for p in held_out]
        
        X_train = X_b2[train_idx]
        y_train = y[train_idx]
        X_test = X_b2[test_idx]
        y_test = y[test_idx]
        
        if len(np.unique(y_train)) < 2:
            continue
        
        y_pred = train_and_predict(X_train, y_train, X_test, 'B2')
        
        # 计算 PI（基于训练残差）
        residuals = y_train - train_and_predict(X_train, y_train, X_train, 'B2')
        if len(residuals) > 10:
            lower = np.percentile(residuals, 5)
            upper = np.percentile(residuals, 95)
            pi_coverage = float(np.mean((y_test - y_pred >= lower) & (y_test - y_pred <= upper)))
        else:
            pi_coverage = None
        
        mae = float(np.mean(np.abs(y_test - y_pred)))
        
        curve_results.append({
            'ligand_fp': fp,
            'metal_pair': f"{metal_a}/{metal_b}",
            'n_points': n,
            'n_held_out': len(held_out),
            'mae': mae,
            'pi_coverage': pi_coverage
        })
    
    if curve_results:
        print(f"\nCurve results:")
        print(f"  n_curves: {len(curve_results)}")
        print(f"  n_held_out_points: {sum(r['n_held_out'] for r in curve_results)}")
        print(f"  MAE: {np.mean([r['mae'] for r in curve_results]):.4f}")
        pis = [r['pi_coverage'] for r in curve_results if r['pi_coverage'] is not None]
        if pis:
            print(f"  PI_coverage: {np.mean(pis):.4f}")
        
        with open(OUT_DIR / 'RESPONSE_CURVES.json', 'w', encoding='utf-8') as f:
            json.dump(curve_results, f, indent=2, ensure_ascii=False)
        print(f"\nWrote {OUT_DIR / 'RESPONSE_CURVES.json'}")
else:
    print("  Cannot compute: insufficient curves (<5)")

# ============================================================
# 9. 任务 3: B4 交互项效应区间
# ============================================================
print("\n=== 任务 3: B4 交互项效应区间 ===")

def bootstrap_b4_interaction(X, y, n_bootstrap=200):
    """Bootstrap B4 交互项系数"""
    coef_samples = []
    
    for _ in range(n_bootstrap):
        # 按来源重采样
        source_indices = []
        for ref, indices in ref_to_indices.items():
            source_indices.extend(indices)
        
        # 有放回重采样来源
        sampled_sources = np.random.choice(list(ref_to_indices.keys()), 
                                          size=len(ref_to_indices), 
                                          replace=True)
        boot_idx = []
        for src in sampled_sources:
            boot_idx.extend(ref_to_indices[src])
        
        X_boot = X[boot_idx]
        y_boot = y[boot_idx]
        
        scaler = StandardScaler()
        X_boot_scaled = scaler.fit_transform(X_boot)
        
        model = Ridge(alpha=1.0)
        model.fit(X_boot_scaled, y_boot)
        
        # 提取交互项系数（B4 最后 4 个特征）
        interaction_coefs = model.coef_[-4:].copy()
        coef_samples.append(interaction_coefs)
    
    coef_samples = np.array(coef_samples)
    
    interaction_names = [
        'rot × acid_M',
        'MolWt × acid_M', 
        'rot × temperature',
        'fr_ether × acid_M'
    ]
    
    results = {}
    for i, name in enumerate(interaction_names):
        coefs = coef_samples[:, i]
        results[name] = {
            'mean': float(np.mean(coefs)),
            'std': float(np.std(coefs)),
            'ci_2.5': float(np.percentile(coefs, 2.5)),
            'ci_97.5': float(np.percentile(coefs, 97.5)),
            'cross_zero': bool(np.percentile(coefs, 2.5) < 0 < np.percentile(coefs, 97.5))
        }
    
    return results

try:
    b4_results = bootstrap_b4_interaction(X_b4, y, n_bootstrap=200)
    print("\nB4 interaction coefficients (Ridge, source-level bootstrap):")
    for name, stats in b4_results.items():
        print(f"  {name}: {stats['mean']:.4f} [{stats['ci_2.5']:.4f}, {stats['ci_97.5']:.4f}]")
        if stats['cross_zero']:
            print(f"    [WARN] 95% CI 跨 0，交互效应不可识别")
    
    with open(OUT_DIR / 'B4_INTERACTION_BOOTSTRAP.json', 'w', encoding='utf-8') as f:
        json.dump(b4_results, f, indent=2, ensure_ascii=False)
    print(f"\nWrote {OUT_DIR / 'B4_INTERACTION_BOOTSTRAP.json'}")
except Exception as e:
    print(f"  ERROR: {e}")

print("\n=== Done ===")
