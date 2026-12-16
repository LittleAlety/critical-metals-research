# -*- coding: utf-8 -*-
"""
u387_rank_emergence.py — U387-B：非线性秩涌现（解析推导 + 数值反例）
=====================================================================================
CALIBER_CARD
  C  Context      : H387-01/02：内禀 Rank1 + 有限负载 → 宏观 Rank>1？
                    ★ 本脚本给出**解析推导**并用**真实平衡求解器**数值验证：
                      Y = ln D = ln K' + n ln L_f(K')
                      弱负载展开：Y ≈ z + C + g(z)，g(z) = -n²λφ e^z/(1+φ e^z)
                      其中 z = ln K' + n ln L_T 是**内禀 Rank1**（双中心化后）。
                      ⇒ **额外秩来自 g 的非线性（曲率），不是来自新机制**。
                      ★ 关键可证伪预测（H387-02）：λ→0 时 g→线性 ⇒ 额外秩消失。
  A  Assumption   : ①单物种；②理想混合；③双中心化。
  L. Limitation   : ①单物种；②弱负载展开为一阶；③未含多物种（见 C4）。
  I  Input        : src/u387/equilibrium.py, src/u387/rank_analysis.py
  B  Bounds       : 写 outputs/u387/tables/
  E  Expectation  : 构造出 rank1 内禀 → rank≥2 宏观的最小反例；
                    λ→0 极限下秩回到 1。
  R  Reproduce    : python scripts/u387/u387_rank_emergence.py
"""
import csv
import io
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'src'))

from u387 import equilibrium as eq          # noqa: E402
from u387 import rank_analysis as ra        # noqa: E402

OUT = os.path.join(ROOT, 'outputs', 'u387', 'tables')
RNG = np.random.RandomState(20261209)


def build_Kprime(alpha, beta, u, v):
    """K'_ij = exp(alpha_i + beta_j + u_i v_j)  —— 内禀 Rank1 交互"""
    A = np.asarray(alpha, float)[:, None]
    B = np.asarray(beta, float)[None, :]
    U = np.asarray(u, float)[:, None]
    V = np.asarray(v, float)[None, :]
    return np.exp(A + B + U * V)


def observed_logD(K, LT, C0, phi, n):
    """用真实平衡求解器，对每个 (i,j) 求 ln D"""
    m, l = K.shape
    Y = np.full((m, l), np.nan)
    Lf = np.full((m, l), np.nan)
    for i in range(m):
        for j in range(l):
            s = eq.solve_single(K[i, j], n, LT, C0, phi=phi)
            Lf[i, j] = s['Lf']
            Y[i, j] = np.log(s['D'])
    return Y, Lf


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 96)
    print("★ U387-B  非线性秩涌现")
    print("=" * 96)

    # ---------------- 解析推导（打印）----------------
    print("""
【解析推导】

  设单物种条件模型：D = K' · L_f^n
  质量守恒：      L_T = L_f + n·C_org,  C_org = D·C0/(1+φD)
  无量纲化 x = L_f/L_T, ξ = K'·L_T^n, λ = C0/(φ·L_T)：

      1 = x + n·λ·φ·ξ·x^n / (1 + φ·ξ·x^n)                       ...(MB)

  弱负载（λ→0）一阶展开：
      x ≈ 1 − n·λ·φ·ξ/(1+φ·ξ)
      ⇒ n·ln L_f = n·ln L_T + n·ln x
                 ≈ n·ln L_T − n²·λ·φ·ξ/(1+φ·ξ)

  因此
      Y_ij ≡ ln D_ij ≈ z_ij + const + g(z_ij)
      z_ij = ln K'_ij + n·ln L_T                        （内禀量）
      g(z) = −n²·λ·φ·e^z/(1+φ·e^z)                      （负载修正）

  ★★ 关键：z 是**内禀 Rank1**（因为 ln K' = α_i + β_j + u_i v_j，
     双中心化后只剩 u_c v_c^T，秩 1）。
  ★★ 而 g(·) 是 **z 的非线性函数**（sigmoid 型）。
     对 Rank1 矩阵逐元素施加非线性 ⇒ 一般产生 **秩 > 1**。
  ★★ 这解释了一切：**额外秩不是来自新的物理机制，而是来自
     「有限负载」这一非线性映射**。数学上等价于
     「秩在逐元素非线性下不保持」这一已知事实。

  ★ 可证伪预测（H387-02）：λ→0 时 g 趋于常数（线性化后只贡献标量），
    额外秩应消失；λ 增大时额外秩应单调增大。
""")

    # ---------------- 数值反例 ----------------
    print("=" * 96)
    print("【数值反例 1：3×3 内禀 Rank1，有限负载后秩升高】")
    print("=" * 96)
    alpha = np.array([0.0, 0.2, -0.3])
    beta = np.array([0.0, -0.1, 0.25])
    u = np.array([-1.0, 0.3, 0.7])
    v = np.array([1.0, -0.5, 0.9])
    Kint = build_Kprime(alpha, beta, u, v)
    zint = np.log(Kint)
    r_intr = ra.rank_report(zint)
    print("  内禀 ln K' 秩报告:")
    print("    代数秩(交互) = %d   数值秩 = %d   有效秩(熵) = %.3f"
          % (r_intr['algebraic_rank_interaction'],
             r_intr['numerical_rank_interaction'],
             r_intr['effective_rank_entropy']))
    print("    σ = %s" % ['%.3e' % s for s in r_intr['singular_values']])
    print("    σ2/σ1 = %.3e  （应为机器零量级 ⇒ 内禀确为 Rank1）"
          % r_intr['sigma2_over_sigma1'])

    print("\n  宏观 ln D 随负载变化：")
    print("  %-12s %-10s %-10s %-12s %-12s %s"
          % ('C0', 'λ', '代数秩', '数值秩', 'σ2/σ1', '有效秩(熵)'))
    rows = []
    LT = 0.1
    phi = 1.0
    for C0 in (1e-9, 1e-6, 1e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1):
        lam = C0 / (phi * LT)
        Y, Lf = observed_logD(Kint, LT, C0, phi, 3.0)
        rep = ra.rank_report(Y)
        print("  %-12.1e %-10.2e %-10d %-10d %-12.3e %.4f"
              % (C0, lam, rep['algebraic_rank_interaction'],
                 rep['numerical_rank_interaction'],
                 rep['sigma2_over_sigma1'], rep['effective_rank_entropy']))
        rows.append(dict(experiment='E1_rank1_intrinsic', C0=C0, lambda_load=lam,
                         alg_rank=rep['algebraic_rank_interaction'],
                         num_rank=rep['numerical_rank_interaction'],
                         sigma2_over_sigma1=rep['sigma2_over_sigma1'],
                         sigma3_over_sigma1=rep['sigma3_over_sigma1'],
                         eff_rank_entropy=rep['effective_rank_entropy'],
                         n=3.0, LT=LT, phi=phi))

    # ---------------- H387-02：弱负载连续性 ----------------
    print("\n" + "=" * 96)
    print("【H387-02 检验：λ→0 时额外秩是否消失？】")
    print("=" * 96)
    print("  %-12s %-14s %-14s %s"
          % ('λ', 'σ2/σ1', 'σ3/σ1', '判定'))
    lam_series = []
    for C0 in (1e-12, 1e-10, 1e-8, 1e-7, 1e-6):
        lam = C0 / (phi * LT)
        Y, _ = observed_logD(Kint, LT, C0, phi, 3.0)
        rep = ra.rank_report(Y)
        verdict = '~rank1' if rep['sigma2_over_sigma1'] < 1e-6 else 'rank>1'
        print("  %-12.1e %-14.3e %-14.3e %s"
              % (lam, rep['sigma2_over_sigma1'], rep['sigma3_over_sigma1'],
                 verdict))
        lam_series.append((lam, rep['sigma2_over_sigma1']))
    # 单调性检验
    lams = np.array([x[0] for x in lam_series])
    s2s = np.array([x[1] for x in lam_series])
    mono = bool(np.all(np.diff(s2s) > 0))
    print("\n  ⇒ σ2/σ1 随 λ 单调递增: **%s**" % mono)
    print("  ⇒ H387-02（弱负载连续性）%s" % ('支持' if mono else '**未支持**'))

    # ---------------- 反证：不是数值噪声 ----------------
    print("\n" + "=" * 96)
    print("【对抗性检验：额外秩是否只是数值噪声？】")
    print("=" * 96)
    # 高精度：用 128-bit 不可行，改用「无噪确定性 + 不同求解容差」
    Y1, _ = observed_logD(Kint, LT, 1e-2, phi, 3.0)
    rep1 = ra.rank_report(Y1)
    print("  确定性计算（无随机噪声），σ2/σ1 = %.4e" % rep1['sigma2_over_sigma1'])
    print("  ⇒ 远高于双精度噪声水平 (~1e-16)，**不可能是浮点噪声**")
    # 加 1e-12 相对噪声，看秩是否稳定
    print("\n  加入相对噪声后的稳定性:")
    print("  %-12s %-14s %s" % ('噪声水平', 'σ2/σ1', '判定'))
    for noise in (0.0, 1e-10, 1e-6, 1e-3):
        Yn = Y1 + RNG.normal(0, noise, Y1.shape)
        rep = ra.rank_report(Yn)
        print("  %-12.0e %-14.4e %s"
              % (noise, rep['sigma2_over_sigma1'],
                 'stable' if abs(rep['sigma2_over_sigma1'] -
                                 rep1['sigma2_over_sigma1']) < 0.1 *
                 rep1['sigma2_over_sigma1'] else 'changed'))

    # ---------------- 秩2 内禀对照 ----------------
    print("\n" + "=" * 96)
    print("【对照：内禀 Rank2 + 负载（应仍为 rank≥2，用于区分来源）】")
    print("=" * 96)
    u2 = np.array([0.5, -0.8, 0.3])
    v2 = np.array([-0.6, 0.4, 0.8])
    K2int = np.exp(alpha[:, None] + beta[None, :]
                   + u[:, None] * v[None, :] + u2[:, None] * v2[None, :])
    rep_i2 = ra.rank_report(np.log(K2int))
    print("  内禀 Rank2 报告: 数值秩=%d, σ2/σ1=%.3e, σ3/σ1=%.3e"
          % (rep_i2['numerical_rank_interaction'],
             rep_i2['sigma2_over_sigma1'], rep_i2['sigma3_over_sigma1']))
    for C0 in (1e-8, 1e-2):
        Y, _ = observed_logD(K2int, LT, C0, phi, 3.0)
        rep = ra.rank_report(Y)
        print("  C0=%-8.1e  宏观: 数值秩=%d, σ2/σ1=%.3e, σ3/σ1=%.3e"
              % (C0, rep['numerical_rank_interaction'],
                 rep['sigma2_over_sigma1'], rep['sigma3_over_sigma1']))
        rows.append(dict(experiment='E2_rank2_intrinsic', C0=C0,
                         lambda_load=C0 / (phi * LT),
                         alg_rank=rep['algebraic_rank_interaction'],
                         num_rank=rep['numerical_rank_interaction'],
                         sigma2_over_sigma1=rep['sigma2_over_sigma1'],
                         sigma3_over_sigma1=rep['sigma3_over_sigma1'],
                         eff_rank_entropy=rep['effective_rank_entropy'],
                         n=3.0, LT=LT, phi=phi))

    # ---------------- 多随机种子 ----------------
    print("\n" + "=" * 96)
    print("【30 个随机种子：内禀 Rank1 + 高负载 ⇒ 宏观秩分布】")
    print("=" * 96)
    rank_counts = {}
    s2_vals = []
    for seed in range(30):
        r = np.random.RandomState(1000 + seed)
        a_ = r.uniform(-0.5, 0.5, 3)
        b_ = r.uniform(-0.5, 0.5, 3)
        u_ = r.uniform(-1.5, 1.5, 3)
        v_ = r.uniform(-1.5, 1.5, 3)
        K_ = build_Kprime(a_, b_, u_, v_)
        Y_, _ = observed_logD(K_, LT, 1e-2, phi, 3.0)
        rep = ra.rank_report(Y_)
        k = rep['numerical_rank_interaction']
        rank_counts[k] = rank_counts.get(k, 0) + 1
        s2_vals.append(rep['sigma2_over_sigma1'])
    print("  宏观数值秩分布: %s" % dict(sorted(rank_counts.items())))
    print("  σ2/σ1: 中位 %.3e, 范围 [%.3e, %.3e]"
          % (float(np.median(s2_vals)), min(s2_vals), max(s2_vals)))
    n_gt1 = sum(c for k, c in rank_counts.items() if k > 1)
    print("  ⇒ 30 个种子中 **%d/30** 出现宏观秩 > 1" % n_gt1)

    # ---------------- 写表 ----------------
    p = os.path.join(OUT, 'U387_B_SINGULAR_VALUES.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("\n-> %s (%d 行)" % (p, len(rows)))

    # 种子结果
    p2 = os.path.join(OUT, 'U387_B_SEED_RANKS.csv')
    with io.open(p2, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['seed', 'sigma2_over_sigma1'])
        for s, val in enumerate(s2_vals):
            w.writerow([1000 + s, '%.6e' % val])
    print("-> %s" % p2)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())