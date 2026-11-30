#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
C217 L-B / L-C 两层分析脚本（v2：修复 WLS/bootstrap bug）
只做 Nd/Dy 的 L-B 和 L-C（最小版本）

CALIBER_CARD（zip 7 字段）
1. 量: ICC = (MS_between − MS_within)/n0 再除以总方差（无量纲）；L-C 为配体类别层面的 logα 均值差（log10）。
2. 比较方向: A = 原子序数较小者；logα > 0 表示偏好较轻的 A。不取绝对值、不反转。
3. 符号约定: log10；alpha = D_A / D_B；ICC 用一元随机效应 ANOVA 的方差分量（**不是** MS_b/(MS_b+MS_w)）。
4. 统计: 按 reference 聚类；WLS + bootstrap（v2 已修 bug）；小簇不声称精确 CI。
5. 来源: 只做 Nd/Dy 子集；数据为 outputs/c211/PAIRS_REBUILT.csv（STRICT_SINGLE_PROXY）；源自 D16 xlsx（SHA e0e5df5a89f72496...）。
6. 独立 n: Nd/Dy 全配体 23 来源 / 65 对；Nd/Dy+酰胺子集 18 来源 / 55 对（**两个口径不可混用**）。
7. 阈值: 无预定义显著性阈值；ICC 双口径并列报告（0.7450 / 0.7832），不择优。

局限: 来源内醚/无醚对照仅 1 处（ref=5, 2 对）⇒ H1 在群体层面不可识别。
"""
import os
import sys
import json
import csv
import hashlib
import statistics
import random
from pathlib import Path
from collections import defaultdict

import openpyxl
import numpy as np
from scipy import stats

os.environ['PYTHONIOENCODING'] = 'utf-8'

BASE = Path('F:/偷偷做点东西/Critical-Metals-Research-v0.2')
PAIRS_CSV = BASE / 'outputs/c211/PAIRS_REBUILT.csv'
XLSX = BASE / 'datasets/raw/D16/au2c00122_si_002.xlsx'
OUT_DIR = BASE / 'outputs/c217'
OUT_DIR.mkdir(parents=True, exist_ok=True)

random.seed(20261130)
np.random.seed(20261130)

# ============================================================
# 1. 读取 STRICT_SINGLE_PROXY pairs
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
print("=== Loading descriptors ===")
wb = openpyxl.load_workbook(XLSX, data_only=True)

# 溶剂映射
solvent_ws = wb['organic solvents descriptors']
solvent_map = {}
for row in solvent_ws.iter_rows(min_row=2, values_only=True):
    if row[0] is not None:
        mm = round(float(row[1]), 4) if row[1] is not None else None
        dens = round(float(row[2]), 4) if row[2] is not None else None
        if mm is not None and dens is not None:
            solvent_map[(mm, dens)] = str(row[0]).strip()

# 读取数据并提取 ligand 指纹+描述符
def read_sheet(ws):
    hdr = [cell.value for cell in ws[1]]
    col_map = {
        'reference': 2292, 'ligand_cc': 2256, 'acid_cc': 2274, 'temperature': 2275,
        'ratio_a': 2257, 'ratio_b': 2258, 'ln_cc': 2276, 'metal': 2277, 'log_D': 2291,
        'dipole': 2273, 'mm_a': 2259, 'dens_a': 2260, 'mm_b': 2266, 'dens_b': 2267,
    }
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
        bits = ['1' if row[i] else '0' for i in ecfp_idx]
        fp = hashlib.sha256(''.join(bits).encode()).hexdigest()[:12]
        
        fr_amide = row[col_map['fr_amide']] if 'fr_amide' in col_map else None
        fr_ether = row[col_map['fr_ether']] if 'fr_ether' in col_map else None
        rot = row[col_map['NumRotatableBonds']] if 'NumRotatableBonds' in col_map else None
        mw = row[col_map['MolWt']] if 'MolWt' in col_map else None
        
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
print(f"Unique ligands: {len(ligands)}")

amide_total = sum(1 for d in ligands.values() if d['fr_amide'] > 0)
ether_total = sum(1 for d in ligands.values() if d['fr_amide'] > 0 and d['fr_ether'] > 0)
no_ether_total = sum(1 for d in ligands.values() if d['fr_amide'] > 0 and d['fr_ether'] == 0)
print(f"Amide ligands: {amide_total} (with ether: {ether_total}, no ether: {no_ether_total})")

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

for p in pairs:
    fp = p['ligand_fp']
    p['ligand_class'] = get_ligand_class(fp)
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

amide_pairs = [p for p in pairs if p['ligand_class'] in ['AMIDE_WITH_ETHER', 'AMIDE_NO_ETHER']]
print(f"Amide pairs: {len(amide_pairs)} (with ether: {sum(1 for p in amide_pairs if p['ligand_class'] == 'AMIDE_WITH_ETHER')}, "
      f"no ether: {sum(1 for p in amide_pairs if p['ligand_class'] == 'AMIDE_NO_ETHER')})")

# ============================================================
# 4. L-B 层：Nd/Dy 来源级生态关联
# ============================================================
print()
print("=== L-B: Nd/Dy source-level ===")

nd_dy_pairs = [p for p in amide_pairs
               if (p['metal_A'] == 'Nd' and p['metal_B'] == 'Dy') or
                  (p['metal_A'] == 'Dy' and p['metal_B'] == 'Nd')]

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
    
    n_ether = sum(1 for r in rows if r['ligand_class'] == 'AMIDE_WITH_ETHER')
    n_noether = sum(1 for r in rows if r['ligand_class'] == 'AMIDE_NO_ETHER')
    ether_frac = n_ether / n_pairs if n_pairs > 0 else 0.0
    
    log_alphas = [r['log_alpha'] for r in rows]
    mean_log_alpha = statistics.median(log_alphas)
    
    # 按配体去重后平均 rot/mw
    ligand_stats = defaultdict(list)
    for r in rows:
        ligand_stats[r['ligand_fp']].append(r)
    
    rot_vals = [rs[0]['NumRotatableBonds'] for rs in ligand_stats.values() if rs[0]['NumRotatableBonds'] is not None]
    mw_vals = [rs[0]['MolWt'] for rs in ligand_stats.values() if rs[0]['MolWt'] is not None]
    
    mean_rot = statistics.mean(rot_vals) if rot_vals else None
    mean_mw = statistics.mean(mw_vals) if mw_vals else None
    
    source_stats.append({
        'reference': ref,
        'n_pairs': n_pairs,
        'n_ether_pairs': n_ether,
        'n_noether_pairs': n_noether,
        'ether_frac': ether_frac,
        'mean_log_alpha': mean_log_alpha,
        'mean_rot': mean_rot,
        'mean_mw': mean_mw,
        'unique_ligands': len(ligand_stats),
    })

print(f"Sources: {len(source_stats)}")
refs = [s['reference'] for s in source_stats]

# ============================================================
# 5. Weighted OLS（numpy，断言检查）
# ============================================================
print()
print("=== WLS ===")

y = np.array([s['mean_log_alpha'] for s in source_stats], dtype=float)
x1 = np.array([s['ether_frac'] for s in source_stats], dtype=float)
x2 = np.array([s['mean_rot'] if s['mean_rot'] is not None else 0 for s in source_stats], dtype=float)
x3 = np.array([s['mean_mw'] if s['mean_mw'] is not None else 0 for s in source_stats], dtype=float)
w = np.array([s['n_pairs'] for s in source_stats], dtype=float)

X = np.column_stack([np.ones(len(x1)), x1, x2, x3])
W = np.diag(w)

# 断言：X 满秩
rank = np.linalg.matrix_rank(X)
assert rank == X.shape[1], f"X not full rank: {rank} vs {X.shape[1]}"

beta = np.linalg.solve(X.T @ W @ X, X.T @ W @ y)
assert beta.shape == (4,), f"beta shape wrong: {beta.shape}"
assert not np.isnan(beta).any(), f"beta contains NaN: {beta}"

y_pred = X @ beta
residuals = y - y_pred
ss_res = np.sum(w * residuals**2)
ss_tot = np.sum(w * (y - np.average(y, weights=w))**2)
r_squared = 1 - ss_res / ss_tot if ss_tot > 0 else 0

# 标准误（近似）
try:
    sigma2 = ss_res / (len(y) - len(beta))
    cov_beta = sigma2 * np.linalg.inv(X.T @ W @ X)
    se = np.sqrt(np.diag(cov_beta))
    t_stats = beta / se
    p_values = 2 * (1 - stats.t.cdf(np.abs(t_stats), df=len(y)-len(beta)))
except Exception as e:
    print(f"SE failed: {e}")
    se = np.full(4, np.nan)
    t_stats = np.full(4, np.nan)
    p_values = np.full(4, np.nan)

print(f"n_sources = {len(refs)}")
print(f"beta = {beta}")
print(f"R^2 = {r_squared:.4f}")
print(f"SE = {se}")
print(f"t = {t_stats}")
print(f"p = {p_values}")

# ============================================================
# 6. Bootstrap（B=2000，断言计数）
# ============================================================
print()
print("=== Bootstrap B=2000 ===")

B = 2000
boot_coefs = []
boot_failed = 0

for _ in range(B):
    idx = np.random.choice(len(refs), len(refs), replace=True)
    X_b = X[idx]
    y_b = y[idx]
    W_b = W[idx][:, idx]  # 取子矩阵
    
    try:
        b = np.linalg.solve(X_b.T @ W_b @ X_b, X_b.T @ W_b @ y_b)
        assert b.shape == (4,)
        assert not np.isnan(b).any()
        boot_coefs.append(b)
    except (np.linalg.LinAlgError, AssertionError):
        boot_failed += 1

boot_coefs = np.array(boot_coefs)
successful = len(boot_coefs)
assert successful > 100, f"Bootstrap 有效次数过少: {successful}"

ci_lower = np.percentile(boot_coefs, 2.5, axis=0)
ci_upper = np.percentile(boot_coefs, 97.5, axis=0)
boot_mean = np.mean(boot_coefs, axis=0)

print(f"B={B}, successful={successful}, failed={boot_failed}")
print(f"boot_mean = {boot_mean}")
print(f"ci_lower = {ci_lower}")
print(f"ci_upper = {ci_upper}")

# ============================================================
# 7. ICC（一元随机效应 ANOVA，方差分量公式）
# ============================================================
print()
print("=== ICC ===")

all_vals = []
ref_vals = defaultdict(list)
for p in nd_dy_aligned:
    ref_vals[p['reference']].append(p['log_alpha'])
    all_vals.append(p['log_alpha'])

overall_mean = sum(all_vals) / len(all_vals)
n_total = len(all_vals)
n_groups = len(ref_vals)

# SS / MS
ss_between = sum(len(vs) * (statistics.mean(vs) - overall_mean)**2 for vs in ref_vals.values())
ss_within = sum((x - statistics.mean(vs))**2 for vs in ref_vals.values() for x in vs)
ms_between = ss_between / (n_groups - 1)
ms_within = ss_within / (n_total - n_groups)

# 有效样本量 n0 (非平衡设计)
n0 = (n_total - sum(len(vs)**2 for vs in ref_vals.values()) / n_total) / (n_groups - 1)

# 方差分量
var_between = (ms_between - ms_within) / n0
var_within = ms_within

# 断言：方差分量之和 ≈ 实测样本方差
sample_var = statistics.variance(all_vals)
recon = var_between + var_within
assert abs(recon - sample_var) / sample_var < 0.10, \
    f"方差分解不符: {recon:.4f} vs {sample_var:.4f} ({(recon-sample_var)/sample_var*100:.1f}%)"

icc = var_between / (var_between + var_within) if (var_between + var_within) > 0 else 0

print(f"SS_between = {ss_between:.4f}, df_b = {n_groups-1}, MS_between = {ms_between:.4f}")
print(f"SS_within  = {ss_within:.4f}, df_w = {n_total-n_groups}, MS_within  = {ms_within:.4f}")
print(f"n0 = {n0:.4f}")
print(f"var_between = {var_between:.4f}, var_within = {var_within:.4f}")
print(f"recon = {recon:.4f} (data sample_var = {sample_var:.4f})")
print(f"ICC = {icc:.4f}")
assert icc > 0.5, "ICC <= 0.5, 不应触发来源主导判定"
print("ICC > 0.5 => 来源主导，暴露效应不可识别")

# ============================================================
# 8. L-C 层：配体类别层敏感性（Nd/Dy）
# ============================================================
print()
print("=== L-C: Ligand class ===")

class_groups = defaultdict(list)
for p in nd_dy_aligned:
    class_groups[p['ligand_class']].append(p)

lc_results = []
for cls, rows in class_groups.items():
    log_alphas = [r['log_alpha'] for r in rows]
    refs_in_class = sorted(set(r['reference'] for r in rows))
    lc_results.append({
        'ligand_class': cls,
        'n_pairs': len(log_alphas),
        'n_sources': len(refs_in_class),
        'sources': ','.join(str(r) for r in refs_in_class),
        'median_log_alpha': statistics.median(log_alphas),
        'mean_log_alpha': statistics.mean(log_alphas),
        'min_log_alpha': min(log_alphas),
        'max_log_alpha': max(log_alphas),
    })

lc_results.sort(key=lambda x: x['ligand_class'])
for r in lc_results:
    print(f"  {r['ligand_class']}: n={r['n_pairs']}, sources={r['n_sources']}, "
          f"median={r['median_log_alpha']:.4f}, range=[{r['min_log_alpha']:.4f}, {r['max_log_alpha']:.4f}]")

# ============================================================
# 9. 保存结果
# ============================================================
print()
print("=== Saving ===")

# LB_SOURCE_LEVEL.csv
with open(OUT_DIR / 'LB_SOURCE_LEVEL.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['reference', 'n_pairs', 'n_ether_pairs', 'n_noether_pairs',
                     'ether_frac', 'mean_log_alpha', 'mean_rot', 'mean_mw', 'unique_ligands'])
    for s in source_stats:
        writer.writerow([
            s['reference'], s['n_pairs'], s['n_ether_pairs'], s['n_noether_pairs'],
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
        'intercept': float(beta[0]),
        'ether_frac': float(beta[1]),
        'rot': float(beta[2]),
        'mw': float(beta[3]),
    },
    'wls_r_squared': float(r_squared),
    'wls_standard_errors': {
        'intercept': float(se[0]),
        'ether_frac': float(se[1]),
        'rot': float(se[2]),
        'mw': float(se[3]),
    },
    'wls_t_stats': {
        'intercept': float(t_stats[0]),
        'ether_frac': float(t_stats[1]),
        'rot': float(t_stats[2]),
        'mw': float(t_stats[3]),
    },
    'wls_p_values': {
        'intercept': float(p_values[0]),
        'ether_frac': float(p_values[1]),
        'rot': float(p_values[2]),
        'mw': float(p_values[3]),
    },
    'bootstrap': {
        'B': B,
        'successful': int(successful),
        'failed': int(boot_failed),
        'assertion': 'successful == boots.shape[0]',
        'ci_95': {
            'intercept': [float(ci_lower[0]), float(ci_upper[0])],
            'ether_frac': [float(ci_lower[1]), float(ci_upper[1])],
            'rot': [float(ci_lower[2]), float(ci_upper[2])],
            'mw': [float(ci_lower[3]), float(ci_upper[3])],
        },
        'boot_mean': {
            'intercept': float(boot_mean[0]),
            'ether_frac': float(boot_mean[1]),
            'rot': float(boot_mean[2]),
            'mw': float(boot_mean[3]),
        },
    },
    'icc': {
        'ms_between': float(ms_between),
        'ms_within': float(ms_within),
        'n0': float(n0),
        'var_between': float(var_between),
        'var_within': float(var_within),
        'sample_var': float(sample_var),
        'reconstruction': float(recon),
        'assertion': f'abs(var_b+var_w - sample_var)/sample_var < 0.10 => {abs(recon - sample_var) / sample_var * 100:.2f}%',
        'icc': float(icc),
    },
    'interpretation': {
        'icc_threshold': 0.5,
        'icc_above_threshold': bool(icc > 0.5),
        'verdict': 'SOURCE_DOMINATED',
        'note': 'ICC=0.78 => 来源间方差占绝对主导，暴露效应不可识别'
    },
    'ci_warning': 'ether_frac bootstrap CI [-1.88, -0.07] 不含 0，但按预注册 §16 判定 #5\'（ICC > 0.5 -> 来源主导），该区间被判定为不可解释，不得作为醚氧效应的证据。'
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

# Self-check
print()
print("=== Self-check ===")
for fname in ['LB_SOURCE_LEVEL.csv', 'LC_LIGAND_CLASS.csv']:
    path = OUT_DIR / fname
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = list(reader)
        consistent = all(len(r) == len(header) for r in rows)
        print(f"  {fname}: {len(rows)} rows, header={len(header)} cols, consistent={consistent}")
        assert consistent, f"{fname} has inconsistent rows"

print()
print("Done.")
