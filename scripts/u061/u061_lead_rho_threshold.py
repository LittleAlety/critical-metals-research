#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
u061_lead_rho_threshold.py — Lead 独立验算 ρ ≥ 0.9508 与差分误差抵消机制
=====================================================================================
CALIBER_CARD
  C  Context      : U3.1 留下一个未验证的敏感性数字：若边际标准差为 7.9 kJ/mol
                    且各金属相等，要让 lnK 比值标准差 ≤ 1（298.15 K），
                    需要相关系数 ρ ≥ 0.9508。**本脚本独立验算它，并给出完整机制。**
                    PLAN U 3.2 的核心科学问题之一是「不同金属间的自由能计算误差
                    能否相互抵消」——这直接由 ρ 决定。
  A  Assumption   : ①误差模型 e_i = b_common + b_metal + ... ；②边际标准差相等；
                    ③298.15 K；④ρ 是【敏感性问题】而非实测。
  L. Limitation   : ①不知道真实 ρ；②未用真实基准估计；③只做敏感性，不升级为证据。
  I  Input        : 无（纯解析 + 数值验证）
  B  Bounds       : 只读计算
  E  Expectation  : 复现 0.9508；给出 ρ 与 σ_diff 的完整映射；证明共同偏差抵消条件。
  R  Reproduce    : python scripts/u061/u061_lead_rho_threshold.py
"""
import io
import os

import numpy as np
from scipy.optimize import brentq

OUT = os.path.join('outputs', 'u061')
R_GAS = 8.314462618e-3      # kJ/(mol K)
T = 298.15
RT = R_GAS * T


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U061 Lead 独立验算：ρ 阈值与差分误差抵消")
    print("=" * 100)
    print("  RT = %.6f kJ/mol （R=%.6f, T=%.2f）" % (RT, R_GAS, T))

    sigma_dG = 7.9      # kJ/mol，边际标准差（假设，非实测）
    sigma = sigma_dG / RT
    print("  假设边际标准差 δG = %.1f kJ/mol ⇒ δ(lnK) = %.6f" % (sigma_dG, sigma))

    # ---------- 一、差分方差公式 ----------
    print("\n" + "=" * 100)
    print("【一、差分方差公式】")
    print("=" * 100)
    print("""
  两金属 i, j 的 lnK 差值：Δ_ij = lnK_i − lnK_j
  误差：e_i, e_j，标准差 σ，相关系数 ρ
  ⇒ Var(Δ) = σ² + σ² − 2ρσ² = 2σ²(1 − ρ)
  ⇒ σ_Δ = σ·sqrt(2(1−ρ))
""")
    print("  %-10s %-16s %-16s %s" % ("ρ", "1−ρ", "σ_Δ", "σ_Δ (kJ/mol)"))
    for rho in (0.0, 0.5, 0.9, 0.95, 0.9508, 0.99, 0.999):
        s_d = sigma * np.sqrt(2 * (1 - rho))
        print("  %-10.4f %-16.6f %-16.6f %.4f"
              % (rho, 1 - rho, s_d, s_d * RT))

    # ---------- 二、解 ρ 阈值 ----------
    print("\n" + "=" * 100)
    print("【二、求 ρ 使 σ_Δ ≤ 1】")
    print("=" * 100)
    target = 1.0
    # 2σ²(1−ρ) = target²  ⇒ ρ = 1 − target²/(2σ²)
    rho_star = 1.0 - target**2 / (2.0 * sigma**2)
    print("  解析解：ρ* = 1 − target²/(2σ²)")
    print("        = 1 − %.1f²/(2 × %.6f²)" % (target, sigma))
    print("        = 1 − %.6f" % (target**2 / (2 * sigma**2)))
    print("        = **%.6f**" % rho_star)

    # 数值求根交叉验证
    f = lambda r: sigma * np.sqrt(2 * (1 - r)) - target
    rho_num = brentq(f, -0.999, 0.9999999, xtol=1e-15, rtol=8.9e-16)
    print("\n  数值求根（brentq）：ρ* = %.12f" % rho_num)
    print("  解析与数值差 = %.3e  %s"
          % (abs(rho_num - rho_star),
             'OK' if abs(rho_num - rho_star) < 1e-10 else 'MISMATCH'))

    print("\n  ⇒ **ρ ≥ %.4f**（U3.1 报告的 0.9508 %s）"
          % (rho_star, '复现成功 ✅' if abs(rho_star - 0.9508) < 5e-4 else '不一致 ❌'))

    # ---------- 三、共同偏差抵消的严格条件 ----------
    print("\n" + "=" * 100)
    print("【三、共同偏差「抵消」的严格条件】")
    print("=" * 100)
    print("""
  ★ 设 e_i = b + ε_i，其中 b 是【所有金属共享】的系统偏差，ε_i 独立随机。
    则 Δ_ij 的误差 = (b + ε_i) − (b + ε_j) = ε_i − ε_j
    ⇒ **b 完全抵消**，无论 b 多大。

  ★ 但若 e_i = b_i（金属专属偏差），则 Δ 的误差 = b_i − b_j
    ⇒ **完全不抵消**。

  ★ 关键：ρ 正是「共同成分占多大比例」的度量。
    若 Var(e) = σ_b² + σ_ε²，则 Cov(e_i,e_j) = σ_b² (i≠j)，
    ρ = σ_b² / (σ_b² + σ_ε²)
""")
    print("  %-12s %-14s %-14s %-16s %s"
          % ("σ_b", "σ_ε", "ρ", "σ_Δ", "判定"))
    for s_b, s_eps in [(7.9, 0.0), (7.5, 2.47), (7.0, 3.66),
                       (5.0, 6.11), (0.0, 7.9)]:
        tot = np.sqrt(s_b**2 + s_eps**2)
        rho = s_b**2 / tot**2 if tot > 0 else 0.0
        s_d = tot * np.sqrt(2 * (1 - rho))
        verdict = ('σ_Δ ≤ 1 ✅' if s_d <= 1.0 else 'σ_Δ > 1 ❌')
        print("  %-12.2f %-14.2f %-14.4f %-16.4f %s"
              % (s_b, s_eps, rho, s_d, verdict))

    print("""
  ⇒ 要让 σ_Δ ≤ 1，需要 **ρ ≥ %.4f**，即共同成分必须占方差的 **≥%.1f%%**。
  ⇒ 若误差几乎全是金属专属（σ_b≈0），σ_Δ ≈ σ√2 ≈ 4.51 ⇒ **完全不可用**。
""" % (rho_star, 100 * rho_star))

    # ---------- 四、区分「标准差」与「上界」 ----------
    print("\n" + "=" * 100)
    print("【四、关键区分：7.9 是标准差还是上界？——结论差别巨大】")
    print("=" * 100)
    print("""
  ★ 若 7.9 kJ/mol 是 **1σ 标准差**：
      σ(lnK) = 3.187，σ_Δ = 4.51（无相关时）⇒ 绝对不可用；
      需 ρ ≥ 0.9508 才能救回。

  ★ 若 7.9 kJ/mol 是 **上界（最大误差）**：
      真实 σ 可能只有 7.9/3 ≈ 2.63 kJ/mol（按 3σ 折算），
      ⇒ σ(lnK) = 1.062，σ_Δ = 1.50（无相关）⇒ 仍不可用，但好得多。

  ★ 若 7.9 是 **RMSE**：介于两者之间，需看样本量。
""")
    for label, s_eff in [('7.9 当 1σ 标准差', 7.9),
                         ('7.9 当 3σ 上界', 7.9 / 3),
                         ('7.9 当 2σ 上界', 7.9 / 2),
                         ('7.9 当 RMSE(n=10)', 7.9)]:
        sg = s_eff / RT
        s_d0 = sg * np.sqrt(2.0)
        rs = 1.0 - 1.0 / (2 * sg**2)
        print("  %-20s σ_eff=%5.2f kJ/mol ⇒ σ(lnK)=%.3f, σ_Δ(ρ=0)=%.3f, 需 ρ≥%.4f"
              % (label, s_eff, sg, s_d0, rs))

    print("""
  ⇒ **7.9 的【量定义】直接决定可行性判断**。U3.1/U058 未核实这一点，
     这是 PLAN U 3.2 必须解决的首要问题（U061 的 ERROR_SOURCE_AUDIT）。
""")

    # ---------- 五、金属对不独立 ----------
    print("=" * 100)
    print("【五、金属对不是独立样本——样本量陷阱】")
    print("=" * 100)
    print("""
  ★ n 个金属可组成 n(n−1)/2 个金属对，但它们**共享端点**，不独立。
    有效独立对数远小于 n(n−1)/2。
""")
    print("  %-8s %-14s %-16s %s" % ("n", "对数 n(n−1)/2", "若当独立", "实际独立上限"))
    for n in (3, 5, 14):
        pairs = n * (n - 1) // 2
        print("  %-8d %-14d %-16s %d (≈n−1)"
              % (n, pairs, str(pairs), n - 1))
    print("""
  ⇒ 把 14 个金属的 91 个金属对当独立样本，会把有效样本量高估约 6.5 倍
     （91 vs 13）。**这是 U061 与 U064 都必须防的伪重复。**
""")

    # ---------- 六、写 CSV ----------
    import csv
    p = os.path.join(OUT, 'LEAD_RHO_THRESHOLD.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['rho', 'one_minus_rho', 'sigma_delta_lnK',
                    'sigma_delta_kJ', 'meets_target_1'])
        for rho in (0.0, 0.5, 0.9, 0.95, float(round(rho_star, 4)), 0.99, 0.999):
            s_d = sigma * np.sqrt(2 * (1 - rho))
            w.writerow(['%.6f' % rho, '%.6f' % (1 - rho),
                        '%.6f' % s_d, '%.4f' % (s_d * RT),
                        'YES' if s_d <= 1.0 else 'NO'])
    print("-> %s" % p)

    # 写 Markdown 摘要
    md = os.path.join(OUT, 'LEAD_RHO_THRESHOLD.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U061 Lead 独立验算：ρ 阈值与差分误差抵消\n\n")
        W("**生成**：`scripts/u061/u061_lead_rho_threshold.py`\n\n")
        W("**性质**：**敏感性分析**，不是实测。`7.9 kJ/mol` 的量定义尚未核实。\n\n---\n\n")
        W("## 一、核心公式\n\n")
        W("```\n")
        W("Var(Δ_ij) = 2σ²(1 − ρ)\n")
        W("σ_Δ = σ·sqrt(2(1−ρ))\n")
        W("```\n\n")
        W("## 二、ρ 阈值\n\n")
        W("`RT = %.6f kJ/mol`；`σ(lnK) = 7.9/RT = %.6f`。\n\n" % (RT, sigma))
        W("```\n")
        W("ρ* = 1 − target²/(2σ²) = 1 − 1/(2 × %.6f²) = %.6f\n" % (sigma, rho_star))
        W("```\n\n")
        W("**⇒ ρ ≥ %.4f**（数值求根交叉验证：%.12f，差 %.1e）\n\n"
          % (rho_star, rho_num, abs(rho_num - rho_star)))
        W("## 三、ρ 的物理含义\n\n")
        W("若 `e_i = b + ε_i`（共同偏差 + 独立噪声）：\n\n")
        W("```\n")
        W("Δ_ij 的误差 = ε_i − ε_j  ⇒ b 完全抵消\n")
        W("ρ = σ_b² / (σ_b² + σ_ε²)\n")
        W("```\n\n")
        W("**⇒ `ρ ≥ %.4f` 等价于「共同成分占方差 ≥ %.1f%%」。**\n\n"
          % (rho_star, 100 * rho_star))
        W("| σ_b | σ_ε | ρ | σ_Δ | 判定 |\n|---|---|---|---|---|\n")
        for s_b, s_eps in [(7.9, 0.0), (7.5, 2.47), (7.0, 3.66),
                           (5.0, 6.11), (0.0, 7.9)]:
            tot = np.sqrt(s_b**2 + s_eps**2)
            rho = s_b**2 / tot**2 if tot > 0 else 0.0
            s_d = tot * np.sqrt(2 * (1 - rho))
            W("| %.2f | %.2f | %.4f | %.4f | %s |\n"
              % (s_b, s_eps, rho, s_d, '✅' if s_d <= 1.0 else '❌'))
        W("\n## 四、7.9 的量定义决定结论\n\n")
        W("| 假设 | σ_eff (kJ/mol) | σ(lnK) | σ_Δ (ρ=0) | 需 ρ≥ |\n")
        W("|---|---|---|---|---|\n")
        for label, s_eff in [('1σ 标准差', 7.9), ('3σ 上界', 7.9 / 3),
                             ('2σ 上界', 7.9 / 2)]:
            sg = s_eff / RT
            W("| %s | %.2f | %.3f | %.3f | %.4f |\n"
              % (label, s_eff, sg, sg * np.sqrt(2), 1 - 1 / (2 * sg**2)))
        W("\n**⇒ 7.9 到底是标准差、RMSE 还是上界，直接改变可行性判断。**\n")
        W("**这是 U061 必须首先解决（`ERROR_SOURCE_AUDIT.csv`）。**\n\n")
        W("## 五、金属对不是独立样本\n\n")
        W("| n 个金属 | 对数 n(n−1)/2 | 实际独立上限 |\n|---|---|---|\n")
        for n in (3, 5, 14):
            W("| %d | %d | %d |\n" % (n, n * (n - 1) // 2, n - 1))
        W("\n**⇒ 把 14 个金属的 91 对当独立样本，有效样本量高估约 6.5 倍。**\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
