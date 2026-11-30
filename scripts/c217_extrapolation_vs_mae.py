#!/usr/bin/env python3
"""
C217 §四 诊断续：条件外推比例 vs B3 MAE 恶化量 相关性

CALIBER_CARD（zip 7 字段）
1. 量: 外推比例（0–1）与 B3−B2 的 MAE 恶化量（logα 单位）；相关系数 r 与其 p 值。
2. 比较方向: 外推 vs 非外推来源的 MAE 定向比较；不反转。
3. 符号约定: log10；logα = logD_A − logD_B，A = 原子序数较小者。
4. 统计: Pearson 相关（scipy.stats）；按来源计算外推比例；未做多重检验（仅一对变量）。
5. 来源: outputs/c217/folds_*.json + outputs/c211/PAIRS_REBUILT.csv；源自 D16 xlsx（SHA e0e5df5a89f72496...）。
6. 独立 n: 31 个 source reference。
7. 阈值: 无预定义显著性阈值；外推定义 = 超出训练集该条件的 min-max 范围。

局限: 仅 5/31 来源存在外推（比例中位 0%）；结论限于「条件值超出训练范围时」，不可推广为「条件无用」。
"""

import json
import pandas as pd
import numpy as np
from pathlib import Path
from scipy import stats

OUT_DIR = Path(__file__).parent.parent / 'outputs' / 'c217'

# 1. 加载 per-fold 结果
with open(OUT_DIR / 'folds_B2_leave_one_source_group_out.json', 'r', encoding='utf-8') as f:
    folds_b2 = json.load(f)
with open(OUT_DIR / 'folds_B3_leave_one_source_group_out.json', 'r', encoding='utf-8') as f:
    folds_b3 = json.load(f)

# 2. 加载条件外推结果
df_extrap = pd.read_csv(OUT_DIR / 'CONDITION_EXTRAPOLATION.csv')

# 3. 提取每个来源的 B2/B3 MAE
folds_b2_map = {r['fold']: r['MAE'] for r in folds_b2}
folds_b3_map = {r['fold']: r['MAE'] for r in folds_b3}

rows = []
for source in df_extrap['source']:
    b2_mae = folds_b2_map.get(str(source), np.nan)
    b3_mae = folds_b3_map.get(str(source), np.nan)
    extrap_ratio = df_extrap[df_extrap['source'] == source]['any_condition_extrap_ratio'].values[0]
    mae_delta = b3_mae - b2_mae  # B3 - B2, positive means B3 worse
    
    rows.append({
        'source': source,
        'B2_MAE': b2_mae,
        'B3_MAE': b3_mae,
        'MAE_delta_B3_minus_B2': mae_delta,
        'any_condition_extrap_ratio': extrap_ratio,
    })

df_corr = pd.DataFrame(rows)

# 4. 计算相关性（Pearson r）
valid = df_corr.dropna(subset=['MAE_delta_B3_minus_B2', 'any_condition_extrap_ratio'])
if len(valid) > 2:
    r, p = stats.pearsonr(valid['any_condition_extrap_ratio'], valid['MAE_delta_B3_minus_B2'])
    rho, p_spearman = stats.spearmanr(valid['any_condition_extrap_ratio'], valid['MAE_delta_B3_minus_B2'])
else:
    r, p, rho, p_spearman = np.nan, np.nan, np.nan, np.nan

print("=== Condition Extrapolation vs B3 MAE Degradation ===")
print(f"Pearson r = {r:.4f}, p = {p:.4f}")
print(f"Spearman ρ = {rho:.4f}, p = {p_spearman:.4f}")

# 5. 输出排序表
df_corr_sorted = df_corr.sort_values('any_condition_extrap_ratio', ascending=False)
df_corr_sorted.to_csv(OUT_DIR / 'EXTRAPOLATION_VS_MAE_DEGRADATION.csv', index=False, encoding='utf-8')
print(f"\nWrote {OUT_DIR / 'EXTRAPOLATION_VS_MAE_DEGRADATION.csv'}")

print("\n=== Top 10 sources by extrapolation ratio ===")
print(df_corr_sorted.head(10).to_string(index=False))

print("\n=== Summary ===")
print(f"Sources with extrapolation: {(df_corr['any_condition_extrap_ratio'] > 0).sum()}/{len(df_corr)}")
print(f"Mean MAE degradation (B3-B2) for extrapolated sources: {df_corr[df_corr['any_condition_extrap_ratio'] > 0]['MAE_delta_B3_minus_B2'].mean():.4f}")
print(f"Mean MAE degradation (B3-B2) for non-extrapolated sources: {df_corr[df_corr['any_condition_extrap_ratio'] == 0]['MAE_delta_B3_minus_B2'].mean():.4f}")

# 6. 判断结论
if p < 0.05 and r > 0.3:
    conclusion = "STRUCTURAL_EXTRAPOLATION: 条件外推与 MAE 恶化显著相关，B3 变差是结构性外推"
elif p < 0.05 and r < -0.3:
    conclusion = "INVERSE: 负相关（异常）"
elif p >= 0.05:
    conclusion = "NO_CORRELATION: 外推比例与 MAE 恶化不相关，B3 变差另有原因（条件共线性 / 来源身份混淆）"
else:
    conclusion = "WEAK_CORRELATION: 弱相关，需更多数据确认"

print(f"\nConclusion: {conclusion}")

with open(OUT_DIR / 'EXTRAPOLATION_DIAGNOSIS.txt', 'w', encoding='utf-8') as f:
    f.write(f"C217 §四 诊断结论\n")
    f.write(f"=================\n\n")
    f.write(f"Pearson r = {r:.4f}, p = {p:.4f}\n")
    f.write(f"Spearman ρ = {rho:.4f}, p = {p_spearman:.4f}\n\n")
    f.write(f"Sources with extrapolation: {(df_corr['any_condition_extrap_ratio'] > 0).sum()}/{len(df_corr)}\n")
    f.write(f"Mean MAE degradation (B3-B2) for extrapolated sources: {df_corr[df_corr['any_condition_extrap_ratio'] > 0]['MAE_delta_B3_minus_B2'].mean():.4f}\n")
    f.write(f"Mean MAE degradation (B3-B2) for non-extrapolated sources: {df_corr[df_corr['any_condition_extrap_ratio'] == 0]['MAE_delta_B3_minus_B2'].mean():.4f}\n\n")
    f.write(f"Conclusion: {conclusion}\n")

print(f"\nWrote {OUT_DIR / 'EXTRAPOLATION_DIAGNOSIS.txt'}")
print("\nDone.")
