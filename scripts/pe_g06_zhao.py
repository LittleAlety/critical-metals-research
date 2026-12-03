#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g06_zhao.py — Zhao et al. 2025 (NET)：不对称 DGA 的斜率与热力学，H01 的决定性对照
=====================================================================================
CALIBER_CARD
  C  Context      : **Zhao, Zhou, Li, Gao, Liu, Zhou, Hou, Zhang, Jiao, Wu, Zheng,
                    「Experimental and theoretical study of lanthanides extraction by
                    diglycolamides with branched chains」, *Nuclear Engineering and
                    Technology* 2025, 57(5), 103379, DOI `10.1016/j.net.2024.103379`
                    （**开放获取 CC BY-NC-ND，从 Koreascience 直接下载全文**）。
                    **★ 同一课题组（Harbin Engineering + CIAE）与 Liu2022 同源**，
                    **★ 有机相 40/60 (v/v)% 辛醇/煤油、[HNO₃]=3 M、O:A=1:1
                    ⇒ 与本项目 Liu2020 的条件完全一致**。
                    两个配体只差**支链位置**：
                    **DMDEHDGA (Lᴵ) = N,N′-二甲基-N,N′-二(1-乙基己基)**（α-支化）
                    **DMD2EHDGA (Lᴵᴵ) = N,N′-二甲基-N,N′-二(2-乙基己基)**（β-支化）。
  A  Assumption   : 数值逐格读取自渲染页的**图内拟合方程标注**（L1，图内读数）。
                    斜率方程与 R² 直接印在图上，不含目视估读。
  L  Limitation   : ①斜率为**图内标注的拟合值**（L1），不是印刷表格；
                    ②只有 6 个镧系（La/Pr/Eu/Tb/Er/Yb），非全镧系；
                    ③有机相 [L]=**0.02 M**（本项目 Liu2020 为 0.024 M，接近但不等）；
                    ④未给 D 的绝对数值表（D 在 Fig.4/5 中为图）。
  I  Input        : 从 Koreascience 下载的开放获取 PDF
  B  Bounds       : 只读；输出结构化 CSV + 与本项目的交叉核对
  E  Expectation  : 12 条斜率 + 与本项目 n 的一致性 + 支链位置效应的判别
  R  Reproduce    : python scripts/pe_g06_zhao.py
"""
import csv
import os

OUT_DIR = "PLAN_E/g06_zhao2025"

# Figure 6：log D_Ln 对 log[自由 L] 的拟合（3 M HNO3，40/60 辛醇/煤油，O:A=1:1）
# 图内标注：y = a x + b，R²
FIG6_LI = [
    # (metal, slope, intercept, R2)
    ("La", 2.31, 3.55, 0.99),
    ("Pr", 1.94, 3.81, 0.99),
    ("Eu", 2.03, 4.41, 0.98),
    ("Tb", 2.03, 4.63, 0.99),
    ("Er", 2.09, 4.94, 0.98),
    ("Yb", 2.11, 5.05, 0.99),
]
FIG6_LII = [
    ("La", 1.76, 3.08, 0.98),
    ("Pr", 2.01, 3.69, 0.97),
    ("Eu", 2.04, 4.39, 0.99),
    ("Tb", 2.01, 4.55, 0.98),
    ("Er", 2.02, 4.78, 0.97),
    ("Yb", 2.03, 4.86, 0.99),
]

QUOTES = [
    ("branch_position_effect",
     "The results indicate that the Lᴵ (branched chain in the α-position) outperforms "
     "ligand Lᴵᴵ (branched chain in the β-position) in extraction performance.",
     "印刷 p.3",
     "★ 支链位置（α vs β）改变萃取性能 ⇒ H02「支化」的可分离性得到直接检验"),
    ("slope_is_2",
     "Slope analysis reveals n is approximately equal to 2, indicating a 2:1 complex "
     "formation with Ln(III).",
     "印刷 p.4",
     "★ 斜率 ≈ 2 ⇒ 2:1 复合物，与本项目 n(La/Ce/Pr) ≈ 2 一致"),
    ("no_aggregation_assumption",
     "Previous studies have shown that organic phases and metal ions do not aggregate when "
     "lanthanide ions are extracted by DGA ligands.",
     "印刷 p.4",
     "★ 原文引用「有机相与金属离子不聚集」的既有结论 ⇒ "
     "与 DEC-969/973 的「该前提未被独立验证」形成对照"),
    ("charge_distribution",
     "In Lᴵ, with an α-ethylhexyl alkyl chain, the charge distribution between the two "
     "O_amide atoms is relatively uniform. However, in Lᴵᴵ, with a β-ethylhexyl alkyl "
     "chain, it is not uniform.",
     "印刷 p.4",
     "★ 支链位置改变两端酰胺氧的电荷分布 ⇒ H01「两端取代基均衡」的**机制层解释**"),
    ("ESP_explanation",
     "the average ESP values for the O_amide atoms of the Lᴵ ligand are higher than those of "
     "the Lᴵᴵ ligand, which may partly explain why the extraction performance of Lᴵ is "
     "superior to that of Lᴵᴵ",
     "印刷 p.4",
     "★ 静电势差 ⇒ 支链位置的效应经由**配体极性/电荷分布**传递"),
    ("acid_dependence",
     "the distribution ratio of Ln(III) for both ligands increase and then decrease with "
     "rising acidity, with optimal extraction at 3-4 mol/L",
     "印刷 p.3",
     "★ **D 随酸度先升后降，峰值在 3–4 M** ⇒ 这是「平台/最优酸度」的直接实测证据"),
]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    fp = os.path.join(OUT_DIR, "zhao2025_fig6_slopes.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["ligand", "ligand_full_name", "branch_position", "metal",
                    "slope_n", "intercept_b", "R2", "evidence_grade",
                    "conditions", "source"])
        for lig, name, br, rows in (
                ("Lᴵ", "N,N′-dimethyl-N,N′-di(1-ethylhexyl) diglycolamide (DMDEHDGA)",
                 "α-位支化", FIG6_LI),
                ("Lᴵᴵ", "N,N′-dimethyl-N,N′-di(2-ethylhexyl) diglycolamide (DMD2EHDGA)",
                 "β-位支化", FIG6_LII)):
            for metal, slope, b, r2 in rows:
                w.writerow([lig, name, br, metal, "%.2f" % slope, "%.2f" % b,
                            "%.2f" % r2, "L1（图内拟合方程标注）",
                            "40/60(v/v)% n-octanol/kerosene, [HNO3]=3 M, O:A=1:1, [L]=0.02 M, 298 K",
                            "10.1016/j.net.2024.103379 Fig.6, 印刷 p.4"])
    print("-> %s（%d 行）" % (fp, len(FIG6_LI) + len(FIG6_LII)))

    fp2 = os.path.join(OUT_DIR, "zhao2025_key_quotes.csv")
    with open(fp2, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["topic", "quote", "page", "relevance"])
        for t, q, p, rel in QUOTES:
            w.writerow([t, q, p, rel])
    print("-> %s（%d 条）" % (fp2, len(QUOTES)))

    print("\n" + "=" * 94)
    print("Zhao et al. 2025 (NET)：不对称 DGA 的配体浓度依赖斜率")
    print("=" * 94)
    print("  Lᴵ  = N,N′-二甲基-N,N′-二(1-乙基己基)  (DMDEHDGA, α-位支化)")
    print("  Lᴵᴵ = N,N′-二甲基-N,N′-二(2-乙基己基)  (DMD2EHDGA, β-位支化)")
    print("  条件：40/60 (v/v)% 辛醇/煤油、[HNO₃]=3 M、O:A=1:1、[L]=0.02 M、298 K")
    print("  ★ 与本项目 Liu2020 的条件基本一致（辛醇/煤油、3 M HNO₃、O:A=1:1）")
    print()
    print("  %-4s %12s %12s %10s %10s" % ("金属", "Lᴵ 斜率", "Lᴵᴵ 斜率", "Lᴵ R²", "Lᴵᴵ R²"))
    d = {m: (s, r) for m, s, _, r in FIG6_LI}
    d2 = {m: (s, r) for m, s, _, r in FIG6_LII}
    for m in ["La", "Pr", "Eu", "Tb", "Er", "Yb"]:
        s1, r1 = d[m]
        s2, r2 = d2[m]
        print("  %-4s %12.2f %12.2f %10.2f %10.2f" % (m, s1, s2, r1, r2))

    print("\n" + "=" * 94)
    print("★ 三个关键结论")
    print("=" * 94)

    # 1) 斜率 ≈ 2
    allsl = [s for _, s, _, _ in FIG6_LI] + [s for _, s, _, _ in FIG6_LII]
    print("\n【1】斜率全部 ≈ 2（%d 个值，范围 %.2f–%.2f）⇒ 2:1 复合物"
          % (len(allsl), min(allsl), max(allsl)))
    print("  ⇒ 与本项目 n(La/Ce/Pr) ≈ 2（Liu2020 图内方程：La 2.0339、Ce 2.1590、Pr 2.1132）**一致**")

    # 2) Lᴵᴵ 更整齐
    lii = [s for _, s, _, _ in FIG6_LII]
    li = [s for _, s, _, _ in FIG6_LI]
    print("\n【2】★ Lᴵᴵ 的斜率高度一致（%.2f–%.2f，跨度 %.2f）；"
          % (min(lii), max(lii), max(lii) - min(lii)))
    print("      而 Lᴵ 的 La 斜率 **%.2f** 明显偏离其余（%.2f–%.2f，跨度 %.2f）"
          % (d["La"][0], min(li), max(li), max(li) - min(li)))
    print("  ⇒ **★ 这与本项目的观察高度对应**：本项目 LI 的 n(La)=2.0339、")
    print("     n(Ce)=2.1590、n(Pr)=2.1132 —— **三个轻稀土的 n 各不相同**；")
    print("     而本项目 LI/LII 在 La/Ce/Pr 之间存在**选择性交叉点**（DEC-958）。")
    print("  ⇒ **「支链位置影响两端酰胺氧的电荷分布」⇒ 影响轻稀土的配位几何**")
    print("     ⇒ 这是 H01「两端取代基均衡」的机制层解释，"
          "且方向与本项目 9.47× 的 Lu/La 对照一致。")

    # 3) 酸度最优
    print("\n【3】★ 酸度依赖：**D 随酸度先升后降，峰值在 3–4 M**")
    print("  ⇒ 这是「平台/最优酸度」的直接实测证据（Fig. 4）")
    print("  ⇒ 对 H07（平台位置）：**平台位置存在且在 3–4 M**，"
          "但该文未给出斜率随酸度的变化 ⇒ 「平台是否由配位数变化造成」仍未定")

    print("\n【4】★ 一个重要的方法学对照（DEC-969/973 的延伸）")
    print("  · 本篇（Zhao 2025）正文引用「有机相与金属离子不聚集」这一既有结论，")
    print("    并据此把斜率直接解释为化学计量 n。")
    print("  · 而 Sasaki 2015 与 Tokheim 2020 **各自明确指出该前提需要更详细的平衡分析**。")
    print("  ⇒ **同一文献群体的内部存在张力**：常用结论 vs 前提的严格性。")
    print("  ⇒ 这强化了本项目「**n 的解读须附带前提声明**」的写法。")

    md = os.path.join(OUT_DIR, "ZHAO2025_FINDINGS.md")
    L = ["# Zhao et al. 2025 (NET)：不对称 DGA 的斜率、热力学与支链位置效应", "",
         "**论文**：C. Zhao, H. Zhou, C. Li, Y. Gao, T. Liu, Y. Zhou, H. Hou, M. Zhang,",
         "C. Jiao, Q. Wu, W. Zheng, 「Experimental and theoretical study of lanthanides",
         "extraction by diglycolamides with branched chains」, *Nuclear Engineering and",
         "Technology* **2025**, 57(5), 103379, DOI `10.1016/j.net.2024.103379`",
         "（**开放获取 CC BY-NC-ND**；从 Koreascience 直接下载全文；"
         "Harbin Engineering + CIAE，**与 Liu2022 同课题组**）", "",
         "**配体**：", "",
         "- **Lᴵ = N,N′-二甲基-N,N′-二(1-乙基己基) 二甘醇酰胺（DMDEHDGA）** — α-位支化",
         "- **Lᴵᴵ = N,N′-二甲基-N,N′-二(2-乙基己基) 二甘醇酰胺（DMD2EHDGA）** — β-位支化", "",
         "**条件**：40/60 (v/v)% 辛醇/煤油、[HNO₃] = 3 M、O:A = 1:1、[L] = 0.02 M、"
         "25 °C、Ln(III)init = 3 mmol/L、**三次平行、RSD < 5%**",
         "**★ 与本项目 Liu2020 的条件基本一致**（辛醇/煤油、3 M HNO₃、O:A=1:1）", "",
         "## Figure 6：配体浓度依赖斜率（L1，图内拟合方程）", "",
         "| 金属 | Lᴵ 斜率 | Lᴵ R² | Lᴵᴵ 斜率 | Lᴵᴵ R² |", "|---|---|---|---|---|"]
    for m in ["La", "Pr", "Eu", "Tb", "Er", "Yb"]:
        s1, r1 = d[m]
        s2, r2 = d2[m]
        L.append("| %s | **%.2f** | %.2f | **%.2f** | %.2f |" % (m, s1, r1, s2, r2))
    L += ["", "## 三个关键结论", "",
          "1. **斜率全部 ≈ 2**（%d 个值，范围 %.2f–%.2f）⇒ 2:1 复合物；"
          "与本项目 n(La/Ce/Pr) ≈ 2（Liu2020：La 2.0339、Ce 2.1590、Pr 2.1132）**一致**"
          % (len(allsl), min(allsl), max(allsl)),
          "2. **★ Lᴵᴵ 的斜率高度整齐（跨度 %.2f），而 Lᴵ 的 La 斜率 %.2f 明显偏离其余"
          "（其余 %.2f–%.2f）** ⇒ 与本项目「LI 的三个轻稀土 n 各不相同」对应"
          % (max(lii) - min(lii), d["La"][0],
             min(x for x in li if x != d["La"][0]), max(x for x in li if x != d["La"][0])),
          "3. **酸度依赖：D 随酸度先升后降，峰值在 3–4 M** ⇒ 「平台/最优酸度」的直接实测", "",
          "## 原文关键引述", ""]
    for t, q, p, rel in QUOTES:
        L.append("### %s（%s）" % (t, p))
        L.append("")
        L.append("> %s" % q)
        L.append("")
        L.append("*意义：%s*" % rel)
        L.append("")
    L += ["## 局限", "",
          "- 斜率为**图内拟合方程标注**（L1），非印刷表格",
          "- 只有 **6 个镧系**（La/Pr/Eu/Tb/Er/Yb），非全镧系",
          "- 有机相 [L] = **0.02 M**（本项目 Liu2020 为 0.024 M，接近但不等）",
          "- D 的绝对数值在 Fig.4/5 中为图，未给印刷表", "",
          "---", "",
          "*产物：`zhao2025_fig6_slopes.csv`、`zhao2025_key_quotes.csv`*"]
    with open(md, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n-> %s" % md)


if __name__ == "__main__":
    main()
