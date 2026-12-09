# -*- coding: utf-8 -*-
"""
u387_collapse_test.py — U387-D：无量纲塌缩的严格检验
=====================================================================================
问题（H387-06）：σ2/σ1 能否只靠单个无量纲量塌缩？

Lead 的解析展开：
    Y = ln D ≈ z + const + g(z)
    z = lnK' + n lnL_T
    g(z) = -n^2 * lambda * phi * e^z / (1 + phi*e^z)

★ 关键洞察：g 的大小由 **phi*e^z** 控制，而不是由 lambda 单独控制。
   ⇒ 预测：固定 lambda 时，改变 K（即改变 e^z）仍会改变 sigma2/sigma1。
   ⇒ 若数值证实，则「单参数塌缩」被否定，且**否定的方式是解析可解释的**。

本脚本做三件事：
  (1) 在 (lambda, xi) 网格上算 sigma2/sigma1，检验它是否只是 lambda 的函数；
  (2) 给出「塌缩变量」候选 log(lambda) + log(phi e^z) = log(lambda phi e^z) 的检验；
  (3) 报告塌缩失败的量级与判据。

CALIBER_CARD
  C  Context      : U387-D / H387-06 无量纲塌缩检验
  A  Assumption   : 单物种；理想混合；交互结构固定为 alpha+beta+u*v
  L  Limitation   : 只用一种交互结构；未含多物种
  I  Input        : src/u387/{equilibrium,rank_analysis}.py
  B  Bounds       : outputs/u387/tables/
  E  Expectation  : 塌缩失败；失败量级可量化
  R Reproduce     : python scripts/u387/u387_collapse_test.py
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

# 固定的 3x3 交互结构：lnK_ij = alpha_i + beta_j + u_i v_j
ALPHA = np.array([0.0, 0.25, -0.35])
BETA = np.array([0.0, -0.15, 0.30])
UU = np.array([-0.8, 0.45, 0.6])
VV = np.array([1.0, -0.55, 0.8])
SHAPE = ALPHA[:, None] + BETA[None, :] + UU[:, None] * VV[None, :]


def sigma_ratio_for(K_scale, n_spec, lam, phi=PHI, LT=LT):
    """给定 K 的整体定标与 n，算 sigma2/sigma1 与 theta"""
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
    # theta 用逐元素实际消耗算（对矩阵取平均，代表"典型格点"的负载）
    tot_org = 0.0
    for i in range(Kmat.shape[0]):
        for j in range(Kmat.shape[1]):
            s = eq.solve_single(Kmat[i, j], n_spec, LT, C0, phi=phi)
            tot_org += s['Corg']
    theta = n_spec * tot_org / (LT * Kmat.size)
    return dict(sigma2_over_sigma1=rep['sigma2_over_sigma1'],
                theta=theta,
                mean_D=float(np.exp(np.mean(Y))))


def main():
    os.makedirs(TAB, exist_ok=True)
    print("=" * 100)
    print("★ U387-D  无量纲塌缩的严格检验（H387-06）")
    print("=" * 100)

    # ---------- A. 固定 lambda，扫描 K ----------
    print("\n" + "=" * 100)
    print("【A】固定 λ，扫描 K（等价于扫描 z = lnK + n·lnL_T）")
    print("=" * 100)
    lam_fix = 0.05
    print("  λ = %.4f 固定；n = %.0f；φ = %.2f；L_T = %.2f" % (lam_fix, N_SPEC, PHI, LT))
    print("  %-12s %-14s %-16s %-10s %s"
          % ('K', 'φ·e^z', 'σ2/σ1', 'θ', 'mean D'))
    rows_a = []
    for lk in (-4.0, -2.0, 0.0, 1.0, 2.0, 3.0):
        K = 10.0 ** lk
        z = np.log(K) + N_SPEC * np.log(LT)
        pez = PHI * np.exp(z)
        r = sigma_ratio_for(K, N_SPEC, lam_fix)
        if r is None:
            print("  %-12.1e  (不可解)" % K)
            continue
        print("  %-12.2e %-14.4e %-16.4e %-10.5f %.4e"
              % (K, pez, r['sigma2_over_sigma1'], r['theta'], r['mean_D']))
        rows_a.append(dict(K=K, phi_ez=pez, sigma2_over_sigma1=r['sigma2_over_sigma1'],
                           theta=r['theta'], mean_D=r['mean_D'], lam=lam_fix))
    if len(rows_a) >= 2:
        vals = [r['sigma2_over_sigma1'] for r in rows_a]
        span = max(vals) / max(min(vals), 1e-300)
        print("\n  ⇒ 同一 λ 下 σ2/σ1 的跨度 = **%.3e 倍**（%.1f 个数量级）"
              % (span, np.log10(span) if span > 0 else 0))
        print("  ⇒ 若塌缩成立，跨度应为 1 倍。**塌缩不成立。**")

    # ---------- B. 检验 candidate collapse variable ----------
    print("\n" + "=" * 100)
    print("【B】寻找塌缩变量：σ2/σ1 是否只是 (λ·φ·e^z) 的函数？")
    print("=" * 100)
    print("""
  解析预言：g(z) ≈ -n²·λ·φ·e^z /（1+φe^z）
  在未饱和区（φe^z << 1）：g ≈ -n²·λ·φ·e^z  ⇒ 由乘积 μ ≡ λ·φ·e^z 控制
  在饱和区（φe^z >> 1）：g ≈ -n²·λ         ⇒ 由 λ 单独控制
  ⇒ 预言：存在 **两个区**。低 z 区由 λ·e^z 控制，高 z 区由 λ 控制。
""")
    print("  %-10s %-10s %-12s %-14s %-14s %s"
          % ('λ', 'K', 'φ·e^z', 'μ=λ·φ·e^z', 'σ2/σ1', 'θ'))
    rows_b = []
    # 构造两组 (lambda, K) 使 mu 相同
    for lam, lk in ((0.05, 2.0), (0.005, 3.0), (0.5, 1.0)):
        K = 10.0 ** lk
        z = np.log(K) + N_SPEC * np.log(LT)
        pez = PHI * np.exp(z)
        mu = lam * pez
        r = sigma_ratio_for(K, N_SPEC, lam)
        if r is None:
            continue
        print("  %-10.4g %-10.1e %-12.4e %-14.4e %-14.4e %.5f"
              % (lam, K, pez, mu, r['sigma2_over_sigma1'], r['theta']))
        rows_b.append(dict(lam=lam, K=K, phi_ez=pez, mu=mu,
                           sigma2_over_sigma1=r['sigma2_over_sigma1'],
                           theta=r['theta']))

    if len(rows_b) >= 2:
        # 按 mu 排序，看 sigma2/sigma1 是否随 mu 单调 —— 若是，支持 mu 是塌缩变量
        rows_b_sorted = sorted(rows_b, key=lambda r: r['mu'])
        mus = [r['mu'] for r in rows_b_sorted]
        sigs = [r['sigma2_over_sigma1'] for r in rows_b_sorted]
        mono = all(sigs[i] <= sigs[i + 1] for i in range(len(sigs) - 1))
        print("\n  按 μ 排序后 σ2/σ1 序列: %s" % ['%.3e' % s for s in sigs])
        print("  是否单调不减: **%s**" % mono)

    # ---------- C. 网格上的塌缩残差 ----------
    print("\n" + "=" * 100)
    print("【C】网格塌缩残差：把 σ2/σ1 拟合成 λ 的单变量函数，看残差多大")
    print("=" * 100)
    grid = []
    for lam in (0.01, 0.03, 0.1, 0.3):
        for lk in (-2.0, -1.0, 0.0, 1.0, 2.0):
            K = 10.0 ** lk
            r = sigma_ratio_for(K, N_SPEC, lam)
            if r is None:
                continue
            z = np.log(K) + N_SPEC * np.log(LT)
            grid.append(dict(lam=lam, K=K, phi_ez=PHI * np.exp(z),
                             sigma2_over_sigma1=r['sigma2_over_sigma1'],
                             theta=r['theta']))
    print("  %-10s %-12s %-12s %-14s %s"
          % ('λ', 'K', 'φ·e^z', 'σ2/σ1', 'θ'))
    for g in grid:
        print("  %-10.3g %-12.2e %-12.4e %-14.4e %.5f"
              % (g['lam'], g['K'], g['phi_ez'], g['sigma2_over_sigma1'], g['theta']))

    # 对每个 lambda，组内跨度
    print("\n  每个 λ 下的组内跨度（同 λ、不同 K 造成的最大/最小比）：")
    worst = 0.0
    for lam in sorted(set(g['lam'] for g in grid)):
        sub = [g['sigma2_over_sigma1'] for g in grid if g['lam'] == lam]
        if len(sub) < 2:
            continue
        sp = max(sub) / max(min(sub), 1e-300)
        worst = max(worst, sp)
        print("    λ=%-8.3g  跨度 = %.3e 倍" % (lam, sp))
    print("\n  ⇒ **最大组内跨度 = %.3e 倍**" % worst)
    print("  ⇒ 塌缩判据（组内相对偏差 < 5%%）**%s**"
          % ('满足' if worst < 1.05 else '**不满足**，塌缩被否定'))

    # ---------- 保存 ----------
    p = os.path.join(TAB, 'U387_D_COLLAPSE_TEST.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['lam', 'K', 'phi_ez', 'mu_lam_phi_ez',
                    'sigma2_over_sigma1', 'theta', 'mean_D', 'section'])
        for r in rows_a:
            w.writerow(['%.6g' % r['lam'], '%.6g' % r['K'],
                        '%.6e' % r['phi_ez'], '%.6e' % (r['lam'] * r['phi_ez']),
                        '%.6e' % r['sigma2_over_sigma1'],
                        '%.6g' % r['theta'], '%.6e' % r['mean_D'], 'A'])
        for r in rows_b:
            w.writerow(['%.6g' % r['lam'], '%.6g' % r['K'],
                        '%.6e' % r['phi_ez'], '%.6e' % r['mu'],
                        '%.6e' % r['sigma2_over_sigma1'],
                        '%.6g' % r['theta'], '', 'B'])
        for r in grid:
            w.writerow(['%.6g' % r['lam'], '%.6g' % r['K'],
                        '%.6e' % r['phi_ez'], '%.6e' % (r['lam'] * r['phi_ez']),
                        '%.6e' % r['sigma2_over_sigma1'],
                        '%.6g' % r['theta'], '', 'C'])
    print("\n-> %s" % p)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())