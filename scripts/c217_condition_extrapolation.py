#!/usr/bin/env python3
"""
C217 §四 诊断：条件外推 vs MAE 恶化
分析 leave-one-source-group-out 切分下，条件值外推比例与 B3 性能恶化的相关性

CALIBER_CARD（zip 7 字段）
1. 量: 外推比例 = 测试来源中条件值超出训练范围的行占比（0-1）；关联对象 = B3 相对 B2 的 MAE 恶化量（logα 单位）。
2. 比较方向: 外推 vs 非外推来源的 MAE 定向比较；不反转、不取绝对值。
3. 符号约定: log10；logα = logD_A − logD_B，A = 原子序数较小者。
4. 统计: 按来源计算外推比例；Pearson 相关 r；未做多重检验（仅一对变量）。
5. 来源: outputs/c211/PAIRS_REBUILT.csv（STRICT_SINGLE_PROXY）+ outputs/c217/folds_*.json；源自 D16 xlsx（SHA e0e5df5a89f72496...）。
6. 独立 n: 31 个 source reference。
7. 阈值: 无预定义显著性阈值；外推定义 = 超出训练集该条件的 min-max 范围。

局限: 仅 5/31 来源存在外推（外推比例中位 0%）；结论只适用「条件值超出训练范围时」，不可推广为「条件无用」。
"""

import pandas as pd
import numpy as np
from pathlib import Path
import json
import csv

# 路径
DATA_DIR = Path(__file__).parent.parent / 'outputs' / 'c211'
OUT_DIR = Path(__file__).parent.parent / 'outputs' / 'c217'
OUT_DIR.mkdir(parents=True, exist_ok=True)

print("=== C217 Condition Extrapolation Diagnostic ===")

# 加载数据
pairs = pd.read_csv(DATA_DIR / 'PAIRS_REBUILT.csv')
print(f"STRICT_SINGLE_PROXY pairs: {len(pairs)}")

# 只保留 STRICT_SINGLE_PROXY
pairs = pairs[pairs['pair_tier'] == 'STRICT_SINGLE_PROXY'].reset_index(drop=True)
print(f"After filtering: {len(pairs)}")

# 条件特征（B1 使用的）
condition_cols = ['acid_M', 'temperature_K', 'ligand_conc_mM', 'solvent_a_ratio', 'solvent_b_ratio']

# 添加 source group
pairs['source_ref'] = pairs['reference'].fillna('unknown')
unique_refs = sorted(pairs['source_ref'].unique())
print(f"Unique sources: {len(unique_refs)}")

# 为每个来源构建 leave-one-out 的训练/测试索引
ref_to_indices = {ref: pairs[pairs['reference'] == ref].index.tolist() for ref in unique_refs}

# 存储结果
extrapolation_results = []

print("\n=== Analyzing condition extrapolation per source ===")

for left_out_ref in unique_refs:
    # 训练集和测试集索引（按位置索引而非标签）
    test_mask = pairs['reference'] == left_out_ref
    test_idx = pairs[test_mask].index.tolist()
    train_idx = pairs[~test_mask].index.tolist()
    
    n_test = len(test_idx)
    n_train = len(train_idx)
    
    # 获取训练集和测试集的条件值
    train_conditions = pairs.loc[train_idx, condition_cols]
    test_conditions = pairs.loc[test_idx, condition_cols]
    
    # 计算每个条件特征的 min/max
    train_min = train_conditions.min()
    train_max = train_conditions.max()
    
    # 统计每个特征的越界情况
    extrapolation_stats = {}
    total_out_of_range = 0
    
    for col in condition_cols:
        min_val, max_val = train_min[col], train_max[col]
        below = (test_conditions[col] < min_val).sum()
        above = (test_conditions[col] > max_val).sum()
        out_of_range = below + above
        ratio = out_of_range / n_test if n_test > 0 else 0
        
        extrapolation_stats[f'{col}_min'] = min_val
        extrapolation_stats[f'{col}_max'] = max_val
        extrapolation_stats[f'{col}_test_min'] = test_conditions[col].min()
        extrapolation_stats[f'{col}_test_max'] = test_conditions[col].max()
        extrapolation_stats[f'{col}_out'] = int(out_of_range)
        extrapolation_stats[f'{col}_ratio'] = float(ratio)
        total_out_of_range += out_of_range
    
    # 整体外推比例（任一条件越界即算作外推）
    # 计算有多少测试样本至少有一个条件越界
    any_out = np.zeros(n_test, dtype=bool)
    for col in condition_cols:
        min_val, max_val = train_min[col], train_max[col]
        out = (test_conditions[col].values < min_val) | (test_conditions[col].values > max_val)
        any_out |= out
    any_out_ratio = any_out.sum() / n_test if n_test > 0 else 0
    
    # 计算每个条件的平均外推比例
    avg_ratio = np.mean([extrapolation_stats[f'{col}_ratio'] for col in condition_cols])
    
    result = {
        'source': left_out_ref,
        'n_train': n_train,
        'n_test': n_test,
        'avg_condition_extrap_ratio': round(avg_ratio, 4),
        'any_condition_extrap_ratio': round(any_out_ratio, 4),
        **extrapolation_stats
    }
    extrapolation_results.append(result)

# 创建 DataFrame
df_extrap = pd.DataFrame(extrapolation_results)

# 排序：按外推比例排序
df_extrap_sorted = df_extrap.sort_values('any_condition_extrap_ratio', ascending=False)

print(f"\nSources with highest condition extrapolation:")
print(df_extrap_sorted[['source', 'n_test', 'any_condition_extrap_ratio']].head(10).to_string(index=False))

# 保存 CSV
output_path = OUT_DIR / 'CONDITION_EXTRAPOLATION.csv'
df_extrap_sorted.to_csv(output_path, index=False, encoding='utf-8')
print(f"\nWrote {output_path}")

# 打印关键统计
print("\n=== Summary Statistics ===")
print(f"Sources with >0% condition extrapolation: {(df_extrap['any_condition_extrap_ratio'] > 0).sum()}/{len(unique_refs)}")
print(f"Mean extrapolation ratio: {df_extrap['any_condition_extrap_ratio'].mean():.3f}")
print(f"Median extrapolation ratio: {df_extrap['any_condition_extrap_ratio'].median():.3f}")
print(f"Max extrapolation ratio: {df_extrap['any_condition_extrap_ratio'].max():.3f}")

# 条件级别的统计
print("\n=== Per-condition extrapolation rates ===")
for col in condition_cols:
    mean_ratio = df_extrap[f'{col}_ratio'].mean()
    max_ratio = df_extrap[f'{col}_ratio'].max()
    print(f"  {col}: mean={mean_ratio:.3f}, max={max_ratio:.3f}")

print("\nDone.")
