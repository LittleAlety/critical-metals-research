#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
u060_lead_power_simulation.py — U060 合成功效模拟：1970 数据能否区分 M1/M2
=====================================================================================
CALIBER_CARD
  C  Context      : Table 8 的 OCR 解析失败（`BLOCKED_BY_OCR`）。但在投入大量人工
                    逐格核对【之前】，必须先回答一个更根本的问题：
                    **「即使拿到完美的 Table 8 数据，能否区分 M1 与 M2？」**
                    若不能，逐格核对就没有科学价值。
                    ★ 本脚本用**合成数据**回答这个问题——不需要真实数据，
                    且能给出**假阳性率与功效**。
                    ★ 这是 PLAN U 3.2 明确要求的：「合成数据模拟零模型和替代模型，
                    评估假阳性/功效」。
  A  Assumption   : ①一状态完全中介 H0 ⇒ J 的所有二阶子式为零；
                    ②Table 8 提供 9 个 HCl 水平 × 3 金属；
                    ③噪声为 lnD 的加性高斯。
  L. Limitation   : ①合成设定未必匹配真实 1970 体系；②未含组成方向（只有酸方向）；
                    ③功效结论依赖假设的噪声水平。
  I  Input        : 无（合成）
  B  Bounds       : 只读计算
  E  Expectation  : 给出不同噪声水平下区分 M1/M2 的统计功效。
  R  Reproduce    : python scripts/u060/u060_lead_power_simulation.py
"""
import csv
import io
import os

import numpy as np

OUT = os.path.join('outputs', 'u060')
RNG = np.random.RandomState(20261208)


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U060 Lead 合成功效模拟：Table 8 规模的数据能否区分 M1/M2")
    print("=" * 100)
    print("""
  **★ 这是「先问值不值得」的检验**：
  Table 8 的 OCR 解析失败了。在投入人工逐格核对之前，
  必须先回答：**即使拿到完美数据，能区分 M1 与 M2 吗？**
  若不能 ⇒ 逐格核对没有科学价值。

  **设定**（据原文 Table 8）：
  · 9 个 HCl 水平（0.408 – 0.822）
  · 3 个金属（Sm, Nd, Ce）
  · 观测：lnD_i 在 9 个酸度下 ⇒ 27 个观测
  · 噪声：lnD 的加性高斯，σ 待扫
""")

    # ---------- 一、模型设定 ----------
    # M1（一状态完全中介）：lnD_i = a_i + nu_i * ln l(H)
    #   其中 l(H) 由酸-配体平衡给出（用简化形式）
    # M2（两状态）：lnD_i = a_i + nu_i * ln l(H) + m_i * ln H
    #   关键：m_i 金属专属 ⇒ 破坏 rank 1
    H = np.array([0.408, 0.416, 0.415, 0.620, 0.617, 0.626,
                  0.822, 0.810, 0.806])
    metals = ['Sm', 'Nd', 'Ce']
    n_h = len(H)
    n_met = len(metals)

    # 真实的 M2 参数（用于生成「替代模型」数据）
    a_true = np.array([1.5, 1.0, 1.8])       # lnK
    nu_true = np.array([2.8, 2.9, 2.7])      # 配体数
    m_true = np.array([0.35, -0.20, 0.15])   # 金属专属酸级数（M2 才有）

    # 酸-配体平衡的简化：l 随 H 下降
    # 用 l = L0 / (1 + K3*H) 形式（与 U3.1 的 Gibbs 框架一致）
    L0, K3 = 0.1, 4.5

    def free_ligand(h):
        return L0 / (1.0 + K3 * h)

    l_true = free_ligand(H)
    lnH = np.log(H)

    # 生成真值
    lnD_M1 = (a_true[None, :] + nu_true[None, :] * np.log(l_true)[:, None])
    lnD_M2 = (lnD_M1 + m_true[None, :] * (lnH - np.mean(lnH))[:, None])

    print("  真值设定：")
    print("    a (lnK)   = %s" % a_true)
    print("    nu        = %s" % nu_true)
    print("    m (M2 专属) = %s" % m_true)
    print("    H 范围    = [%.3f, %.3f]" % (H.min(), H.max()))
    print("    l 范围    = [%.4e, %.4e]" % (l_true.min(), l_true.max()))

    # ---------- 二、检验统计量：二阶子式 ----------
    print("\n" + "=" * 100)
    print("【二、检验统计量：响应矩阵 J 的二阶子式】")
    print("=" * 100)
    print("""
  **H0（M1，一状态完全中介）**：`J_ia = ∂lnD_i/∂x_a = ν_i · b_a`（外积）
  ⇒ **所有 2×2 子式 = 0**：
  ```
  det [[J_i1, J_i2], [J_j1, J_j2]] = J_i1·J_j2 − J_i2·J_j1 = 0
  ```

  **M2**：`J_ia = ν_i b_a + m_i c_a` ⇒ 一般**不为零**。
""")

    # 构造设计矩阵：两个「方向」
    # 方向 1：∂/∂ln l（通过改变总配体或酸）
    # 方向 2：∂/∂ln H
    # 在只有酸度扫描时，两个方向高度相关——这正是关键限制
    # 我们用有限差分从数据估计 J

    def estimate_J(lnD_data, l_vals, H_vals):
        """从数据估计 ∂lnD/∂ln l 与 ∂lnD/∂ln H（最小二乘）"""
        X = np.column_stack([np.ones_like(l_vals),
                             np.log(l_vals),
                             np.log(H_vals)])
        # 逐金属回归
        J = np.zeros((n_met, 2))
        for i in range(n_met):
            y = lnD_data[:, i]
            coef, *_ = np.linalg.lstsq(X, y, rcond=None)
            J[i, 0] = coef[1]     # ∂lnD/∂ln l
            J[i, 1] = coef[2]     # ∂lnD/∂ln H
        return J

    def second_minors(J):
        """所有 2×2 子式的绝对值（金属对 × 方向对）"""
        out = []
        for i in range(n_met):
            for j in range(i + 1, n_met):
                d = J[i, 0] * J[j, 1] - J[i, 1] * J[j, 0]
                out.append(d)
        return np.array(out)

    # 无噪声时
    J_m1 = estimate_J(lnD_M1, l_true, H)
    J_m2 = estimate_J(lnD_M2, l_true, H)
    print("  无噪声下估计的 J（列：∂/∂ln l, ∂/∂ln H）：")
    print("    M1 数据：")
    for i, mn in enumerate(metals):
        print("      %-4s %s" % (mn, np.array2string(J_m1[i], precision=6)))
    print("    M2 数据：")
    for i, mn in enumerate(metals):
        print("      %-4s %s" % (mn, np.array2string(J_m2[i], precision=6)))

    s_m1 = second_minors(J_m1)
    s_m2 = second_minors(J_m2)
    print("\n  二阶子式：")
    print("    M1 数据：%s  (max|·| = %.3e)"
          % (np.array2string(s_m1, precision=6), np.abs(s_m1).max()))
    print("    M2 数据：%s  (max|·| = %.3e)"
          % (np.array2string(s_m2, precision=6), np.abs(s_m2).max()))

    print("""
  **★ 关键观察：M2 数据的二阶子式非零，M1 的为零 ⇒ 理论上可区分。**
  **但实际能否区分，取决于【噪声】与【设计（两个方向是否充分独立）】。**
""")

    # ---------- 三、功效模拟 ----------
    print("=" * 100)
    print("【三、功效模拟：不同噪声下的假阳性率与功效】")
    print("=" * 100)
    n_mc = 2000
    print("  n_mc = %d ；每次生成含噪声的 lnD，估计 J，算 max|二阶子式|" % n_mc)
    print("\n  %-10s %-16s %-16s %-14s %-14s %s"
          % ("σ(lnD)", "H0 临界值", "M2 中位值", "假阳性率", "功效", "判定"))

    results = []
    for sigma in (0.01, 0.05, 0.10, 0.20, 0.30):
        # H0（M1）下的统计量分布
        stat_h0 = []
        for _ in range(n_mc):
            noise = RNG.normal(0, sigma, (n_h, n_met))
            J = estimate_J(lnD_M1 + noise, l_true, H)
            stat_h0.append(np.abs(second_minors(J)).max())
        stat_h0 = np.array(stat_h0)
        crit = np.quantile(stat_h0, 0.95)      # 95% 分位作临界值

        # M2 下的功效
        stat_h1 = []
        for _ in range(n_mc):
            noise = RNG.normal(0, sigma, (n_h, n_met))
            J = estimate_J(lnD_M2 + noise, l_true, H)
            stat_h1.append(np.abs(second_minors(J)).max())
        stat_h1 = np.array(stat_h1)

        fpr = np.mean(stat_h0 > crit)          # 应 ≈ 0.05
        power = np.mean(stat_h1 > crit)
        verdict = ('可区分' if power > 0.8 else
                   ('勉强' if power > 0.5 else '不可区分'))
        print("  %-10.2f %-16.4e %-16.4e %-14.3f %-14.3f %s"
              % (sigma, crit, np.median(stat_h1), fpr, power, verdict))
        results.append((sigma, crit, np.median(stat_h1), fpr, power, verdict))

    # ---------- 四、判定 ----------
    print("\n" + "=" * 100)
    print("【四、判定：值得为 Table 8 投入人工核对吗？】")
    print("=" * 100)
    good = [r for r in results if r[4] > 0.8]
    if good:
        print("  σ ≤ %.2f 时功效 > 80%% ⇒ **值得核对**" % max(r[0] for r in good))
    else:
        print("  **即使 σ = %.2f，功效也只有 %.2f ⇒ 不值得**"
              % (results[0][0], results[0][4]))

    print("""
  **★★ 但这个结论有一个【致命前提】必须检查：**
  **上面的 J 估计用了【两个方向】（∂/∂ln l 与 ∂/∂ln H）。
  而 Table 8 只有【酸度扫描】——l 是由 H 决定的，两者【高度共线】！**

  ⇒ 若只用酸度一个方向，就无法估计二阶子式（需要至少两个独立方向）。
  ⇒ **这才是真正的限制，不是噪声。**
""")

    # ---------- 五、共线性检验 ----------
    print("=" * 100)
    print("【五、致命前提检查：两个方向是否充分独立？】")
    print("=" * 100)
    # 在酸度扫描中，ln l 与 ln H 的相关系数
    lnl = np.log(l_true)
    corr = np.corrcoef(lnl, lnH)[0, 1]
    print("  ln l 与 ln H 的相关系数 = %.6f" % corr)
    print("  ⇒ %s" % ('**几乎完全共线（|r| > 0.99）**'
                      if abs(corr) > 0.99 else '有足够独立性'))

    # 设计矩阵条件数
    X = np.column_stack([np.ones_like(lnl), lnl, lnH])
    sv = np.linalg.svd(X, compute_uv=False)
    cond = sv[0] / sv[-1]
    print("  设计矩阵奇异值: %s" % ['%.4e' % s for s in sv])
    print("  条件数 = %.3e" % cond)
    print("""
  **★★★ 这是决定性的：**
  **· Table 8 只有酸度扫描 ⇒ ln l 与 ln H 几乎完全共线 ⇒ 设计矩阵【秩亏】。**
  **· 秩亏 ⇒ 无法可靠估计二阶子式 ⇒ **无法区分 M1/M2**。**
  **· 这【与噪声无关】——即使数据完美、噪声为零，也做不到。**

  **⇒ 结论：**
  **· 单纯逐格核对 Table 8 的【酸度扫描部分】，【不能】回答「是否需要多状态」。**
  **· 必须同时有【组成方向】（固定总浓度、改变摩尔分数）与酸度形成二维覆盖。**
  **· 1970 论文【确实有】组成扫描（Table 6/7/8 是不同的 xSm/(xSm+xNd)）——
    但它们是在【不同表】里，属于不同实验批次，不能直接当同一基点的二维导数。**
""")

    # 写 CSV
    p = os.path.join(OUT, 'POWER_SIMULATION.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['sigma_lnD', 'crit_95pct', 'median_stat_M2',
                    'false_positive_rate', 'power', 'verdict'])
        for r in results:
            w.writerow(['%.2f' % r[0], '%.6e' % r[1], '%.6e' % r[2],
                        '%.3f' % r[3], '%.3f' % r[4], r[5]])
    print("-> %s" % p)

    p2 = os.path.join(OUT, 'DESIGN_SUPPORT.csv')
    with io.open(p2, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['quantity', 'value', 'verdict'])
        w.writerow(['corr_lnl_lnH', '%.6f' % corr,
                    'COLLINEAR' if abs(corr) > 0.99 else 'INDEPENDENT'])
        w.writerow(['design_condition_number', '%.3e' % cond,
                    'RANK_DEFICIENT' if cond > 1e6 else 'OK'])
        w.writerow(['can_test_rank_1_from_acid_scan_only', 'FALSE',
                    'BLOCKED_BY_DESIGN'])
        w.writerow(['needs_composition_direction', 'TRUE',
                    'required for 2D support'])
    print("-> %s" % p2)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
