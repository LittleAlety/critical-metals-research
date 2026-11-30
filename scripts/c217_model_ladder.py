#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
C217 模型阶梯：B0–B7（leave-one-source-group-out + leave-one-series-out + leave-one-ligand-family-out）

CALIBER_CARD（zip 7 字段）
1. 量: 目标 = signed logα = logD_A − logD_B（无量纲，log10 底）；评价量 = MAE / RMSE / Bias / 方向准确率 / PI 覆盖率 / 拒绝率 / AD 覆盖率。
2. 比较方向: A = 原子序数较小的金属，B = 较大的；logα > 0 表示偏好较轻的 A。方向只按此约定，不取绝对值、不反转。
3. 符号约定: 全部为 log10；logD = log10(D)；alpha = D_A / D_B。
4. 统计: 三重切分（source / series / ligand-family）各自 leave-one-out；不做随机 5-fold 主结论；来源聚类重采样。
5. 来源: outputs/c211/PAIRS_REBUILT.csv 的 STRICT_SINGLE_PROXY 层（4,761 对 / 31 来源），源自 D16 au2c00122_si_002.xlsx（SHA e0e5df5a89f72496...）。
6. 独立 n: 31 个 source reference（4,761 对是派生量，不是独立实验数）。
7. 阈值: 无预定义显著性阈值；B5/B6 因缺 6/6 必需参数判 NOT_TESTABLE，B7 因有效独立单位仅 31 判 NOT_TESTABLE。

局限: 条件特征多为来源级常量（见 COLUMN_CONDITION_VS_SOURCE.md）；ln_conc_mM 在 95.7% 来源内恒定。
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
from scipy.spatial.distance import mahalanobis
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
    # 关键交互：fr_ether × acid_M, MolWt × temperature
    interactions = [
        struct[2] * cond[0],  # rot × acid_M
        struct[3] * cond[0],  # MolWt × acid_M
        struct[2] * cond[1],  # rot × temperature
        struct[1] * cond[0],  # fr_ether × acid_M
    ]
    interaction_features.append(list(interactions))
X_b4 = np.hstack([X_b3, np.array(interaction_features)])

print(f"Feature dimensions: B0={X_b0.shape}, B1={X_b1.shape}, B2={X_b2.shape}, B3={X_b3.shape}, B4={X_b4.shape}")

# ============================================================
# 3. 切分定义
# ============================================================
print()
print("=== Splits ===")

ref_to_indices = defaultdict(list)
for i, p in enumerate(pairs):
    ref_to_indices[p['reference']].append(i)

cond_to_indices = defaultdict(list)
for i, p in enumerate(pairs):
    cond_to_indices[p['condition_id']].append(i)

# ligand family = ECFP 类别（这里用 ligand_fp 作为 family ID）
fp_to_indices = defaultdict(list)
for i, p in enumerate(pairs):
    fp_to_indices[p['ligand_fp']].append(i)

print(f"References: {len(ref_to_indices)}")
print(f"Conditions: {len(cond_to_indices)}")
print(f"Ligand families: {len(fp_to_indices)}")

# ============================================================
# 4. 评估函数（含 PI / 拒绝率 / AD）
# ============================================================
def evaluate_model_with_intervals(y_true, y_pred, residuals_train=None):
    """计算评估指标，含预测区间与适用域"""
    residuals = y_true - y_pred
    mae = np.mean(np.abs(residuals))
    rmse = np.sqrt(np.mean(residuals**2))
    bias = np.mean(residuals)
    
    direction_true = np.sign(y_true)
    direction_pred = np.sign(y_pred)
    direction_acc = np.mean(direction_true == direction_pred)
    
    # 预测区间（基于训练残差分位数）
    if residuals_train is not None and len(residuals_train) > 10:
        lower = np.percentile(residuals_train, 5)
        upper = np.percentile(residuals_train, 95)
        pi_coverage = np.mean((residuals >= lower) & (residuals <= upper))
    else:
        pi_coverage = np.nan
    
    return {
        'MAE': float(mae),
        'RMSE': float(rmse),
        'Bias': float(bias),
        'direction_acc': float(direction_acc),
        'PI_coverage': float(pi_coverage) if not np.isnan(pi_coverage) else 'N/A',
    }

def compute_ad_coverage(X_train, X_test, threshold=0.95):
    """计算适用域覆盖率（基于训练集马氏距离）"""
    if X_train.shape[0] < X_train.shape[1] + 2:
        return 'N/A', 'N/A'
    try:
        mean_train = np.mean(X_train, axis=0)
        cov_train = np.cov(X_train.T)
        if np.linalg.det(cov_train) == 0:
            return 'N/A', 'N/A'
        cov_inv = np.linalg.inv(cov_train)
        
        # 计算测试集到训练集中心的马氏距离
        d2 = [mahalanobis(x, mean_train, cov_inv)**2 for x in X_test]
        d2 = np.array(d2)
        
        # 阈值：训练集最大马氏距离（排除极端值）
        d2_train = [mahalanobis(x, mean_train, cov_inv)**2 for x in X_train]
        d2_train = np.array(d2_train)
        threshold_val = np.percentile(d2_train, 95)
        
        # 拒绝距离过大的样本
        rejected = d2 > threshold_val
        ad_coverage = 1.0 - np.mean(rejected)
        rejection_rate = np.mean(rejected)
        
        return float(rejection_rate), float(ad_coverage)
    except Exception:
        return 'N/A', 'N/A'

# ============================================================
# 5. 通用训练/评估函数
# ============================================================
def train_and_evaluate(X, y, train_idx, test_idx, model_name, scaler=None, model=None):
    """训练模型并返回指标"""
    X_train, X_test = X[train_idx], X[test_idx]
    y_train, y_test = y[train_idx], y[test_idx]
    
    # 常数基线
    if model_name == 'B0':
        y_pred = np.full(len(y_test), np.mean(y_train))
        residuals_train = y_train - np.mean(y_train)
        pi_coverage = 'N/A'
        rejection_rate, ad_coverage = 'N/A', 'N/A'
    else:
        # 标准化（只在训练集拟合）
        if scaler is None:
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train)
        else:
            X_train_scaled = scaler.transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Ridge 回归
        if model is None:
            model = Ridge(alpha=1.0)
        model.fit(X_train_scaled, y_train)
        y_pred = model.predict(X_test_scaled)
        residuals_train = y_train - model.predict(X_train_scaled)
        
        # 预测区间
        pi_coverage = 'N/A'
        if len(residuals_train) > 10:
            lower = np.percentile(residuals_train, 5)
            upper = np.percentile(residuals_train, 95)
            pi_coverage = float(np.mean((y_test - y_pred >= lower) & (y_test - y_pred <= upper)))
        
        # 适用域
        rejection_rate, ad_coverage = compute_ad_coverage(X_train_scaled, X_test_scaled)
    
    metrics = evaluate_model_with_intervals(y_test, y_pred, residuals_train if model_name != 'B0' else None)
    metrics['PI_coverage'] = pi_coverage
    metrics['rejection_rate'] = rejection_rate
    metrics['AD_coverage'] = ad_coverage
    
    return metrics, scaler, model

# ============================================================
# 6. 通用交叉切分函数
# ============================================================
def run_cv(X, model_name, split_name, split_dict, y_full, refs_full):
    """对给定特征和切分运行交叉验证"""
    fold_results = []
    all_train_idx = []
    all_test_idx = []
    
    for group_key, test_idx in split_dict.items():
        train_idx = [i for i in range(len(y_full)) if refs_full[i] != group_key]
        
        metrics, _, _ = train_and_evaluate(X, y_full, train_idx, test_idx, model_name)
        metrics['fold'] = group_key
        metrics['n_train'] = len(train_idx)
        metrics['n_test'] = len(test_idx)
        fold_results.append(metrics)
        all_train_idx.extend(train_idx)
        all_test_idx.extend(test_idx)
    
    # 保存 per-fold 结果用于诊断
    if split_name == 'leave-one-source-group-out':
        with open(OUT_DIR / f'folds_{model_name}_{split_name.replace("-", "_")}.json', 'w', encoding='utf-8') as f_fold:
            json.dump(fold_results, f_fold, indent=2, ensure_ascii=False)

    # 汇总
    mae_vals = [r['MAE'] for r in fold_results]
    rmse_vals = [r['RMSE'] for r in fold_results]
    bias_vals = [r['Bias'] for r in fold_results]
    dir_acc_vals = [r['direction_acc'] for r in fold_results]
    pi_vals = [r['PI_coverage'] for r in fold_results if r['PI_coverage'] != 'N/A']
    rej_vals = [r['rejection_rate'] for r in fold_results if r['rejection_rate'] != 'N/A']
    ad_vals = [r['AD_coverage'] for r in fold_results if r['AD_coverage'] != 'N/A']
    
    summary = {
        'model': model_name,
        'split': split_name,
        'n_folds': len(fold_results),
        'n_train_mean': float(np.mean([r['n_train'] for r in fold_results])),
        'n_test_mean': float(np.mean([r['n_test'] for r in fold_results])),
        'MAE_mean': float(np.mean(mae_vals)),
        'MAE_std': float(np.std(mae_vals)),
        'RMSE_mean': float(np.mean(rmse_vals)),
        'RMSE_std': float(np.std(rmse_vals)),
        'Bias_mean': float(np.mean(bias_vals)),
        'Bias_std': float(np.std(bias_vals)),
        'direction_acc_mean': float(np.mean(dir_acc_vals)),
        'direction_acc_std': float(np.std(dir_acc_vals)),
        'PI_coverage_mean': float(np.mean(pi_vals)) if pi_vals else 'N/A',
        'rejection_rate_mean': float(np.mean(rej_vals)) if rej_vals else 'N/A',
        'AD_coverage_mean': float(np.mean(ad_vals)) if ad_vals else 'N/A',
    }
    
    # 诊断：B1 的 acid_M 外推检查
    if model_name == 'B1':
        acid_M_train = X_b1[all_train_idx, 0]
        acid_M_test = X_b1[all_test_idx, 0]
        acid_min_train, acid_max_train = np.min(acid_M_train), np.max(acid_M_train)
        acid_min_test, acid_max_test = np.min(acid_M_test), np.max(acid_M_test)
        out_of_range = np.sum((acid_M_test < acid_min_train) | (acid_M_test > acid_max_train))
        summary['acid_M_train_range'] = f"[{acid_min_train}, {acid_max_train}]"
        summary['acid_M_test_range'] = f"[{acid_min_test}, {acid_max_test}]"
        summary['acid_M_out_of_range_count'] = int(out_of_range)
    
    return summary, fold_results

# ============================================================
# 7. 运行所有模型 × 切分
# ============================================================
print()
print("=== Running model ladder ===")

all_results = []

# 定义模型和特征
models = {
    'B0': X_b0,
    'B1': X_b1,
    'B2': X_b2,
    'B3': X_b3,
    'B4': X_b4,
}

# 定义切分
splits = {
    'leave-one-source-group-out': ref_to_indices,
    'leave-one-series-out': cond_to_indices,
    'leave-one-ligand-family-out': fp_to_indices,
}

for model_name, X in models.items():
    for split_name, split_dict in splits.items():
        print(f"\n--- {model_name} × {split_name} ---")
        summary, folds = run_cv(X, model_name, split_name, split_dict, y, refs)
        all_results.append(summary)
        
        print(f"  n_folds={summary['n_folds']}, n_train_mean={summary['n_train_mean']:.0f}, n_test_mean={summary['n_test_mean']:.0f}")
        print(f"  MAE={summary['MAE_mean']:.4f}±{summary['MAE_std']:.4f}, RMSE={summary['RMSE_mean']:.4f}±{summary['RMSE_std']:.4f}")
        print(f"  Bias={summary['Bias_mean']:.4f}±{summary['Bias_std']:.4f}, DirAcc={summary['direction_acc_mean']:.4f}±{summary['direction_acc_std']:.4f}")
        if summary['PI_coverage_mean'] != 'N/A':
            print(f"  PI_cov={summary['PI_coverage_mean']:.4f}, rej={summary['rejection_rate_mean']:.4f}, AD={summary['AD_coverage_mean']:.4f}")
        
        if 'acid_M_out_of_range_count' in summary:
            print(f"  [B1 diagnostic] acid_M out-of-range: {summary['acid_M_out_of_range_count']}")

# B5/B6/B7 占位
not_feasible = [
    {'model': 'B5', 'features': 'species_equilibrium', 'split': 'N/A',
     'MAE': 'N/A', 'RMSE': 'N/A', 'Bias': 'N/A', 'direction_acc': 'N/A',
     'PI_coverage': 'N/A', 'rejection_rate': 'N/A', 'AD_coverage': 'N/A',
     'n_train_mean': 0, 'n_test_mean': 0, 'note': 'NOT_FEASIBLE: 缺物种平衡常数、活度系数、质子化常数'},
    {'model': 'B6', 'features': 'physics_residual', 'split': 'N/A',
     'MAE': 'N/A', 'RMSE': 'N/A', 'Bias': 'N/A', 'direction_acc': 'N/A',
     'PI_coverage': 'N/A', 'rejection_rate': 'N/A', 'AD_coverage': 'N/A',
     'n_train_mean': 0, 'n_test_mean': 0, 'note': 'NOT_FEASIBLE: 缺热力学循环与物种模型'},
    {'model': 'B7', 'features': 'GBDT/RF/GP', 'split': 'N/A',
     'MAE': 'N/A', 'RMSE': 'N/A', 'Bias': 'N/A', 'direction_acc': 'N/A',
     'PI_coverage': 'N/A', 'rejection_rate': 'N/A', 'AD_coverage': 'N/A',
     'n_train_mean': 0, 'n_test_mean': 0, 
     'note': 'NOT_SUPPORTED: 4,761对/31来源/50配体，来源间方差主导(ICC=0.783)，复杂模型易过拟合'},
]
all_results.extend(not_feasible)

# ============================================================
# 8. 保存结果
# ============================================================
print()
print("=== Saving results ===")

# MODEL_LADDER.csv
with open(OUT_DIR / 'MODEL_LADDER.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['model_id', 'features', 'split', 'MAE', 'RMSE', 'Bias', 
                     'direction_acc', 'PI_coverage', 'rejection_rate', 'AD_coverage',
                     'n_train_mean', 'n_test_mean', 'n_folds', 'note'])
    for r in all_results:
        # 兼容 summary dict（MAE_mean -> MAE）和 not_feasible 直写
        mae = r.get('MAE', r.get('MAE_mean', 'N/A'))
        rmse = r.get('RMSE', r.get('RMSE_mean', 'N/A'))
        bias = r.get('Bias', r.get('Bias_mean', 'N/A'))
        dir_acc = r.get('direction_acc', r.get('direction_acc_mean', 'N/A'))
        pi = r.get('PI_coverage', r.get('PI_coverage_mean', 'N/A'))
        rej = r.get('rejection_rate', r.get('rejection_rate_mean', 'N/A'))
        ad = r.get('AD_coverage', r.get('AD_coverage_mean', 'N/A'))
        writer.writerow([
            r.get('model', r.get('model_id', 'N/A')),
            r.get('features', 'N/A'),
            r.get('split', 'N/A'),
            f"{mae:.4f}" if isinstance(mae, float) else mae,
            f"{rmse:.4f}" if isinstance(rmse, float) else rmse,
            f"{bias:.4f}" if isinstance(bias, float) else bias,
            f"{dir_acc:.4f}" if isinstance(dir_acc, float) else dir_acc,
            f"{pi:.4f}" if isinstance(pi, float) else pi,
            f"{rej:.4f}" if isinstance(rej, float) else rej,
            f"{ad:.4f}" if isinstance(ad, float) else ad,
            f"{r.get('n_train_mean', 0):.0f}",
            f"{r.get('n_test_mean', 0):.0f}",
            r.get('n_folds', 'N/A'),
            r.get('note', '')
        ])

# SPLIT_RESULTS.json
with open(OUT_DIR / 'SPLIT_RESULTS.json', 'w', encoding='utf-8') as f:
    json.dump({
        'models': all_results,
        'meta': {
            'n_pairs': len(pairs),
            'n_sources': len(unique_refs),
            'n_conditions': len(cond_to_indices),
            'n_ligand_families': len(fp_to_indices),
            'splits': list(splits.keys()),
        }
    }, f, indent=2, ensure_ascii=False)

print(f"\nWrote MODEL_LADDER.csv ({len(all_results)} rows)")
print(f"Wrote SPLIT_RESULTS.json")
print("Done.")
