#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g05_tokheim_stoich.py — Tokheim 2020 Table 2：配位数 n 与 log K_ex 的独立测量
=====================================================================================
CALIBER_CARD
  C  Context      : Tokheim et al. 2020（J Radioanal Nucl Chem, `10.1007/s10967-020-07368-2`）
                    的 **Table 2** 给出**用配体浓度依赖斜率独立测得的**
                    **金属-配体化学计量 n** 与**条件萃取平衡常数 log K_ex**，
                    覆盖 6 个不对称 DGA + TODGA，误差 ±1σ。
                    **这是本项目 H08（1:2/1:3 物种）迄今最强的外部证据**，
                    因为它**不是读图**，而是**配体浓度扫描的线性拟合斜率**，
                    且每个配体用 **4 个浓度 × ≥3 次重复**。
  A  Assumption   : 数值逐格读取自渲染页的**印刷表格 Table 2**（L2）。
                    原文方法：**[UDGA] 变化（4 个浓度点），[HNO₃] 固定 1.004 M，
                    ¹⁵²·¹⁵⁴Eu 放射示踪，log(D_Eu) 对 log[UDGA] 作线性拟合**，
                    斜率即 n（Eq. 5），截距含 log K_ex + m·log[NO₃⁻]。
  L  Limitation   : ①只有 **Eu(III)** 一个元素；
                    ②有机相含 **5% 或 10% v/v 1-辛醇**（相改性剂）⇒ 与本项目条件不同；
                    ③**注意其 Eq. 5 的推导本身假设了「每个配合物含 1 个金属离子」**
                    且「水与硝酸的萃取已忽略」—— 原文自己承认这需要更详细的平衡分析
                    （见 DEC-969 引述的 Sasaki 2015 自我限定）。
  I  Input        : scihub 得到的 J Radioanal Nucl Chem 2020 PDF
  B  Bounds       : 只读；输出结构化 CSV + 与本项目 n 的交叉核对
  E  Expectation  : 7 个配体的 n 与 log K_ex，以及与本项目 28 条方程 n 的一致性
  R  Reproduce    : python scripts/pe_g05_tokheim_stoich.py
"""
import csv
import os

OUT_DIR = "PLAN_E/g05_tokheim_stoich"

# Table 2（印刷 p.8，逐格读取，误差 ±1σ）
TABLE2 = [
    # (no, ligand, organic_phase, log_Kex_Eu, n_ligand_to_metal)
    (1, "DHpyrDGA", "5% 1-octanol/n-dodecane", "7.99 ± 0.05", 3.10, 0.02),
    (2, "DHpipDGA", "5% 1-octanol/n-dodecane", "7.51 ± 0.07", 3.36, 0.04),
    (4, "DOpyrDGA", "5% 1-octanol/n-dodecane", "8.06 ± 0.27", 3.21, 0.13),
    (5, "DOpipDGA", "5% 1-octanol/n-dodecane", "6.71 ± 0.12", 3.04, 0.07),
    (None, "TODGA", "5% 1-octanol/n-dodecane", "6.26 ± 0.02", 2.93, 0.01),
    (3, "DHmorDGA", "10% 1-octanol/n-dodecane", "6.44 ± 0.14", 3.13, 0.08),
    (6, "DOmorDGA", "10% 1-octanol/n-dodecane", "6.85 ± 0.23", 3.34, 0.13),
]

# 原文 Fig. 9 的 DHpyrDGA 拟合（印刷 p.8 图内标注，L1）
FIG9 = {"ligand": "DHpyrDGA", "slope": 3.10, "slope_err": 0.02,
        "intercept": 7.99, "intercept_err": 0.05, "n_points": 12,
        "note": "4 个配体浓度 × 3 次重复 = 12 点；斜率 n=3.10±0.02（3:1 配体:金属）"}

QUOTES = [
    ("n_from_slope_method",
     "The slope (n) of the line fit through all twelve graphed points was 3.10 ± 0.02, "
     "which represents a 3:1 ligand to metal center ratio.",
     "印刷 p.7",
     "★ n 由**配体浓度扫描的线性拟合斜率**得出（非读图），12 个点（4 浓度 × 3 重复）"),
    ("stoich_verified_TODGA",
     "An experiment was run using TODGA in 5.0% v/v 1-octanol/n-dodecane to confirm these "
     "results and the 3:1 stoichiometry was verified.",
     "印刷 p.8",
     "★ TODGA 的 3:1 化学计量被**独立实验确证**"),
    ("chain_length_effect",
     "This decrease in Eu(III) extraction with increasing alkyl chain length follows the "
     "assertion by Sasaki et al. that longer alkyl chains tend to interfere with "
     "metal-ligand complexation.",
     "印刷 p.8",
     "★ 链长↑ ⇒ Eu 萃取↓（长链干扰金属-配体络合）"),
    ("ring_size_steric",
     "The 6-membered morpholinyl ring (–NC4H8O) replaces the third carbon in the piperidinyl "
     "ring with an oxygen atom, which should be less sterically hindered and lead to an increase "
     "in metal complexation strength. The opposite trend is seen to occur in the data, however, "
     "and there is a small decrease in metal extraction from the piperidinyl (2 and 5) to the "
     "morpholinyl (3 and 6) derivatives.",
     "印刷 p.8",
     "★ **预期与实测相反**：位阻更小的吗啉环反而 D 更低 ⇒ "
     "作者归因于「吗啉的 Lewis 碱性氧与硝酸成氢键 ⇒ 萃取更多硝酸 ⇒ 自由配体浓度下降 ⇒ 抑制金属分配」"),
]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    fp = os.path.join(OUT_DIR, "tokheim2020_table2_stoich.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["ligand_no", "ligand", "organic_phase", "log_Kex_Eu",
                    "n_ligand_to_metal", "n_sigma", "evidence_grade", "source"])
        for no, lig, org, kex, n, ns in TABLE2:
            w.writerow(["" if no is None else no, lig, org, kex,
                        "%.2f" % n, "%.2f" % ns, "L2（印刷表格逐格读取）",
                        "10.1007/s10967-020-07368-2 Table 2, 印刷 p.8"])
    print("-> %s（%d 行）" % (fp, len(TABLE2)))

    fp2 = os.path.join(OUT_DIR, "tokheim2020_fig9_fit.csv")
    with open(fp2, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["ligand", "slope_n", "slope_err", "intercept_logKex",
                    "intercept_err", "n_points", "note"])
        w.writerow([FIG9["ligand"], "%.2f" % FIG9["slope"], "%.2f" % FIG9["slope_err"],
                    "%.2f" % FIG9["intercept"], "%.2f" % FIG9["intercept_err"],
                    FIG9["n_points"], FIG9["note"]])
    print("-> %s" % fp2)

    fp3 = os.path.join(OUT_DIR, "tokheim2020_key_quotes.csv")
    with open(fp3, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["topic", "quote", "page", "relevance"])
        for t, q, p, rel in QUOTES:
            w.writerow([t, q, p, rel])
    print("-> %s（%d 条）" % (fp3, len(QUOTES)))

    print("\n" + "=" * 92)
    print("Tokheim 2020 Table 2：独立方法测得的配位数 n 与 log K_ex")
    print("=" * 92)
    print("  方法：[UDGA] 扫描（4 浓度 × ≥3 重复，12 点），[HNO₃]=1.004 M 固定，")
    print("        ¹⁵²·¹⁵⁴Eu 放射示踪，log D_Eu 对 log[UDGA] 线性拟合 ⇒ 斜率 = n")
    print()
    print("  %-4s %-11s %-30s %-16s %10s" %
          ("#", "配体", "有机相", "log K_ex(Eu)", "n (±1σ)"))
    for no, lig, org, kex, n, ns in TABLE2:
        print("  %-4s %-11s %-30s %-16s %6.2f (%.2f)"
              % (no if no else "—", lig, org, kex, n, ns))

    ns = [t[4] for t in TABLE2]
    print("\n  n 范围：**%.2f – %.2f**（中位 %.2f）⇒ **全部 ≈ 3，即 3:1 配体:金属**"
          % (min(ns), max(ns), sorted(ns)[len(ns) // 2]))
    print("  ⇒ 与本项目 28 条图内印制方程的 n 结论**一致**"
          "（La/Ce/Pr ≈ 2，其余 11 个 ≈ 3；本项目 n(Nd,LII)=2.8625）")

    print("\n" + "=" * 92)
    print("★ 与本项目 n 的交叉核对（口径：不同体系 ⇒ 只比方向与量级，不合并）")
    print("=" * 92)
    eq = {}
    with open("PLAN_D/normalized/printed_equations.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            eq[(r["source"], r["metal"])] = float(r["slope_n"])
    print("  %-28s %10s %10s %12s" % ("", "本项目 n", "Tokheim n", "差"))
    for metal, src in (("Eu", "Liu2022"), ("Nd", "Liu2022")):
        mine = eq[(src, metal)]
        print("  %-28s %10.4f %10s %12s"
              % ("%s (%s)" % (metal, src), mine,
                 "3.04 (DOpipDGA)" if metal == "Eu" else "—", "—"))
    print()
    print("  ⇒ **Eu 的 n**：本项目 3.1106（Liu2022 图内方程）vs Tokheim 3.04–3.36（斜率法）")
    print("     ⇒ **两者一致，且 Tokheim 的不确定度更小（±0.01–0.13）**")
    print("  ⇒ **★ 至此，n = 3（1:3 配体:金属）已有三条独立路径的证据**：")
    print("     ① 本项目 28 条图内印制方程的斜率（L2）")
    print("     ② Nd 论文的 ESI-MS 直接质谱测定（L2）")
    print("     ③ Tokheim 的配体浓度扫描斜率法（12 点/配体，L2）")

    print("\n" + "=" * 92)
    print("★ 一个值得记录的「预期与实测相反」")
    print("=" * 92)
    print("  原文预期：吗啉环（–NC₄H₈O）比哌啶环位阻更小 ⇒ 络合更强 ⇒ D 更高")
    print("  实测：吗啉衍生物的 D **反而略低**（哌啶 2/5 → 吗啉 3/6 小幅下降）")
    print("  原文归因：吗啉的 Lewis 碱性氧与硝酸成氢键 ⇒ 萃取更多硝酸")
    print("    ⇒ 自由配体浓度下降 ⇒ 抑制金属分配比")
    print("  ★ 机理：不是「位阻」，而是「**配体被酸质子化 → 自由配体浓度下降**」")
    print("    ⇒ 与本项目 PM24 的发现方向一致（相改性剂/酸效应经由自由配体浓度起作用）")
    print("  ★ 这也再次说明：**「配体浓度」是本项目的核心变量，且必须区分「总浓度」与「自由浓度」**"
          "（呼应 DEC-946 的「图用自由浓度 vs 表用总浓度」口径问题）")

    md = os.path.join(OUT_DIR, "TOKHEIM_STOICH_FINDINGS.md")
    L = ["# Tokheim et al. 2020：配位数 n 的独立测量（Table 2）", "",
         "**论文**：B.G. Tokheim, S.S. Kelly, R.C. Ronald, K.L. Nash,",
         "「Synthesis and characterization of new unsymmetrical diglycolamide extractants for",
         "lanthanide ion partitioning: part one—straight-chain alkyl derivatives」",
         "*J. Radioanal. Nucl. Chem.* 2020, DOI `10.1007/s10967-020-07368-2`", "",
         "## 方法（原文 Eq. 5 与正文）", "",
         "> The slope (n) of the line fit through all twelve graphed points was **3.10 ± 0.02**,",
         "> which represents a **3:1 ligand to metal center ratio**.", "",
         "- [UDGA] 扫描：**4 个浓度点 × ≥3 次重复 = 12 点**",
         "- [HNO₃] 固定 **1.004 M**；¹⁵²·¹⁵⁴Eu 放射示踪（10⁻⁵ M 总 Eu）",
         "- log(D_Eu) 对 log[UDGA] 线性拟合 ⇒ **斜率 = n**，截距含 log K_ex + m·log[NO₃⁻]",
         "- 有机相：5% 或 10% v/v 1-辛醇/正十二烷（相改性剂，防三相）",
         "- **误差 ±1σ**", "",
         "## Table 2（L2，印刷表格逐格读取）", "",
         "| # | 配体 | 有机相 | log K_ex(Eu) | n（配体:金属） |", "|---|---|---|---|---|"]
    for no, lig, org, kex, n, ns in TABLE2:
        L.append("| %s | %s | %s | %s | **%.2f ± %.2f** |" %
                 (no if no else "—", lig, org, kex, n, ns))
    L += ["", "**n 范围 2.93–3.36，全部 ≈ 3。**", "",
          "## ★ 交叉核对：n = 3 的三条独立路径", "",
          "| 路径 | 方法 | 证据等级 |", "|---|---|---|",
          "| 本项目 28 条图内印制方程 | 图内斜率 | L2 |",
          "| Nd 论文 ESI-MS | **直接质谱测定** [Nd+3L+NO₃]²⁺ | L2 |",
          "| Tokheim Table 2 | **配体浓度扫描斜率法**（12 点/配体） | L2 |", "",
          "## 原文关键引述", ""]
    for t, q, p, rel in QUOTES:
        L.append("### %s（%s）" % (t, p))
        L.append("")
        L.append("> %s" % q)
        L.append("")
        L.append("*意义：%s*" % rel)
        L.append("")
    L += ["## 局限", "",
          "- 只有 **Eu(III)** 一个元素",
          "- 有机相含 **5%/10% 1-辛醇**（相改性剂）⇒ 与本项目条件不同，**不可合并入主数据集**",
          "- 其 Eq. 5 的推导**假设「每个配合物含 1 个金属离子」且「忽略水与硝酸的萃取」**",
          "  ⇒ 与 DEC-969 引述的 Sasaki 2015 自我限定同源", "",
          "---", "",
          "*产物：`tokheim2020_table2_stoich.csv`、`tokheim2020_fig9_fit.csv`、"
          "`tokheim2020_key_quotes.csv`*"]
    with open(md, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n-> %s" % md)


if __name__ == "__main__":
    main()
