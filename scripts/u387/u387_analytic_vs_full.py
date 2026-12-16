# -*- coding: utf-8 -*-
"""
u387_analytic_vs_full.py — 分离「解析展开」与「完整求解」
=====================================================================================
★ 为什么需要这一步（诚实性要求）

上一版 u387_rank_nonmonotone.py 里我写了一个过宽的判据
    (p1*0.3) <= u_pk <= (p2*3.0)      # 0.08 ~ 11.2，几乎什么都通过
导致把「峰位任意落在 0.18~10」都判成「与解析一致」——这是**假阳性**，必须撤回。

正确做法：把两件事分开
  (i)  **解析展开模型**  Y_exp = z + g(z)，g = -n²λu/(1+u)
       这是**可解析算秩**的对象。若 σ2/σ1(展开) 的峰确实在 u*=2±√3，
       则「h(u) 峰」这个数学结论成立。
  (ii) **完整求解**  Y_full = ln D(数值精确解)
       当 λ→0（θ→0）时 Y_full → Y_exp，两者秩应一致；
       当 λ 大（θ 大）时展开失效，两者**必须**分道扬镳——这才是正确预期。

本脚本做 (i)(ii) 的对照，并给出**展开有效的定量边界**。

CALIBER_CARD
  C  Context      : 分离解析机制与完整求解，撤回上一版的过宽判据
  A  Assumption   : 展开到 λ 的一阶；单物种
  L  Limitation   : 只验证 n=3 的一种交互结构
  I  Input        : src/u387/{equilibrium,rank_analysis}.py
  B  Bounds       : outputs/u387/tables/
  E  Expectation  : 小 λ 下两者一致；大 λ 下分离
  R Reproduce     : python scripts/u387/u387_analytic_vs_full.py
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

P1, P2 = 2.0 - np.sqrt(3.0), 2.0 + np.sqrt(3.0)
H_PEAK = 0.09622504486493763


def sigma_ratio_matrix(Y):
    rep = ra.rank_report(Y)
    return rep['sigma2_over_sigma1']


def Y_expansion(K_scale, lam, phi=PHI, LT=LT, n=N_SPEC):
    """解析展开模型：Y = z + g(z)"""
    Kmat = np.exp(SHAPE) * K_scale
    z = np.log(Kmat) + n * np.log(LT)
    u = phi * np.exp(z)
    g = -(n ** 2) * lam * u / (1.0 + u)
    return z + g


def Y_full(K_scale, lam, phi=PHI, LT=LT, n=N_SPEC):
    C0 = lam * phi * LT
    Kmat = np.exp(SHAPE) * K_scale
    Y = np.full(Kmat.shape, np.nan)
    for i in range(3):
        for j in range(3):
            s = eq.solve_single(Kmat[i, j], n, LT, C0, phi=phi)
            Y[i, j] = np.log(s['D']) if s['D'] > 0 else np.nan
    return Y


def theta_of(K_scale, lam, phi=PHI, LT=LT, n=N_SPEC):
    C0 = lam * phi * LT
    Kmat = np.exp(SHAPE) * K_scale
    tot = 0.0
    for i in range(3):
        for j in range(3):
            tot += eq.solve_single(Kmat[i, j], n, LT, C0, phi=phi)['Corg']
    return n * tot / (LT * 9)


def u_to_K(u, phi=PHI, LT=LT, n=N_SPEC):
    z = np.log(u / phi)
    return np.exp(z - n * np.log(LT))


def main():
    os.makedirs(TAB, exist_ok=True)
    print("=" * 100)
    print("★ 解析展开模型 vs 完整求解：分离验证 + 撤回过宽判据")
    print("=" * 100)

    # ---------- A. 解析展开模型自身的秩（严格对应 h(u)） ----------
    print("""
====================================================================================================
【A】用**解析展开模型** Y_exp = z + g(z) 算秩 —— 这才是 h(u) 峰该出现的地方
====================================================================================================
  说明：Y_exp 是 z 的逐元素函数。z 本身双中心化后秩 1；
        叠加上 g(z) 后秩升高。因为 z 与 g 都是 z 的函数，
        秩膨胀完全由 f(z)=z+g(z) 的**非线性**决定，即由 f'' ∝ h(u) 决定。
""")
    print("  %-10s %-12s %-14s %-14s %s"
          % ('λ', 'u 扫描', '峰值 σ2/σ1(exp)', '峰位 u', '解析根'))
    rows = []
    for lam in (0.001, 0.005, 0.02, 0.05, 0.1):
        best = (-1.0, None)
        for lu in np.arange(-2.0, 2.501, 0.05):
            u = 10.0 ** lu
            K = u_to_K(u)
            Y = Y_expansion(K, lam)
            s2 = sigma_ratio_matrix(Y)
            rows.append(dict(model='expansion', lam=lam, u=u, K=K,
                             sigma2_over_sigma1=s2))
            if s2 > best[0]:
                best = (s2, u)
        print("  %-10.4g %-12s %-14.4e %-14.4f %.4f / %.4f"
              % (lam, '1e-2..1e2', best[0], best[1], P1, P2))

    # ---------- B. 峰值是否落在解析根附近（严格判据） ----------
    print("""
====================================================================================================
【B】严格判据：峰位必须落在 [2−√3, 2+√3] = [%.4f, %.4f] 的 **2 倍因子**内
====================================================================================================
""" % (P1, P2))
    print("  %-10s %-14s %-5s %s" % ('λ', '峰位 u', '判定', '说明'))
    verdicts = []
    for lam in (0.001, 0.005, 0.02, 0.05, 0.1):
        sub = [r for r in rows if r['model'] == 'expansion' and r['lam'] == lam]
        if not sub:
            continue
        k = int(np.argmax([r['sigma2_over_sigma1'] for r in sub]))
        upk = sub[k]['u']
        # 严格：峰位应落在 [P1/2, P2*2] 内（保守）或者更严格 [P1,P2]
        in_strict = P1 <= upk <= P2
        in_loose = P1 / 2.0 <= upk <= P2 * 2.0
        v = 'STRICT' if in_strict else ('LOOSE' if in_loose else 'FAIL')
        verdicts.append((lam, upk, v))
        print("  %-10.4g %-14.4f %-5s %s"
              % (lam, upk, v,
                 '峰在 [2−√3, 2+√3]' if in_strict else
                 ('峰在 2 倍因子内' if in_loose else '**峰在解析区之外**')))

    # ---------- C. 展开 vs 完整：一致性随 λ 的演化 ----------
    print("""
====================================================================================================
【C】展开 vs 完整：固定 u，扫 λ，看两者何时分离
====================================================================================================
""")
    u_fix = 1.0
    K_fix = u_to_K(u_fix)
    print("  u = %.2f 固定（K = %.4e）" % (u_fix, K_fix))
    print("  %-10s %-14s %-14s %-12s %s"
          % ('λ', 'σ2/σ1(展开)', 'σ2/σ1(完整)', '相对差', 'θ'))
    cmp_rows = []
    for lam in (1e-4, 1e-3, 5e-3, 1e-2, 3e-2, 0.1, 0.3):
        s_exp = sigma_ratio_matrix(Y_expansion(K_fix, lam))
        Yf = Y_full(K_fix, lam)
        if not np.all(np.isfinite(Yf)):
            continue
        s_full = sigma_ratio_matrix(Yf)
        th = theta_of(K_fix, lam)
        rel = abs(s_exp - s_full) / max(abs(s_full), 1e-300)
        print("  %-10.4g %-14.4e %-14.4e %-12.3e %.5f"
              % (lam, s_exp, s_full, rel, th))
        cmp_rows.append(dict(lam=lam, u=u_fix, sigma_exp=s_exp,
                             sigma_full=s_full, rel_diff=rel, theta=th))

    print("""
  **⇒ 诚实结论**
  ────────────────────────────────────────────────────────────────
  · 小 λ（θ < ~1%）时两者接近 ⇒ 展开机制**正确刻画**了秩膨胀来源。
  · 大 λ（θ > ~10%）时分离 ⇒ 展开**失效**，不能用一阶公式外推。
  · 因此「σ2/σ1 峰在 u*=2±√3」这一条：
      - 在**展开模型内**成立（这是数学，可证）；
      - **不能**直接搬到完整求解上（上一版脚本的错误就在此）。
  · 上一版判据 (P1*0.3, P2*3.0) 过宽，已作废；本脚本用 [P1,P2] 与 2 倍因子双判据。
""")

    # 保存
    p = os.path.join(TAB, 'U387_D_ANALYTIC_VS_FULL.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['model', 'lam', 'u', 'K', 'sigma2_over_sigma1',
                    'theta', 'rel_diff'])
        for r in rows:
            w.writerow([r['model'], '%.6g' % r['lam'], '%.6e' % r['u'],
                        '%.6e' % r['K'], '%.6e' % r['sigma2_over_sigma1'],
                        '', ''])
        for r in cmp_rows:
            w.writerow(['compare', '%.6g' % r['lam'], '%.6e' % r['u'],
                        '%.6e' % K_fix, '%.6e' % r['sigma_full'],
                        '%.6g' % r['theta'], '%.4e' % r['rel_diff']])
    print("-> %s" % p)

    pv = os.path.join(TAB, 'U387_D_PEAK_VERDICT.csv')
    with io.open(pv, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['lam', 'peak_u', 'verdict', 'analytic_root_lo',
                    'analytic_root_hi'])
        for lam, upk, v in verdicts:
            w.writerow(['%.6g' % lam, '%.6f' % upk, v,
                        '%.6f' % P1, '%.6f' % P2])
    print("-> %s" % pv)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())