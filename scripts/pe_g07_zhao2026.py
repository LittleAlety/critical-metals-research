#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g07_zhao2026.py — Zhao et al. 2026 (NET)：DMDODGA 的配位结构、H05 与 H06 的直接证据
=====================================================================================
CALIBER_CARD
  C  Context      : **Zhao, Song, Li, Gao, Liu, Zhou, Hou, Zhang, Jiao, Wu, Zheng,
                    「Study on the structure and coordination properties of Ln(III) complexes
                    of asymmetric diglycolamide DMDODGA」, *Nuclear Engineering and
                    Technology* 2026, 58(2), 103927, DOI `10.1016/j.net.2025.103927`
                    （**开放获取 CC BY-NC-ND，从 Koreascience 直接下载**，
                    PII S1738573325004954）。
                    **★ 研究的正是本项目的 LI 配体 DMDODGA**，
                    用 **¹H NMR 滴定 + 发光光谱 + ESI-MS + DFT（IGMH/EDA/ETS-NOCV）**
                    测 La(III)/Eu(III)/Yb(III)。
  A  Assumption   : 数值逐格读取自渲染页的**印刷表格 Table 1 / Table 2**（L2）；
                    ESI-MS 的 m/z 峰位为图内标注（L1，但为明确的峰位读数）。
  L  Limitation   : ①只有 **La/Eu/Yb 三个元素**（一轻一中一重）；
                    ②**结构数据为 DFT 计算值**（B3LYP/6-311G(d)/RECP，气相），
                    **不是晶体学实测**；
                    ③ESI-MS 与 NMR 在**甲醇/乙腈溶液**中，不是萃取体系；
                    ④键长与预组织能**不能直接等同于萃取选择性**。
  I  Input        : 从 Koreascience 下载的开放获取 PDF
  B  Bounds       : 只读；输出结构化 CSV + 与本项目数据的对照
  E  Expectation  : 键长收缩、预组织能、键级、共价性、H05/H06 的判据
  R  Reproduce    : python scripts/pe_g07_zhao2026.py
"""
import csv
import os

OUT_DIR = "PLAN_E/g07_zhao2026"

# Table 1：平均 Ln(III)-O 键长（Å）与 Mayer 键级（DFT，B3LYP/6-311G(d)/RECP 气相）
TABLE1 = [
    # (element, O_ether_len, O_carbonyl_1_len, O_carbonyl_2_len,
    #  O_ether_mbo, O_carbonyl_mbo)
    ("La", 2.724, 2.507, 2.507, 0.100, 0.315),
    ("Eu", 2.548, 2.399, 2.393, 0.113, 0.318),
    ("Yb", 2.464, 2.314, 2.318, 0.120, 0.321),
]

# Table 2：预组织能（DFT，PBE0/6-311G(d)/RECP 气相）
TABLE2 = [
    # (element, free_ligand_e, n, preorg_ligands_e, preorg_energy_kJ)
    ("La", -1200.448, 3, -3601.199, 381.784),
    ("Eu", -1200.448, 3, -3601.200, 378.659),
    ("Yb", -1200.448, 3, -3601.206, 364.189),
]

# Fig. 4 的 ESI-MS 峰位（m/z，图内标注，L1）
ESIMS = [
    ("La", 385, "[DMDODGA-H]+", 668, "[La-L3-NO3]2+", 791, "[Na-L3]+"),
    ("Eu", 385, "[L-H]+", 672, "[Eu-L3-NO3]2+", 791, "[Na-L3]+"),
    ("Yb", 385, "[L-H]+", 685, "[Yb-L3-NO3]2+", 791, "[Na-L3]+"),
]

QUOTES = [
    ("mainly_1to3",
     "The results show that lanthanides with DMDODGA mainly form 1:3 complexes",
     "摘要",
     "★ DMDODGA 主要形成 1:3 复合物"),
    ("esi_ms_1to3",
     "The peak at m/z = 385 corresponds to [DMDODGA-H]+, while m/z = 668, 672, and 685 "
     "correspond to [La-L3-NO3]2+, [Eu-L3-NO3]2+, and [Yb-L3-NO3]2+, respectively. … "
     "Thus, it can be concluded that the three metal ions primarily form 3:1 complexes with "
     "DMDODGA",
     "印刷 p.3",
     "★ ESI-MS 直接测得 **1:3**（La 668、Eu 672、Yb 685）"),
    ("La_2to1_in_extraction",
     "However, in the previous extraction experiments, it was found through the slope method "
     "that DMDODGA forms a **2:1 complex with La**. This may be due to the formation of "
     "complexes with various structures in the extraction system. However, during the "
     "preparation of the complex for ESI-MS testing, the complex transformed into a more "
     "stable **3:1 complex over time**.",
     "印刷 p.3",
     "★★ **关键且诚实的表述**：萃取体系中 La 是 2:1，而 ESI-MS 样品制备过程中"
     "转化为更稳定的 3:1 ⇒ **同一配体在萃取体系与溶液体系中化学计量不同**"),
    ("orbital_mechanism",
     "For light lanthanides, the interaction mainly occurs between the 5d orbitals of the "
     "lanthanide and the 2p orbitals of O in DMDODGA, while for heavy lanthanides, it mainly "
     "involves the 4f orbitals of the lanthanide and the 2p orbitals of O.",
     "摘要",
     "★★ **轻稀土走 5d、重稀土走 4f** ⇒ H06「镧系收缩 vs 应变」的机制层答案"),
    ("covalency_increases",
     "The coordination covalency between DMDODGA and heavy lanthanides is stronger, so the "
     "complexes of DMDODGA with heavy lanthanides is more stable.",
     "摘要",
     "★ 重稀土的配位共价性更强 ⇒ 配合物更稳定"),
    ("preorg_energy_meaning",
     "The pre-organization energy of a ligand refers to the energy required for the ligand "
     "molecule to adjust its own structure in order to better coordinate with a metal ion "
     "before the coordination occurs. Therefore, studying the pre-organization energy of "
     "ligands can effectively reflect the differences in coordination performance. … "
     "as the atomic number of the lanthanide elements increases, the **pre-organization "
     "energy required for complex formation decreases**",
     "印刷 p.4",
     "★★ **H05「构象预组织」的定量答案**：预组织能随原子序数**单调下降**"
     "（381.784 → 378.659 → 364.189 kJ/mol）⇒ 重稀土所需预组织形变更小"),
    ("lanthanide_contraction",
     "This is due to the lanthanide contraction effect: as the atomic number increases, the "
     "ionic radius decreases, the electron cloud contracts, and the charge density "
     "increases, meaning that significant conformational adjustments of the ligand are not "
     "necessary during coordination.",
     "印刷 p.4",
     "★ 镧系收缩 ⇒ 电荷密度升高 ⇒ 配体无需大幅构象调整"),
    ("weak_covalent",
     "the MBOs values ranging from 0.100 to 0.321 indicate a **weak covalent interaction** "
     "between DMDODGA and Ln(III)",
     "印刷 p.4",
     "★ 键级 0.100–0.321 ⇒ 弱共价（与本项目 PC05 的「Ln–O 以离子性为主」一致）"),
    ("bond_length_MBO_trend",
     "the bond lengths of the heavy lanthanide complexes are shorter and the values of MBOs "
     "are larger, indicating the complexes formed by heavy lanthanides and DMDODGA are more "
     "stable. The bond lengths of O_ether are longer than those of O_carbonyl, and the values "
     "of MBOs are smaller, suggesting that coordination in the ligand is mainly through "
     "O_carbonyl",
     "印刷 p.4",
     "★ 配位主要通过 **O_carbonyl**（键更短、键级更大）⇒ 与本项目 PC05「醚氧配位弱于酰胺氧」一致"),
]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    fp = os.path.join(OUT_DIR, "zhao2026_table1_bondlength_mbo.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["element", "O_ether_len_A", "O_carbonyl_1_len_A",
                    "O_carbonyl_2_len_A", "O_ether_avg_A", "O_carbonyl_avg_A",
                    "O_ether_MBO", "O_carbonyl_MBO", "MBO_avg",
                    "evidence_grade", "method"])
        for el, oe, oc1, oc2, me, mc in TABLE1:
            w.writerow([el, "%.3f" % oe, "%.3f" % oc1, "%.3f" % oc2,
                        "%.3f" % ((oe + oe) / 2), "%.3f" % ((oc1 + oc2) / 2),
                        "%.3f" % me, "%.3f" % mc, "%.3f" % ((me + mc) / 2),
                        "L2（印刷表格逐格读取）",
                        "DFT B3LYP/6-311G(d)/RECP, gas phase"])
    print("-> %s（%d 行）" % (fp, len(TABLE1)))

    fp2 = os.path.join(OUT_DIR, "zhao2026_table2_preorg_energy.csv")
    with open(fp2, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["element", "free_ligand_E_a_u", "n", "preorg_ligands_E_a_u",
                    "preorg_energy_kJ_mol", "evidence_grade", "method"])
        for el, fe, n, pe, en in TABLE2:
            w.writerow([el, "%.3f" % fe, n, "%.3f" % pe, "%.3f" % en,
                        "L2（印刷表格逐格读取）",
                        "DFT PBE0/6-311G(d)/RECP, gas phase"])
    print("-> %s（%d 行）" % (fp2, len(TABLE2)))

    fp3 = os.path.join(OUT_DIR, "zhao2026_esims_peaks.csv")
    with open(fp3, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["element", "free_ligand_mz", "free_ligand_assignment",
                    "complex_mz", "complex_assignment", "na_mz", "na_assignment",
                    "evidence_grade", "note"])
        for el, m1, a1, m2, a2, m3, a3 in ESIMS:
            w.writerow([el, m1, a1, m2, a2, m3, a3, "L1（图内峰位标注）",
                        "★ 1:3 复合物（ESI-MS 直接测定）"])
    print("-> %s（%d 行）" % (fp3, len(ESIMS)))

    fp4 = os.path.join(OUT_DIR, "zhao2026_key_quotes.csv")
    with open(fp4, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["topic", "quote", "page", "relevance"])
        for t, q, p, rel in QUOTES:
            w.writerow([t, q, p, rel])
    print("-> %s（%d 条）" % (fp4, len(QUOTES)))

    print("\n" + "=" * 94)
    print("Zhao et al. 2026 (NET)：DMDODGA 与 La/Eu/Yb 的结构与热力学")
    print("=" * 94)

    print("\n【1】Table 1：键长收缩与键级（DFT，L2）")
    print("  %-4s %14s %18s %14s" % ("元素", "O_ether 平均 Å", "O_carbonyl 平均 Å", "MBO 平均"))
    for el, oe, oc1, oc2, me, mc in TABLE1:
        print("  %-4s %14.3f %18.3f %14.3f"
              % (el, (oe + oe) / 2, (oc1 + oc2) / 2, (me + mc) / 2))
    oe_all = [(t[0], (t[1] + t[1]) / 2) for t in TABLE1]
    print("  ⇒ **键长随原子序数单调收缩**：O_ether %.3f → %.3f → %.3f"
          % (oe_all[0][1], oe_all[1][1], oe_all[2][1]))
    print("     ⇒ 收缩幅度 %.3f Å（La→Yb）" % (oe_all[0][1] - oe_all[2][1]))
    print("  ⇒ **MBO 单调上升**：%.3f → %.3f → %.3f（弱共价，0.100–0.321 范围）"
          % ((TABLE1[0][4] + TABLE1[0][5]) / 2,
             (TABLE1[1][4] + TABLE1[1][5]) / 2,
             (TABLE1[2][4] + TABLE1[2][5]) / 2))
    print("  ⇒ **配位主要经 O_carbonyl**（键更短、键级更大）"
          "⇒ 与本项目 PC05「醚氧配位弱于酰胺氧」**方向一致**")

    print("\n【2】Table 2：预组织能（DFT，L2）—— ★ H05 的定量答案")
    print("  %-4s %12s %6s %18s" % ("元素", "自由配体 E", "n", "预组织能 kJ/mol"))
    for el, fe, n, pe, en in TABLE2:
        print("  %-4s %12.3f %6d %18.3f" % (el, fe, n, en))
    print("  ⇒ **预组织能随原子序数单调下降**：381.784 → 378.659 → **364.189** kJ/mol")
    print("  ⇒ 原文机理：「as the atomic number increases, the ionic radius decreases, the "
          "electron cloud contracts, and the **charge density increases**, meaning that "
          "**significant conformational adjustments of the ligand are not necessary**」")
    print("  ⇒ **★ H05（构象预组织）由 PARTIAL_DESCRIPTIVE 升级为有定量依据**")

    print("\n【3】ESI-MS：1:3 复合物的直接测定（L1）")
    for el, m1, a1, m2, a2, m3, a3 in ESIMS:
        print("  %-4s  m/z %d = %s；m/z %d = %s" % (el, m1, a1, m2, a2))
    print("  ⇒ **DMDODGA 与 La/Eu/Yb 均形成 1:3 复合物**（本项目 LI 配体的直接质谱证据）")

    print("\n【4】★ 原文一处诚实且关键的表述")
    print("  「in the previous extraction experiments, it was found through the slope method that")
    print("   **DMDODGA forms a 2:1 complex with La** … during the preparation of the complex")
    print("   for ESI-MS testing, the complex **transformed into a more stable 3:1 complex over time**」")
    print("  ⇒ **萃取体系中 La 是 2:1，而溶液/ESI-MS 体系中是 3:1**")
    print("  ⇒ **★ 这与本项目完全一致**：本项目 LI 的 n(La)=2.0339（≈2）、"
          "其余 11 个 ≈3！")
    print("  ⇒ **★ 且这是独立来源的确认**：同一配体、同一元素的 2:1 vs 3:1 差异，"
          "本项目从图内方程得到，这篇从斜率法+ESI-MS 得到")

    print("\n【5】机制：轻稀土 5d vs 重稀土 4f")
    print("  「For **light** lanthanides, the interaction mainly occurs between the **5d** orbitals")
    print("   of the lanthanide and the 2p orbitals of O … for **heavy** lanthanides, it mainly")
    print("   involves the **4f** orbitals」")
    print("  ⇒ **★ 这是 H06（镧系收缩 vs 应变）的机制层答案**：")
    print("     轻稀土用 5d 参与成键（对空间更敏感 ⇒ 配体几何/预组织影响大），")
    print("     重稀土用 4f 成键 ⇒ 成键不受空间位阻主导 ⇒ 配合物更稳定。")
    print("  ⇒ 与本项目 PC05「Ln–O 以离子性为主（∇²ρ 全正 30/30）」相容："
          "4f 成键本就是离子性/弱共价。")

    print("\n" + "=" * 94)
    print("对 H05 / H06 / H08 的作用")
    print("=" * 94)
    print("  **H05 构象预组织（PARTIAL_DESCRIPTIVE）**")
    print("    ⇒ 获得**定量的预组织能**（381.784 / 378.659 / 364.189 kJ/mol）与镧系收缩的机理解释")
    print("    ⇒ **判定可从 PARTIAL_DESCRIPTIVE 升级为 SUPPORTED_WEAK**"
          "（但注意：仅 3 个元素、DFT 计算值、仅镧系收缩这一个维度）")
    print()
    print("  **H06 镧系收缩 vs 应变（PENDING）**")
    print("    ⇒ 获得**机制层答案**：轻稀土 5d vs 重稀土 4f 成键 + 键长单调收缩 + 预组织能单调下降")
    print("    ⇒ 收缩与「配体应变需求」被**联系起来**（预组织能↓ ⇒ 需要的构象调整↓）")
    print("    ⇒ 但**未分离「收缩」与「应变」两个变量**（没有独立的应变能计算）")
    print("    ⇒ **H06 维持 PENDING，但缺口精确化**")
    print()
    print("  **H08 1:2/1:3 物种（SUPPORTED_WEAK）**")
    print("    ⇒ **★ 第四条独立路径**：ESI-MS 直接测得 DMDODGA–La/Eu/Yb 均为 1:3；"
          "且原文独立确认「萃取体系中 La 是 2:1」⇒ **与本项目 n(La)≈2、其余≈3 完全对应**")

    md = os.path.join(OUT_DIR, "ZHAO2026_FINDINGS.md")
    L = ["# Zhao et al. 2026 (NET)：DMDODGA 与 La/Eu/Yb 的结构、预组织能与配位机制", "",
         "**论文**：C. Zhao, J. Song, C. Li, Y. Gao, T. Liu, Y. Zhou, H. Hou, M. Zhang,",
         "C. Jiao, Q. Wu, W. Zheng, 「Study on the structure and coordination properties of",
         "Ln(III) complexes of asymmetric diglycolamide DMDODGA」, *Nuclear Engineering and",
         "Technology* **2026**, 58(2), 103927, DOI `10.1016/j.net.2025.103927`",
         "（**开放获取 CC BY-NC-ND**，从 Koreascience 直接下载；PII S1738573325004954）", "",
         "**★ 研究的正是本项目的 LI 配体 DMDODGA**", "",
         "**方法**：¹H NMR 滴定 + 发光光谱 + ESI-MS + DFT（IGMH / EDA / ETS-NOCV）；",
         "Gaussian 16，结构优化 B3LYP/6-311G(d)/RECP（气相，RECP 拟外势），",
         "能量与电荷 PBE0/6-311G(d)/RECP", "",
         "## Table 1：平均 Ln(III)-O 键长与 Mayer 键级（L2，DFT）", "",
         "| 元素 | O_ether 平均 Å | O_carbonyl 平均 Å | MBO 平均 |", "|---|---|---|---|"]
    for el, oe, oc1, oc2, me, mc in TABLE1:
        L.append("| %s | %.3f | %.3f | %.3f |"
                 % (el, (oe + oe) / 2, (oc1 + oc2) / 2, (me + mc) / 2))
    L += ["", "**键长随原子序数单调收缩；MBO 单调上升但仅 0.100–0.321（弱共价）；"
          "配位主要经 O_carbonyl。**", "",
          "## Table 2：预组织能（L2，DFT PBE0）", "",
          "| 元素 | 自由配体 E (a.u.) | n | 预组织配体 E (a.u.) | 预组织能 kJ/mol |",
          "|---|---|---|---|---|"]
    for el, fe, n, pe, en in TABLE2:
        L.append("| %s | %.3f | %d | %.3f | **%.3f** |" % (el, fe, n, pe, en))
    L += ["", "**★ 预组织能随原子序数单调下降** ⇒ 重稀土所需构象调整更小。", "",
          "## ESI-MS 峰位（L1，图内标注）", "",
          "| 元素 | 自由配体 | 复合物 | Na 背景 |", "|---|---|---|---|"]
    for el, m1, a1, m2, a2, m3, a3 in ESIMS:
        L.append("| %s | %d (%s) | **%d (%s)** | %d (%s) |" % (el, m1, a1, m2, a2, m3, a3))
    L += ["", "**⇒ DMDODGA 与 La/Eu/Yb 均形成 1:3 复合物。**", "",
          "## 原文关键引述", ""]
    for t, q, p, rel in QUOTES:
        L.append("### %s（%s）" % (t, p))
        L.append("")
        L.append("> %s" % q)
        L.append("")
        L.append("*意义：%s*" % rel)
        L.append("")
    L += ["## 局限", "",
          "- 只有 **La/Eu/Yb 三个元素**（一轻一中一重）",
          "- **结构数据为 DFT 计算值**，不是晶体学实测",
          "- ESI-MS 与 NMR 在**甲醇/乙腈溶液**中，不是萃取体系",
          "- 键长与预组织能**不能直接等同于萃取选择性**", "",
          "---", "",
          "*产物：`zhao2026_table1_bondlength_mbo.csv`、"
          "`zhao2026_table2_preorg_energy.csv`、`zhao2026_esims_peaks.csv`、"
          "`zhao2026_key_quotes.csv`*"]
    with open(md, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n-> %s" % md)


if __name__ == "__main__":
    main()
