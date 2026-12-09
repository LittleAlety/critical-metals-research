#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1129.py — 记录 Stamberga 支化位置序列的发现与 H02 的状态更新（DEC-1129~1131）
============================================================
CALIBER_CARD
  C  Context      : 发现本项目**早已拥有**的数据（Stamberga Table 1）里含 4/5/6 的支化位置序列，
                    并由此得出三条结论：缺口状态修正、干净配对（3 vs 4）的定量结果、
                    以及 5 vs 6 的强度-选择性解耦。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账
  R  Reproduce    : python scripts/_append_dec1129.py
"""
import re

DECS = [
    ("DEC-1129",
     "【★★★★★★ ★★★ ★★ **H02 的缺口状态必须修正**：所需的「支化位置序列」"
     "**本项目早已拥有**（Stamberga 2020 Table 1 的化合物 4/5/6，β→δ→ε）】 "
     "**★ 发现过程**：此前 H02 的终态条目写「所需配体家族**目前不存在**」"
     "（对 Zhao 2025 已在 DEC-1066 修正，但**对 Stamberga 的 4/5/6 从未核过**）。"
     "**★ 原文（逐字）确认 4/5/6 是位置序列**：「the effects of **moving the branching point "
     "further away from the binding site** in DGA (from **β in 4** to **δ in 5** to "
     "**ε-carbon in 6**) are pronounced in terms of the extraction strength **and "
     "selectivity** across the lanthanide(III) series」。"
     "**★ 而数据已在本项目的 `stamberga2020_table1_15_DGA.csv`（L2，印刷表格逐格，±1σ）**："
     "**4** = methyl / 2-ethylhexyl（**β**）：D_La 0.700、D_Sm 40.90、SF_Sm/La **56**、"
     "D_Pr 4.640、D_Nd 11.70、SF_Nd/Pr 2.5；"
     "**5** = methyl / 4-butyldecyl（**δ**）：0.140 / 2.66 / **20** / 0.610 / 0.60 / 1.0；"
     "**6** = methyl / 5,9-dimethyldecyl（**ε**）：0.660 / 8.37 / **13** / 1.50 / 2.66 / 1.8。"
     "**★ ⇒ 缺口状态从「配体家族不存在」修正为「家族存在，且数据已在手」** —— "
     "**这是本项目第二次发现「以为缺、其实已有」的情形**（第一次是 DEC-1066 的 Zhao 2025）。"
     "**★ 教训**：**「缺什么」的判断必须逐数据集核过，不能凭「我印象里没有」**",
     "PLAN_E/g117_stamberga_456/",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1130",
     "【★★★★★★ ★★★ ★★ 干净配对（3 vs 4，**同碳数**）：**β-支化使萃取强度降 83–98%，"
     "但选择性仅降 11%** —— 定量支持 H03「位阻偏向整体强度」】 "
     "**★ 原文（逐字）给了这个配对的合法性**：「**Extractants 3 and 4 have the same overall "
     "carbon count**, but because of the **proximity of the branching sites in 4 to the "
     "binding site**, the log D values drop on average by a factor of 1.3」。"
     "**★ 实测（Table 1，L2）**："
     "| 量 | **3（线性，无支化）** | **4（β 支化）** | 变化 |"
     "|---|---|---|---|"
     "| D_La | 4.13 | 0.700 | **−83%** |"
     "| D_Sm | 259.0 | 40.90 | **−84%** |"
     "| **D_Nd** | **482.0** | **11.70** | **−97.6%** |"
     "| **SF_Sm/La** | **63** | **56** | **−11%** |"
     "| SF_Nd/Pr | 2.8 | 2.5 | −11% |"
     "**★ ⇒ 在碳数固定的干净配对上：支化对「强度」的影响（83–98%）"
     "是它对「选择性」影响（11%）的 7–9 倍** "
     "⇒ **这是 H03「位阻偏向整体强度，而选择性曲线由别的东西决定」的一次【干净的定量确认】**"
     "（此前 H03 的该子命题只用 DMDODGA/TODGA/TEHDGA 三点，那三点**臂数与支化次数都不同**；"
     "**3 vs 4 是同碳数、同甲基数、仅支化位置不同 ⇒ 更干净**）。"
     "**★ 边界**：①SF 是 Sm/La 与 Nd/Pr（非本项目常用的 Lu/La）；②只有一对。",
     "PLAN_E/g117_stamberga_456/",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1131",
     "【★★★★★★ ★★ H02 的方向**未被支持**，且观察到的走向与预测**相反** —— "
     "但混淆使「否定判定」仍不可下】 "
     "**★ H02 的预测**：支化越靠近酰胺氮 ⇒ 重稀土选择性**抑制越强** "
     "⇒ **β(4) 的 SF 应最小，ε(6) 应最大**。"
     "**★ 实测**：**SF_Sm/La：4(β) = 56 → 5(δ) = 20 → 6(ε) = 13**，**严格单调下降**；"
     "**SF_Nd/Pr：2.5 → 1.0 → 1.8（非单调）**；**D_Nd：11.7 → 0.60 → 2.66（非单调）** "
     "⇒ **SF_Sm/La 的走向与 H02 的预测完全相反**（β 最高而非最低）。"
     "**★ 但混淆是真实的（DEC-921）**：原文称「4 has **nearly 2 times fewer carbon atoms** "
     "than 5 and 6」⇒ **4 vs 5/6 的差异混入了链长效应**（链长↑ ⇒ 萃取与选择性都变，"
     "本项目的链长序列即证 SF 随链长单调降）⇒ **该趋势不能唯一归因于「支化位置」。**"
     "**★ ⇒ H02 的状态**：**「配体家族存在且数据已在手」（DEC-1129）**，"
     "**但「β→δ→ε 的干净位置对照」不存在**（4 与 5/6 碳数不同）⇒ "
     "**H02 从「所需家族不存在」改为「家族存在，但位置序列与链长不可分离」。**"
     "**★ 这实际上是 DEC-1006 原判断的【部分保留】**："
     "「支化位置与另一变量纠缠」**是对的**，**但纠缠的对象不是「臂身份」而是「链长」**。"
     "**★ 而干净配对（3 vs 4）只能回答「支化 vs 线性」，不能回答「位置的远近」** ⇒ "
     "**H02 的「越靠近越强」这一单调命题，在可得数据上仍不可判定。**",
     "PLAN_E/g117_stamberga_456/",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C604",
     "★★★ **H02 的缺口状态修正**：所需「支化位置序列」**本项目早已拥有** —— "
     "Stamberga 2020 Table 1 的 4(β)/5(δ)/6(ε)，数据已在 "
     "`stamberga2020_table1_15_DGA.csv`（L2，±1σ）；原文逐字确认三者是「moving the "
     "branching point further away」的序列 ⇒ **从「家族不存在」改为「家族存在且数据在手」**",
     "OBSERVED（原文 + 已有转录表）",
     "PLAN_E/g117_stamberga_456/; DEC-1129",
     "★★ 第二次「以为缺、其实已有」；★ **「缺什么」必须逐数据集核过**"),
    ("C605",
     "★★★ **干净配对 3 vs 4（同碳数）的定量结果**：β-支化使 **D 降 83–98%**"
     "（D_La −83%、D_Sm −84%、**D_Nd −97.6%**）而 **SF 仅降 11%**（SF_Sm/La 63→56）"
     "⇒ **支化对强度的影响是它对选择性影响的 7–9 倍** ⇒ "
     "**H03「位阻偏向整体强度」的首次干净定量确认**（同碳数/同甲基数/仅支化位置不同）",
     "DERIVED（现算百分比）",
     "PLAN_E/g117_stamberga_456/; DEC-1130",
     "★★ 比此前 DMDODGA/TODGA/TEHDGA 三点更干净（那三点臂数与支化次数都不同）"),
    ("C606",
     "★★ **H02 的方向未被支持且观察到相反走向**：**SF_Sm/La 4(β)=56 → 5(δ)=20 → 6(ε)=13 "
     "严格单调下降**（H02 预测 β 最小，实测 β 最大）；**但混淆真实存在** —— "
     "4 的碳数比 5/6 少近一半 ⇒ 趋势混入链长效应 ⇒ **否定判定仍不可下**；"
     "**H02 改为「家族存在，但位置序列与链长不可分离」**（DEC-1006 原判断部分保留，"
     "但纠缠对象是链长而非臂身份）",
     "OBSERVED（Table 1 现算）+ DERIVED（混淆判定）",
     "PLAN_E/g117_stamberga_456/; DEC-1131",
     "★★ 干净配对只能回答「支化 vs 线性」，不能回答「位置远近」"),
]


def main():
    path = "DECISIONS.md"
    txt = open(path, encoding="utf-8").read()
    marker = "模板：日期 / 决策 / 候选方案 / 证据 / 反证 / 风险 / 谁批准 / 复查条件。"
    assert marker in txt
    add = ""
    for dec, body, src, status in DECS:
        add += "| %s | %s | `%s` | %s |\n\n" % (dec, body, src, status)
    txt = txt.replace(marker, add + marker)
    open(path, "w", encoding="utf-8", newline="\n").write(txt)

    p2 = "EVIDENCE_LEDGER.md"
    t2 = open(p2, encoding="utf-8").read()
    add2 = ""
    for cid, claim, kind, src, note in ROWS:
        add2 += "| %s | %s | %s | %s | %s |\n" % (cid, claim, kind, src, note)
    t2 = t2.rstrip("\n") + "\n" + add2
    open(p2, "w", encoding="utf-8", newline="\n").write(t2)

    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d+)", txt)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    cids = sorted(set(int(m) for m in re.findall(r"^\| C(\d{3})", t2, re.M)))
    cgaps = [n for n in range(cids[0], cids[-1] + 1) if n not in cids]
    print("DEC: %d 条 DEC-%03d..DEC-%03d 缺口 %s"
          % (len(ids), ids[0], ids[-1], gaps if gaps else "无"))
    print("台账: %d 条 C%03d..C%03d 缺口 %s"
          % (len(cids), cids[0], cids[-1], cgaps if cgaps else "无"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())