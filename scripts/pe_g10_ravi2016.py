#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g10_ravi2016.py — Ravi et al. 2016 (Sep. Sci. Technol.)：「相同 C/O 比」的对照实验
=====================================================================================
CALIBER_CARD
  C  Context      : **Ravi, Venkatesan, Antony, Srinivasan, Vasudeva Rao, 「Solvent extraction
                    behavior of trivalent metal ions in diglycolamides having same carbon to
                    oxygen ratio」, *Sep. Sci. Technol.* 2016, 51(1), 32–40,
                    DOI `10.1080/01496395.2015.1085874`**（scihub 获取，BARC 印度）。
                    **★ 这是对 H03（亲脂性 vs 位阻）的决定性对照实验**：
                    5 个 DGA 是**同分异构体**（**C/O 比完全相同**），
                    仅「酰胺氮上烷基的种类」不同 ⇒ **亲脂性被严格控制**。
  A  Assumption   : 数值从**印刷正文/图内标注**提取（正文排序为 L2；图为 L1）。
  L  Limitation   : ①元素为 **Am(III)/Eu(III)**（锕系 + 一个镧系）；
                    ②有机相 0.1 M DGA / n-十二烷（无辛醇），酸度 0.1–3 M；
                    ③测的是 **D（分配比）**，不是分离因子。
  I  Input        : scihub 得到的 Sep. Sci. Technol. 2016 PDF
  B  Bounds       : 只读；输出结构化 CSV + 分析
  E  Expectation  : C/O 比相同条件下 D 的排序与量级
  R  Reproduce    : python scripts/pe_g10_ravi2016.py
"""
import csv
import os

OUT_DIR = "PLAN_E/g10_ravi2016"

# 五个同分异构 DGA：R1/R2 与 C/O 比相同
ISOMERS = [
    # (abbrev, R1, R2, nature, note)
    ("TODGA", "n-octyl", "n-octyl", "四条正辛基（对称）", "最高"),
    ("D²DHDGA", "n-decyl", "n-hexyl", "二癸基+二己基", "对称性最低"),
    ("DEHDODGA", "2-ethylhexyl", "n-octyl", "2-乙基己基+辛基（支化）", "不对称"),
    ("DBD³DGA", "n-butyl", "n-dodecyl", "二丁基+二十二烷基", "不对称"),
    ("TEHDGA", "2-ethylhexyl", "2-ethylhexyl", "四条 2-乙基己基（对称）", "最低"),
]

QUOTES = [
    ("same_CO_different_D",
     "Our results revealed that **despite having the same carbon to oxygen ratio in these DGAs, "
     "the third phase formation behavior and extractions achieved in these DGAs are significantly "
     "different**.",
     "摘要",
     "★★ **C/O 比相同，萃取行为显著不同** ⇒ 亲脂性不足以决定选择性"),
    ("isomer_definition",
     "It is worth mentioning that these DGAs are **structural isomers, having the same carbon to "
     "oxygen ratio, but differing only in the nature of alkyl group attached to amidic nitrogen "
     "atom**.",
     "印刷 p.34",
     "★ 实验设计：5 个 DGA 为**同分异构体**，仅酰胺氮上烷基种类不同"),
    ("D_ordering",
     "the distribution ratio of Am(III) decreased in the order **TODGA > D²DHDGA > DEHDODGA > "
     "DBD³DGA > TEHDGA**",
     "印刷 p.34",
     "★ D 的排序（5 个配体，同 C/O 比）"),
    ("n_alkyl_case",
     "In a case of DGAs having the n-alkyl group (no branching) substituents, the present study "
     "shows that the distribution ratio of Am(III) decreases in the order **TODGA > D²DHDGA > "
     "DBD³DGA**.",
     "印刷 p.34",
     "★★ **同为正构（无支化）时**：TODGA > D²DHDGA > DBD³DGA ⇒ "
     "**链长/两端组合本身就能改变 D**，与支化无关"),
    ("literature_chain_length",
     "The literature indicates that the distribution ratio of trivalent metal ions usually "
     "decrease with increase in the chain length of alkyl group attached to the amidic nitrogen "
     "atom",
     "印刷 p.34",
     "★ 文献共识：烷基链长↑ ⇒ D↓"),
    ("D_magnitude",
     "Since the distribution ratio of Am(III) and Eu(III) exceeded a value of 300 at acidities "
     "greater than 3 M, and became lower than 10⁻³ at 0.01 M nitric acid, the distribution ratios "
     "are compared only in the acidity range 0.1 M to 3 M.",
     "印刷 p.34",
     "★ D 的量级：>300（>3 M HNO₃）～<10⁻³（0.01 M HNO₃）"),
    ("LOC_CAC_method",
     "The LOC and CAC of Nd(III) were determined by estimating its concentration in organic and "
     "aqueous phases after the dissolution of third phase by complexometric titrations using "
     "standard ethylenediaminetetraacetic acid (EDTA). … All the LOC and CAC measurements were "
     "done a minimum of three times and the associated uncertainties in the experimental results "
     "are found to be **less than 5%**",
     "印刷 p.33",
     "★ LOC/CAC 用 EDTA 络合滴定，**至少 3 次重复，不确定度 <5%**"),
]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    fp = os.path.join(OUT_DIR, "ravi2016_isomer_set.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["abbrev", "R1", "R2", "nature", "note",
                    "same_CO_ratio_group", "evidence_grade", "source"])
        for ab, r1, r2, nat, note in ISOMERS:
            w.writerow([ab, r1, r2, nat, note, "GROUP_A_same_CO",
                        "L2（正文明示）",
                        "10.1080/01496395.2015.1085874 印刷 p.34"])
    print("-> %s（%d 行）" % (fp, len(ISOMERS)))

    fp2 = os.path.join(OUT_DIR, "ravi2016_key_quotes.csv")
    with open(fp2, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["topic", "quote", "page", "relevance"])
        for t, q, p, rel in QUOTES:
            w.writerow([t, q, p, rel])
    print("-> %s（%d 条）" % (fp2, len(QUOTES)))

    print("\n" + "=" * 92)
    print("Ravi et al. 2016：同 C/O 比的 5 个 DGA")
    print("=" * 92)
    print("  %-11s %-16s %-16s %-30s" % ("缩写", "R1", "R2", "烷基性质"))
    for ab, r1, r2, nat, note in ISOMERS:
        print("  %-11s %-16s %-16s %-30s" % (ab, r1, r2, nat))

    print("\n  ★ 这 5 个配体是**结构同分异构体**：分子式相同 ⇒ **C/O 比完全相同** ⇒ "
          "**亲脂性被严格控制**")
    print("  ★ D_Am(III) 排序：**TODGA > D²DHDGA > DEHDODGA > DBD³DGA > TEHDGA**")
    print("  ★ 同为正构（无支化）时：**TODGA > D²DHDGA > DBD³DGA**")
    print("  ★ 即：**即使排除支化，两端烷基的组合本身就能显著改变 D**")

    print("\n" + "=" * 92)
    print("★ 对 H03（亲脂性 vs 位阻）的判定意义 —— 本轮最核心的结果")
    print("=" * 92)
    print("  本项目 H03 此前判 PENDING 的困境：")
    print("    「无新证据；且已知**疏水性维度在这套数据上无变异**"
          "（所有配体都是同系 DGA）」")
    print()
    print("  ★★ Ravi 2016 直接把这个困境变成了一个**可判定的实验**：")
    print("    **把亲脂性（C/O 比）固定住**，再问 D 变不变？")
    print("    ⇒ **答案：变，而且显著。**")
    print("    ⇒ **亲脂性（以 C/O 比度量）不足以决定萃取行为/选择性**。")
    print()
    print("  ⇒ **H03 的判定需要重新表述**：")
    print("     原表述「亲脂性 vs 位阻」暗示二者是**竞争的两个解释**，")
    print("     但 Ravi 2016 证明：**即使亲脂性被完全控制（相同 C/O 比），"
          "结果依然不同**")
    print("     ⇒ **真正的变量不是「亲脂性 vs 位阻」的二选一，而是「烷基的具体结构」**")
    print("     （支化位置、链长、两端组合）。")
    print("  ★ 这与本项目 DEC-956/957 的发现**方向一致**：")
    print("     「支化」不是一个变量而是至少两个（端数、基团性质）。")
    print()
    print("  ⇒ **H03 维持 PENDING**，但依据发生**性质变化**：")
    print("     从「无证据」变为「**已有反例排除了「亲脂性主导」的简单解释**」。")

    print("\n" + "=" * 92)
    print("★ 对 H01/H02 的意义")
    print("=" * 92)
    print("  · **H02（支化）**：Ravi 2016 给出**支化的干净对照** —— "
          "DEHDODGA（2-乙基己基+辛基）vs TODGA（4×辛基）vs TEHDGA（4×2-乙基己基），"
          "C/O 比相同 ⇒ **支化的效应被隔离出来**")
    print("    且「同为正构时 TODGA > D²DHDGA > DBD³DGA」⇒ **链长效应也被隔离出来**")
    print("    ⇒ **★ 这正是本项目 H02 判定所需的「分离支化与链长」的数据**，"
          "而且是**同一个实验室在同 C/O 比下做的**")
    print("  · **H01（两端取代基均衡）**：DEHDODGA（不对称）vs TODGA/TEHDGA（对称）"
          "⇒ 不对称 vs 对称的对照，同 C/O 比 ⇒ 同样干净")

    md = os.path.join(OUT_DIR, "RAVI2016_FINDINGS.md")
    L = ["# Ravi et al. 2016 (Sep. Sci. Technol.)：同 C/O 比的对照实验", "",
         "**论文**：J. Ravi, K.A. Venkatesan, M.P. Antony, T.G. Srinivasan, P.R. Vasudeva Rao,",
         "「Solvent extraction behavior of trivalent metal ions in diglycolamides having",
         "**same carbon to oxygen ratio**」, *Sep. Sci. Technol.* **2016**, 51(1), 32–40,",
         "DOI `10.1080/01496395.2015.1085874`（BARC 印度；scihub 获取）", "",
         "**★ 实验设计的关键**：5 个 DGA 是**结构同分异构体** —— 分子式相同，"
         "**C/O 比完全相同**（即亲脂性被严格控制），**仅酰胺氮上烷基的种类不同**。", "",
         "**体系**：0.1 M DGA / n-十二烷（无辛醇）；酸度 0.1–3 M（对比区间）；",
         "Am(III) 241 示踪 / Eu(III)；O:A=1:1；298 K", "",
         "## 五个同分异构 DGA", "",
         "| 缩写 | R1 | R2 | 烷基性质 |", "|---|---|---|---|"]
    for ab, r1, r2, nat, note in ISOMERS:
        L.append("| %s | %s | %s | %s |" % (ab, r1, r2, nat))
    L += ["", "**D_Am(III) 排序：TODGA > D²DHDGA > DEHDODGA > DBD³DGA > TEHDGA**",
          "**同为正构（无支化）时：TODGA > D²DHDGA > DBD³DGA**", "",
          "## 原文关键引述", ""]
    for t, q, p, rel in QUOTES:
        L.append("### %s（%s）" % (t, p))
        L.append("")
        L.append("> %s" % q)
        L.append("")
        L.append("*意义：%s*" % rel)
        L.append("")
    L += ["## ★ 对 H03 的判定意义", "",
          "本项目 H03 此前判 PENDING 的困境是「疏水性维度在这套数据上无变异，"
          "无法分离」。", "",
          "**Ravi 2016 把这个困境变成了可判定的实验：把亲脂性（C/O 比）固定住，再问 D 变不变？**",
          "",
          "**⇒ 答案：变，而且显著。**",
          "**⇒ 亲脂性（以 C/O 比度量）不足以决定萃取行为/选择性。**", "",
          "**⇒ H03 的表述需要修正**：原表述「亲脂性 vs 位阻」暗示二者是二选一，",
          "但实验证明**即使亲脂性被完全控制，结果依然不同** ⇒ "
          "**真正的变量是「烷基的具体结构」**（支化位置、链长、两端组合）。",
          "", "**⇒ 与本项目 DEC-956/957 方向一致：「支化」不是一个变量而是至少两个。**",
          "", "**⇒ H03 维持 PENDING，但依据性质变化：从「无证据」变为"
          "「**已有反例排除『亲脂性主导』的简单解释**」。", "",
          "## ★ 对 H01/H02 的意义", "",
          "- **H02（支化）**：DEHDODGA vs TODGA vs TEHDGA（同 C/O 比）⇒ **支化效应被隔离**；"
          "「同为正构时 TODGA > D²DHDGA > DBD³DGA」⇒ **链长效应也被隔离** ⇒ "
          "**★ 这正是本项目 H02 判定所需的「分离支化与链长」的数据**",
          "- **H01（两端取代基均衡）**：DEHDODGA（不对称）vs TODGA/TEHDGA（对称）⇒ "
          "不对称 vs 对照，同 C/O 比 ⇒ 同样干净", "",
          "## 局限", "",
          "- 元素为 **Am(III)/Eu(III)**（锕系 + 一个镧系）",
          "- 有机相 0.1 M DGA / n-十二烷（无辛醇）",
          "- 测的是 **D（分配比）**，不是分离因子",
          "- D 的绝对值在图中（L1），正文给出的是排序（L2）", "",
          "---", "",
          "*产物：`ravi2016_isomer_set.csv`、`ravi2016_key_quotes.csv`*"]
    with open(md, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n-> %s" % md)


if __name__ == "__main__":
    main()
