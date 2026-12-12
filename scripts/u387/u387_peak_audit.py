# -*- coding: utf-8 -*-
"""
u387_peak_audit.py — 峰位审计：先看清函数形状，再谈"峰"
=====================================================================================
★ 为什么必须做这一步（发现的严重问题）

两版脚本给出**互相矛盾**的峰位：
  · u387_analytic_vs_full.py（粗网格 0.05 dex，扫 1e-2..1e2）→ 峰在 u = 0.1995
  · u387_peak_sharpen.py（黄金分割，扫 1e-2..1e2）      → 峰在 u = 3.40

**矛盾原因**：黄金分割假设函数**单峰**。若非单峰，它收敛到某个局部峰，
结果取决于初始区间，不可信。

⇒ 正确做法：**先做高分辨率全扫描，看清形状**，再判断是否有唯一峰、峰在哪。
这是"先看再动"的纪律。

CALIBER_CARD
  C  Context      : 审计峰位，解决两版脚本矛盾
  A  Assumption   : 展开模型 Y = z + g(z)
  L  Limitation   : 只用一种交互结构 + 一种 n
  I  Input        : src/u387/rank_analysis.py
  B  Bounds       : outputs/u387/tables/
  E  Expectation  : 给出完整形状，判定单峰/多峰
  R Reproduce     : python scripts/u387/u387_peak_audit.py
"""
import csv
import io
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'src'))

from u387 import rank_analysis as ra    # noqa: E402

TAB = os.path.join(ROOT, 'outputs', 'u387', 'tables')

LT = 0.1
PHI = 1.0
N_SPEC = 3.0
P1, P2 = 2.0 - np.sqrt(3.0), 2.0 + np.sqrt(3.0)

UU = np.array([-0.8, 0.45, 0.6])
VV = np.array([1.0, -0.55, 0.8])
ALPHA_REF = np.array([0.0, 0.25, -0.35])
BETA_REF = np.array([0.0, -0.15, 0.30])

SHAPE_REF = ALPHA_REF[:, None] + BETA_REF[None, :] + UU[:, None] * VV[None, :]
SHAPE_ZERO = UU[:, None] * VV[None, :]


def sigma_ratio(zbase, shape, lam, phi=PHI, n=N_SPEC):
    """zbase 是基准 z；格点 z = zbase + shape"""
    z = zbase + shape
    u = phi * np.exp(z)
    g = -(n ** 2) * lam * u / (1.0 + u)
    Y = z + g
    return ra.rank_report(Y)['sigma2_over_sigma1']


def main():
    os.makedirs(TAB, exist_ok=True)
    print("=" * 100)
    print("★ 峰位审计：高分辨率全扫描，看清形状")
    print("=" * 100)
    print("\n  解析根 2−√3 = %.4f,  2+√3 = %.4f" % (P1, P2))

    rows = []
    lam = 0.01
    print("\n" + "-" * 100)
    print("  λ = %.4f，形态 A：z = zbase + SHAPE（含 α,β），zbase 扫 -6..+6")
    print("-" * 100)
    print("  %-10s %-12s %-14s %-10s %s"
          % ('zbase', 'u=φe^zbase', 'σ2/σ1', '局部极大', 'θ'))
    zs = np.arange(-6.0, 6.001, 0.02)
    vals = []
    for zb in zs:
        s = sigma_ratio(zb, SHAPE_REF, lam)
        vals.append(s)
        rows.append(dict(shape='with_alpha_beta', lam=lam, zbase=zb,
                         u=np.exp(zb), sigma2_over_sigma1=s))
    vals = np.array(vals)
    # 找所有局部极大
    peaks = []
    for i in range(1, len(vals) - 1):
        if vals[i] > vals[i - 1] and vals[i] > vals[i + 1]:
            peaks.append((zs[i], np.exp(zs[i]), vals[i]))
    print("\n  **检测到 %d 个局部极大**：" % len(peaks))
    for zb, u, s in peaks:
        print("    zbase=%+.3f  u=%-12.4f σ2/σ1=%.6e" % (zb, u, s))
    if peaks:
        bz, bu, bs = max(peaks, key=lambda t: t[2])
        print("  ⇒ 全局峰在 u = %.4f（σ2/σ1 = %.6e）" % (bu, bs))
        print("  ⇒ 与 2+√3=%.4f 的比: %.3f×；与 2−√3=%.4f 的比: %.3f×"
              % (P2, bu / P2, P1, bu / P1))

    # 形态 B：纯 u·v（无 α,β）
    print("\n" + "-" * 100)
    print("  形态 B：纯 u·v（α=β=0），同样扫描")
    print("-" * 100)
    vals0 = []
    for zb in zs:
        s = sigma_ratio(zb, SHAPE_ZERO, lam)
        vals0.append(s)
        rows.append(dict(shape='pure_uv', lam=lam, zbase=zb,
                         u=np.exp(zb), sigma2_over_sigma1=s))
    vals0 = np.array(vals0)
    peaks0 = []
    for i in range(1, len(vals0) - 1):
        if vals0[i] > vals0[i - 1] and vals0[i] > vals0[i + 1]:
            peaks0.append((zs[i], np.exp(zs[i]), vals0[i]))
    print("  **检测到 %d 个局部极大**：" % len(peaks0))
    for zb, u, s in peaks0:
        print("    zbase=%+.3f  u=%-12.4f σ2/σ1=%.6e" % (zb, u, s))
    if peaks0:
        bz, bu, bs = max(peaks0, key=lambda t: t[2])
        print("  ⇒ 全局峰在 u = %.4f" % bu)

    # ---------- 判定 ----------
    print("""
====================================================================================================
  **判定（用于修正报告）**
====================================================================================================
""")
    n_pk_a = len(peaks)
    n_pk_b = len(peaks0)
    if n_pk_a > 1 or n_pk_b > 1:
        print("  ⇒ σ2/σ1 沿 u 轴 **不是单峰** ⇒ 黄金分割**不适用**，")
        print("     u387_peak_sharpen.py 给出的峰位是**算法假象**，必须作废。")
    else:
        print("  ⇒ 单峰 ⇒ 黄金分割可用。")

    # 保存
    p = os.path.join(TAB, 'U387_D_PEAK_AUDIT.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['shape', 'lam', 'zbase', 'u', 'sigma2_over_sigma1'])
        for r in rows:
            w.writerow([r['shape'], '%.6g' % r['lam'], '%.4f' % r['zbase'],
                        '%.6e' % r['u'], '%.6e' % r['sigma2_over_sigma1']])
    print("\n-> %s  (%d 行)" % (p, len(rows)))

    # 峰值列表
    p2 = os.path.join(TAB, 'U387_D_PEAK_LIST.csv')
    with io.open(p2, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['shape', 'lam', 'zbase', 'u', 'sigma2_over_sigma1',
                    'is_global'])
        gmax = max([t[2] for t in peaks]) if peaks else None
        for zb, u, s in peaks:
            w.writerow(['with_alpha_beta', '%.6g' % lam, '%.4f' % zb,
                        '%.6e' % u, '%.6e' % s,
                        'YES' if s == gmax else 'no'])
        gmax0 = max([t[2] for t in peaks0]) if peaks0 else None
        for zb, u, s in peaks0:
            w.writerow(['pure_uv', '%.6g' % lam, '%.4f' % zb,
                        '%.6e' % u, '%.6e' % s,
                        'YES' if s == gmax0 else 'no'])
    print("-> %s" % p2)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())