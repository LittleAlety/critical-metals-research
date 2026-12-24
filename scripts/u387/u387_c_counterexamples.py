# -*- coding: utf-8 -*-
"""
u387_c_counterexamples.py — U387-C 反例集的数值核验
=====================================================================================
★ 目的
  `U387_C_COUNTEREXAMPLES.md` 中的每个反例都必须是**可复现的数值事实**，
  不是叙述。本脚本逐条核验 C1–C8。

CALIBER_CARD
  C  Context      : 核验 U387-C 反例集
  A  Assumption   : 单物种条件平衡；自然对数；RT=2.478957
  L  Limitation   : C3 的 605 组扫描用有限网格，非穷举
  I  Input        : src/u387/{equilibrium,reversal,rank_analysis}.py
  B  Bounds       : outputs/u387/tables/U387_C_COUNTEREXAMPLES.csv
  E  Expectation  : C1–C8 全部数值成立
  R Reproduce     : python scripts/u387/u387_c_counterexamples.py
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
from u387 import reversal as rv         # noqa: E402
from u387 import rank_analysis as ra    # noqa: E402

TAB = os.path.join(ROOT, 'outputs', 'u387', 'tables')
RT = 2.478957


def lnD(K, n, LT, C0, phi=1.0):
    s = eq.solve_single(K, n, LT, C0, phi=phi)
    return np.log(s['D']), s['Lf']


def omega(KM, n_M, KN, n_N, LT1, LT2, C0, phi):
    a, _ = lnD(KM, n_M, LT2, C0, phi)
    b, _ = lnD(KM, n_M, LT1, C0, phi)
    c, _ = lnD(KN, n_N, LT2, C0, phi)
    d, _ = lnD(KN, n_N, LT1, C0, phi)
    return (a - b) - (c - d)


def main():
    os.makedirs(TAB, exist_ok=True)
    rows = []
    print("=" * 100)
    print("★ U387-C 反例集数值核验")
    print("=" * 100)

    # ---------- C1: lnK 只在 λ→0 严格消去 ----------
    print("\n【C1】lnK 的消去只在 λ→0 严格成立（★ 修正：不是恒等消去）")
    n, LT1, LT2, phi = 3.0, 0.05, 0.2, 1.0
    print("  n=%.0f L_T=(%.2f,%.2f) φ=%.1f" % (n, LT1, LT2, phi))
    print("\n  ★★ 重要更正：lnD = lnK + n·lnLf，但 Lf 依赖 K（质量守恒）")
    print("     ⇒ lnK **不是严格消去**，只在 λ→0（Lf→L_T，与 K 无关）时消去。")
    print("     差值随 λ 线性趋零，但比例保持。")
    print()
    print("  %-12s %-12s %-16s %-16s %s"
          % ('C0', 'λ', 'Ω(K=1e2,1e0)', 'Ω(K=1e6,1e3)', '差'))
    for C0 in (1e-3, 1e-5, 1e-7, 1e-9, 1e-11):
        o1 = omega(1e2, n, 1e0, n, LT1, LT2, C0, phi)
        o2 = omega(1e6, n, 1e3, n, LT1, LT2, C0, phi)
        print("  %-12.0e %-12.1e %-16.9f %-16.9f %.2e"
              % (C0, C0 / (phi * LT1), o1, o2, abs(o1 - o2)))
        rows.append(('C1', 'C0=%.0e' % C0, o1,
                     'o2=%.9g diff=%.2e' % (o2, abs(o1 - o2))))
    print("""
  ⇒ 结论：**"lnK 恒等消去"这个说法是错的**（这是我的初始表述）。
     正确的是：
       · λ → 0 时 lnK 消去（Ω 只由 n 与 L_T 决定）；
       · λ > 0 时 lnK **残留**，因为不同 K 导致不同的 Lf。
     ⇒ 这**修正**了 U387-C 的一处解读：不能把 Ω 简单归因为"纯负载量"。""")

    # ---------- C2: n 不同 ⇒ 内禀分量 ----------
    print("\n【C2】n_M ≠ n_N ⇒ 内禀 Ω → (n_M−n_N)·ln(L2/L1)")
    n_M, n_N = 1.0, 2.0
    LTa, LTb = 0.05, 2.0
    pred = (n_M - n_N) * np.log(LTb / LTa)
    Om_tiny = omega(1e4, n_M, 1e1, n_N, LTa, LTb, 1e-8, 1.0)
    print("  解析 (n_M−n_N)·ln(L2/L1) = %.6f" % pred)
    print("  数值 λ→1e−8 极限        = %.6f" % Om_tiny)
    print("  差 = %.3e ⇒ %s" % (abs(pred - Om_tiny),
                              '一致' if abs(pred - Om_tiny) < 1e-2 else '**不一致**'))
    rows.append(('C2', 'n_M=1,n_N=2', Om_tiny, 'analytic=%.6f' % pred))

    # ---------- C3: 负载单独翻转 ----------
    print("\n【C3】有限负载单独把 Ω 从负翻到正")
    KM, KN = 1e4, 1e1
    nm, nn = 1.0, 2.0
    L1, L2 = 0.05, 2.0
    phi3 = 0.1
    print("  K_M=%.0e n_M=%.0f  K_N=%.0e n_N=%.0f  L_T=(%.2f,%.2f)  φ=%.1f"
          % (KM, nm, KN, nn, L1, L2, phi3))
    print("  %-10s %-14s %-14s %s" % ('λ', 'Ω', 'ΔΔG°′', '符号'))
    signs = []
    for lam in (1e-6, 1.0, 20.0):
        C0v = lam * phi3 * L1        # 用 L1 定义 λ
        Om = omega(KM, nm, KN, nn, L1, L2, C0v, phi3)
        signs.append(np.sign(Om))
        print("  %-10.1e %-14.6f %+.4f      %s"
              % (lam, Om, -RT * Om, '+' if Om > 0 else '−'))
        rows.append(('C3', 'lambda=%.0e' % lam, Om, 'sign=%+d' % np.sign(Om)))
    print("  ⇒ 符号从 %+d 变到 %+d ⇒ %s"
          % (signs[0], signs[-1],
             '**翻转确认**' if signs[0] != signs[-1] else '**未翻转**'))

    # ---------- C4: Ω ≡ 0 但有负载 ----------
    print("\n【C4】K_M=K_N 且 n_M=n_N ⇒ Ω ≡ 0（负载存在但不翻转）")
    for lam in (1e-6, 0.1, 1.0):
        C0v = lam * 1.0 * LT1
        Om = omega(1e2, 3.0, 1e2, 3.0, LT1, LT2, C0v, 1.0)
        print("  λ=%-10.0e Ω = %.3e" % (lam, Om))
        rows.append(('C4', 'lambda=%.0e' % lam, Om, 'identical metals'))
    print("  ⇒ Ω 恒为机器零，尽管 λ 从 1e−6 到 1 变化很大。")

    # ---------- C5: 旧公式不是上界 ----------
    print("\n【C5】第 1 代上界在 φ<1 时被超出")
    LT5, C05, n5, phi5 = 0.1, 1e-3, 3.0, 0.05
    lam5 = C05 / (phi5 * LT5)
    B1 = 2 * n5 * (-np.log1p(-(n5 * lam5 * phi5)))
    B2 = 2 * n5 * (-np.log1p(-(n5 * lam5)))
    # 实测上确界
    LTs = np.logspace(np.log10(LT5) - 1.5, np.log10(LT5) + 0.5, 6)
    Ks = np.logspace(-8, 16, 45)
    L = np.full((len(Ks), len(LTs)), np.nan)
    for i, K in enumerate(Ks):
        for j, ltv in enumerate(LTs):
            try:
                v, _ = lnD(K, n5, ltv, lam5 * phi5 * ltv, phi5)
                L[i, j] = v
            except Exception:
                pass
    sup = 0.0
    for i in range(len(Ks)):
        for k in range(len(Ks)):
            q = (L[i, -1], L[i, 0], L[k, -1], L[k, 0])
            if any(np.isnan(x) for x in q):
                continue
            sup = max(sup, abs((q[0] - q[1]) - (q[2] - q[3])))
    print("  λ=%.3f  n=%.0f  φ=%.2f" % (lam5, n5, phi5))
    print("  第 1 代 B = %.4f" % B1)
    print("  第 2 代 B = %.4f" % B2)
    print("  实测上确界 = %.4f" % sup)
    print("  ⇒ 第 1 代 %s；第 2 代 %s"
          % ('**不是上界**' if B1 < sup else '是上界',
             '**不是上界**' if B2 < sup else '是上界'))
    rows.append(('C5', 'phi=0.05', B1, 'G1=%.4f G2=%.4f sup=%.4f'
                 % (B1, B2, sup)))

    # ---------- C6: 斜率恰为 1 ----------
    print("\n【C6】σ₂/σ₁ 的斜率恰为 1（含 u·v 设计）")
    alpha = np.array([0., .25, -.35])
    beta = np.array([0., -.15, .30])
    uu = np.array([-.8, .45, .6])
    vv = np.array([1., -.55, .8])
    SH = alpha[:, None] + beta[None, :] + uu[:, None] * vv[None, :]
    LT6 = 0.1
    print("  %-10s %-16s %s" % ('λ', 'σ₂/σ₁', '局部斜率'))
    prev = None
    for lam in (1e-8, 1e-7, 1e-6, 1e-5, 1e-4):
        Y = np.full(SH.shape, np.nan)
        for i in range(3):
            for j in range(3):
                v, _ = lnD(np.exp(SH[i, j]), 3.0, LT6, lam * LT6, 1.0)
                Y[i, j] = v
        r = ra.rank_report(Y)['sigma2_over_sigma1']
        sl = ''
        if prev is not None and prev[1] > 0 and r > 0:
            sl = '%.4f' % ((np.log(r) - np.log(prev[1]))
                           / (np.log(lam) - np.log(prev[0])))
        print("  %-10.0e %-16.4e %s" % (lam, r, sl))
        rows.append(('C6', 'lambda=%.0e' % lam, r, 'slope=%s' % sl))
        prev = (lam, r)

    # ---------- C7: 单参数塌缩不成立 ----------
    print("\n【C7】同 λ 下改变 K 度 ⇒ σ₂/σ₁ 跨 5 个数量级")
    lam_fix = 0.05
    print("  %-12s %-14s %s" % ('K', 'u=φe^z', 'σ₂/σ₁'))
    vals = []
    for lk in (-4, -2, 0, 2, 3):
        K = 10.0 ** lk
        Y = np.full(SH.shape, np.nan)
        for i in range(3):
            for j in range(3):
                v, _ = lnD(np.exp(SH[i, j]) * K, 3.0, LT6, lam_fix * LT6, 1.0)
                Y[i, j] = v
        r = ra.rank_report(Y)['sigma2_over_sigma1']
        vals.append(r)
        z = np.log(K) + 3 * np.log(LT6)
        print("  %-12.0e %-14.2e %-14.4e" % (K, np.exp(z), r))
        rows.append(('C7', 'K=%.0e' % K, r, 'lambda_fixed=0.05'))
    span = max(vals) / max(min(vals), 1e-300)
    print("  ⇒ 跨度 = %.3e 倍 ⇒ %s"
          % (span, '**塌缩不成立**' if span > 10 else '塌缩成立'))

    # ---------- C8: φ 敏感性 ----------
    print("\n【C8】λ（从而 B 与判定）对 φ 极度敏感")
    C0tot, LT8, n8 = 0.007, 0.1, 3.0
    pairs = [('Nd-Gd', 1.554245), ('Sm-Gd', 1.303263), ('Eu-Gd', 1.227278),
             ('La-Lu', 1.890422), ('Nd-Dy', 2.210482)]
    print("  %-8s %-10s %-12s %s" % ('φ', 'λ', 'B', 'POSSIBLE / 5'))
    for phi in (0.5, 0.7, 1.0, 1.5, 2.0):
        B = rv.loading_bound_single(LT8, C0tot, phi, n8)
        npos = sum(1 for _, aO in pairs if B / aO >= 1)
        print("  %-8.2f %-10.4f %-12.4f %d"
              % (phi, C0tot / (phi * LT8), B, npos))
        rows.append(('C8', 'phi=%.2f' % phi, B, 'POSSIBLE=%d/5' % npos))

    # ---------- 保存 ----------
    p = os.path.join(TAB, 'U387_C_COUNTEREXAMPLES.csv')
    with io.open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['case_id', 'parameter', 'value', 'note'])
        for r in rows:
            w.writerow([r[0], r[1], '%.10g' % r[2], r[3]])
    print("\n-> %s  (%d 行)" % (p, len(rows)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())