# -*- coding: utf-8 -*-
"""
u387_same_design_test.py — 同设计比较：真实矩阵 vs 负载能产生什么
=====================================================================================
★ 起因

U387-B 断言 "真实 σ2/σ1 = 0.2911，负载最多 5.3e-5，差 560 倍 ⇒ 负载 REFUTED"。
而 u387_review_verify_A.py 证明 σ2/σ1 强烈依赖设计跨度。
⇒ 必须确认：这个 "560 倍" 是不是**跨设计比较**的产物？

★ 做法（严格同设计）

找出 U387-B 用的那个真实矩阵（14 元素 × 15 配体，来自
outputs/u37/U37_DISTRIBUTION_MATRIX_WIDE.csv），然后：

  1. 复现真实的 σ2/σ1（含 NaN 处理）；
  2. 用**完全相同的矩阵形状与 NaN 模式**，把 lnD 当作低负载极限的 lnK'，
     施加质量守恒（同一个 λ、φ、n），得到"该设计下负载能产生什么"；
  3. 在同一设计下比较两者。

若同设计下 load-only 仍比真实小 2–3 个数量级 ⇒ U387-B 的结论成立（但表述需精确）。
若同设计下差距缩到 <10 倍 ⇒ U387-B 的 560 倍是跨设计假象，必须修正。

CALIBER_CARD
  C  Context      : 检验 U387-B 的 560x 是否跨设计假象
  A  Assumption   : 实测 lnD 可作 lnK' 的低负载代理（λ 小 ⇒ Lf≈L_T）
  L  Limitation   : 若实测已在中等负载，代理偏保守（会低估真实内禀秩）
  I  Input        : outputs/u37/U37_DISTRIBUTION_MATRIX_WIDE.csv
  B  Bounds       : outputs/u387/tables/
  E  Expectation  : 同设计差距明确；判定 560x 是否成立
  R Reproduce     : python scripts/u387/u387_same_design_test.py
"""
import csv
import io
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'src'))

from u387 import equilibrium as eq      # noqa: E402
from u387 import rank_analysis as ra    # noqa: E402

TAB = os.path.join(ROOT, 'outputs', 'u387', 'tables')
WIDE = os.path.join(ROOT, 'outputs', 'u37', 'U37_DISTRIBUTION_MATRIX_WIDE.csv')


def load_wide():
    rows = list(csv.DictReader(io.open(WIDE, encoding='utf-8')))
    cols = [c for c in rows[0] if c != 'element']
    els = [r['element'] for r in rows]
    D = np.full((len(rows), len(cols)), np.nan)
    for i, r in enumerate(rows):
        for j, c in enumerate(cols):
            v = (r.get(c) or '').strip()
            if v in ('', 'NA', 'NaN', 'nan', 'None'):
                continue
            try:
                f = float(v)
            except ValueError:
                continue
            if f > 0:
                D[i, j] = f
    return els, cols, D


def main():
    os.makedirs(TAB, exist_ok=True)
    print("=" * 100)
    print("★ 同设计比较：真实矩阵的 σ2/σ1 vs 负载能产生的 σ2/σ1")
    print("=" * 100)

    els, ligs, D = load_wide()
    print("\n【1】真实数据矩阵")
    print("  形状: %d 元素 × %d 配体；有效格点 %d / %d"
          % (D.shape[0], D.shape[1], int(np.sum(~np.isnan(D))), D.size))
    print("  元素: %s" % ', '.join(els))
    print("  配体: %s" % ', '.join(ligs[:6]) + (' ...' if len(ligs) > 6 else ''))

    Y = np.full(D.shape, np.nan)
    m = ~np.isnan(D)
    Y[m] = np.log(D[m])
    print("  lnD 范围: %.3f .. %.3f （跨度 %.2f decades）"
          % (np.nanmin(Y), np.nanmax(Y),
             (np.nanmax(Y) - np.nanmin(Y)) / np.log(10)))

    rep_real = ra.rank_report(Y)
    sv = rep_real['singular_values']
    print("\n  奇异值: %s" % ['%.4f' % s for s in sv[:5]])
    print("  σ2/σ1 = **%.4f**" % rep_real['sigma2_over_sigma1'])
    print("  σ3/σ1 = %.4f" % rep_real['sigma3_over_sigma1'])
    print("  有效秩(熵) = %.3f" % rep_real['effective_rank_entropy'])
    print("\n  U387-B 报告值: σ1=3.381, σ2=0.984, σ2/σ1=0.2911")

    # ---------- 2. 同设计 load-only ----------
    print("\n" + "=" * 100)
    print("【2】同设计 load-only：把实测 lnD 当 lnK'，施加质量守恒")
    print("=" * 100)
    print("  说明：λ 小 ⇒ Lf≈L_T，故 lnD ≈ lnK' + n·lnL_T。")
    print("        令 lnK'_ij = lnD_ij − n·lnL_T，再求解完整质量守恒。")
    print("        NaN 模式**完全保留**（不填补）。")

    LT = 0.1
    phi = 1.0
    print("\n  %-10s %-8s %-14s %-14s %-12s %s"
          % ('n', 'λ', 'σ2/σ1(load)', 'σ2/σ1(real)', 'real/load', 'θ'))
    rows_out = []
    for n_sp in (2.0, 3.0):
        lnK_struct = Y - n_sp * np.log(LT)     # 低负载极限的 lnK'
        for lam in (1e-6, 1e-4, 1e-3, 0.01, 0.07, 0.3, 1.0):
            C0 = lam * phi * LT
            Y2 = np.full(Y.shape, np.nan)
            ok = True
            thetas = []
            for i in range(Y.shape[0]):
                for j in range(Y.shape[1]):
                    if np.isnan(lnK_struct[i, j]):
                        continue
                    K = np.exp(lnK_struct[i, j])
                    try:
                        s = eq.solve_single(K, n_sp, LT, C0, phi=phi)
                    except Exception:
                        ok = False
                        break
                    if s['D'] <= 0:
                        ok = False
                        break
                    Y2[i, j] = np.log(s['D'])
                    thetas.append(1.0 - s['Lf'] / LT)
                if not ok:
                    break
            if not ok:
                continue
            r2 = ra.rank_report(Y2)
            ratio = r2['sigma2_over_sigma1']
            gap = rep_real['sigma2_over_sigma1'] / max(ratio, 1e-300)
            th = float(np.mean(thetas)) if thetas else 0.0
            print("  %-10.1f %-8.3g %-14.4e %-14.4f %-12.2f %.5f"
                  % (n_sp, lam, ratio, rep_real['sigma2_over_sigma1'], gap, th))
            rows_out.append(dict(n=n_sp, lam=lam, sigma_load=ratio,
                                 sigma_real=rep_real['sigma2_over_sigma1'],
                                 gap=gap, theta=th))

    # ---------- 3. 判定 ----------
    print("""
====================================================================================================
【3】判定
====================================================================================================
""")
    # 取真实条件 λ≈0.07 的值
    cand = [r for r in rows_out if r['n'] == 3.0 and abs(r['lam'] - 0.07) < 1e-9]
    cand2 = [r for r in rows_out if r['n'] == 3.0 and abs(r['lam'] - 1.0) < 1e-9]
    if cand:
        g = cand[0]['gap']
        print("  真实条件 λ≈0.07（θ=%.1f%%）下，同设计 gap = **%.1f 倍**"
              % (100 * cand[0]['theta'], g))
        print("  ⇒ load-only σ2/σ1 = %.3e vs 真实 %.4f"
              % (cand[0]['sigma_load'], cand[0]['sigma_real']))
    if cand2:
        print("  极端 λ=1.0（θ=%.1f%%，不可能达到）下，gap = **%.1f 倍**"
              % (100 * cand2[0]['theta'], cand2[0]['gap']))

    print("""
  **判读**
  ────────────────────────────────────────────────────────────────
  · 若同设计 gap 与 U387-B 的 560 倍同量级 ⇒ 560x **成立**，
    U387-B 结论无需修改（但应说明"同设计"）。
  · 若同设计 gap 显著更小 ⇒ 560x 含跨设计成分，必须修正。
  · 注意：λ=1.0 时 θ 已接近饱和，现实中不可达；
    真实 Stamberga λ≈0.07 才是应引用的数字。
""")

    # 保存
    p = os.path.join(TAB, 'U387_SAME_DESIGN_TEST.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['n', 'lam', 'sigma2_load_only', 'sigma2_real', 'gap_ratio',
                    'theta'])
        for r in rows_out:
            w.writerow(['%.1f' % r['n'], '%.6g' % r['lam'],
                        '%.6e' % r['sigma_load'], '%.6f' % r['sigma_real'],
                        '%.3f' % r['gap'], '%.6f' % r['theta']])
    print("-> %s" % p)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())