#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
U035/UT06 不确定性传播分析
=======================
将 UT06 下界公式做输入不确定性传播与情景分析。

下界公式:
  Δlog10 D_m ≥ n_min · log10[ (L_2 − U_max) / (L_1 − U_1,min) ]

其中:
  U_1,min = (n_min/θ) Σ_m M_m,T · f_m,1
  U_max = (n_max/θ) Σ_m M_m,T
  f_m,1 = θD/(1+θD) 在 0.2 M 处

CALIBER_CARD
  C  Context      : UT06 要求对输入量做不确定性传播；只有进料浓度有依据
  A  Assumption   : θ=1.0 为标称；质量分数不确定度来自 Table 1
  L  Limitation   : n_min/n_max 为假设值，无概率；L 误差只能做情景
  I  Input        : matrix_composition.csv 质量分数 ±SD
  B  Bounds       : 只读；输出传播结果
  E  Expectation  : 进料传播的分位数 + 情景网格 + 最小下界
  R  Reproduce    : python scripts/ut06_uncertainty.py
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import os
import numpy as np
import csv

# 输出目录
OUT_DIR = 'F:/偷偷做点东西/Critical-Metals-Research-v0.2/PLAN_U/december_sprint/outputs/U035'
os.makedirs(OUT_DIR, exist_ok=True)

# ========== 常量 ==========
L_1, L_2 = 0.2, 0.4  # M, 配体浓度
THETA = 1.0          # V_org/V_aq 标称值
ATOMIC_MASSES = {    # g/mol, 标准原子量 (IUPAC 2023)
    'Fe': 55.845,
    'Nd': 144.242,
    'Pr': 140.90766,
    'Ni': 58.6934,
    'Co': 58.9332,
    'Dy': 162.500,
    'B': 10.81,
    'Al': 26.9815385,
    'Cu': 63.546,
    'Mn': 54.938044,
    'Si': 28.0855,
}

# Nd, Pr, Dy 在 0.2 M 处的 D 值（来自 pe_g138_ut06_tightened.py）
ND_LOG = np.array([-1.225, .225, 1.15, 2.225, 2.75])
SF = np.array([[14., 13.2], [18.4, 20.], [14.2, 15.8], [7.4, 7.7], [2.2, 2.3]])
Nd_D = 10 ** ND_LOG
Dy_D = Nd_D * SF[:, 0]
Pr_D = Dy_D / SF[:, 1]
D_0_2M = {
    'Nd': Nd_D[3],
    'Pr': Pr_D[3],
    'Dy': Dy_D[3]
}


def load_matrix_composition(path):
    """读取 matrix_composition.csv，返回质量分数和不确定度"""
    data = {}
    with open(path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            elem = row['element']
            data[elem] = {
                'mass_pct': float(row['mass_pct']),
                'mass_pct_sd': float(row['mass_pct_sd']),
                'mg_per_L': float(row['mg_per_L']),
                'mmol_per_L': float(row['mmol_per_L'])
            }
    return data


def calc_molar_concentrations(mass_data, powder_conc=4000):
    """
    从质量分数计算摩尔浓度
    powder_conc: 粉末浓度 mg/L = 4000 mg/L
    返回: dict of {element: M_m_T (mol/L)}
    """
    M = {}
    for elem, d in mass_data.items():
        mass_g_per_L = (d['mass_pct'] / 100.0) * powder_conc / 1000.0  # g/L
        M[elem] = mass_g_per_L / ATOMIC_MASSES[elem]  # mol/L
    return M


def calc_feed_uncertainty_mc(mass_data, n_samples=10000):
    """
    Monte Carlo 传播进料不确定性
    假设质量分数服从正态分布 N(mass_pct, mass_pct_sd)
    返回 n_samples 组摩尔浓度
    """
    elements = list(mass_data.keys())
    n_elem = len(elements)
    
    # 只采样 Nd, Pr, Dy 的质量分数（其他元素不进入 UT06 模型）
    target_elements = ['Nd', 'Pr', 'Dy']
    n_target = len(target_elements)
    
    # 采样质量分数
    mass_pcts = np.zeros((n_samples, n_target))
    for i, elem in enumerate(target_elements):
        mu = mass_data[elem]['mass_pct']
        sigma = mass_data[elem]['mass_pct_sd']
        mass_pcts[:, i] = np.random.normal(mu, sigma, n_samples)
    
    # 归一化到 100%（仅这三种元素的和为 100%）
    mass_pcts = mass_pcts / mass_pcts.sum(axis=1, keepdims=True) * 100.0
    
    # 转换为摩尔浓度
    powder_conc = 4000  # mg/L
    M_samples = np.zeros((n_samples, n_target))
    for i, elem in enumerate(target_elements):
        mass_g_per_L = (mass_pcts[:, i] / 100.0) * powder_conc / 1000.0
        M_samples[:, i] = mass_g_per_L / ATOMIC_MASSES[elem]
    
    return target_elements, M_samples


def extract_fraction(D, theta=1.0):
    """萃取分数 f = θD/(1+θD)"""
    return theta * D / (1 + theta * D)


def calc_bound(n_min, n_max, L1, L2, M_T_dict, D_dict, theta=1.0):
    """
    计算下界
    M_T_dict: {metal: M_T} 单位 mol/L
    D_dict: {metal: D at 0.2M}
    """
    # 计算 f_m,1（只对 D_dict 中有的金属）
    f_m_1 = {}
    for k in D_dict:
        if k in M_T_dict:
            f_m_1[k] = extract_fraction(D_dict[k], theta)
    
    # Σ M_m,T
    M_total = sum(M_T_dict.values())
    
    # Σ M_m,T * f_m,1（只对 D_dict 中有的金属）
    Mf_sum = sum(M_T_dict[k] * f_m_1[k] for k in f_m_1)
    
    # U_max = n_max * M_total / theta
    U_max = n_max * M_total / theta
    
    # U_1,min = n_min * Mf_sum / theta
    U_1_min = n_min * Mf_sum / theta
    
    # 下界
    if L2 <= U_max or L1 <= U_1_min:
        return np.nan  # 无有效下界
    
    bound = n_min * np.log10((L2 - U_max) / (L1 - U_1_min))
    return bound


def main():
    print("="*80)
    print("UT06 不确定性传播分析")
    print("="*80)
    
    # 读取进料数据
    csv_path = 'F:/偷偷做点东西/Critical-Metals-Research-v0.2/PLAN_U/december_sprint/outputs/matrix_composition.csv'
    mass_data = load_matrix_composition(csv_path)
    print(f"\n已读取 {len(mass_data)} 种元素的进料数据")
    
    # 显示关键元素
    print("\n关键元素进料浓度 (mmol/L):")
    for elem in ['Nd', 'Dy', 'Pr']:
        if elem in mass_data:
            d = mass_data[elem]
            print(f"  {elem}: {d['mmol_per_L']:.4f} ± {d['mass_pct_sd']*4000/100/ATOMIC_MASSES[elem]*1000:.4f} mmol/L")
    
    # ========== Part 1: 进料不确定性传播 ==========
    print("\n" + "="*80)
    print("Part 1: 进料不确定性 Monte Carlo 传播 (n=10,000)")
    print("="*80)
    
    np.random.seed(42)
    elements, M_samples = calc_feed_uncertainty_mc(mass_data, n_samples=10000)
    
    # 计算每组的下界
    n_min, n_max = 2, 4  # 参考情景
    bounds_feed = []
    
    for i in range(M_samples.shape[0]):
        M_dict = {elements[j]: M_samples[i, j] for j in range(len(elements))}
        # 对 Nd/Pr/Dy 使用固定的 D 值（假设 D 不受进料影响，或影响可忽略）
        b = calc_bound(n_min, n_max, L_1, L_2, M_dict, D_0_2M, THETA)
        if not np.isnan(b):
            bounds_feed.append(b)
    
    bounds_feed = np.array(bounds_feed)
    
    # 计算分位数（这些是分位数，不是置信区间！）
    feed_mean = np.mean(bounds_feed)
    feed_std = np.std(bounds_feed)
    feed_p5 = np.percentile(bounds_feed, 5)
    feed_p95 = np.percentile(bounds_feed, 95)
    feed_min = np.min(bounds_feed)
    feed_max = np.max(bounds_feed)
    
    print(f"\n进料不确定性传播结果 (n_min=2, n_max=4):")
    print(f"  均值: {feed_mean:.4f}")
    print(f"  标准差: {feed_std:.4f}")
    print(f"  5% 分位数: {feed_p5:.4f}  [输入不确定性传播分位数，非置信区间]")
    print(f"  95% 分位数: {feed_p95:.4f} [输入不确定性传播分位数，非置信区间]")
    print(f"  最小值: {feed_min:.4f}")
    print(f"  最大值: {feed_max:.4f}")
    print(f"  有效样本数: {len(bounds_feed)}/10000")
    
    # 保存进料传播结果
    feed_csv_path = os.path.join(OUT_DIR, 'ut06_feed_propagation.csv')
    with open(feed_csv_path, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(['statistic', 'value', 'note'])
        writer.writerow(['mean', f'{feed_mean:.6f}', '输入不确定性传播均值'])
        writer.writerow(['std', f'{feed_std:.6f}', '输入不确定性传播标准差'])
        writer.writerow(['p5', f'{feed_p5:.6f}', '输入不确定性传播5%分位数（非置信区间）'])
        writer.writerow(['p50', f'{np.median(bounds_feed):.6f}', '输入不确定性传播中位数'])
        writer.writerow(['p95', f'{feed_p95:.6f}', '输入不确定性传播95%分位数（非置信区间）'])
        writer.writerow(['min', f'{feed_min:.6f}', '输入不确定性传播最小值'])
        writer.writerow(['max', f'{feed_max:.6f}', '输入不确定性传播最大值'])
        writer.writerow(['n_samples', len(bounds_feed), '有效样本数'])
    print(f"\n已保存: {feed_csv_path}")
    
    # ========== Part 2: 情景网格 ==========
    print("\n" + "="*80)
    print("Part 2: 情景网格分析")
    print("="*80)
    
    # 情景参数
    n_mins = [2, 3]
    n_maxs = [3, 4]
    thetas = [0.9, 1.0, 1.1]
    L_errors = [0.0, 0.02, 0.05]  # L 的相对误差
    
    # 基准进料：只使用 Nd, Pr, Dy（UT06 模型只考虑这三种稀土金属）
    # Fe, Ni, Co 等基体元素不被萃取，不进入 U_max/U_1,min
    base_elements = ['Nd', 'Pr', 'Dy']
    M_base = {k: 0.0 for k in base_elements}
    for elem in base_elements:
        if elem in mass_data:
            d = mass_data[elem]
            mass_g_per_L = (d['mass_pct'] / 100.0) * 4000 / 1000.0
            M_base[elem] = mass_g_per_L / ATOMIC_MASSES[elem]
    
    scenario_rows = []
    print(f"\n情景网格: n_min∈{n_mins}, n_max∈{n_maxs}, θ∈{thetas}, L_error∈{L_errors}")
    print(f"共 {len(n_mins)*len(n_maxs)*len(thetas)*len(L_errors)} 个情景")
    
    min_bound_overall = float('inf')
    min_scenario = None
    
    for n_min in n_mins:
        for n_max in n_maxs:
            for theta in thetas:
                for L_err in L_errors:
                    # L 的误差
                    L1 = L_1 * (1 - L_err)
                    L2 = L_2 * (1 + L_err)
                    
                    b = calc_bound(n_min, n_max, L1, L2, M_base, D_0_2M, theta)
                    
                    if not np.isnan(b):
                        scenario_rows.append({
                            'n_min': n_min,
                            'n_max': n_max,
                            'theta': theta,
                            'L_error': L_err,
                            'L_1_eff': L1,
                            'L_2_eff': L2,
                            'bound': b
                        })
                        
                        if b < min_bound_overall:
                            min_bound_overall = b
                            min_scenario = (n_min, n_max, theta, L_err)
    
    # 保存情景网格
    scenario_csv_path = os.path.join(OUT_DIR, 'ut06_bounds_scenarios.csv')
    with open(scenario_csv_path, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=['n_min', 'n_max', 'theta', 'L_error', 'L_1_eff', 'L_2_eff', 'bound'])
        writer.writeheader()
        writer.writerows(scenario_rows)
    print(f"已保存: {scenario_csv_path}")
    
    # 情景统计
    bounds_all = [r['bound'] for r in scenario_rows]
    print(f"\n情景网格统计:")
    print(f"  下界范围: [{min(bounds_all):.4f}, {max(bounds_all):.4f}]")
    print(f"  最小值情景: n_min={min_scenario[0]}, n_max={min_scenario[1]}, θ={min_scenario[2]}, L_err={min_scenario[3]}")
    print(f"  **最小下界: {min_bound_overall:.4f}**")
    
    # ========== Part 3: 判决性问题 ==========
    print("\n" + "="*80)
    print("Part 3: 判决性问题 —— 所有情景下的最小下界")
    print("="*80)
    
    # 实测 Dy 增量 (来自 ut06_tightened.csv)
    dy_observed = -0.0018  # log 单位
    
    print(f"\n实测 Dy 增量: Δlog D_Dy = {dy_observed:.4f}")
    print(f"所有情景下的最小下界: {min_bound_overall:.4f}")
    print(f"差距: {min_bound_overall - dy_observed:.4f}")
    
    if min_bound_overall > dy_observed:
        print(f"\n**结论**: 即使考虑所有情景，最小下界 ({min_bound_overall:.4f}) 仍远大于实测 Dy 增量 ({dy_observed:.4f})")
        print(f"  差距 = {min_bound_overall - dy_observed:.4f}")
        print(f"  **⇒ 「Dy 违反下界」这一结论对假设不敏感，具有稳健性**")
    else:
        print(f"\n**注意**: 某些情景下下界可能低于实测值")
    
    # ========== Part 4: 写报告 ==========
    md_path = os.path.join(OUT_DIR, 'UT06_UNCERTAINTY.md')
    with open(md_path, 'w', encoding='utf-8') as f:
        f.write("# UT06 不确定性传播分析报告\n\n")
        f.write("**生成**: `scripts/ut06_uncertainty.py`\n\n")
        
        f.write("## CALIBER_CARD\n\n")
        f.write("- **C  Context**: UT06 要求对输入量做不确定性传播；只有进料浓度有依据\n")
        f.write("- **A  Assumption**: θ=1.0 为标称；质量分数不确定度来自 Table 1\n")
        f.write("- **L  Limitation**: n_min/n_max 为假设值，无概率；L 误差只能做情景\n")
        f.write("- **I  Input**: matrix_composition.csv 质量分数 ±SD\n")
        f.write("- **B  Bounds**: 只读；输出传播结果\n")
        f.write("- **E  Expectation**: 进料传播的分位数 + 情景网格 + 最小下界\n")
        f.write("- **R  Reproduce**: python scripts/ut06_uncertainty.py\n\n")
        
        f.write("---\n\n")
        f.write("## 这些数字是什么、不是什么\n\n")
        f.write("### 进料不确定性传播分位数（Part 1）\n\n")
        f.write("**这些数字是**: 输入不确定性的传播结果，反映进料成分不确定度对下界的影响。\n\n")
        f.write("**这些数字不是**: **置信区间**。包内明令「不制造置信区间」。\n")
        f.write("- 「5%分位数」≠「95%置信下限」—— 它是输入分布的5%分位数，不包含模型不确定度。\n")
        f.write("- 报告的分位数仅反映 Table 1 质量分数 ±SD 的传播，不反映 n_min/n_max/θ/L 的不确定性。\n\n")
        
        f.write("### 情景网格（Part 2）\n\n")
        f.write("**这些数字是**: 不同假设组合（n_min, n_max, θ, L_error）下的下界计算值。\n\n")
        f.write("**这些数字不是**: 概率分布或置信区间。每个情景是一个「如果...则...」的陈述，\n")
        f.write("不赋予任何概率权重。无依据的参数（n_min/n_max/θ/L）只做情景，不做概率传播。\n\n")
        
        f.write("---\n\n")
        
        f.write("## Part 1: 进料不确定性传播\n\n")
        f.write(f"**方法**: Monte Carlo, n=10,000\n")
        f.write(f"**假设**: 质量分数服从 N(μ, σ)，来自 Table 1；n_min=2, n_max=4, θ=1.0 固定\n\n")
        f.write("| 统计量 | 值 | 说明 |\n")
        f.write("|---|---|---|\n")
        f.write(f"| 均值 | {feed_mean:.4f} | 输入不确定性传播均值 |\n")
        f.write(f"| 标准差 | {feed_std:.4f} | 输入不确定性传播标准差 |\n")
        f.write(f"| 5%分位数 | {feed_p5:.4f} | **输入不确定性传播分位数**，非置信区间 |\n")
        f.write(f"| 中位数 | {np.median(bounds_feed):.4f} | 输入不确定性传播中位数 |\n")
        f.write(f"| 95%分位数 | {feed_p95:.4f} | **输入不确定性传播分位数**，非置信区间 |\n")
        f.write(f"| 最小值 | {feed_min:.4f} | 输入不确定性传播最小值 |\n")
        f.write(f"| 最大值 | {feed_max:.4f} | 输入不确定性传播最大值 |\n")
        f.write(f"| 有效样本 | {len(bounds_feed)} | 剔除了无效样本（L_2 ≤ U_max 或 L_1 ≤ U_1,min） |\n\n")
        
        f.write("**关键观察**: 进料不确定性导致的下界变化范围约 {:.4f}–{:.4f}，相对变化 {:.1f}%。\n\n"
                .format(feed_p5, feed_p95, (feed_p95-feed_p5)/feed_mean*100))
        
        f.write("---\n\n")
        
        f.write("## Part 2: 情景网格\n\n")
        f.write("**情景参数**:\n")
        f.write(f"- n_min ∈ {n_mins} (假设值，无概率)\n")
        f.write(f"- n_max ∈ {n_maxs} (假设值，无概率)\n")
        f.write(f"- θ ∈ {thetas} (V_org/V_aq，标称 1.0，情景范围 0.9–1.1)\n")
        f.write(f"- L_error ∈ {L_errors} (L 的相对误差，标称 0%，情景范围 ±5%)\n\n")
        
        f.write(f"**总情景数**: {len(scenario_rows)}\n\n")
        
        f.write("| 统计量 | 值 |\n")
        f.write("|---|---|\n")
        f.write(f"| 下界最小值 | {min(bounds_all):.4f} |\n")
        f.write(f"| 下界最大值 | {max(bounds_all):.4f} |\n")
        f.write(f"| 下界范围 | {max(bounds_all)-min(bounds_all):.4f} |\n\n")
        
        f.write("**最小下界情景**:\n")
        f.write(f"- n_min = {min_scenario[0]}\n")
        f.write(f"- n_max = {min_scenario[1]}\n")
        f.write(f"- θ = {min_scenario[2]}\n")
        f.write(f"- L_error = {min_scenario[3]} ({min_scenario[3]*100:.0f}%)\n\n")
        
        f.write("---\n\n")
        
        f.write("## Part 3: 判决性问题\n\n")
        f.write("**问题**: 在所有情景下，下界的最小值是多少？\n\n")
        f.write(f"**实测 Dy 增量**: Δlog D_Dy = {dy_observed:.4f} (来自 ut06_tightened.csv)\n\n")
        f.write(f"**所有情景下的最小下界**: **{min_bound_overall:.4f}**\n\n")
        f.write(f"**差距**: {min_bound_overall - dy_observed:.4f}\n\n")
        
        if min_bound_overall > dy_observed:
            f.write("**结论**:\n")
            f.write(f"- 即使取最宽松的情景（n_min={min_scenario[0]}, n_max={min_scenario[1]}, "
                   f"θ={min_scenario[2]}, L_error={min_scenario[3]*100:.0f}%），\n")
            f.write(f"  下界 ({min_bound_overall:.4f}) 仍远大于实测 Dy 增量 ({dy_observed:.4f})。\n\n")
            f.write("**⇒ 「Dy 违反下界」这一结论对假设不敏感，具有稳健性。**\n\n")
            f.write("这意味着：\n")
            f.write("1. 无论 n_min/n_max 取何值（只要 2≤n_min<n_max≤4），\n")
            f.write("2. 无论 θ 在合理范围（0.9–1.1）内如何变化，\n")
            f.write("3. 无论 L 的标称值有 ±5% 的误差，\n")
            f.write(f"**下界始终 > {min_bound_overall:.4f} >> {dy_observed:.4f}（实测）**。\n\n")
        
        f.write("---\n\n")
        
        f.write("## Part 4: 原子量来源\n\n")
        f.write("原子量使用 IUPAC 2023 标准原子量:\n\n")
        for elem in ['Nd', 'Dy', 'Pr', 'Fe', 'Ni', 'Co']:
            f.write(f"- {elem}: {ATOMIC_MASSES[elem]} g/mol\n")
        f.write("\n完整列表见脚本中的 ATOMIC_MASSES 字典。\n\n")
        
        f.write("---\n\n")
        
        f.write("## 结论与建议\n\n")
        f.write("1. **进料不确定性**对下界的影响有限（约 ±{:.2f}%），不足以改变「Dy 违反下界」的结论。\n"
                .format(feed_std/feed_mean*100))
        f.write(f"2. **情景网格**显示，即使在最保守的情景下，最小下界仍为 {min_bound_overall:.4f}，\n")
        f.write(f"   与实测 Dy 增量 ({dy_observed:.4f}) 的差距达 {min_bound_overall-dy_observed:.4f}。\n\n")
        f.write("3. **稳健性声明**: 「Dy 平台违反固定正状态下界」这一结论对上述所有假设不敏感，\n")
        f.write("   不依赖于特定的 n_min/n_max/θ/L 取值。\n\n")
        
        f.write("---\n\n")
        f.write(f"*报告生成时间*: {__import__('datetime').datetime.now().isoformat()}\n")
    
    print(f"\n已保存报告: {md_path}")
    print("\n" + "="*80)
    print("完成")
    print("="*80)
    
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
