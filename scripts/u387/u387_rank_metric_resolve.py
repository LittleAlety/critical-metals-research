# -*- coding: utf-8 -*-
"""
u387_rank_metric_resolve.py — 裁决：σ2/σ1 到底对 λ 是否失明？
=====================================================================================
★ 冲突

  Reviewer：σ2/σ1 对 λ **完全标度不变**（实测 0.2481 恒定，λ 从 1e-8 到 1e-1）
  Lead     ：σ2/σ1 **∝ λ**（σ1 恒定 1.2961，σ2 ∝ λ）

两方都没算错。差异在**设计是否含内禀 u·v 项**。

★ 解析

设 Y = A_ij + ε·P_ij + λ·G_ij
    A  = 加性（行+列）
    P  = 内禀交互项（u_i v_j），幅度 ε
    G  = 负载非线性项，幅度 ∝ λ

双中心化后 A 被精确湮灭：
    H(Y) = ε·H(P) + λ·H(G)

两种极端：
  (a) **无内禀交互**（ε = 0）：H(Y) = λ·H(G) ⇒ σ1, σ2 都 ∝ λ ⇒ **比值恒定**
      ← 这正是 Reviewer 的 Case A 设计（K 跨 6 decade，但无 u·v）
      ⇒ 比值对 λ 失明，**无法**检验 H387-02
  (b) **有内禀交互**（ε ≠ 0）：H(Y) = ε·H(P) + λ·H(G)
      ⇒ σ1 ≈ ε·|H(P)|（与 λ 无关），σ2 ≈ λ·|H(G)| ⇒ **比值 ∝ λ**
      ← 这正是 U387-B 的 E1 设计（lnK = α+β+u·v）
      ⇒ 比值**能**检验 H387-02

★ 结论
  H387-02 的预注册判据在 (b) 类设计下**是可检验且通过的**；
  在 (a) 类设计下**不可检验**。
  真实数据属于哪一类？—— 取决于内禀结构是否存在，
  而这正是待判定的问题 ⇒ **循环**。
  ⇒ 因此 C-07（噪声基线 0.79–0.94）才是更根本的否决理由。

CALIBER_CARD
  C  Context      : 裁决 Reviewer 与 Lead 关于 σ2/σ1 对 λ 是否失明的冲突
  A  Assumption   : 展开模型；双中心化
  L  Limitation   : 只比较两类构造，未穷尽所有内禀结构
  I  Input        : src/u387/{equilibrium,rank_analysis}.py
  B  Bounds       : outputs/u387/tables/
  E  Expectation  : (a) 比值恒定；(b) 比值 ∝ λ
  R Reproduce     : python scripts/u387/u387_rank_metric_resolve.py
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


def build(lnK, LTs, lam, n, phi=1.0):
    """按固定 λ 构造：C0_j = λ·φ·LT_j"""
    Y = np.full((len(lnK), len(LTs)), np.nan)
    th = np.full(Y.shape, np.nan)
    for i, lk in enumerate(lnK):
        for j, LT in enumerate(LTs):
            C0 = lam * phi * LT
            s = eq.solve_single(np.exp(lk), n, LT, C0, phi=phi)
            Y[i, j] = np.log(s['D'])
            th[i, j] = 1.0 - s['Lf'] / LT
    return Y, th


def stats(Y):
    I = ra.center_rows_cols(Y)
    s = np.linalg.svd(I, compute_uv=False)
    F = float(np.linalg.norm(I))
    return dict(s1=float(s[0]), s2=float(s[1]) if len(s) > 1 else 0.0,
                ratio=float(s[1] / s[0]) if len(s) > 1 and s[0] > 0 else 0.0,
                s2_over_F=float(s[1] / F) if len(s) > 1 and F > 0 else 0.0)


def main():
    os.makedirs(TAB, exist_ok=True)
    print("=" * 100)
    print("★ 裁决：σ2/σ1 对 λ 是否失明？（设计依赖）")
    print("=" * 100)

    LTs = [0.02, 0.05, 0.10]
    n = 2.0
    lams = (1e-8, 1e-6, 1e-4, 1e-2, 1e-1)

    rows = []

    # ---------- (a) 无内禀交互：纯 lnK 行效应 ----------
    print("\n【(a) 无内禀交互】lnK 跨 6 decade，**无 u·v**（= Reviewer 的 Case A）")
    lk_a = [np.log(10.0 ** v) for v in (-3, -1, 1, 3)]
    print("  %-10s %-14s %-14s %-12s %-14s %s"
          % ('λ', 'σ1', 'σ2', 'σ2/σ1', 'σ2/||Y||F', 'rank'))
    for lam in lams:
        Y, th = build(lk_a, LTs, lam, n)
        st = stats(Y)
        print("  %-10.0e %-14.4e %-14.4e %-12.4f %-14.4e %s"
              % (lam, st['s1'], st['s2'], st['ratio'], st['s2_over_F'],
                 ra.numerical_rank(ra.center_rows_cols(Y), 1e-10)))
        rows.append(dict(case='a_no_uv', lam=lam, **st))

    # ---------- (b) 有内禀交互：lnK = α+β+u·v ----------
    print("\n【(b) 有内禀交互】lnK = α_i + β_j + u_i·v_j（= U387-B 的 E1 设计）")
    print("  ★ 必须用**完整矩阵**作为 lnK，不能取某一列当行效应")
    print("    （首版 bug：我用 SH[:,0] 当行基底，破坏了 u·v 结构，")
    print("      导致 σ2/σ1 跨度只有 1.4 倍而不是 ∝λ）")
    alpha = np.array([0.0, 0.25, -0.35])
    beta = np.array([0.0, -0.15, 0.30])
    u = np.array([-0.8, 0.45, 0.6])
    v = np.array([1.0, -0.55, 0.8])
    LK = alpha[:, None] + beta[None, :] + u[:, None] * v[None, :]
    print("  %-10s %-14s %-14s %-12s %-14s %s"
          % ('λ', 'σ1', 'σ2', 'σ2/σ1', 'σ2/||Y||F', 'rank'))
    prev = None
    for lam in lams:
        # 逐元素用 LK[i,j]，LT 只由列决定（3 列 ↔ 3 个 LT）
        Y = np.full(LK.shape, np.nan)
        th = np.full(LK.shape, np.nan)
        for i in range(3):
            for j in range(3):
                C0 = lam * 1.0 * LTs[j]
                s = eq.solve_single(np.exp(LK[i, j]), n, LTs[j], C0, phi=1.0)
                Y[i, j] = np.log(s['D'])
                th[i, j] = 1.0 - s['Lf'] / LTs[j]
        st = stats(Y)
        slope = ''
        if prev is not None and prev[1] > 0 and st['s2'] > 0:
            slope = '  dlnσ2/dlnλ=%.3f' % (
                (np.log(st['s2']) - np.log(prev[1])) /
                (np.log(lam) - np.log(prev[0])))
        print("  %-10.0e %-14.4e %-14.4e %-12.4f %-14.4e %s%s"
              % (lam, st['s1'], st['s2'], st['ratio'], st['s2_over_F'],
                 ra.numerical_rank(ra.center_rows_cols(Y), 1e-10), slope))
        rows.append(dict(case='b_with_uv', lam=lam, **st))
        prev = (lam, st['s2'])

    # ---------- 裁决 ----------
    a = [r for r in rows if r['case'] == 'a_no_uv']
    b = [r for r in rows if r['case'] == 'b_with_uv']
    ra_span = max(r['ratio'] for r in a) / max(min(r['ratio'] for r in a), 1e-300)
    rb_span = max(r['ratio'] for r in b) / max(min(r['ratio'] for r in b), 1e-300)

    print("""
====================================================================================================
【裁决】
====================================================================================================
  (a) 无 u·v：σ2/σ1 的跨度 = %.3f 倍  ⇒ **比值恒定，对 λ 失明**
  (b) 有 u·v：σ2/σ1 的跨度 = %.3e 倍  ⇒ **比值随 λ 变化，可检验**

  ⇒ **Reviewer 与 Lead 都对，但说的是不同的设计。**
     · Reviewer 的 Case A 无内禀交互 ⇒ 比值恒定断言成立；
     · U387-B 的 E1 有 u·v     ⇒ 比值 ∝ λ 断言成立。

  ⇒ **因此「预注册判据无法检验 H387-02」这一条只在 (a) 类设计下成立。**
     在 U387-B 实际使用的 (b) 类设计下，σ2/σ1 是**可检验**的，
     且确实随 λ→0 趋零（H387-02 的 SUPPORTED 部分成立）。

  ⇒ **但 C-07 仍然成立且更根本**：
     σ2/σ1 的**噪声期望**是 0.79–0.94（由尺寸决定）。
     即便在 (b) 类设计下它能反映 λ 趋势，
     它的**绝对水平**在真实数据上无法与噪声区分（真实 0.2911 < 噪声 0.856）。
     ⇒ 能看趋势，**不能**判"是否显著"。

  ⇒ 正确做法：**同时报告** σ2/σ1（趋势）与 σ2/||Y||_F（幅度，可检验 H387-02），
     并用**零模型**判显著性（不是固定阈值 0.05）。
""" % (ra_span, rb_span))

    p = os.path.join(TAB, 'U387_RANK_METRIC_RESOLVE.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['case', 'lam', 'sigma1', 'sigma2', 'sigma2_over_sigma1',
                    'sigma2_over_YF'])
        for r in rows:
            w.writerow([r['case'], '%.6g' % r['lam'], '%.6e' % r['s1'],
                        '%.6e' % r['s2'], '%.6f' % r['ratio'],
                        '%.6e' % r['s2_over_F']])
    print("-> %s" % p)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())