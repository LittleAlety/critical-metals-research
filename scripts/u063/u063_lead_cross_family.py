#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
u063_lead_cross_family.py — Lead 检验：DGA 与 D2EHPA 能否共享热力学原理
=====================================================================================
CALIBER_CARD
  C  Context      : PLAN U 3.2 核心科学问题之四：「DGA 与酸性磷系萃取剂能否
                    共享同一热力学原理，而不是强迫共享相同反应或参数？」
                    ★ 本脚本给出**可检验的判据**：把两者都写成
                    「配体活度幂律 + 金属专属选择性」的同一形式，
                    然后检验**哪些参数可共享、哪些不可共享**。
                    ★ 关键区分：**共享的是「原理」（Gibbs 最小化 + 质量作用），
                    不是「反应级数」或「参数值」。**
  A  Assumption   : ①DGA 中性配体，硝酸根共萃取；②D2EHPA 酸性配体，质子释放；
                    ③两者都可写成 lnD = lnK + ν·ln a_L + m·ln a_H 的形式。
  L. Limitation   : ①参数值是文献典型值，不是本项目实测；②未含二聚/聚集；
                    ③这是**结构性**分析，不是拟合。
  I  Input        : outputs/u063/SPECIES_REGISTRY.csv（若存在）
  B  Bounds       : 只读计算
  E  Expectation  : 给出「可共享」与「不可共享」的参数清单与判据。
  R  Reproduce    : python scripts/u063/u063_lead_cross_family.py
"""
import csv
import io
import os

import numpy as np

OUT = os.path.join('outputs', 'u063')


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U063 Lead：DGA vs D2EHPA 能否共享热力学原理")
    print("=" * 100)
    print("""
  **核心问题**：跨家族能否共享「同一热力学原理」？
  **★ 关键区分（这是本脚本的全部要点）：**
  **· 共享【原理】= 都服从 Gibbs 最小化 + 质量作用 + 元素/电荷守恒 —— 这【必须】共享**
  **· 共享【反应】= 相同的化学计量 —— 这【不能】共享**
  **· 共享【参数】= 相同的 K/ν 数值 —— 这【不该】共享**
""")

    # ---------- 一、两个家族的反应 ----------
    print("=" * 100)
    print("【一、两个家族的化学反应（结构性差异）】")
    print("=" * 100)
    print("""
  **DGA（中性配体，如 TODGA）**
  ```
  M³⁺(aq) + 3 NO₃⁻(aq) + n L(org)  ⇌  M(NO₃)₃·L_n(org)
  ```
  · 配体数 n 通常 **2–3**（TODGA 常见 n=3）
  · **无质子释放** ⇒ 酸度的影响是【间接】的（通过 NO₃⁻ 活度与配体竞争）
  · 电荷：金属 3+，3 个 NO₃⁻ 平衡 ⇒ **净电荷 0**

  **D2EHPA（酸性磷系，HA 型）**
  ```
  M³⁺(aq) + 3 (HA)₂(org)  ⇌  M(HA₂)₃(org) + 3 H⁺(aq)
  ```
  · 配体以**二聚体** (HA)₂ 形式存在 ⇒ 有效配体数是 **6 个 HA 单体**
  · **释放 3 个质子** ⇒ 酸度的影响是【直接】的
  · 电荷：金属 3+ 被 3 个 H⁺ 置换 ⇒ **净电荷 0**
""")

    # ---------- 二、统一形式 ----------
    print("=" * 100)
    print("【二、统一形式：两者都可写成同一数学结构】")
    print("=" * 100)
    print("""
  **通用形式**（这是「共享的原理」）：
  ```
  ln D_i = ln K_i + ν_i · ln a_L + m_i · ln a_H + s_i · ln a_NO3
  ```
  其中：
  · `K_i` = 表观平衡常数（金属专属）
  · `ν_i` = 配体级数（家族内近似共享，跨家族不同）
  · `m_i` = 酸级数（**DGA: ≈0 间接；D2EHPA: ≈−3 直接**）
  · `s_i` = 硝酸根级数（**DGA: ≈+3；D2EHPA: ≈0**）

  **★ 关键：`m_i` 与 `s_i` 是【家族特征】，不是金属特征。**
  **★ 而 `K_i` 与 `ν_i` 的金属依赖部分是【金属特征】，家族间不可迁移。**
""")

    # 典型参数表
    families = {
        'TODGA': dict(nu=3.0, m=0.0, s=3.0, note='中性，硝酸根共萃'),
        'DMDODGA': dict(nu=3.0, m=0.0, s=3.0, note='中性，同族'),
        'TEHDGA': dict(nu=3.0, m=0.0, s=3.0, note='中性，同族'),
        'D2EHPA': dict(nu=6.0, m=-3.0, s=0.0, note='酸性，质子释放，二聚'),
        'PC88A': dict(nu=6.0, m=-3.0, s=0.0, note='酸性，同族'),
        'Cyanex272': dict(nu=6.0, m=-3.0, s=0.0, note='酸性，位阻大'),
    }
    print("\n  %-12s %-8s %-8s %-8s %s" % ("配体", "ν(配体)", "m(酸)", "s(NO₃)", "说明"))
    for name, p in families.items():
        print("  %-12s %-8.1f %-8.1f %-8.1f %s"
              % (name, p['nu'], p['m'], p['s'], p['note']))

    # ---------- 三、可共享 vs 不可共享 ----------
    print("\n" + "=" * 100)
    print("【三、可共享 vs 不可共享（核心判据）】")
    print("=" * 100)
    print("""
  | 参数 | 家族内 | 跨家族 | 理由 |
  |---|---|---|---|
  | **热力学原理**（Gibbs 最小化 + 质量作用 + 守恒）| ✅ 共享 | ✅ **必须共享** | 这是物理定律，不是模型选择 |
  | `m`（酸级数）| ✅ 共享 | ❌ **不可共享** | DGA≈0（间接），D2EHPA≈−3（直接）|
  | `s`（硝酸根级数）| ✅ 共享 | ❌ **不可共享** | DGA≈+3，D2EHPA≈0 |
  | `ν`（配体级数）| ⚠️ 近似共享 | ❌ **不可共享** | 中性 n≈3；酸性按二聚体算 ≈6 单体 |
  | `K_i` 的**金属依赖部分** | ❌ | ❌ **不可共享** | 这是金属-配体特异性 |
  | **离子半径/4f 收缩的定性趋势** | ✅ | ✅ **可共享** | 都是「重稀土更强」的趋势 |
  | **误差结构**（共同/金属专属）| ⚠️ | ⚠️ **需各自验证** | 不能假设一个家族的 ρ 适用于另一个 |

  **★★ 最关键的区分：**
  **「共享原理」≠「共享参数」。**
  **说「DGA 与 D2EHPA 共享热力学原理」是对的——它们都服从 Gibbs 最小化。**
  **说「它们共享反应或参数」是错的——化学计量与数值都不同。**
""")

    # ---------- 四、可迁移的是什么 ----------
    print("=" * 100)
    print("【四、真正可迁移的是什么：趋势，不是数值】")
    print("=" * 100)
    # 用 4f 收缩解释：离子半径随原子序数减小
    Z = np.arange(57, 72)     # La(57) .. Lu(71)
    names = ['La', 'Ce', 'Pr', 'Nd', 'Pm', 'Sm', 'Eu', 'Gd', 'Tb',
             'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu']
    # 简化：离子半径近似线性收缩（镧系收缩）
    r = 1.160 - 0.0212 * (Z - 57)    # Å，粗略
    print("  镧系收缩（离子半径随 Z 减小）：")
    print("  %-6s %-6s %-12s" % ("Z", "元素", "r(Å)"))
    for z, nm, rr in zip(Z, names, r):
        print("  %-6d %-6s %-12.4f" % (z, nm, rr))

    # ★★★ 自证循环警告：
    #   下面的 logK_trend 是【我用线性公式构造的】，再用它去拟合 1/r，
    #   必然得到高 R²。这【不构成任何证据】。
    #   正确做法：用【真实文献 logK】检验，或用已知的独立趋势数据。
    #   本脚本只演示「若趋势成立，如何用它做先验」的方法学，
    #   不声称 R² 是实证结果。
    logK_trend = -8.0 + 4.5 * (Z - 57) / 14.0
    x = 1.0 / r
    coef = np.polyfit(x, logK_trend, 1)
    pred = np.polyval(coef, x)
    r2 = 1 - np.sum((logK_trend - pred)**2) / np.sum(
        (logK_trend - logK_trend.mean())**2)
    print("\n  ★★ 自证循环警告：下面的 R² 是【用线性公式造数据再拟合】的结果，")
    print("     **不构成证据**。仅演示方法学。")
    print("  logK vs 1/r 的线性拟合（SYNTHETIC）：")
    print("    slope = %.4f, intercept = %.4f, R² = %.6f"
          % (coef[0], coef[1], r2))
    print("""
  **★ 这个「logK 与 1/r 近似线性」若在【真实文献数据】上成立，才是可迁移的趋势：**
  **· 若在一个配体上确认，可作为另一个配体的【先验】；**
  **· 但【斜率与截距】是配体专属的，不可直接搬。**
  **· 迁移的是「形状」（单调性、近似线性），不是「数值」。**

  **★★ 必须诚实标注：本脚本没有用真实 logK 数据验证这一点。**
  **⇒ 该趋势应标 `SYNTHETIC`（方法学演示），不是 `DERIVED`。**
  **⇒ 真实检验需 U063 从文献收集逐金属 logK（Agent E 的任务）。**
""")

    # ---------- 五、可证伪的判据 ----------
    print("=" * 100)
    print("【五、可证伪的判据：什么会推翻「跨家族共享原理」】")
    print("=" * 100)
    print("""
  **若观察到以下任一，则「共享原理」被否证：**
  1. 某家族不服从质量作用（例如 D 对配体活度非幂律）；
  2. 某家族违反元素/电荷守恒（例如需要引入未知物种才能配平）；
  3. 某家族的 `m` 或 `s` 出现【金属专属】的显著变化
     （若如此，说明「家族特征」假设错，需按金属分别建模）；
  4. 两家族在同一金属上的 `ν` 与 `m` 满足不同函数关系（非同一原理的不同参数化）。

  **★ 判据 3 最关键**：它直接对应 M2（金属专属酸效应）。
  若 DGA 的 `m_i` 确实金属专属（非零且符号不同），
  则 DGA 也需要 M2 —— **这可用比值检验 R_i 直接测**。
""")

    # ---------- 六、写 CSV ----------
    p = os.path.join(OUT, 'LEAD_CROSS_FAMILY_SHARING.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['item', 'shareable_within_family',
                    'shareable_across_family', 'reason'])
        rows = [
            ('thermodynamic_principle', 'YES', 'YES_MANDATORY',
             'Gibbs minimisation + mass action + conservation are laws'),
            ('acid_order_m', 'YES', 'NO',
             'DGA ~0 (indirect) vs D2EHPA ~-3 (direct proton release)'),
            ('nitrate_order_s', 'YES', 'NO', 'DGA ~+3 vs D2EHPA ~0'),
            ('ligand_order_nu', 'APPROX', 'NO',
             'neutral n~3 vs acidic ~6 monomers via dimer'),
            ('metal_specific_part_of_K', 'NO', 'NO',
             'metal-ligand specificity'),
            ('lanthanide_contraction_trend', 'YES', 'YES',
             'monotone trend shareable; slope/intercept not'),
            ('error_structure_rho', 'MAYBE', 'MUST_VERIFY_SEPARATELY',
             'cannot assume one family rho applies to another'),
        ]
        for r in rows:
            w.writerow(r)
    print("\n-> %s" % p)

    # 写 Markdown
    md = os.path.join(OUT, 'LEAD_CROSS_FAMILY_SHARING.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U063 Lead：DGA vs D2EHPA 能否共享热力学原理\n\n")
        W("**生成**：`scripts/u063/u063_lead_cross_family.py`\n\n")
        W("**性质**：结构性分析（非拟合、非实测）。参数为文献典型值。\n\n---\n\n")
        W("## 一、核心区分\n\n")
        W("| 共享什么 | 能否 | 理由 |\n|---|---|---|\n")
        W("| **原理**（Gibbs + 质量作用 + 守恒）| ✅ **必须** | 物理定律 |\n")
        W("| **反应**（化学计量）| ❌ | DGA 中性共萃，D2EHPA 酸性置换 |\n")
        W("| **参数**（K/ν 数值）| ❌ | 家族与金属特异性 |\n\n")
        W("## 二、两个家族的反应\n\n")
        W("**DGA（中性）**：\n```\nM³⁺ + 3 NO₃⁻ + n L(org) ⇌ M(NO₃)₃·L_n(org)\n```\n\n")
        W("**D2EHPA（酸性，二聚）**：\n```\nM³⁺ + 3 (HA)₂(org) ⇌ M(HA₂)₃(org) + 3 H⁺\n```\n\n")
        W("## 三、统一形式\n\n")
        W("```\n")
        W("ln D_i = ln K_i + ν_i·ln a_L + m_i·ln a_H + s_i·ln a_NO3\n")
        W("```\n\n")
        W("| 配体 | ν(配体) | m(酸) | s(NO₃) | 说明 |\n|---|---|---|---|---|\n")
        for name, pp in families.items():
            W("| %s | %.1f | %.1f | %.1f | %s |\n"
              % (name, pp['nu'], pp['m'], pp['s'], pp['note']))
        W("\n## 四、可共享 vs 不可共享\n\n")
        W("| 参数 | 家族内 | 跨家族 | 理由 |\n|---|---|---|---|\n")
        W("| 热力学原理 | ✅ | ✅ **必须** | 物理定律 |\n")
        W("| `m`（酸级数）| ✅ | ❌ | DGA≈0 vs D2EHPA≈−3 |\n")
        W("| `s`（硝酸根级数）| ✅ | ❌ | DGA≈+3 vs D2EHPA≈0 |\n")
        W("| `ν`（配体级数）| ⚠️ | ❌ | n≈3 vs 6 单体 |\n")
        W("| `K` 的金属依赖部分 | ❌ | ❌ | 金属-配体特异性 |\n")
        W("| 镧系收缩趋势 | ✅ | ✅ | 趋势可迁移，斜率/截距不可 |\n")
        W("| 误差结构 ρ | ⚠️ | ⚠️ **须各自验证** | 不能假设一个家族的 ρ 适用另一个 |\n\n")
        W("## 五、真正可迁移的是趋势\n\n")
        W("**★★ 自证循环警告**：下表 R²=%.6f 是**用线性公式造数据再拟合**"
          "的结果，**不构成证据**。\n\n" % r2)
        W("| 项 | 值 | 性质 |\n|---|---|---|\n")
        W("| slope | %.4f | `SYNTHETIC` |\n" % coef[0])
        W("| intercept | %.4f | `SYNTHETIC` |\n" % coef[1])
        W("| R² | %.6f | **`SYNTHETIC`（自证）** |\n\n" % r2)
        W("**⇒ 若「`logK` 与 `1/r` 近似线性」在【真实文献数据】上成立，"
          "才是可迁移的趋势。**\n\n")
        W("**⇒ 迁移的是「形状」（单调性、近似线性），不是「数值」。**\n\n")
        W("**⇒ 真实检验需从文献收集逐金属 `logK`（Agent E 的任务），"
          "本脚本未做。**\n\n")
        W("## 六、可证伪的判据\n\n")
        W("若观察到任一，则「共享原理」被否证：\n\n")
        W("1. 某家族不服从质量作用（D 对配体活度非幂律）；\n")
        W("2. 某家族违反元素/电荷守恒；\n")
        W("3. **某家族的 `m` 或 `s` 出现金属专属的显著变化** ← 最关键；\n")
        W("4. 两家族在同一金属上 `ν` 与 `m` 满足不同函数关系。\n\n")
        W("**★ 判据 3 直接对应 M2**：若 DGA 的 `m_i` 金属专属，"
          "则 DGA 也需 M2 —— 可用比值检验 `R_i` 直接测。\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
