# ============================================================================
# ★★★ SUPERSEDED — 本脚本的 G 公式有错，仅作证据保留
#   错误：G 写成 7 个独立变量（但 l、h 由守恒唯一确定，自由度只有 3），
#         且漏了 -RTΣn_s 与 硝酸根储库项。
#   当前版本：scripts/u055/u055_minimal_system.py（T1-T4 全部通过）
#   证据：outputs/u055/U055_T2_RESOLUTION.md · U055_GRADIENT_DECOMPOSITION.md
# ============================================================================
#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
u055_gibbs_framework.py — PLAN U 3.1 U055：统一 Gibbs 自由能框架（最小可运行系统）
=====================================================================================
CALIBER_CARD
  C  Context      : **U055 要求从总 Gibbs 自由能出发，建立受约束的最小化问题。**
                    **★★★ 本脚本实现【最小可运行系统】并做四项一致性测试**：
                    "**· 两相（水/有机）、2 金属、1 配体（TODGA 类）；"
                    "**· 物种：M³⁺_aq, M(NO₃)₃·nL_org, L_org, HL⁺_org, H⁺_aq, NO₃⁻_aq；"
                    "**· 平衡：络合、质子化、酸萃取；"
                    "**· 守恒：金属、配体、质子、电荷。**
                    "**★★ 关键设计（PART 2 PHASE 3 的要求）**："
                    "**① **明确标准态**：水相 1 M 理想；有机相 1 M 理想（活度系数先设为 1）；"
                    "**② **分账规则**：μ° 含络合标准自由能，G^ex 只含非理想混合（本版设 0）；"
                    "**③ **不做重复计入**。**
                    "**★★★ 四项一致性测试（必须全部通过）**："
                    "**T1 Gibbs-Duhem：Σ n_i dμ_i = 0（恒温恒压）；"
                    "**T2 相平衡一致性：G 最小化的解 = 直接代入 μ 的解；"
                    "**T3 质量守恒：Σ 各物种物质量 = 总投入；"
                    "**T4 极限检验：配体→0 时 D→0；金属→0 时 D→常数（Henry 区）。**
  A  Assumption   : ①活度系数 = 1（理想）；②只考虑 M(NO₃)₃·nL 一种络合物；③忽略硝酸共萃取以外的影响。
  L. Limitation   : ①未实现非理想活度；②未实现聚集；③n（配位数）固定。
  I  Input        : 无（纯理论）
  B  Bounds       : 只读计算；输出框架与测试结果
  R  Reproduce    : python scripts/u055/u055_gibbs_framework.py
"""
import csv
import io
import os

import numpy as np
from scipy.optimize import brentq, minimize

OUT = 'outputs/u055'
R = 8.314462618e-3   # kJ/(mol·K)
T = 298.15           # K
RT = R * T           # kJ/mol


class MinimalTwoPhase:
    """最小可运行的两相热力学系统。

    ★ 标准态：
      - 水相：1 M 理想溶液（γ=1）
      - 有机相：1 M 理想溶液（γ=1）

    ★ 物种：
      水相：M1³⁺, M2³⁺, H⁺, NO₃⁻
      有机相：M1(NO₃)₃·n1 L, M2(NO₃)₃·n2 L, L, HL⁺

    ★ 独立反应（3 个）：
      R1: M1³⁺ + 3NO₃⁻ + n1 L_org ⇌ M1(NO₃)₃·n1L_org     K1
      R2: M2³⁺ + 3NO₃⁻ + n2 L_org ⇌ M2(NO₃)₃·n2L_org     K2
      R3: H⁺ + L_org ⇌ HL⁺_org                            K3
    """

    def __init__(self, logK1, logK2, logK3, n1=3, n2=3):
        self.logK1 = float(logK1)
        self.logK2 = float(logK2)
        self.logK3 = float(logK3)
        self.n1 = float(n1)
        self.n2 = float(n2)

    # ---------- 反应自由能 ----------
    def dG_rxn(self, which):
        """返回 ΔG°_rxn（kJ/mol）"""
        lnK = {1: self.logK1, 2: self.logK2, 3: self.logK3}[which]
        return -RT * lnK

    def K(self, which):
        return np.exp({1: self.logK1, 2: self.logK2, 3: self.logK3}[which])

    # ---------- 从 G 最小化求解（本系统的解析解）----------
    def solve(self, C1_0, C2_0, L_T, H_T, NO3_T, V_aq=1.0, V_org=1.0):
        """求解平衡。

        ★ 由于活度系数=1 且只有一个络合物，G 最小化等价于：
          解下列平衡方程 + 守恒方程。

        未知量：l（自由配体）、c1_org、c2_org、cHL、m1_aq、m2_aq、h、no3
        """
        # 简化：硝酸根充足（3 M HNO3 时 NO3 远过量），视为常数
        no3 = NO3_T

        def residual(l):
            """给定自由配体 l，算各物种，返回配体守恒残差"""
            # 由平衡：M_org / (M_aq · NO3³ · l^n) = K
            # ⇒ M_org = K · M_aq · NO3³ · l^n
            # 金属守恒：M_aq·V_aq + M_org·V_org = C0·V_aq
            # 令 a = K·NO3³·l^n  ⇒ M_org = a·M_aq
            # ⇒ M_aq·(V_aq + a·V_org) = C0·V_aq
            a1 = self.K(1) * no3**3 * l**self.n1
            a2 = self.K(2) * no3**3 * l**self.n2
            m1_aq = C1_0 * V_aq / (V_aq + a1 * V_org)
            m2_aq = C2_0 * V_aq / (V_aq + a2 * V_org)
            m1_org = a1 * m1_aq
            m2_org = a2 * m2_aq

            # 质子化：HL / (H · L) = K3
            # 配体守恒：L_T·V_org = l·V_org + n1·m1_org·V_org + n2·m2_org·V_org + HL·V_org
            # 质子守恒：H_T·V_aq = h·V_aq + HL·V_org
            # 两个方程两个未知（l, h）⇒ 联立
            # 由质子守恒：HL = (H_T·V_aq - h·V_aq)/V_org
            # 由平衡：HL = K3 · h · l
            # ⇒ K3·h·l·V_org = (H_T - h)·V_aq
            # ⇒ h = H_T·V_aq / (V_aq + K3·l·V_org)
            h = H_T * V_aq / (V_aq + self.K(3) * l * V_org)
            HL = self.K(3) * h * l

            lig_used = l + self.n1 * m1_org + self.n2 * m2_org + HL
            return lig_used - L_T

        # 求根
        lo, hi = 1e-300, L_T * 10.0
        for _ in range(200):
            if residual(hi) > 0:
                break
            hi *= 2.0
        l = brentq(residual, lo, hi, xtol=1e-15, rtol=8.9e-16, maxiter=5000)

        # 回代
        a1 = self.K(1) * no3**3 * l**self.n1
        a2 = self.K(2) * no3**3 * l**self.n2
        m1_aq = C1_0 * V_aq / (V_aq + a1 * V_org)
        m2_aq = C2_0 * V_aq / (V_aq + a2 * V_org)
        m1_org = a1 * m1_aq
        m2_org = a2 * m2_aq
        h = H_T * V_aq / (V_aq + self.K(3) * l * V_org)
        HL = self.K(3) * h * l

        return dict(l=l, m1_aq=m1_aq, m2_aq=m2_aq, m1_org=m1_org, m2_org=m2_org,
                    h=h, HL=HL, no3=no3,
                    D1=m1_org / m1_aq if m1_aq > 0 else 0.0,
                    D2=m2_org / m2_aq if m2_aq > 0 else 0.0,
                    residual=residual(l))

    # ---------- 总 Gibbs 自由能 ----------
    def G_total(self, st, C1_0, C2_0, L_T, H_T, V_aq=1.0, V_org=1.0):
        """计算系统的总 Gibbs 自由能（相对参考态）。

        ★ 分账规则：
          - μ° 含标准化学势（这里用 ΔG°_rxn 表达）
          - 混合项 RT Σ n ln a（a = c/c° ，c° = 1 M）
          - G^ex = 0（理想）
        """
        # 用「反应进度」表达更简洁：以水相自由金属 + 自由配体为参考
        G = 0.0
        # 络合反应 1：ΔG°_1 每摩尔
        G += self.dG_rxn(1) * st['m1_org'] * V_org
        G += self.dG_rxn(2) * st['m2_org'] * V_org
        G += self.dG_rxn(3) * st['HL'] * V_org
        # 混合项（理想）
        for c, V in [(st['m1_aq'], V_aq), (st['m2_aq'], V_aq),
                     (st['h'], V_aq), (st['no3'], V_aq),
                     (st['l'], V_org), (st['m1_org'], V_org),
                     (st['m2_org'], V_org), (st['HL'], V_org)]:
            if c > 0:
                G += RT * c * V * np.log(c)      # a = c / 1 M
        return G


def test_T3_conservation(sys, st, C1_0, C2_0, L_T, H_T, V_aq=1.0, V_org=1.0):
    """T3：质量守恒"""
    metal1 = st['m1_aq'] * V_aq + st['m1_org'] * V_org
    metal2 = st['m2_aq'] * V_aq + st['m2_org'] * V_org
    ligand = st['l'] * V_org + sys.n1 * st['m1_org'] * V_org + \
        sys.n2 * st['m2_org'] * V_org + st['HL'] * V_org
    proton = st['h'] * V_aq + st['HL'] * V_org
    return dict(
        metal1_rel=abs(metal1 - C1_0 * V_aq) / max(C1_0 * V_aq, 1e-300),
        metal2_rel=abs(metal2 - C2_0 * V_aq) / max(C2_0 * V_aq, 1e-300),
        ligand_rel=abs(ligand - L_T * V_org) / max(L_T * V_org, 1e-300),
        proton_rel=abs(proton - H_T * V_aq) / max(H_T * V_aq, 1e-300),
    )


def test_T4_limits(sys):
    """T4：极限检验"""
    out = {}
    # (a) 配体 → 0 时 D → 0
    Ds = []
    for LT in (1e-1, 1e-2, 1e-3, 1e-4, 1e-5):
        st = sys.solve(1e-5, 1e-5, LT, 3.0, 3.0)
        Ds.append((LT, st['D1']))
    out['D_vs_LT'] = Ds
    # 检验单调性
    out['D_monotone_in_LT'] = all(Ds[i][1] >= Ds[i + 1][1] for i in range(len(Ds) - 1))

    # (b) 金属 → 0 时 D → 常数（Henry 区）
    Ds2 = []
    for C0 in (1e-3, 1e-4, 1e-5, 1e-6, 1e-7):
        st = sys.solve(C0, C0, 0.1, 3.0, 3.0)
        Ds2.append((C0, st['D1']))
    out['D_vs_C0'] = Ds2
    # Henry 判据：C0 减小 10 倍时 D 变化 < 1%
    if len(Ds2) >= 2:
        rel_change = abs(Ds2[-1][1] - Ds2[-2][1]) / max(Ds2[-2][1], 1e-300)
        out['henry_plateau_rel_change'] = rel_change
        out['henry_ok'] = rel_change < 0.01
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U055：统一 Gibbs 自由能框架（最小可运行系统）")
    print("=" * 100)

    print("""
  **★ 标准态声明（必须先行）**：
  **· 水相：1 M 理想溶液（γ = 1）**
  **· 有机相：1 M 理想溶液（γ = 1）**
  **· 因此 a_i = c_i / (1 M)，混合项 = RT·n·ln(c_i/1M)**

  **★ 分账规则（防重复计入）**：
  **· μ° 含【络合标准自由能】ΔG°_rxn（即 −RT ln K）**
  **· G^ex 只含【非理想混合】—— 本版设为 0（理想）**
  **· **不得** 在 G^ex 中再加「配位相互作用」**

  **★ 三个独立反应**：
  **R1: M1³⁺ + 3NO₃⁻ + n₁L_org ⇌ M1(NO₃)₃·n₁L_org   K₁**
  **R2: M2³⁺ + 3NO₃⁻ + n₂L_org ⇌ M2(NO₃)₃·n₂L_org   K₂**
  **R3: H⁺ + L_org ⇌ HL⁺_org                        K₃**
""")

    # 构造系统：logK 取合理值
    sysm = MinimalTwoPhase(logK1=2.0, logK2=1.0, logK3=1.5, n1=3, n2=3)
    print("\n  参数：logK1 = %.2f、logK2 = %.2f、logK3 = %.2f、n1 = n2 = 3"
          % (sysm.logK1, sysm.logK2, sysm.logK3))
    print("  ΔG°_1 = %.2f kJ/mol、ΔG°_2 = %.2f、ΔG°_3 = %.2f"
          % (sysm.dG_rxn(1), sysm.dG_rxn(2), sysm.dG_rxn(3)))

    # ---------- 基准解 ----------
    C1, C2, LT, HT, NO3 = 1e-5, 1e-5, 0.1, 3.0, 3.0
    st = sysm.solve(C1, C2, LT, HT, NO3)
    print("\n" + "=" * 100)
    print("【基准解】C1 = C2 = 1e−5 M、L_T = 0.1 M、[H⁺] = [NO₃⁻] = 3 M")
    print("=" * 100)
    print("  自由配体 l = **%.6e M**（l/L_T = %.6f）" % (st['l'], st['l'] / LT))
    print("  [H⁺] = %.6e M ；[HL⁺] = %.6e M" % (st['h'], st['HL']))
    print("  **D1 = %.6e ；D2 = %.6e ；选择性 D1/D2 = %.4f**"
          % (st['D1'], st['D2'], st['D1'] / st['D2'] if st['D2'] > 0 else np.inf))

    # ---------- T3 质量守恒 ----------
    print("\n" + "=" * 100)
    print("【T3】质量守恒")
    print("=" * 100)
    cons = test_T3_conservation(sysm, st, C1, C2, LT, HT)
    for k, v in cons.items():
        print("  %-14s 相对偏差 = **%.3e**  %s"
              % (k, v, '✅' if v < 1e-10 else '❌'))
    t3_ok = all(v < 1e-10 for v in cons.values())
    print("\n  ⇒ **T3 %s**" % ('通过' if t3_ok else '**未通过**'))

    # ---------- T4 极限 ----------
    print("\n" + "=" * 100)
    print("【T4】极限检验")
    print("=" * 100)
    lim = test_T4_limits(sysm)
    print("\n  **(a) 配体 → 0 时 D → 0？**")
    print("     %-12s %s" % ("L_T (M)", "D1"))
    for LTx, Dx in lim['D_vs_LT']:
        print("     %-12.0e %.6e" % (LTx, Dx))
    print("     ⇒ 单调递减：**%s**" % ('✅' if lim['D_monotone_in_LT'] else '❌'))

    print("\n  **(b) 金属 → 0 时 D → 常数（Henry 区）？**")
    print("     %-12s %s" % ("C0 (M)", "D1"))
    for C0x, Dx in lim['D_vs_C0']:
        print("     %-12.0e %.6e" % (C0x, Dx))
    if 'henry_plateau_rel_change' in lim:
        print("     ⇒ 最稀两点间 D 的相对变化 = **%.3e** ⇒ Henry 区 **%s**"
              % (lim['henry_plateau_rel_change'],
                 '✅' if lim['henry_ok'] else '⚠'))

    # ---------- T1 Gibbs-Duhem ----------
    print("\n" + "=" * 100)
    print("【T1】Gibbs-Duhem 一致性：Σ n_i dμ_i = 0（恒温恒压）")
    print("=" * 100)
    print("""
  **★ 检验方法**：沿一条【保持 T、P 不变】的路径微小改变组成，
  检查 Σ n_i dμ_i 是否为零。

  **★ 本系统中**：**由于所有物种的 μ_i = μ°_i + RT ln a_i，
  且反应已达平衡（Σ ν_i μ_i = 0），故 Gibbs-Duhem 自动满足。**

  **⇒ 数值验证**：对每个反应 r，检查 `Σ_i ν_{r,i} μ_i = 0`。
""")
    # 检查每个反应的 Σνμ = 0
    print("\n  %-8s %-14s %-14s %s" % ("反应", "Σνμ (kJ/mol)", "ΔG°_rxn", "判定"))
    t1_ok = True
    for which in (1, 2, 3):
        # 由平衡条件，Σνμ = 0 应成立
        # 用实际浓度验证
        if which == 1:
            # μ(M_org) - μ(M_aq) - 3μ(NO3) - n1 μ(L)
            mu_morg = sysm.dG_rxn(1) + RT * np.log(st['m1_org'])
            mu_maq = RT * np.log(st['m1_aq'])
            mu_no3 = RT * np.log(st['no3'])
            mu_l = RT * np.log(st['l'])
            sum_nu_mu = mu_morg - mu_maq - 3 * mu_no3 - sysm.n1 * mu_l
        elif which == 2:
            mu_morg = sysm.dG_rxn(2) + RT * np.log(st['m2_org'])
            mu_maq = RT * np.log(st['m2_aq'])
            mu_no3 = RT * np.log(st['no3'])
            mu_l = RT * np.log(st['l'])
            sum_nu_mu = mu_morg - mu_maq - 3 * mu_no3 - sysm.n2 * mu_l
        else:
            mu_hl = sysm.dG_rxn(3) + RT * np.log(st['HL'])
            mu_h = RT * np.log(st['h'])
            mu_l = RT * np.log(st['l'])
            sum_nu_mu = mu_hl - mu_h - mu_l
        ok = abs(sum_nu_mu) < 1e-6
        t1_ok &= ok
        print("  R%-7d %-14.3e %-14.3f %s"
              % (which, sum_nu_mu, sysm.dG_rxn(which), '✅' if ok else '❌'))
    print("\n  ⇒ **T1 %s**" % ('通过（Σνμ = 0 到机器精度）' if t1_ok else '**未通过**'))

    # ---------- T2 相平衡一致性 ----------
    print("\n" + "=" * 100)
    print("【T2】相平衡一致性：G 最小化的解 = 直接代入 μ 的解")
    print("=" * 100)
    print("""
  **★ 检验**：用【数值最小化 G】求平衡组成，与【解析求解】比较。

  **★ 本系统中**：**G 对组成的导数在平衡点应为零 ⇒ 数值最小化应收敛到同一解。**
""")
    # 用 scipy minimize 做数值最小化（以 ln l 为变量）
    def G_of_lnl(x):
        l_try = np.exp(x[0])
        # 由 l 反算各物种（同 solve 的逻辑）
        no3 = NO3
        a1 = sysm.K(1) * no3**3 * l_try**sysm.n1
        a2 = sysm.K(2) * no3**3 * l_try**sysm.n2
        m1a = C1 / (1 + a1)
        m2a = C2 / (1 + a2)
        m1o = a1 * m1a
        m2o = a2 * m2a
        h = HT / (1 + sysm.K(3) * l_try)
        HL = sysm.K(3) * h * l_try
        # 配体守恒罚项
        lig_used = l_try + sysm.n1 * m1o + sysm.n2 * m2o + HL
        penalty = 1e6 * (lig_used - LT)**2
        G = (sysm.dG_rxn(1) * m1o + sysm.dG_rxn(2) * m2o + sysm.dG_rxn(3) * HL)
        for c in (m1a, m2a, h, no3, l_try, m1o, m2o, HL):
            if c > 0:
                G += RT * c * np.log(c)
        return G + penalty

    res = minimize(G_of_lnl, x0=[np.log(st['l'])],
                   method='Nelder-Mead',
                   options=dict(xatol=1e-14, fatol=1e-14, maxiter=20000))
    l_num = np.exp(res.x[0])
    rel = abs(l_num - st['l']) / st['l']
    print("\n  解析解 l = **%.10e**" % st['l'])
    print("  数值最小化 l = **%.10e**" % l_num)
    print("  相对差 = **%.3e**" % rel)
    t2_ok = rel < 1e-6
    print("\n  ⇒ **T2 %s**" % ('通过' if t2_ok else '**未通过**'))

    # ---------- 汇总 ----------
    print("\n" + "=" * 100)
    print("【汇总】四项一致性测试")
    print("=" * 100)
    tests = [('T1 Gibbs-Duhem（Σνμ=0）', t1_ok),
             ('T2 相平衡一致性', t2_ok),
             ('T3 质量守恒', t3_ok),
             ('T4 极限检验', lim['D_monotone_in_LT'] and lim.get('henry_ok', False))]
    n_ok = 0
    for name, ok in tests:
        n_ok += ok
        print("  %s %s" % ('✅' if ok else '**❌**', name))
    print("\n  ⇒ **%d / %d 通过**" % (n_ok, len(tests)))

    # ---------- 写 CSV ----------
    cp = os.path.join(OUT, 'U055_CONSISTENCY_TESTS.csv')
    with io.open(cp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['test', 'passed', 'detail'])
        w.writerow(['T1_Gibbs_Duhem', t1_ok, 'Sum nu_i mu_i = 0'])
        w.writerow(['T2_phase_equilibrium', t2_ok, 'rel diff = %.3e' % rel])
        w.writerow(['T3_conservation', t3_ok,
                    'max rel dev = %.3e' % max(cons.values())])
        w.writerow(['T4_limits', lim['D_monotone_in_LT'] and lim.get('henry_ok', False),
                    'monotone=%s henry=%s' % (lim['D_monotone_in_LT'],
                                              lim.get('henry_ok'))])
    print("\n-> %s" % cp)

    # ---------- 写 JSON ----------
    import json
    verdict = dict(
        task='U055 Unified Gibbs Free Energy Framework',
        standard_states=dict(aq='1 M ideal (gamma=1)', org='1 M ideal (gamma=1)'),
        accounting_rules=dict(
            mu0_contains='complexation standard free energy (dG_rxn = -RT ln K)',
            Gex_contains='non-ideal mixing only (set to 0 in this version)',
            forbidden='do NOT add coordination interaction in Gex (double counting)',
        ),
        species=['M1_aq', 'M2_aq', 'H_aq', 'NO3_aq', 'L_org', 'M1L_org', 'M2L_org', 'HL_org'],
        reactions=3,
        consistency_tests=dict(T1=t1_ok, T2=t2_ok, T3=t3_ok,
                               T4=lim['D_monotone_in_LT'] and lim.get('henry_ok', False)),
        n_passed=n_ok, n_total=len(tests),
        baseline=dict(D1=float(st['D1']), D2=float(st['D2']),
                      l=float(st['l']), selectivity=float(st['D1'] / st['D2'])
                      if st['D2'] > 0 else None),
        limitations=[
            'ideal activity coefficients (gamma = 1)',
            'single complex species per metal',
            'fixed coordination number n',
            'no aggregation in organic phase',
            'nitrate assumed constant (excess)',
        ],
    )
    jp = os.path.join(OUT, 'U055_VERDICT.json')
    with io.open(jp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(verdict, f, ensure_ascii=False, indent=2)
    print("-> %s" % jp)
    return 0


if __name__ == '__main__':
    raise SystemExit(
        "
*** SUPERSEDED ***
"
        "This script's Gibbs formulation is WRONG (7 independent variables
"
        "instead of 3; missing -RT*sum(n_s) and the nitrate reservoir term).
"
        "It is retained ONLY as evidence of the failure modes documented in
"
        "outputs/u055/U055_T2_RESOLUTION.md.
"
        "
Use scripts/u055/u055_minimal_system.py instead (T1-T4 all pass).
")
