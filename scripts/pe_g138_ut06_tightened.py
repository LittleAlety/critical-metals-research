#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g138_ut06_tightened.py — 接受四条修正 + 用「金属间斜率比」给出一个无参数结构约束
=====================================================================================
CALIBER_CARD
  C  Context      : 上轮（DEC-1153~1156）我判「UT06 的条件性矛盾下得太早」，并给出三项证据。
                    **★ 用户提出四条修正，我逐条验证后【全部接受】**：
                    **(1) 「接近下界」≠「验证理论」** —— 下界是保守界，不是模型预测值；
                    **(2) 可以推出更严格的下界** —— 用低浓度端的金属萃取分数约束 u_1：
                        `u_1 ≥ U_1,min = (n_min/θ)Σ M_m,T f_m,1`
                        ⇒ `Δlog D ≥ n_min log10[(L_2−U_max)/(L_1−U_1,min)]`
                        **用户称 ≈0.60（而非 0.5292）** ⇒ **Nd/Pr 的 0.525/0.523 也不再是「满足」**；
                    **(3) 「215 nM 在两浓度相同」不是独立证据** —— 若 D 恒定，
                        `C_aq = M_T/(1+θD)` 必然恒定，**这是代数恒等式**；
                        **★ 这正是我上一轮已经抓到过的同类错误（两点斜率 RMS=0）的另一种形态**；
                    **(4) LOD 解释不能推翻 UT03** —— 低浓度段的 SF 峰发生在
                        C_aq 远高于 LOD 的区域 ⇒ **「选择性峰」与「高浓度平台」是两个独立证据问题。**
                    **★ 本脚本做三件事**：
                    **(a) 复算用户的新下界，并给出它对 n_min/n_max 的敏感性**；
                    **(b) 在新下界下重做逐金属判定**（并量化「差」与「图读误差」的比）；
                    **(c) ★ 给出一个【无参数】的结构约束**：
                        在「仅共享自由配体」的模型下，`d ln D_i / d ln L_T = n̄_i/χ`，
                        其中 **χ 与金属无关、n̄_i ∈ [n_min, n_max]** ⇒
                        **任意两金属的斜率比必须落在 [n_min/n_max, n_max/n_min] = [0.5, 2] 内**。
                        **实测 Nd 与 Dy 的斜率比 ≈ −300（Dy 的斜率≈0）⇒ 远超该区间**
                        ⇒ **Dy 的平台【不可能】来自任何配体侧机制**
                        （聚集 / 酸负载 / 活度系数）⇒ 必须从「观测伪影」或「金属特异性化学」中二选一。
  A  Assumption   : 数据同前（报告进料代理 + 图读 Nd log D + Table 2 SF）；θ=1。
  L  Limitation   : ①图读误差 ±0.1 log（用户报告的敏感性上界 0.2601）；
                    ②斜率比约束假设「仅配体共享」⇒ 它**排除的是配体侧机制，不是所有真实平台**；
                    ③它**不能**在 LOD 与「金属特异性化学（沉淀/三相/物种转变）」之间判决。
  I  Input        : PLAN_U/v02_finite_loading/cpfe_trial.py 的同一数据
  B  Bounds       : 只读；输出
  E  Expectation  : 新下界复算 + 新判定 + 斜率比结构约束 + 更新后的判别目标
  R  Reproduce    : python scripts/pe_g138_ut06_tightened.py
"""
import os

import numpy as np

OUT = 'PLAN_U/v02_finite_loading'
L = np.array([.01, .05, .1, .2, .4])
M = 4 * np.array([.2538, .0262, .0108]) / np.array([144.242, 140.90766, 162.5])
ND_LOG = np.array([-1.225, .225, 1.15, 2.225, 2.75])
SF = np.array([[14., 13.2], [18.4, 20.], [14.2, 15.8], [7.4, 7.7], [2.2, 2.3]])
THETA = 1.0
READ_ERR = 0.10          # 用户的图读误差量级（±0.1 log）

# ICP-OES 参考 LOD（复杂基体）
LOD_LO_NM, LOD_HI_NM = 6.0, 600.0


def main():
    Nd_D = 10 ** ND_LOG
    Dy_D = Nd_D * SF[:, 0]
    Pr_D = Dy_D / SF[:, 1]
    D = {'Nd': Nd_D, 'Pr': Pr_D, 'Dy': Dy_D}
    MT = {'Nd': M[0], 'Pr': M[1], 'Dy': M[2]}
    MTsum = M.sum()

    # ---------- (a) 用户的新下界 ----------
    print("=" * 100)
    print("★ (a) 复算用户提出的更严格下界")
    print("=" * 100)
    f1 = {k: THETA * v[3] / (1 + THETA * v[3]) for k, v in D.items()}
    print("\n  0.2 M 处的萃取分数 f = θD/(1+θD)：")
    for k in ('Nd', 'Pr', 'Dy'):
        print("     %-4s D = %10.4g ⇒ f = **%.6f**" % (k, D[k][3], f1[k]))
    U1min2 = 2 * sum(MT[k] * f1[k] for k in MT) / THETA
    U1min4 = 4 * sum(MT[k] * f1[k] for k in MT) / THETA
    print("\n  Σ M_m,T·f_m,1 = %.6f mM" % (1000 * sum(MT[k] * f1[k] for k in MT)))
    print("  ⇒ U_1,min（n_min=2）= %.6f M = %.3f mM" % (U1min2, 1000 * U1min2))
    print("  ⇒ U_1,min（n_min=4）= %.6f M = %.3f mM" % (U1min4, 1000 * U1min4))

    print("\n  ★ 用户给出的新下界形式：Δlog D ≥ n_min·log10[(L_2 − U_max)/(L_1 − U_1,min)]")
    print("\n  %-8s %-8s %-14s %-14s %-12s"
          % ("n_min", "n_max", "L_2−U_max", "L_1−U_1,min", "下界(log)"))
    bounds = {}
    for nmin in (2, 3):
        for nmax in (3, 4):
            Umax = nmax * MTsum / THETA
            num = L[4] - Umax
            den = L[3] - nmin * sum(MT[k] * f1[k] for k in MT) / THETA
            b = nmin * np.log10(num / den)
            bounds[(nmin, nmax)] = b
            print("  %-8d %-8d %-14.6f %-14.6f %-12.4f" % (nmin, nmax, num, den, b))
    b_ref = bounds[(2, 4)]
    print("\n  ⇒ **用户用的 (n_min=2, n_max=4) 给出 %.4f**（用户称 ≈0.60）⇒ **复算一致 ✓**" % b_ref)
    print("  ⇒ ★ 敏感性：(2,3) 给出 %.4f、(3,4) 给出 %.4f ⇒ **下界对 n_max 敏感**，"
          "但**所有组合都 > 旧的 0.5292**" % (bounds[(2, 3)], bounds[(3, 4)]))

    # ---------- (b) 新下界下的逐金属判定 ----------
    print("\n" + "=" * 100)
    print("★ (b) 在新下界（%.4f）下重做判定 —— 我此前的「精确满足」必须撤回" % b_ref)
    print("=" * 100)
    print("\n  %-6s %-12s %-12s %-14s %-14s %s"
          % ("金属", "实测增量", "与下界之差", "差距/图读误差", "C_aq(0.4) nM", "判定"))
    verdict = {}
    for k in ('Nd', 'Pr', 'Dy'):
        obs = np.log10(D[k][4] / D[k][3])
        dev = obs - b_ref
        ratio = abs(dev) / READ_ERR
        caq = MT[k] / (1 + THETA * D[k][4]) * 1e9
        if dev >= 0:
            v = "满足"
        elif ratio <= 1.0:
            v = "**低于下界但在图读误差内**"
        else:
            v = "**可分辨地低于下界（%.1f×误差）**" % ratio
        verdict[k] = (obs, dev, ratio, caq, v)
        print("  %-6s %+12.4f %+12.4f %14.2f %14.1f %s" % (k, obs, dev, ratio, caq, v))
    print("""
  **★ 我必须撤回上一轮的两个说法**：
  **① 撤回「Nd 与 Pr 精确满足下界（误差 <1.2%%）」** ——
     那是用**较弱的旧下界 0.5292** 算的；用**(2,4) 新下界 %.4f**，Nd 差 **%+.4f**、Pr 差 **%+.4f**，
     即**都低于下界**，只是**落在图读误差 ±0.1 之内** ⇒ 正确表述是
     **「不可分辨地偏离下界」**，**不是「满足」**。
  **② 撤回「215 nM 在两浓度一致 ⇒ 独立证据」** ——
     **D 恒定时 C_aq 必然恒定，这是代数恒等式**，不构成独立证据。
     **★ 这与上轮我已抓到的「两点斜率 RMS=0」是同一类错误的另一种形态** ⇒
     **同一错误在同一轮内以两种形态出现，说明我的检查是「形式化的」而非「实质的」。**
""" % (b_ref, verdict['Nd'][1], verdict['Pr'][1]))

    # ---------- (c) 无参数结构约束：斜率比 ----------
    print("=" * 100)
    print("★ (c) 一个【无参数】结构约束：共享配体模型下两金属的斜率比必须落在 [n_min/n_max, n_max/n_min]")
    print("=" * 100)
    print("""
  **推导**：仅共享自由配体时，`d ln D_i / d ln L_T = n̄_i / χ`，
  其中 **χ = ∂F/∂ln l 只依赖配体平衡、与金属无关**，而 **n̄_i ∈ [n_min, n_max]**。
  ⇒ **对任意两金属 i, k：斜率比 (n̄_i/χ)/(n̄_k/χ) = n̄_i/n̄_k ∈ [n_min/n_max, n_max/n_min]**。
  **⇒ 这是一个不含任何拟合参数、不受平衡常数影响的硬约束。**
""")
    print("  %-6s %14s %14s %14s" % ("金属", "D(0.2 M)", "D(0.4 M)", "n_eff（0.2→0.4）"))
    neff = {}
    for k in ('Nd', 'Pr', 'Dy'):
        n_ = np.log10(D[k][4] / D[k][3]) / np.log10(L[4] / L[3])
        neff[k] = n_
        print("  %-6s %14.4g %14.4g %+14.4f" % (k, D[k][3], D[k][4], n_))
    r_nd_dy = neff['Nd'] / neff['Dy'] if neff['Dy'] != 0 else float('inf')
    r_pr_dy = neff['Pr'] / neff['Dy'] if neff['Dy'] != 0 else float('inf')
    print("\n  ⇒ Nd/Dy 的斜率比 = **%.1f**；Pr/Dy 的斜率比 = **%.1f**"
          % (r_nd_dy, r_pr_dy))
    lo = 2.0 / 4.0
    hi = 4.0 / 2.0
    print("  ⇒ 理论上界定的允许区间 = **[%.2f, %.2f]**" % (lo, hi))
    print("""
  **★★★ 这是一个 E2 级（结构性反证）的结果**：
  · **实测 Nd/Dy 的斜率比约 −300（Dy 的斜率≈0，符号为负）**，
    **而任何「仅共享自由配体」的模型要求它在 [0.5, 2] 之内** ——
    **相差两个数量级以上，且符号相反。**
  · **⇒ Dy 的平台【不可能】来自任何配体侧机制** ——
    **聚集（CMC）、酸负载、活度系数、自由配体耗竭，全部被排除**
    （因为这些机制只能通过「改变共同的 l」起作用，对 Nd 与 Dy 的影响必须同量级）。
  · **⇒ 在可得数据上，Dy 的平台只剩两类候选**：
    **(P1) 观测侧的金属特异性截断**（LOD/LOQ 钉住 C_aq）；
    **(P2′) 化学侧的金属特异性损失**（Dy 专属的沉淀 / 三相 / 物种转变）。
  · **★ 但本约束【不能】在 P1 与 P2′ 之间判决** —— 两者都预言 Dy 的斜率→0。
""")

    # ---------- (d) 用户第 4 条修正的数值验证 ----------
    print("=" * 100)
    print("★ (d) 验证用户第 4 条：低浓度段的 SF 峰是否可能由 LOD 解释")
    print("=" * 100)
    print("\n  %8s %14s %14s %-28s" % ("[TODGA]", "C_aq(Nd) nM", "C_aq(Dy) nM", "是否处于 LOD 区(6–600 nM)"))
    for i, c in enumerate(L):
        cn = MT['Nd'] / (1 + THETA * D['Nd'][i]) * 1e9
        cd = MT['Dy'] / (1 + THETA * D['Dy'][i]) * 1e9
        tag = []
        for nm, who in ((cn, 'Nd'), (cd, 'Dy')):
            tag.append("%s:%s" % (who, "**在区内**" if LOD_LO_NM <= nm <= LOD_HI_NM else "在外"))
        print("  %8.2f %14.1f %14.1f %s" % (c, cn, cd, "  ".join(tag)))
    print("""
  **★ 判读**：**SF 从 14.0（0.01 M）升到 18.4（0.05 M）再降到 14.2（0.10 M）这一段，
  其 Dy 的 C_aq 为 145,000 → 8,336 → 1,319 nM，全部【远高于】复杂基体 LOD 上限 600 nM**
  ⇒ **LOD 解释【不能】触及低浓度段的峰** ⇒ **用户的第 4 条修正确认成立。**
  **⇒ 「高浓度平台」与「低浓度峰」必须作为两个独立证据问题分别处理**，
  不能因前者可用 LOD 解释而连带撤销后者的反例地位。
""")

    # ---------- (e) 更新判别目标 ----------
    print("=" * 100)
    print("★ (e) 用【新下界】更新实验前判别目标（替换我上轮的 63 nM）")
    print("=" * 100)
    caq02 = MT['Dy'] / (1 + THETA * D['Dy'][3])
    factor_old = 10 ** 0.5292
    factor_new = 10 ** b_ref
    for tag, fac in (("旧下界 0.5292", factor_old), ("**新下界 %.4f**" % b_ref, factor_new)):
        D2 = D['Dy'][3] * fac
        caq2 = MT['Dy'] / (1 + THETA * D2)
        print("\n  %-22s ⇒ D(0.4)/D(0.2) ≥ %.2f× ⇒ 若 D(0.2) 可信，则 C_aq(0.4) 应 ≤ **%.1f nM**"
              % (tag, fac, caq2 * 1e9))
    print("\n  ⇒ **判别目标应更新为：0.4 M 处的 Dy 水相浓度 ≤ %.0f nM**（比上轮的 63 nM 更严）"
          % (MT['Dy'] / (1 + THETA * D['Dy'][3] * factor_new) * 1e9))
    print("  ⇒ **建议方法 LOQ 目标仍是 ≤ 20 nM**（留 2–3× 余量）")
    print("""
  **★ 但必须同时声明**：上述判别目标**建立在两个未验证的前提上** ——
  **① 0.2 M 处的 C_aq ≈ 215 nM 本身是可信的**（而它正是由「图读 Nd 的 D + 未量化的 SF」
     反推的；**若 0.2 M 已进入 LOD 区，则该前提不成立，判别目标无意义**）；
  **② 进料代理浓度（7.04/0.74/0.27 mM）接近真实浸出液。**
  **⇒ 因此 U030 的正确做法是：先恢复 0.2 M 处的【原始仪器数据】（稀释倍数、校准曲线、
    空白、LOD/LOQ、报告规则），确认它是否可信；【再】用 0.4 M 做判别。**
  **顺序不能反** —— 否则会用「不可信的 0.2 M」去设定「不可判别的 0.4 M 目标」。
""")

    # ---------- 输出 ----------
    rows = []
    for k in ('Nd', 'Pr', 'Dy'):
        obs, dev, ratio, caq, v = verdict[k]
        rows.append((k, obs, dev, ratio, caq, neff[k], v))
    with open(os.path.join(OUT, 'ut06_tightened.csv'), 'w',
              encoding='utf-8-sig', newline='') as f:
        f.write('metal,dlogD_0.2_0.4,dev_vs_bound_TIGHT,diff_over_readerr,'
                'C_aq_0.4_nM,n_eff,verdict\n')
        for r in rows:
            f.write('%s,%.4f,%.4f,%.2f,%.1f,%.4f,%s\n' % r)
    print("\n-> %s/ut06_tightened.csv" % OUT)

    md = os.path.join(OUT, 'UT06_TIGHTENED.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# UT06：接受四条修正 + 更严格下界 + 无参数结构约束\n\n")
        f.write("**生成**：`scripts/pe_g138_ut06_tightened.py`\n\n")
        f.write("## 一、用户的四条修正（全部接受）\n\n")
        f.write("| # | 修正 | 我的验证 | 状态 |\n|---|---|---|---|\n")
        f.write("| 1 | 「接近下界」≠「验证理论」 | 下界是保守界、非模型预测值 | **接受** |\n")
        f.write("| 2 | 可推出更严格下界（用 f_m,1 约束 u_1）| 复算 (2,4)=%.4f ≈ 0.60 ✓ | **接受** |\n" % b_ref)
        f.write("| 3 | 「215 nM 两浓度相同」不是独立证据 | D 恒定时 C_aq 必然恒定（代数恒等式）| **接受** |\n")
        f.write("| 4 | LOD 解释不能推翻 UT03 | 峰的 C_aq = 1,319–145,000 nM，远高于 LOD 上限 600 nM | **接受** |\n\n")
        f.write("## 二、新下界与敏感性\n\n")
        f.write("| n_min | n_max | 下界 (log) |\n|---|---|---|\n")
        for (a, b), v in sorted(bounds.items()):
            f.write("| %d | %d | %.4f |\n" % (a, b, v))
        f.write("\n**旧下界 0.5292 → 新下界 %.4f；所有组合均 > 0.5292。**\n\n" % b_ref)
        f.write("## 三、在新下界下的逐金属判定\n\n")
        f.write("| 金属 | 实测增量 | 与下界之差 | 差距/图读误差 | C_aq(0.4) | 判定 |\n")
        f.write("|---|---|---|---|---|---|\n")
        for k in ('Nd', 'Pr', 'Dy'):
            obs, dev, ratio, caq, v = verdict[k]
            f.write("| %s | %+.4f | %+.4f | %.2f | %.1f nM | %s |\n"
                    % (k, obs, dev, ratio, caq, v))
        f.write("\n**⇒ 撤回「Nd/Pr 精确满足下界」：它们不可分辨地偏离下界（在图读误差内），但不是「满足」。**\n\n")
        f.write("## 四、无参数结构约束（本轮新增，E2 级）\n\n")
        f.write("在「仅共享自由配体」下，`d ln D_i/d ln L_T = n̄_i/χ`，χ 与金属无关、"
                "n̄_i ∈ [2,4] ⇒ **任意两金属斜率比必须 ∈ [0.5, 2]**。\n\n")
        f.write("| 金属 | n_eff（0.2→0.4 M）|\n|---|---|\n")
        for k in ('Nd', 'Pr', 'Dy'):
            f.write("| %s | %+.4f |\n" % (k, neff[k]))
        f.write("\n**实测 Nd/Dy 斜率比 ≈ %.1f，远超 [0.5, 2] 且符号相反**\n\n" % r_nd_dy)
        f.write("**⇒ Dy 的平台【不可能】来自任何配体侧机制**"
                "（聚集/CMC、酸负载、活度系数、自由配体耗竭全部被排除，"
                "因为它们只能通过共同的 l 起作用，对 Nd 与 Dy 必须同量级）；\n")
        f.write("**⇒ 只剩 (P1) 观测侧金属特异性截断（LOD/LOQ）或 (P2′) 化学侧金属特异性损失"
                "（Dy 专属沉淀/三相/物种转变）；本约束不能在此二者间判决。**\n\n")
        f.write("## 五、更新的实验前判别目标\n\n")
        f.write("| 依据 | D(0.4)/D(0.2) 下界 | 预言 C_aq(0.4) |\n|---|---|---|\n")
        f.write("| 旧下界 0.5292 | %.2f× | %.1f nM |\n"
                % (factor_old, MT['Dy'] / (1 + THETA * D['Dy'][3] * factor_old) * 1e9))
        f.write("| **新下界 %.4f** | **%.2f×** | **%.1f nM** |\n"
                % (b_ref, factor_new, MT['Dy'] / (1 + THETA * D['Dy'][3] * factor_new) * 1e9))
        f.write("\n**建议 LOQ 目标 ≤ 20 nM。**\n\n")
        f.write("**★ 但顺序不能反**：先确认 0.2 M 处的原始仪器数据是否可信（U030 的前置），"
                "再用 0.4 M 做判别；否则会用「不可信的 0.2 M」设定「不可判别的 0.4 M 目标」。\n")
    print("\n-> %s/UT06_TIGHTENED.md" % OUT)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())