#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g11_ravi2012.py — Ravi et al. 2012 (JRNC)：modifier-free、链长调三相、选择性随浓度反转
=====================================================================================
CALIBER_CARD
  C  Context      : **Ravi, Venkatesan, Antony, Srinivasan, Vasudeva Rao, 「Tuning the
                    diglycolamides for modifier-free minor actinide partitioning」,
                    *J. Radioanal. Nucl. Chem.* 2013, 295, 1283–1292,
                    DOI `10.1007/s10967-012-1905-9`**（scihub 获取，BARC 印度）。
                    **★ 三条对本项目直接相关的结果**：
                    ① **用链长（而非相改性剂）抑制三相**：LOC/CAC 随链长单调升高
                    ② **配体选择性排序随配体浓度而反转**（非单调）
                    ③ **斜率随链长下降**（DHDODGA 斜率 4 > D²DODGA 3 = D³DODGA 3）
  A  Assumption   : 数值逐格读取自渲染页的**印刷表格 Table 1/2/3**（L2）；
                    图内斜率与 R² 为 L1。
  L  Limitation   : ①元素为 **Am(III)/Eu(III)/Sr(II)**（锕系 + 一个镧系）；
                    ②有机相 0.03 或 0.1 M DGA / n-十二烷（**无辛醇、无相改性剂**）；
                    ③测的是 **D 与 SF_Eu/Am**，不是本项目的全镧系 SF；
                    ④第 8 页正文提到「When the concentration DGA is in between 0.005 and 0.1 M…」
                    —— Table 2 只给 0.03 与 0.1 M 两点，中间行为是**文字推断**，未列表。
  I  Input        : scihub 得到的 JRNC 2013 PDF
  B  Bounds       : 只读；输出结构化 CSV + 分析
  E  Expectation  : 三张表 + 排序反转现象
  R  Reproduce    : python scripts/pe_g11_ravi2012.py
"""
import csv
import os

OUT_DIR = "PLAN_E/g11_ravi2012"

# Table 1：SF(Eu/Am) at 298 K，0.1 M DGA / n-十二烷
TABLE1 = [
    # (HNO3_M, DHDODGA, TODGA, D2DODGA, D3DODGA)
    (0.1, 39, 11, 38, 10),
    (0.5, 14, 9, 21, 7),
    (1.0, 4, 5, 6, 9),
    (2.0, 1.8, 2, 2, 5),
]

# Table 2：D_Am(III) 随酸度与 DGA 浓度
TABLE2 = [
    # (HNO3_M, DGA_conc_M, DHDODGA, D2DODGA, D3DODGA)
    (1.0, 0.03, 0.10, 0.24, 0.02),
    (1.0, 0.10, 21, 14, 1.2),
    (2.0, 0.03, 5.3, 10, 10),
    (2.0, 0.10, 165, 158, 23),
    (3.0, 0.03, 60, 84, 60),
    (3.0, 0.10, ">300", 285, 214),
    (4.0, 0.03, 96, ">300", 120),
    (4.0, 0.10, "Third-phase", ">300", ">300"),
]

# Table 3：三相形成（0.1 M DGA / n-十二烷，298 K）
TABLE3 = [
    # (DGA, HNO3_ini_M, LOC_M, CAC_M)
    ("DHDODGA", 4, 0.08, 3.2),
    ("TODGA", 6, 0.18, 5.1),
    ("D²DODGA", 7, 0.20, 5.6),
    ("D³DODGA", 12, 0.28, 9.3),
]

# Figure 5 的斜率（图内标注，L1）
FIG5 = [
    ("DHDODGA", 4, 0.994),
    ("D²DODGA", 3, 0.998),
    ("D³DODGA", 3, 0.996),
]

QUOTES = [
    ("order_reversal",
     "It is observed that the distribution ratio of Am(III) **increases in the order "
     "D³DODGA < D²DODGA < DHDODGA when the concentration of DGA is 0.1 M**. The order "
     "**changes to D³DODGA < DHDODGA < D²DODGA when the concentration of DGA is 0.03 M**. … "
     "the study thus shows that **depending upon the concentration of DGA employed for "
     "extraction, the order of selectivity is different**.",
     "印刷 p.1289",
     "★★ **配体的选择性排序随配体浓度而反转** ⇒ 「结构 → 选择性」不是单值映射，"
     "**必须带上配体浓度这个条件**"),
    ("slope_decreases_with_chain",
     "the magnitude of slope obtained from such plot (Fig. 5) is regarded as the stoichiometry "
     "of metal-solvate complex in organic phase. It is interesting to note that the magnitude of "
     "slope **varies in the order D³DODGA (3) = D²DODGA (3) < DHDODGA (4)**. Therefore, the "
     "number of DGA molecules associated with Am(III) **increases with decreasing the chain "
     "length** attached to DGA.",
     "印刷 p.1289",
     "★★ **斜率（配位数）随链长下降而升高**：DHDODGA **4** > D²DODGA = D³DODGA **3**"
     " ⇒ **n 不是固定物性**（与本项目 Kajan 的稀释剂改变 n 跨度 0.96–1.45 同源）"),
    ("chain_length_suppresses_third_phase",
     "the CAC of nitric acid can be increased to higher concentration levels, by simply "
     "**increasing chain length of alkyl group attached to amidic nitrogen atom**. The third-phase "
     "is observed only when the initial concentration of nitric acid is increased above "
     "**3.6, 6, 7, and 12 M in DHDODGA, TODGA, D²DODGA and D³DODGA systems** respectively.",
     "印刷 p.1290",
     "★★ **用链长抑制三相、无需相改性剂** ⇒ 这是 H12/H14 的**方法学路线**"),
    ("LOC_CAC_order",
     "It is observed that the LOC of nitric acid **increases with increase in the chain length of "
     "alkyl group attached to amidic nitrogen atom in the order DHDODGA < TODGA < D²DODGA < "
     "D³DODGA**. At LOC, the stoichiometry of DGA:HNO₃ also increases in the same order "
     "DHDODGA < TODGA (1:1) < D²DODGA (1:2) < D³DODGA (1:3).",
     "印刷 p.1289-1290",
     "★ LOC 随链长单调升高，且 **DGA:HNO₃ 化学计量也随链长从 1:1 → 1:2 → 1:3 变化**"),
    ("protonation_stoichiometry",
     "Higher stoichiometry observed in D²DODGA and D³DODGA indicates that both the carbonyl "
     "groups present in DGA are likely to be **protonated with the increase in alkyl chain "
     "length**.",
     "印刷 p.1290",
     "★★ **链长↑ ⇒ 酰胺羰基质子化程度↑ ⇒ 极性↑** ⇒ 与 DEC-982 的质子化机制一致"),
    ("modifier_free_achievement",
     "the study thus indicates that neodymium(III) could be loaded to near stoichiometric levels "
     "from 3 to 4 M nitric acid medium in 0.1 M D³DODGA/n-dodecane **without the formation of "
     "third-phase**",
     "印刷 p.1290",
     "★ D³DODGA 在 3–4 M HNO₃ 无相改性剂、无三相、近化学计量装载"),
]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    for name, rows, hdr in (
            ("ravi2012_table1_SF_Eu_Am.csv", TABLE1,
             ["HNO3_M", "SF_DHDODGA", "SF_TODGA", "SF_D2DODGA", "SF_D3DODGA"]),
            ("ravi2012_table2_D_Am.csv", TABLE2,
             ["HNO3_M", "DGA_conc_M", "D_DHDODGA", "D_D2DODGA", "D_D3DODGA"]),
            ("ravi2012_table3_LOC_CAC.csv", TABLE3,
             ["DGA", "HNO3_ini_M", "LOC_M", "CAC_M"]),
    ):
        fp = os.path.join(OUT_DIR, name)
        with open(fp, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(hdr + ["evidence_grade", "source"])
            for r in rows:
                w.writerow(list(r) + ["L2（印刷表格逐格读取）",
                                      "10.1007/s10967-012-1905-9, 印刷 p.1287-1290"])
        print("-> %s（%d 行）" % (fp, len(rows)))

    fp = os.path.join(OUT_DIR, "ravi2012_fig5_slopes.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["DGA", "slope_n", "R2", "evidence_grade", "note"])
        for dga, sl, r2 in FIG5:
            w.writerow([dga, sl, "%.3f" % r2, "L1（图内拟合方程标注）",
                        "斜率 = 金属-溶剂合物化学计量"])
    print("-> %s（%d 行）" % (fp, len(FIG5)))

    fp2 = os.path.join(OUT_DIR, "ravi2012_key_quotes.csv")
    with open(fp2, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["topic", "quote", "page", "relevance"])
        for t, q, p, rel in QUOTES:
            w.writerow([t, q, p, rel])
    print("-> %s（%d 条）" % (fp2, len(QUOTES)))

    print("\n" + "=" * 92)
    print("Ravi et al. 2012 (JRNC)：三张表与三条结论")
    print("=" * 92)

    print("\n【1】Table 3：链长 ↑ ⇒ LOC/CAC 单调 ↑（无需相改性剂）")
    print("  %-10s %12s %8s %8s" % ("DGA", "[HNO3]ini", "LOC", "CAC"))
    for dga, h, loc, cac in TABLE3:
        print("  %-10s %12d %8.2f %8.1f" % (dga, h, loc, cac))
    print("  ⇒ CAC **%.1f → %.1f M（%.2f×）**；三相起始酸度 **4 → 12 M**"
          % (TABLE3[0][3], TABLE3[-1][3], TABLE3[-1][3] / TABLE3[0][3]))
    print("  ⇒ **DGA:HNO₃ 化学计量随链长 1:1 → 1:2 → 1:3 变化**（羰基质子化↑）")

    print("\n【2】★ Table 2：配体的选择性排序随 DGA 浓度反转")
    print("  0.1 M DGA 时：D³DODGA < D²DODGA < DHDODGA")
    print("  0.03 M DGA 时：**D³DODGA < DHDODGA < D²DODGA** ← 反转")
    print("  ⇒ **★★ 「结构 → 选择性」不是单值映射**：")
    print("     同样的三个配体，仅改变配体浓度就交换了相对次序")
    print("  ⇒ **这是本项目「条件 → 选择性」通路最直接的外部证据之一**")
    print("     （对照本项目 PM24：相改性剂使 Lu/La 变 8×）")

    print("\n【3】★ Figure 5：斜率（配位数）随链长变化")
    for dga, sl, r2 in FIG5:
        print("  %-10s 斜率 %d  (R²=%.3f)" % (dga, sl, r2))
    print("  ⇒ **DHDODGA 斜率 4 > D²DODGA = D³DODGA 斜率 3**")
    print("  ⇒ **n 随链长变化** ⇒ n 不是固定物性"
          "（与本项目 Kajan 的稀释剂使 n 变动 0.96–1.45 同源）")

    print("\n" + "=" * 92)
    print("★ 对本项目假说的作用")
    print("=" * 92)
    print("  **H12 聚集非单调 / H14 三相**")
    print("    ⇒ 获得**「用链长替代相改性剂」的方法学路线**：CAC 3.2 → 9.3 M（2.9×），")
    print("      三相起始酸度 4 → 12 M ⇒ **不用相改性剂也能压住三相**")
    print("    ⇒ 且给出了**「聚集/质子化程度随链长上升」**的机制（羰基质子化↑ ⇒ 极性↑）")
    print("      ⇒ 与 DEC-982 的质子化驱动机制**相互印证**")
    print()
    print("  **H08 物种（1:2/1:3）**")
    print("    ⇒ ★ DGA:HNO₃ 的化学计量随链长从 **1:1 → 1:2 → 1:3** 变化，")
    print("      而金属-溶剂合物的斜率也从 3 变到 4 ⇒ **同一配体家族内，n 系统性变化**")
    print("    ⇒ 与本项目「n 对酸度不敏感（1/2/3 M）」形成对照：")
    print("      **n 对「链长」敏感，对「酸度」不敏感**（两者是不同的维度）")
    print("    ⇒ **H08 维持 SUPPORTED_WEAK**（本项目数据未变），但 n 的「可变量」属性再次坐实")
    print()
    print("  **H03 亲脂性**")
    print("    ⇒ 链长↑ ⇒ LOC↑ ⇒ 说明**链长是三相的可控变量**；")
    print("      与 Ravi 2016 的「同 C/O 比但行为不同」互补："
          "**亲脂性（C/O 比）影响三相，烷基结构影响选择性**")
    print()
    print("  **H04 链长最优区间**")
    print("    ⇒ 链长↑ ⇒ D↓（表观斜率亦↓）；但本文的「链长效应」与本项目的「SF 链长效应」"
          "仍属不同响应量 ⇒ 不可互推（DEC-921）")

    md = os.path.join(OUT_DIR, "RAVI2012_FINDINGS.md")
    L = ["# Ravi et al. 2012/2013 (JRNC)：modifier-free 与「选择性排序反转」", "",
         "**论文**：J. Ravi, K.A. Venkatesan, M.P. Antony, T.G. Srinivasan, P.R. Vasudeva Rao,",
         "「Tuning the diglycolamides for modifier-free minor actinide partitioning」,",
         "*J. Radioanal. Nucl. Chem.* **2013**, 295, 1283–1292, "
         "DOI `10.1007/s10967-012-1905-9`（BARC 印度；scihub 获取）", "",
         "**体系**：0.03 或 0.1 M DGA / n-十二烷（**无辛醇、无相改性剂**）；",
         "HNO₃ 10⁻³–8 M；¹⁵²+¹⁵⁴Eu / ²⁴¹Am / ⁸⁵+⁸⁹Sr 示踪；O:A=1:1；298 K", "",
         "## Table 1：分离因子 SF(Eu/Am)（L2）", "",
         "| [HNO₃] (M) | DHDODGA | TODGA | D²DODGA | D³DODGA |", "|---|---|---|---|---|"]
    for r in TABLE1:
        L.append("| %g | %g | %g | %g | %g |" % r)
    L += ["", "## Table 2：D_Am(III)（L2）", "",
          "| [HNO₃] (M) | [DGA] (M) | DHDODGA | D²DODGA | D³DODGA |",
          "|---|---|---|---|---|"]
    for r in TABLE2:
        L.append("| %g | %g | %s | %s | %s |" % r)
    L += ["", "## Table 3：三相形成（0.1 M DGA / n-十二烷，L2）", "",
          "| DGA | [HNO₃]ini (M) | LOC (M) | CAC (M) |", "|---|---|---|---|"]
    for r in TABLE3:
        L.append("| %s | %d | %.2f | %.1f |" % r)
    L += ["", "## Figure 5：配体浓度依赖斜率（L1，图内标注）", "",
          "| DGA | 斜率(=n) | R² |", "|---|---|---|"]
    for dga, sl, r2 in FIG5:
        L.append("| %s | %d | %.3f |" % (dga, sl, r2))
    L += ["", "## 原文关键引述", ""]
    for t, q, p, rel in QUOTES:
        L.append("### %s（%s）" % (t, p))
        L.append("")
        L.append("> %s" % q)
        L.append("")
        L.append("*意义：%s*" % rel)
        L.append("")
    L += ["## 对本项目假说的作用", "",
          "- **H12/H14**：获得**「用链长替代相改性剂」的方法学路线**"
          "（CAC 3.2→9.3 M，三相起始酸度 4→12 M）；并与 DEC-982 的质子化机制相互印证",
          "- **H08**：DGA:HNO₃ 化学计量随链长 1:1→1:2→1:3、金属-溶剂合物斜率 3→4 "
          "⇒ **n 对「链长」敏感，对「酸度」不敏感**（两个不同维度）",
          "- **H03**：链长是三相的可控变量；与 Ravi 2016 的「同 C/O 比但行为不同」互补："
          "**亲脂性影响三相，烷基结构影响选择性**",
          "- **H04**：本文链长效应与本项目 SF 链长效应属不同响应量 ⇒ 不可互推", "",
          "## 局限", "",
          "- 元素为 Am(III)/Eu(III)/Sr(II)",
          "- 有机相 n-十二烷，**无辛醇、无相改性剂**",
          "- 测 D 与 SF_Eu/Am，非全镧系 SF",
          "- 「0.005–0.1 M 之间」的行为是**文字推断**，Table 2 只给 0.03 与 0.1 M 两点", "",
          "---", "",
          "*产物：`ravi2012_table1_SF_Eu_Am.csv`、`ravi2012_table2_D_Am.csv`、"
          "`ravi2012_table3_LOC_CAC.csv`、`ravi2012_fig5_slopes.csv`、"
          "`ravi2012_key_quotes.csv`*"]
    with open(md, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n-> %s" % md)


if __name__ == "__main__":
    main()
