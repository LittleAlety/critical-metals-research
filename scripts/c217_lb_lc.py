#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
C217 L-B / L-C 两层分析脚本（最小版本：先跑 Nd/Dy 的 L-B）
"""
import os
import sys
import json
import csv
import hashlib
import statistics
import math
from pathlib import Path
from collections import defaultdict
import random

import openpyxl
import numpy as np
from scipy import stats

# ============================================================
# 7. CALIBER CARD
# ============================================================
# 1. 量的定义      ：
#     L-B: 单位=reference；ether_frac=含醚酰胺pair/总酰胺pair；
#           mean_logα=Nd/Dy对log_alpha中位数；mean_rot/molWt=来源平均描述符
#     L-C: 单位=ECFP类别(93类)；每类logα中位数；类别只出现在1-4来源
# 2. 比较方向      ：
#     L-B: ether_frac越高→来源平均logα？探索性，不做因果
#     L-C: AMIDE_WITH_ETHER vs AMIDE_NO_ETHER的logα分布；不报p值
# 3. 符号约定      ：
#     logα = logD_Nd - logD_Dy（Nd为A，原子序数小）
#     正=Nd更偏重稀土，负=Dy更偏重稀土
# 4. 统计约定      ：
#     L-B: 来源级weighted OLS，权重=来源pair数；bootstrap B=2000
#     L-C: 中位数、范围；无p值（类别不独立）
# 5. 数据来源      ：
#     PAIRS_REBUILT.csv (STRICT_SINGLE_PROXY层)
#     au2c00122_si_002.xlsx (SI自带RDKit描述符)
# 6. 独立样本量    ：
#     L-B: n=来源数（ref数），不是pair数
#     L-C: n=类别数（93类），每类1-4来源
# 7. 阈值与参数    ：
#     bootstrap B=2000；CI=百分位法；ICC>0.5判来源主导
# ============================================================

PY = sys.executable
os.environ['PYTHONIOENCODING'] = 'utf-8'

BASE = Path('F:/偷偷做点东西/Critical-Metals-Research-v0.2')
PAIRS_CSV = BASE / 'outputs/c211/PAIRS_REBUILT.csv'
XLSX = BASE / 'datasets/raw/D16/au2c00122_si_002.xlsx'
OUT_DIR = BASE / 'outputs/c217'
OUT_DIR.mkdir(parents=True, exist_ok=True)

random.seed(20261130)
np.random.seed(20261130)

# ============================================================
# 1. 读取 PAIRS_REBUILT.csv (STRICT_SINGLE_PROXY 层)
# ============================================================
print("=== Loading PAIRS_REBUILT.csv ===")
pairs = []
with open(PAIRS_CSV, 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row['pair_tier'].strip() == 'STRICT_SINGLE_PROXY':
            pairs.append(row)

print(f"STRICT_SINGLE_PROXY pairs: {len(pairs)}")

# ============================================================
# 2. 从 xlsx 读取配体描述符
# ============================================================
print("=== Loading descriptors from xlsx ===")
wb = openpyxl.load_workbook(XLSX, data_only=True)

# 构建溶剂映射（和之前一样）
solvent_ws = wb['organic solvents descriptors']
solvent_map = {}
for row in solvent_ws.iter_rows(min_row=2, values_only=True):
    if row[0] is not None:
        mm = round(float(row[1]), 4) if row[1] is not None else None
        dens = round(float(row[2]), 4) if row[2] is not None else None
        if mm is not None and dens is not None:
            solvent_map[(mm, dens)] = str(row[0]).strip()

# 读取数据并计算 ligand 指纹
def read_sheet(ws):
    hdr = [cell.value for cell in ws[1]]
    col_map = {
        'reference': 2292, 'ligand_cc': 2256, 'acid_cc': 2274, 'temperature': 2275,
        'ratio_a': 2257, 'ratio_b': 2258, 'ln_cc': 2276, 'metal': 2277, 'log_D': 2291,
        'dipole': 2273, 'mm_a': 2259, 'dens_a': 2260, 'mm_b': 2266, 'dens_b': 2267,
        'fr_amide': None, 'fr_ether': None, 'NumRotatableBonds': None, 'MolWt': None
    }
    # 动态查找描述符列
    for i, h in enumerate(hdr):
        if h == 'fr_amide':
            col_map['fr_amide'] = i
        elif h == 'fr_ether':
            col_map['fr_ether'] = i
        elif h == 'NumRotatableBonds':
            col_map['NumRotatableBonds'] = i
        elif h == 'MolWt':
            col_map['MolWt'] = i
    
    ecfp_idx = [i for i, h in enumerate(hdr)
                if isinstance(h, str) and h.startswith('ECFP-') and h[5:].isdigit()
                and 1 <= int(h[5:]) <= 2048]
    
    ligands = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        # 计算指纹
        bits = ['1' if row[i] else '0' for i in ecfp_idx]
        fp = hashlib.sha256(''.join(bits).encode()).hexdigest()[:12]
        
        # 提取描述符
        fr_amide = row[col_map['fr_amide']] if col_map['fr_amide'] is not None else None
        fr_ether = row[col_map['fr_ether']] if col_map['fr_ether'] is not None else None
        rot = row[col_map['NumRotatableBonds']] if col_map['NumRotatableBonds'] is not None else None
        mw = row[col_map['MolWt']] if col_map['MolWt'] is not None else None
        
        # 同一指纹可能重复出现，取第一个有效值
        if fp not in ligands and fr_amide is not None:
            ligands[fp] = {
                'fingerprint': fp,
                'fr_amide': float(fr_amide),
                'fr_ether': float(fr_ether) if fr_ether is not None else 0.0,
                'NumRotatableBonds': float(rot) if rot is not None else None,
                'MolWt': float(mw) if mw is not None else None,
            }
    return ligands

ligands_train = read_sheet(wb['training set'])
ligands_val = read_sheet(wb['validation set'])
ligands = {**ligands_train, **ligands_val}
print(f"Unique ligands with descriptors: {len(ligands)}")

# 检查 fr_amide > 0 的配体
amide_ligands = [fp for fp, d in ligands.items() if d['fr_amide'] > 0]
ether_ligands = [fp for fp, d in ligands.items() if d['fr_amide'] > 0 and d['fr_ether'] > 0]
no_ether_ligands = [fp for fp, d in ligands.items() if d['fr_amide'] > 0 and d['fr_ether'] == 0]

print(f"Amide ligands (fr_amide>0): {len(amide_ligands)}")
print(f"  With ether (fr_ether>0): {len(ether_ligands)}")
print(f"  No ether (fr_ether==0): {len(no_ether_ligands)}")

# ============================================================
# 3. 为每个 pair 标记配体类别
# ============================================================
print("=== Classifying pairs ===")

def get_ligand_class(ligand_fp):
    if ligand_fp not in ligands:
        return 'UNKNOWN'
    d = ligands[ligand_fp]
    if d['fr_amide'] > 0 and d['fr_ether'] > 0:
        return 'AMIDE_WITH_ETHER'
    elif d['fr_amide'] > 0 and d['fr_ether'] == 0:
        return 'AMIDE_NO_ETHER'
    else:
        return 'OTHER'

# 由于 PAIRS_REBUILT.csv 只有 ligand_fp 没有 metal-specific ligand,
# 我们需要推断：每个 pair 涉及两个金属，但 ligand 是同一个（因为是条件键的一部分）
# 所以 ligand_fp 就是配体的指纹

for p in pairs:
    fp = p['ligand_fp']
    p['ligand_class'] = get_ligand_class(fp)
    # 添加配体描述符
    if fp in ligands:
        p['fr_amide'] = ligands[fp]['fr_amide']
        p['fr_ether'] = ligands[fp]['fr_ether']
        p['NumRotatableBonds'] = ligands[fp]['NumRotatableBonds']
        p['MolWt'] = ligands[fp]['MolWt']
    else:
        p['fr_amide'] = None
        p['fr_ether'] = None
        p['NumRotatableBonds'] = None
        p['MolWt'] = None

# 统计
amide_pairs = [p for p in pairs if p['ligand_class'] in ['AMIDE_WITH_ETHER', 'AMIDE_NO_ETHER']]
print(f"Amide pairs (total): {len(amide_pairs)}")
print(f"  AMIDE_WITH_ETHER pairs: {sum(1 for p in amide_pairs if p['ligand_class'] == 'AMIDE_WITH_ETHER')}")
print(f"  AMIDE_NO_ETHER pairs: {sum(1 for p in amide_pairs if p['ligand_class'] == 'AMIDE_NO_ETHER')}")

# ============================================================
# 4. L-B 层：来源级生态关联（Nd/Dy）
# ============================================================
print()
print("=== L-B: Source-level analysis (Nd/Dy only) ===")

# 筛选 Nd/Dy 对 (metal_A=Nd=60, metal_B=Dy=66)
nd_dy_pairs = [p for p in amide_pairs
               if (p['metal_A'] == 'Nd' and p['metal_B'] == 'Dy') or
                  (p['metal_A'] == 'Dy' and p['metal_B'] == 'Nd')]

# 统一方向：log_alpha 总是 Nd - Dy（Nd为A）
# 如果 pair 中 metal_A=Dy, metal_B=Nd，需要取反
nd_dy_aligned = []
for p in nd_dy_pairs:
    if p['metal_A'] == 'Nd' and p['metal_B'] == 'Dy':
        log_alpha = float(p['log_alpha_A_over_B'])
    else:
        log_alpha = -float(p['log_alpha_A_over_B'])
    nd_dy_aligned.append({
        'reference': p['reference'],
        'ligand_fp': p['ligand_fp'],
        'ligand_class': p['ligand_class'],
        'log_alpha': log_alpha,
        'NumRotatableBonds': p['NumRotatableBonds'],
        'MolWt': p['MolWt'],
        'fr_ether': p['fr_ether'],
    })

print(f"Nd/Dy amide pairs: {len(nd_dy_aligned)}")

# 按 reference 分组
ref_groups = defaultdict(list)
for p in nd_dy_aligned:
    ref_groups[p['reference']].append(p)

# 计算每个 source 的统计量
source_stats = []
for ref, rows in ref_groups.items():
    n_pairs = len(rows)
    if n_pairs == 0:
        continue
    
    # 含醚配体占比（在 Nd/Dy pairs 中）
    n_ether = sum(1 for r in rows if r['ligand_class'] == 'AMIDE_WITH_ETHER')
    ether_frac = n_ether / n_pairs if n_pairs > 0 else 0.0
    
    # 平均 logα（中位数）
    log_alphas = [r['log_alpha'] for r in rows]
    mean_log_alpha = statistics.median(log_alphas)
    
    # 平均 rot 和 mw（按配体去重后平均）
    ligand_stats = defaultdict(list)
    for r in rows:
        ligand_stats[r['ligand_fp']].append(r)
    
    rot_vals = []
    mw_vals = []
    for fp, rs in ligand_stats.items():
        rot_vals.append(rs[0]['NumRotatableBonds'])
        mw_vals.append(rs[0]['MolWt'])
    
    mean_rot = statistics.mean(rot_vals) if rot_vals else None
    mean_mw = statistics.mean(mw_vals) if mw_vals else None
    
    source_stats.append({
        'reference': ref,
        'n_pairs': n_pairs,
        'n_ether_pairs': n_ether,
        'ether_frac': ether_frac,
        'mean_log_alpha': mean_log_alpha,
        'mean_rot': mean_rot,
        'mean_mw': mean_mw,
        'unique_ligands': len(ligand_stats),
    })

print(f"Sources with Nd/Dy amide pairs: {len(source_stats)}")

# ============================================================
# 5. Weighted OLS (来源级，权重 = 来源 pair 数)
# ============================================================
print()
print("=== L-B Weighted OLS ===")

# 准备数据
refs = [s['reference'] for s in source_stats]
y = np.array([s['mean_log_alpha'] for s in source_stats])
x1 = np.array([s['ether_frac'] for s in source_stats])  # ether_frac
x2 = np.array([s['mean_rot'] if s['mean_rot'] is not None else 0 for s in source_stats])  # rot
x3 = np.array([s['mean_mw'] if s['mean_mw'] is not None else 0 for s in source_stats])  # mw
w = np.array([s['n_pairs'] for s in source_stats], dtype=float)

print(f"n_sources = {len(refs)}")
print(f"y mean = {np.mean(y):.4f}, std = {np.std(y):.4f}")
print(f"x1 (ether_frac) mean = {np.mean(x1):.4f}")
print(f"x2 (rot) mean = {np.mean(x2):.4f}")
print(f"x3 (mw) mean = {np.mean(x3):.4f}")
print(f"weights sum = {np.sum(w)}")

# Weighted least squares using numpy
X = np.column_stack([np.ones(len(x1)), x1, x2, x3])
W = np.diag(w)
try:
    # beta = (X'WX)^-1 X'W y
    beta = np.linalg.solve(X.T @ W @ X, X.T @ W @ y)
    print(f"Coefficients: intercept={beta[0]:.4f}, ether_frac={beta[1]:.4f}, rot={beta[2]:.4f}, mw={beta[3]:.4f}")
    
    # Residuals and R²
    y_pred = X @ beta
    residuals = y - y_pred
    ss_res = np.sum(w * residuals**2)
    ss_tot = np.sum(w * (y - np.average(y, weights=w))**2)
    r_squared = 1 - ss_res / ss_tot if ss_tot > 0 else 0
    print(f"Weighted R² = {r_squared:.4f}")
    
    # Standard errors (approximate)
    try:
        sigma2 = ss_res / (len(y) - len(beta))
        cov_beta = sigma2 * np.linalg.inv(X.T @ W @ X)
        se = np.sqrt(np.diag(cov_beta))
        t_stats = beta / se
        p_values = 2 * (1 - stats.t.cdf(np.abs(t_stats), df=len(y)-len(beta)))
        
        print(f"Standard errors: {se}")
        print(f"t-stats: {t_stats}")
        print(f"p-values: {p_values}")
    except Exception as e:
        print(f"SE calculation failed: {e}")
        se = None
        p_values = None
except Exception as e:
    print(f"WLS failed: {e}")
    beta = None

# ============================================================
# 6. Bootstrap (B=2000, cluster by reference)
# ============================================================
print()
print("=== Bootstrap (B=2000) ===")

B = 2000
boot_coefs = []
boot_failed = 0

for b in range(B):
    # Resample references with replacement
    boot_refs = [random.choice(refs) for _ in range(len(refs))]
    boot_rows = []
    for ref in boot_refs:
        s = next(s for s in source_stats if s['reference'] == ref)
        boot_rows.append(s)
    
    y_b = np.array([s['mean_log_alpha'] for s in boot_rows])
    x1_b = np.array([s['ether_frac'] for s in boot_rows])
    x2_b = np.array([s['mean_rot'] if s['mean_rot'] is not None else 0 for s in boot_rows])
    x3_b = np.array([s['mean_mw'] if s['mean_mw'] is not None else 0 for s in boot_rows])
    w_b = np.array([s['n_pairs'] for s in boot_rows], dtype=float)
    
    X_b = np.column_stack([np.ones(len(x1_b)), x1_b, x2_b, x3_b])
    try:
        beta_b = np.linalg.solve(X_b.T @ np.diag(w_b) @ X_b, X_b.T @ np.diag(w_b) @ y_b)
        boot_coefs.append(beta_b)
    except np.linalg.LinAlgError:
        boot_failed += 1

if boot_coefs:
    boot_coefs = np.array(boot_coefs)
    ci_lower = np.percentile(boot_coefs, 2.5, axis=0)
    ci_upper = np.percentile(boot_coefs, 97.5, axis=0)
    boot_mean = np.mean(boot_coefs, axis=0)
    
    print(f"Bootstrap iterations: {len(boot_coefs)} (failed: {boot_failed})")
    print(f"Coefficient means: {boot_mean}")
    print(f"95% CI lower: {ci_lower}")
    print(f"95% CI upper: {ci_upper}")
else:
    print("Bootstrap failed completely")
    ci_lower = ci_upper = boot_mean = None

# ============================================================
# 7. ICC (Intraclass Correlation Coefficient)
# ============================================================
print()
print("=== ICC ===")

# ICC = 来源间方差 / 总方差
# 使用方差分量模型
all_log_alphas = []
ref_means = []
for ref, rows in ref_groups.items():
    vals = [r['log_alpha'] for r in rows]
    all_log_alphas.extend(vals)
    ref_means.append(statistics.mean(vals))

overall_mean = statistics.mean(all_log_alphas)
# 总方差
total_var = sum((x - overall_mean)**2 for x in all_log_alphas) / (len(all_log_alphas) - 1)
# 来源间方差 (between)
between_var = sum(len(ref_groups[ref]) * (statistics.mean([r['log_alpha'] for r in ref_groups[ref]]) - overall_mean)**2
                  for ref in ref_groups) / (len(ref_groups) - 1) if len(ref_groups) > 1 else 0
# 来源内方差 (within)
within_var = sum(sum((r['log_alpha'] - statistics.mean([rr['log_alpha'] for rr in ref_groups[ref]]))**2
                     for r in ref_groups[ref])
                 for ref in ref_groups) / (len(all_log_alphas) - len(ref_groups)) if len(ref_groups) > 0 else 0

icc = between_var / (between_var + within_var) if (between_var + within_var) > 0 else 0
print(f"Total variance: {total_var:.6f}")
print(f"Between-source variance: {between_var:.6f}")
print(f"Within-source variance: {within_var:.6f}")
print(f"ICC = {icc:.4f}")

# ============================================================
# 8. L-C 层：配体类别层敏感性（Nd/Dy）
# ============================================================
print()
print("=== L-C: Ligand class analysis (Nd/Dy) ===")

class_groups = defaultdict(list)
for p in nd_dy_aligned:
    class_groups[p['ligand_class']].append(p)

lc_results = []
for cls, rows in class_groups.items():
    log_alphas = [r['log_alpha'] for r in rows]
    refs_in_class = list(set(r['reference'] for r in rows))
    lc_results.append({
        'ligand_class': cls,
        'n_pairs': len(log_alphas),
        'n_sources': len(refs_in_class),
        'sources': ','.join(str(r) for r in sorted(refs_in_class)),
        'median_log_alpha': statistics.median(log_alphas),
        'mean_log_alpha': statistics.mean(log_alphas),
        'min_log_alpha': min(log_alphas),
        'max_log_alpha': max(log_alphas),
    })

lc_results.sort(key=lambda x: x['ligand_class'])
print(f"Ligand classes found: {len(lc_results)}")
for r in lc_results:
    print(f"  {r['ligand_class']}: n={r['n_pairs']}, sources={r['n_sources']}, "
          f"median={r['median_log_alpha']:.4f}, range=[{r['min_log_alpha']:.4f}, {r['max_log_alpha']:.4f}]")

# ============================================================
# 9. 保存结果
# ============================================================
print()
print("=== Saving results ===")

# LB_SOURCE_LEVEL.csv
with open(OUT_DIR / 'LB_SOURCE_LEVEL.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['reference', 'n_pairs', 'n_ether_pairs', 'ether_frac',
                     'mean_log_alpha', 'mean_rot', 'mean_mw', 'unique_ligands'])
    for s in source_stats:
        writer.writerow([
            s['reference'], s['n_pairs'], s['n_ether_pairs'],
            f"{s['ether_frac']:.4f}", f"{s['mean_log_alpha']:.4f}",
            f"{s['mean_rot']:.4f}" if s['mean_rot'] is not None else '',
            f"{s['mean_mw']:.4f}" if s['mean_mw'] is not None else '',
            s['unique_ligands']
        ])

# LB_RESULT.json
lb_result = {
    'metal_pair': 'Nd/Dy',
    'n_sources': len(source_stats),
    'n_pairs_total': len(nd_dy_aligned),
    'wls_coefficients': {
        'intercept': float(beta[0]) if beta is not None else None,
        'ether_frac': float(beta[1]) if beta is not None else None,
        'rot': float(beta[2]) if beta is not None else None,
        'mw': float(beta[3]) if beta is not None else None,
    },
    'wls_r_squared': float(r_squared) if 'r_squared' in dir() else None,
    'bootstrap': {
        'B': B,
        'successful': len(boot_coefs) if isinstance(boot_coefs, list) else 0,
        'failed': boot_failed,
        'ci_95': {
            'intercept': [float(ci_lower[0]), float(ci_upper[0])] if ci_lower is not None else None,
            'ether_frac': [float(ci_lower[1]), float(ci_upper[1])] if ci_lower is not None else None,
            'rot': [float(ci_lower[2]), float(ci_upper[2])] if ci_lower is not None else None,
            'mw': [float(ci_lower[3]), float(ci_upper[3])] if ci_lower is not None else None,
        },
        'boot_mean': {
            'intercept': float(boot_mean[0]) if boot_mean is not None else None,
            'ether_frac': float(boot_mean[1]) if boot_mean is not None else None,
            'rot': float(boot_mean[2]) if boot_mean is not None else None,
            'mw': float(boot_mean[3]) if boot_mean is not None else None,
        } if boot_mean is not None else None,
    },
    'icc': {
        'between_var': float(between_var),
        'within_var': float(within_var),
        'total_var': float(total_var),
        'icc': float(icc),
    },
    'interpretation': {
        'icc_threshold': 0.5,
        'icc_above_threshold': icc > 0.5,
        'note': 'Source-level n small; ecological estimate only directional hint'
    }
}

with open(OUT_DIR / 'LB_RESULT.json', 'w', encoding='utf-8') as f:
    json.dump(lb_result, f, indent=2, ensure_ascii=False)

# LC_LIGAND_CLASS.csv
with open(OUT_DIR / 'LC_LIGAND_CLASS.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['ligand_class', 'n_pairs', 'n_sources', 'sources',
                     'median_log_alpha', 'mean_log_alpha', 'min_log_alpha', 'max_log_alpha'])
    for r in lc_results:
        writer.writerow([
            r['ligand_class'], r['n_pairs'], r['n_sources'], r['sources'],
            f"{r['median_log_alpha']:.4f}", f"{r['mean_log_alpha']:.4f}",
            f"{r['min_log_alpha']:.4f}", f"{r['max_log_alpha']:.4f}"
        ])

print("Files saved:")
print(f"  LB_SOURCE_LEVEL.csv ({len(source_stats)} rows)")
print(f"  LB_RESULT.json")
print(f"  LC_LIGAND_CLASS.csv ({len(lc_results)} rows)")

# Self-check
print()
print("=== Self-check: CSV row counts ===")
for fname in ['LB_SOURCE_LEVEL.csv', 'LC_LIGAND_CLASS.csv']:
    path = OUT_DIR / fname
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = list(reader)
        consistent = all(len(r) == len(header) for r in rows)
        print(f"  {fname}: {len(rows)} rows, header={len(header)} cols, consistent={consistent}")
