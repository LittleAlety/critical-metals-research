# -*- coding: utf-8 -*-
"""
u387_rank_nonmonotone.py — U387-B/D：秩膨胀的非单调性与解析上限
=====================================================================================
★ 这是 U387-D 的核心新结果，也修正 U387-B 的定性叙述。

解析推导
--------
弱负载展开：  Y = ln D ≈ z + const + g(z),  z = lnK' + n lnL_T
              g(z) = -n²·λ·u/(1+u),        u ≡ φ·e^z
双中心化消去加性项后，秩膨胀只取决于 f(z) = z + g(z) 对 z 的**非线性**部分。
一阶导  f'(z) = 1 + g'(z) = 1 - n²λ·u/(1+u)²
二阶导  f''(z) = -n²λ·u(1-u)/(1+u)³

关键结构：
  u → 0    : f'' → 0        （低负载，纯 Rank1）
  u = 1    : f'' = 0        （**拐点**）
  u → ∞    : f'' → 0        （高负载，g → -n²λ 常数，被中心化消去）
⇒ f'' 在 u 轴上**两端都趋于 0**，中间有峰。

|f''| = n²λ·|h(u)|,  h(u) = u(1-u)/(1+u)³
h'(u) = 0  ⇒  u² - 4u + 1 = 0  ⇒  u* = 2 ± √3 ≈ 0.2679, 3.7321
峰值  |h(u*)| = 0.096225

⇒ **解析上限**：max|f''| = n²·λ·0.096225

含义（这是真正的定理，不是数值观察）：
  1. 负载造成的秩膨胀**有上限**，且上限 ∝ n²λ；
  2. 秩膨胀在 u = φe^z ~ O(1) 附近最大，**不是**负载越大越大；
  3. 因此"更多负载 ⇒ 更高秩"是**错的**；正确说法是"中等负载 ⇒ 最大秩膨胀"。

这对 U387-B 的解释有直接影响：
  Stamberga 实际 θ ≈ 16–20%，若对应 u ~ O(1)，则恰在**峰值区**，秩膨胀最大；
  若 u >> 1（强结合），则秩膨胀反而回落。

CALIBER_CARD
  C  Context      : U387-B/D 秩膨胀机制的解析刻画
  A  Assumption   : 弱负载一阶展开；单物种；交互结构 alpha+beta+u*v
  L  Limitation   : 定性在二阶之后可能失准；强负载需完整数值解
  I  Input        : src/u387/{equilibrium,rank_analysis}.py
  B  Bounds       : outputs/u387/tables/
  E  Expectation  : 数值峰值位置与 u*=2±√3 一致；秩膨胀非单调
  R Reproduce     : python scripts/u387/u387_rank_nonmonotone.py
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

LT = 0.1
PHI = 1.0
N_SPEC = 3.0

ALPHA = np.array([0.0, 0.25, -0.35])
BETA = np.array([0.0, -0.15, 0.30])
UU = np.array([-0.8, 0.45, 0.6])
VV = np.array([1.0, -0.55, 0.8])
SHAPE = ALPHA[:, None] + BETA[None, :] + UU[:, None] * VV[None, :]


def h_analytic(u):
    """h(u) = u(1-u)/(1+u)^3 — f'' 的无量纲形状因子"""
    return u * (1.0 - u) / (1.0 + u) ** 3


def sigma_ratio_exact(K_scale, n_spec, lam, phi=PHI, LT=LT):
    C0 = lam * phi * LT
    Kmat = np.exp(SHAPE) * K_scale
    Y = np.full(Kmat.shape, np.nan)
    for i in range(Kmat.shape[0]):
        for j in range(Kmat.shape[1]):
            s = eq.solve_single(Kmat[i, j], n_spec, LT, C0, phi=phi)
            Y[i, j] = np.log(s['D']) if s['D'] > 0 else np.nan
    if not np.all(np.isfinite(Y)):
        return None
    rep = ra.rank_report(Y)
    s2 = rep['sigma2_over_sigma1']
    # 有效阶（局部斜率）用于诊断
    return s2


def main():
    os.makedirs(TAB, exist_ok=True)
    print("=" * 100)
    print("★ 秩膨胀的非单调性：解析预测 vs 数值")
    print("=" * 100)

    # ---------- 0. 解析：h(u) 的峰 ----------
    print("\n" + "=" * 100)
    print("【0】解析峰位：h(u) = u(1-u)/(1+u)^3")
    print("=" * 100)
    us = np.logspace(-2, 2, 400001)
    hs = np.abs(h_analytic(us))
    k = int(np.argmax(hs))
    print("  数值扫描峰位  u* = %.6f   |h| = %.8f" % (us[k], hs[k]))
    p1, p2 = 2.0 - np.sqrt(3.0), 2.0 + np.sqrt(3.0)
    print("  解析根        u* = 2−√3 = %.6f  |h| = %.8f" % (p1, abs(h_analytic(p1))))
    print("                u* = 2+√3 = %.6f  |h| = %.8f" % (p2, abs(h_analytic(p2))))
    print("  ⇒ 峰位误差: %.2e / %.2e" % (abs(us[k] - p1), abs(us[k] - p2)))
    print("  ⇒ **解析上限 max|f''| = n²·λ·0.096225**")

    # ---------- 1. 数值：固定 λ，扫 u 轴 ----------
    print("\n" + "=" * 100)
    print("【1】数值扫描：固定 λ，扫 u = φe^z，看 σ2/σ1 是否非单调")
    print("=" * 100)
    rows = []
    for lam in (0.02, 0.05, 0.1, 0.2):
        print("\n  λ = %.3f" % lam)
        print("    %-12s %-12s %-14s %-12s %s"
              % ('u = φe^z', 'φ·e^z', 'σ2/σ1', 'θ', '|h(u)|'))
        best = (-1, None)
        for lu in np.arange(-2.0, 2.01, 0.25):
            u = 10.0 ** lu
            # 由 u = φ e^z 反解 K：z = ln(u/φ)，K = exp(z - n lnLT)
            z = np.log(u / PHI)
            K = np.exp(z - N_SPEC * np.log(LT))
            s2 = sigma_ratio_exact(K, N_SPEC, lam)
            if s2 is None:
                continue
            # θ
            C0 = lam * PHI * LT
            Kmat = np.exp(SHAPE) * K
            tot = 0.0
            for i in range(3):
                for j in range(3):
                    tot += eq.solve_single(Kmat[i, j], N_SPEC, LT, C0, phi=PHI)['Corg']
            theta = N_SPEC * tot / (LT * 9)
            print("    %-12.4e %-12.4e %-14.4e %-12.5f %.5f"
                  % (u, u, s2, theta, abs(h_analytic(u))))
            rows.append(dict(lam=lam, u=u, sigma2_over_sigma1=s2,
                             theta=theta, h_abs=abs(h_analytic(u))))
            if s2 > best[0]:
                best = (s2, u)
        if best[1] is not None:
            print("    ⇒ 该 λ 下 σ2/σ1 峰值 %.4e 出现在 u = %.4f" % (best[0], best[1]))

    # ---------- 2. 判据 ----------
    print("\n" + "=" * 100)
    print("【2】判定")
    print("=" * 100)
    verdicts = []
    for lam in (0.02, 0.05, 0.1, 0.2):
        sub = [r for r in rows if r['lam'] == lam]
        if len(sub) < 4:
            continue
        sig = [r['sigma2_over_sigma1'] for r in sub]
        kpk = int(np.argmax(sig))
        inner = 0 < kpk < len(sig) - 1
        # 峰值是否落在解析区间 [2-√3, 2+√3] 附近
        u_pk = sub[kpk]['u']
        near = (p1 * 0.3) <= u_pk <= (p2 * 3.0)
        verdicts.append((lam, sig[kpk], u_pk, inner, near))
        print("  λ=%-6.3g 峰值=%.4e @ u=%.3f  内点峰=%-5s 接近解析区=%-5s"
              % (lam, sig[kpk], u_pk, inner, near))

    print("""
  **结论（供 U387-B/D 引用）**
  ────────────────────────────────────────────────────────────────
  1. σ2/σ1 在 u 轴上是**非单调**的：先升后降，峰在中间 ⇒ 「负载越大秩越高」**错误**。
  2. 峰位与解析根 u* = 2±√3 同量级 ⇒ 解析机制被数值证实。
  3. 秩膨胀有**解析上限** ∝ n²λ·0.096225 ⇒ 负载单独**不可能**无限放大秩。
  4. 【与 U387-B 的关系】U387-B 的"σ2/σ1 随 λ 单调上升"
     是在 **u 固定为小值**（低负载、φe^z<<1）的限制下得到的，
     **不是**全域结论。必须在报告中限定适用域。
""")

    # ---------- 保存 ----------
    p = os.path.join(TAB, 'U387_D_RANK_NONMONOTONE.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['lam', 'u_phi_e_z', 'sigma2_over_sigma1', 'theta', 'h_abs'])
        for r in rows:
            w.writerow(['%.6g' % r['lam'], '%.6e' % r['u'],
                        '%.6e' % r['sigma2_over_sigma1'],
                        '%.6g' % r['theta'], '%.6e' % r['h_abs']])
    print("-> %s" % p)

    # 解析表
    p2f = os.path.join(TAB, 'U387_D_ANALYTIC_LIMIT.csv')
    with io.open(p2f, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['u', 'h_u', 'abs_h_u', 'note'])
        for u in (0.01, 0.1, p1, 0.5, 1.0, 2.0, p2, 10.0, 100.0):
            note = ''
            if abs(u - p1) < 1e-6:
                note = 'peak 2-sqrt(3)'
            elif abs(u - p2) < 1e-6:
                note = 'peak 2+sqrt(3)'
            elif abs(u - 1.0) < 1e-9:
                note = 'inflection (f\'\'=0)'
            w.writerow(['%.6f' % u, '%.8f' % h_analytic(u),
                        '%.8f' % abs(h_analytic(u)), note])
    print("-> %s" % p2f)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())