#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
C217 B1_no_lnc: 条件-only 去掉 ln_conc_mM

CALIBER_CARD（zip 7 字段）
1. 量: 目标 = signed logα = logD_A − logD_B（log10）；评价量 = MAE / RMSE / Bias / 方向准确率。
2. 比较方向: A = 原子序数较小者；logα > 0 表示偏好较轻的 A。不取绝对值、不反转。
3. 符号约定: log10；logD = log10(D)；alpha = D_A / D_B。
4. 统计: leave-one-source-group-out（31 折）；与原 B1 同一切分、仅去掉 ln_conc_mM 一个特征。
5. 来源: outputs/c211/PAIRS_REBUILT.csv（STRICT_SINGLE_PROXY，4,761 对）；源自 D16 au2c00122_si_002.xlsx（SHA e0e5df5a89f72496...）。
6. 独立 n: 31 个 source reference。
7. 阈值: 无预定义显著性阈值；用于量化 ln_conc_mM 的边际贡献（实测仅 +1.6%，因与其他来源常量共线）。

局限: 只回答「去掉 lnc 改善多少」，不能单独推断 lnc 的因果作用（见 B1_DECOMPOSITION_CORRECTION.md）。
"""
import os
import sys
import json
import csv
import hashlib
from pathlib import Path
from collections import defaultdict

import numpy as np
import openpyxl
from scipy.spatial.distance import mahalanobis
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge

os.environ['PYTHONIOENCODING'] = 'utf-8'

BASE = Path('F:/偷偷做点东西/Critical-Metals-Research-v0.2')
PAIRS_CSV = BASE / 'outputs/c211/PAIRS_REBUILT.csv'
XLSX = BASE / 'datasets/raw/D16/au2c00122_si_002.xlsx'
OUT_DIR = BASE / 'outputs/c217'

print("=== C217 B1_no_lnc ===")

# 1. 加载数据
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

# 2. 构建特征
print("=== Building features ===")

# B0: 常数
X_b0 = np.ones((len(pairs), 1))

# B1: 条件-only（含 ln_conc_mM）
condition_features_full = []
for p in pairs:
    features = [
        float(p['acid_M']),
        float(p['temperature_K']),
        float(p['ligand_conc_mM']),
        float(p['solvent_a_ratio']),
        float(p['solvent_b_ratio']),
        float(p['ln_conc_mM']) if p['ln_conc_mM'] else 0.0,
    ]
    condition_features_full.append(features)
X_b1 = np.array(condition_features_full)

# B1_no_lnc: 条件-only（去掉 ln_conc_mM）
condition_features_no_lnc = []
for p in pairs:
    features = [
        float(p['acid_M']),
        float(p['temperature_K']),
        float(p['ligand_conc_mM']),
        float(p['solvent_a_ratio']),
        float(p['solvent_b_ratio']),
        # 去掉 ln_conc_mM
    ]
    condition_features_no_lnc.append(features)
X_b1_no_lnc = np.array(condition_features_no_lnc)

print(f"Feature dimensions: B0={X_b0.shape}, B1={X_b1.shape}, B1_no_lnc={X_b1_no_lnc.shape}")

# 3. 切分定义
ref_to_indices = defaultdict(list)
for i, p in enumerate(pairs):
    ref_to_indices[p['reference']].append(i)

print(f"References: {len(ref_to_indices)}")

# 4. 训练与预测函数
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

def evaluate_model(y_true, y_pred, residuals_train=None):
    """计算评估指标"""
    residuals = y_true - y_pred
    mae = np.mean(np.abs(residuals))
    rmse = np.sqrt(np.mean(residuals**2))
    bias = np.mean(residuals)
    
    direction_true = np.sign(y_true)
    direction_pred = np.sign(y_pred)
    direction_acc = np.mean(direction_true == direction_pred)
    
    result = {
        'MAE': float(mae),
        'RMSE': float(rmse),
        'Bias': float(bias),
        'direction_acc': float(direction_acc),
    }
    
    # PI coverage
    if residuals_train is not None and len(residuals_train) > 10:
        lower = np.percentile(residuals_train, 5)
        upper = np.percentile(residuals_train, 95)
        pi_coverage = float(np.mean((residuals >= lower) & (residuals <= upper)))
        result['PI_coverage'] = pi_coverage
    
    return result

# 5. 运行 leave-one-source-group-out
print("\n=== Leave-One-Source-Group-Out ===")

results = []

for model_name, X in [('B0', X_b0), ('B1', X_b1), ('B1_no_lnc', X_b1_no_lnc)]:
    print(f"\n{model_name}:")
    fold_results = []
    
    for ref, test_idx in ref_to_indices.items():
        train_idx = [i for i in range(len(y)) if i not in test_idx]
        
        if len(train_idx) < 5 or len(test_idx) < 2:
            continue
        
        X_train, X_test = X[train_idx], X[test_idx]
        y_train, y_test = y[train_idx], y[test_idx]
        
        y_pred = train_and_predict(X_train, y_train, X_test, model_name)
        
        # Get training residuals for PI
        if model_name != 'B0':
            y_train_pred = train_and_predict(X_train, y_train, X_train, model_name)
            residuals_train = y_train - y_train_pred
        else:
            residuals_train = None
        
        metrics = evaluate_model(y_test, y_pred, residuals_train)
        metrics['fold'] = ref
        metrics['n_train'] = len(train_idx)
        metrics['n_test'] = len(test_idx)
        fold_results.append(metrics)
    
    if fold_results:
        mae_vals = [r['MAE'] for r in fold_results]
        rmse_vals = [r['RMSE'] for r in fold_results]
        bias_vals = [r['Bias'] for r in fold_results]
        dir_acc_vals = [r['direction_acc'] for r in fold_results]
        pi_vals = [r['PI_coverage'] for r in fold_results if 'PI_coverage' in r]
        
        summary = {
            'model': model_name,
            'n_folds': len(fold_results),
            'MAE_mean': float(np.mean(mae_vals)),
            'MAE_std': float(np.std(mae_vals)),
            'RMSE_mean': float(np.mean(rmse_vals)),
            'RMSE_std': float(np.std(rmse_vals)),
            'Bias_mean': float(np.mean(bias_vals)),
            'Bias_std': float(np.std(bias_vals)),
            'direction_acc_mean': float(np.mean(dir_acc_vals)),
            'direction_acc_std': float(np.std(dir_acc_vals)),
            'PI_coverage_mean': float(np.mean(pi_vals)) if pi_vals else None,
        }
        
        results.append(summary)
        
        print(f"  n_folds={summary['n_folds']}")
        print(f"  MAE={summary['MAE_mean']:.4f} ± {summary['MAE_std']:.4f}")
        print(f"  RMSE={summary['RMSE_mean']:.4f} ± {summary['RMSE_std']:.4f}")
        print(f"  Bias={summary['Bias_mean']:.4f} ± {summary['Bias_std']:.4f}")
        print(f"  DirAcc={summary['direction_acc_mean']:.4f} ± {summary['direction_acc_std']:.4f}")
        if summary['PI_coverage_mean']:
            print(f"  PI_coverage={summary['PI_coverage_mean']:.4f}")

# 6. 对比
print("\n=== 对比 ===")
for r in results:
    print(f"{r['model']}: MAE={r['MAE_mean']:.4f}")

# 计算相对 B0 的变化
b0_mae = [r['MAE_mean'] for r in results if r['model'] == 'B0'][0]
for r in results:
    if r['model'] != 'B0':
        diff = r['MAE_mean'] - b0_mae
        pct = diff / b0_mae * 100
        print(f"{r['model']} vs B0: +{diff:.4f} ({pct:+.1f}%)")

# 7. 保存
with open(OUT_DIR / 'B1_NO_LNC_RESULTS.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
print(f"\nWrote {OUT_DIR / 'B1_NO_LNC_RESULTS.json'}")

print("\n=== Done ===")
