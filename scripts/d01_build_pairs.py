#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
D01 配对重建：独立复制 C217 核心结论
"""

import pandas as pd
import numpy as np
from pathlib import Path
from collections import defaultdict
import json

BASE = Path('F:/偷偷做点东西/Critical-Metals-Research-v0.2')
D01_CSV = BASE / 'datasets/raw/D01/ree_lgD_pH_data_clean.csv'
OUT_DIR = BASE / 'outputs/d01_replication'
OUT_DIR.mkdir(parents=True, exist_ok=True)

print("=== D01 配对重建 ===")

# 1. 加载数据
df = pd.read_csv(D01_CSV)
print(f"D01 原始数据: {len(df)} 行")

# 2. 稀土原子序数映射
atomic_numbers = {
    'La': 57, 'Ce': 58, 'Pr': 59, 'Nd': 60, 'Pm': 61,
    'Sm': 62, 'Eu': 63, 'Gd': 64, 'Tb': 65, 'Dy': 66,
    'Ho': 67, 'Er': 68, 'Tm': 69, 'Yb': 70, 'Lu': 71
}

# 只保留已知原子序数的稀土
df['atomic_num'] = df['ree'].map(atomic_numbers)
df = df.dropna(subset=['atomic_num'])
print(f"有效 REE 数据: {len(df)} 行")

# 3. 处理 concentration_M 缺失
df['concentration_M_filled'] = df['concentration_M'].fillna(-999)  # 用特殊值标记缺失

# 4. 构建条件键
# 条件键 = extractant × concentration_M × pH × group_id
df['condition_key'] = (
    df['extractant'].astype(str) + '|' +
    df['concentration_M_filled'].astype(str) + '|' +
    df['pH'].astype(str) + '|' +
    df['group_id'].astype(str)
)

print(f"唯一条件键: {df['condition_key'].nunique()}")

# 5. 构建配对
pairs = []
pair_id = 0

for cond_key, group in df.groupby('condition_key'):
    # 获取该条件下的所有 REE
    rees = group[['ree', 'atomic_num', 'lg_D']].to_dict('records')
    
    if len(rees) < 2:
        continue
    
    # 构建所有 REE 对（固定方向：A=原子序数小，B=大）
    for i in range(len(rees)):
        for j in range(i + 1, len(rees)):
            ree_a, ree_b = rees[i], rees[j]
            
            # 固定方向：A = 轻稀土，B = 重稀土
            if ree_a['atomic_num'] < ree_b['atomic_num']:
                metal_A, metal_B = ree_a['ree'], ree_b['ree']
                lg_D_A, lg_D_B = ree_a['lg_D'], ree_b['lg_D']
            else:
                metal_A, metal_B = ree_b['ree'], ree_a['ree']
                lg_D_A, lg_D_B = ree_b['lg_D'], ree_a['lg_D']
            
            # 计算 logα
            log_alpha = lg_D_A - lg_D_B
            
            # 分级：D01 无温度/相比/离子强度，最高只能 APPROX_MATCHED
            pair_tier = 'APPROX_MATCHED'
            
            # 解析条件键
            parts = cond_key.split('|')
            extractant = parts[0]
            concentration_M = float(parts[1]) if parts[1] != '-999' else None
            pH = float(parts[2])
            group_id = int(parts[3])
            
            pairs.append({
                'pair_id': pair_id,
                'condition_key': cond_key,
                'group_id': group_id,
                'extractant': extractant,
                'concentration_M': concentration_M,
                'pH': pH,
                'metal_A': metal_A,
                'metal_B': metal_B,
                'lg_D_A': lg_D_A,
                'lg_D_B': lg_D_B,
                'log_alpha_A_over_B': log_alpha,
                'pair_tier': pair_tier
            })
            pair_id += 1

print(f"总配对数: {len(pairs)}")

# 转换为 DataFrame
pairs_df = pd.DataFrame(pairs)

# 6. 统计
print("\n=== 统计 ===")
print(f"涉及 group_id 数: {pairs_df['group_id'].nunique()}")
print(f"涉及稀土对数: {pairs_df[['metal_A', 'metal_B']].apply(tuple, axis=1).nunique()}")
print(f"配对分级分布:")
print(pairs_df['pair_tier'].value_counts())

# 保存
pairs_df.to_csv(OUT_DIR / 'D01_PAIRS.csv', index=False, encoding='utf-8')
print(f"\nWrote {OUT_DIR / 'D01_PAIRS.csv'}")

# 7. 详细统计
print("\n=== 详细统计 ===")
print(f"唯一条件键数: {pairs_df['condition_key'].nunique()}")
print(f"唯一萃取剂数: {pairs_df['extractant'].nunique()}")

# Top 10 稀土对
print("\nTop 10 稀土对:")
metal_pairs = pairs_df['metal_A'] + '/' + pairs_df['metal_B']
print(metal_pairs.value_counts().head(10))

# Group 分布
print("\nGroup 分布 (Top 10):")
print(pairs_df['group_id'].value_counts().head(10))

print(f"\n=== 完成 ===")
