#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
D01 ICC 和 leave-one-group-out 交叉验证
"""

import pandas as pd
import numpy as np
from pathlib import Path
from collections import defaultdict
import json

BASE = Path('F:/偷偷做点东西/Critical-Metals-Research-v0.2')
OUT_DIR = BASE / 'outputs/d01_replication'
PAIRS_CSV = OUT_DIR / 'D01_PAIRS.csv'

print("=== D01 ICC + Leave-One-Group-Out ===")

# 1. 加载配对数据
pairs_df = pd.read_csv(PAIRS_CSV)
print(f"D01 配对数: {len(pairs_df)}")
print(f"Group 数: {pairs_df['group_id'].nunique()}")
print(f"提取剂数: {pairs_df['extractant'].nunique()}")

# 2. ICC 计算（一元随机效应 ANOVA）
# 公式：ICC = var_between / (var_between + var_within)
# var_between = (MS_b - MS_w) / n0
# var_within = MS_w

def compute_icc(y, group):
    """计算组内相关系数 ICC(1)"""
    groups = pd.Series(group)
    y = pd.Series(y)
    
    # 计算各组均值和总体均值
    group_means = y.groupby(groups).mean()
    group_sizes = y.groupby(groups).count()
    overall_mean = y.mean()
    
    k = len(group_means)  # 组数
    n0 = (len(y) - group_sizes.sum() / len(group_means)) / (k - 1)  # 有效样本量
    
    # 平方和
    SS_between = sum(group_sizes[g] * (group_means[g] - overall_mean)**2 for g in group_means.index)
    SS_within = sum((y[groups == g] - group_means[g])**2 for g in group_means.index).sum()
    
    # 自由度
    df_between = k - 1
    df_within = len(y) - k
    
    # 均方
    MS_between = SS_between / df_between
    MS_within = SS_within / df_within
    
    # 方差分量
    var_between = (MS_between - MS_within) / n0
    var_within = MS_within
    
    # ICC
    icc = var_between / (var_between + var_within)
    
    return {
        'icc': icc,
        'var_between': var_between,
        'var_within': var_within,
        'MS_between': MS_between,
        'MS_within': MS_within,
        'n0': n0,
        'k_groups': k,
        'n_total': len(y),
        'df_between': df_between,
        'df_within': df_within
    }

# 计算 D01 ICC
icc_result = compute_icc(pairs_df['log_alpha_A_over_B'].values, pairs_df['group_id'].values)
print(f"\n=== D01 ICC ===")
print(f"ICC = {icc_result['icc']:.4f}")
print(f"var_between = {icc_result['var_between']:.4f}")
print(f"var_within = {icc_result['var_within']:.4f}")
print(f"n0 = {icc_result['n0']:.4f}")
print(f"Groups = {icc_result['k_groups']}")

with open(OUT_DIR / 'D01_ICC.json', 'w', encoding='utf-8') as f:
    json.dump(icc_result, f, indent=2, ensure_ascii=False)
print(f"Wrote {OUT_DIR / 'D01_ICC.json'}")

# 3. Leave-one-group-out：B0 vs B1
print("\n=== Leave-One-Group-Out ===")

def prepare_features(df_subset):
    """准备特征"""
    # B0: 常数
    X_b0 = np.ones((len(df_subset), 1))
    
    # B1: 条件-only（pH, concentration_M）
    X_b1 = []
    for _, row in df_subset.iterrows():
        conc = row['concentration_M'] if pd.notna(row['concentration_M']) else 0.0
        X_b1.append([row['pH'], conc])
    X_b1 = np.array(X_b1)
    
    return X_b0, X_b1

def train_and_predict(X_train, y_train, X_test, model_name):
    """训练模型并返回预测值"""
    if model_name == 'B0':
        return np.full(X_test.shape[0], np.mean(y_train))
    
    from sklearn.preprocessing import StandardScaler
    from sklearn.linear_model import Ridge
    
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    model = Ridge(alpha=1.0)
    model.fit(X_train_scaled, y_train)
    return model.predict(X_test_scaled)

def compute_metrics(y_true, y_pred):
    """计算评估指标"""
    residuals = y_true - y_pred
    mae = np.mean(np.abs(residuals))
    rmse = np.sqrt(np.mean(residuals**2))
    bias = np.mean(residuals)
    
    direction_true = np.sign(y_true)
    direction_pred = np.sign(y_pred)
    direction_acc = np.mean(direction_true == direction_pred)
    
    return {
        'MAE': float(mae),
        'RMSE': float(rmse),
        'Bias': float(bias),
        'direction_acc': float(direction_acc),
        'n': len(y_true)
    }

# 按 group_id 划分
group_to_indices = {gid: pairs_df.index[pairs_df['group_id'] == gid].tolist() 
                    for gid in pairs_df['group_id'].unique()}

results = []

for group_id, test_idx in group_to_indices.items():
    train_idx = [i for i in pairs_df.index if i not in test_idx]
    
    train_df = pairs_df.loc[train_idx]
    test_df = pairs_df.loc[test_idx]
    
    if len(test_df) < 2:
        continue
    
    X_b0_train, X_b1_train = prepare_features(train_df)
    X_b0_test, X_b1_test = prepare_features(test_df)
    y_train = train_df['log_alpha_A_over_B'].values
    y_test = test_df['log_alpha_A_over_B'].values
    
    # B0
    y_pred_b0 = train_and_predict(X_b0_train, y_train, X_b0_test, 'B0')
    metrics_b0 = compute_metrics(y_test, y_pred_b0)
    metrics_b0['model'] = 'B0'
    metrics_b0['group_id'] = group_id
    results.append(metrics_b0)
    
    # B1（只在有浓度数据时）
    if train_df['concentration_M'].notna().sum() > 0 and test_df['concentration_M'].notna().sum() > 0:
        y_pred_b1 = train_and_predict(X_b1_train, y_train, X_b1_test, 'B1')
        metrics_b1 = compute_metrics(y_test, y_pred_b1)
        metrics_b1['model'] = 'B1'
        metrics_b1['group_id'] = group_id
        results.append(metrics_b1)

results_df = pd.DataFrame(results)

# 汇总
print("\n=== 汇总结果 ===")
for model in ['B0', 'B1']:
    model_results = results_df[results_df['model'] == model]
    if len(model_results) > 0:
        print(f"\n{model}:")
        print(f"  MAE: {model_results['MAE'].mean():.4f} ± {model_results['MAE'].std():.4f}")
        print(f"  RMSE: {model_results['RMSE'].mean():.4f} ± {model_results['RMSE'].std():.4f}")
        print(f"  Bias: {model_results['Bias'].mean():.4f} ± {model_results['Bias'].std():.4f}")
        print(f"  DirAcc: {model_results['direction_acc'].mean():.4f} ± {model_results['direction_acc'].std():.4f}")
        print(f"  n_folds: {len(model_results)}")

# 保存
results_df.to_csv(OUT_DIR / 'D01_LEAVE_ONE_GROUP_OUT.csv', index=False, encoding='utf-8')
print(f"\nWrote {OUT_DIR / 'D01_LEAVE_ONE_GROUP_OUT.csv'}")

# 4. 对比 D16
print("\n=== D01 vs D16 对比 ===")
print(f"D01 ICC = {icc_result['icc']:.4f}（组间方差占比）")
print(f"D16 ICC = 0.4919（全数据集，31 组）")
print(f"D01 配对数 = {len(pairs_df)}")
print(f"D16 配对数 = 4761")

print(f"\n=== 完成 ===")
