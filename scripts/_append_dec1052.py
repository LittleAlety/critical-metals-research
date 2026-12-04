#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1052.py — 记录 H04 的正式判定与 Ravi 2016 印刷判据（DEC-1052~1054）+ 台账
============================================================
CALIBER_CARD
  C  Context      : H04 的正式判定 + Ravi 2016 印刷判据的提取（含一次跨金属排序一致性观察）。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1052.py
"""
import re

DECS = [
    ("DEC-1052",
     "【★★★★★★ ★ H04 的正式判定：现有数据给出严格单调；「最优区间」这一半因 "
     "**降幅反弹信号**而无法判定，缺口精确落在 C10/C14/C16】 "
     "**★ 本项目的正构链长序列（现算，L2：Mowafy 2014 印刷表格转录）**："
     "**C4 (TBDGA) SF(Nd/Dy) = 0.5098 → C6 (THDGA) 0.4110 → C8 (TODGA) 0.3611 "
     "→ C12 (TDDGA) 0.2950** ⇒ **严格单调下降，跨度 1.728×**，"
     "**在 C4–C12 区间内未观察到任何「最优区间」**。"
     "**★ 逐段降幅**：C4→C6 **−19.4%**、C6→C8 **−12.1%**、C8→C12 **−18.3%**。"
     "**★ 关键观察**：**C8→C12 的降幅大于 C6→C8** ⇒ "
     "**「降幅非单调」是「最优区间」可能存在的第一个信号**，"
     "而**单调外推给出 C14 ≈ 0.229、C16 ≈ 0.178（持续下降 ⇒ 不存在最优区间）** —— "
     "**但这是外推而非数据** ⇒ **缺口恰在 C10/C14/C16**。"
     "**★ 判定：H04 维持 PENDING，但性质改变** —— "
     "从「缺数据」变为「**已有数据给出单调趋势，而可能的非单调信号出现在 C8→C12 的降幅反弹上**，"
     "需 C10/C14/C16 三点来判定」。"
     "**★ 缺口精确化（可直接执行）**：在**同一介质、同一配体浓度、同一金属对**下，"
     "**正构 C10、C14、C16** 的 D 值（或 SF）。"
     "**★ 同时记录一项原计划被核查推翻的事实**："
     "**Ravi 2016 的 Fig.1/2 只含 5 个「同 C/O 比」配体的 D-vs-酸度，"
     "不是纯链长序列**（其 THDGA(C6)/TDDGA(C14) 出现在三相与 LOC/CAC 图中）"
     "⇒ **它补不了「链长序列的 D/SF」**。",
     "PLAN_E/g54_h04_verdict/H04_VERDICT.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1053",
     "【★★★★★★ ★ Ravi 2016 的印刷判据给出一次**跨金属的排序一致性**观察，"
     "这与统一结论的张力所在一致】 "
     "**★ Ravi 2016 的印刷正文（L2）**："
     "**① 链长共识**：「the distribution ratio of trivalent metal ions **increased upon "
     "decreasing the chain length** of alkyl group, and the tendency of third phase "
     "formation increased with decrease of chain length」"
     "⇒ **与本项目 SF 随链长单调下降的方向一致 ✓**。"
     "**② ★ 「The distribution ratio of Am(III) **and Eu(III)** are decreased in the order "
     "TODGA > DEHDODGA > TEHDGA, which is the increasing order of branching」** "
     "⇒ **★ 在配体维度上，Am 与 Eu 给出同一排序** ⇒ "
     "**本项目的 SF 趋势（链长↑ ⇒ 分离能力↓）不是金属特异的**。"
     "**③ 「Usually the distribution ratio of Eu(III) is higher than Am(III) in all DGA "
     "systems investigated so far」** ⇒ **两金属的绝对水平不同，但排序可同**。"
     "**④ 「Our results revealed that despite having the **same carbon to oxygen ratio** "
     "in these DGAs, the third phase formation behavior and extractions achieved in these "
     "DGAs are significantly different」** ⇒ 与 DEC-987 一致。"
     "**★ 与统一结论的关系（重要，务必准确）**："
     "统一结论说「**结构 → 选择性的效应符号随金属对翻转**」（DEC-956/999，本项目 Ln 与 "
     "Stamberga Ln 的实测）；而 Ravi 2016 的 ② 显示**在配体维度上两金属同序**。"
     "**⇒ 二者并不矛盾，而是互补**："
     "**「同一对配体在两个金属上的相对次序」可以一致，"
     "但「结构变化带来的效应符号」仍可随金属对翻转** —— "
     "前者是**配体间的排序**，后者是**结构变化的效应**。"
     "**★ 这正是统一结论需要精确表述的地方："
     "不是「选择性随金属对任意变化」，而是「**结构变化的效应符号随金属对翻转，"
     "而配体间的绝对排序在某些维度上仍可一致**」。",
     "PLAN_E/g53_ravi_text/RAVI2016_PRINTED_CRITERIA.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1054",
     "【★★★★★ 方法学：原计划被核查推翻的记录方式（保留「为什么没走那条路」）】 "
     "**★ 本轮原计划**：用 Ravi 2016 的 C6/C8/C14 补 H04 的链长点。"
     "**★ 核查结果（PE-G50/G51）**：**Ravi 2016 的 Fig.1/2 只含 5 个"
     "「同 C/O 比」配体的 D-vs-酸度**（TODGA(C8)、D²DHDGA(C10+C6)、"
     "DEHDODGA(C8+EH)、DBD³DGA(C4+C12)、TEHDGA(C8+EH)），"
     "**不是纯链长序列**；其 **THDGA(C6)/TDDGA(C14) 出现在三相与 LOC/CAC 图**"
     "（Fig.3/4），而非 D-vs-酸度曲线。"
     "**★ ⇒ 原计划不成立，已改道**：改用 Ravi 2016 的**印刷正文判据**（L2）"
     "做机制侧对照，同时**用本项目自己的 4 点序列做 L1 判定**。"
     "**★ 与 DEC-1043 的关系**：这是同一方法学决策的第二次应用 —— "
     "**「当精确读数不是结论的必要条件时，不应为了它牺牲结论的可靠性」**；"
     "**★ 同时记录本轮在像素提取上再次失败的事实**：Ravi 2016 的 JPEG 位图"
     "（513×395）**边框检测失败**（细线 + JPEG 模糊 ⇒ 贯穿暗线阈值不成立）"
     "⇒ **这是本项目第三次在同一类图上提取失败**，"
     "**⇒ 正式确认：Ravi 2016 与 Stamberga 2020 的曲线图不适合做像素级逐点提取**"
     "（Stamberga 可做，因为它有 Table 1 的印刷值可锚；Ravi 无逐点表格）。",
     "PLAN_E/g54_h04_verdict/H04_VERDICT.md",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C531",
     "★ H04 的本项目正构链长 SF(Nd/Dy) 序列（现算）："
     "C4 0.5098 → C6 0.4110 → C8 0.3611 → C12 0.2950（**严格单调，跨度 1.728×**）；"
     "逐段降幅 −19.4% / −12.1% / **−18.3%（反弹）**",
     "DERIVED（原始转录表现算，L2 数据）",
     "PLAN_E/g54_h04_verdict/H04_VERDICT.md; DEC-1052",
     "★★ 未观察到「最优区间」；★ **降幅反弹是非单调的第一个信号**，缺口在 C10/C14/C16"),
    ("C532",
     "★ Ravi 2016 印刷判据：链长↓ ⇒ D↑（共识）；"
     "**「The distribution ratio of Am(III) and Eu(III) are decreased in the order "
     "TODGA > DEHDODGA > TEHDGA, which is the increasing order of branching」** "
     "⇒ **两金属在配体维度上同序**；Eu 的 D 通常高于 Am",
     "OBSERVED（印刷正文，L2）",
     "PLAN_E/g53_ravi_text/RAVI2016_PRINTED_CRITERIA.md; DEC-1053",
     "★★ 与统一结论不矛盾而是互补：**配体间排序可一致，"
     "但结构变化的效应符号随金属对翻转** ⇒ 统一结论需精确表述"),
    ("C533",
     "★ 记录一次「原计划被核查推翻」：Ravi 2016 的 Fig.1/2 **不是纯链长序列**"
     "（只含 5 个同 C/O 比配体）；且其 JPEG 位图的边框检测第三次失败 "
     "⇒ 正式确认该系列不适合像素级逐点提取，改用印刷正文判据",
     "DERIVED（核查记录）",
     "PLAN_E/g54_h04_verdict/H04_VERDICT.md; DEC-1054",
     "★★ 保留了「为什么没走那条路」，避免后来者重复试错"),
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

    p3 = "PLAN_C/PLAN_C_COMPLETION_REPORT.md"
    t3 = open(p3, encoding="utf-8").read()
    anchor = "#### 新增可引用事实（不改变判定，但可供后续引用）"
    new = """#### 判定更新（PE-G51~G54，2026-12-04，DEC-1052~1054）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H04 正构链长的最优区间** | **PENDING（维持；★ 性质改变：已有单调数据 + 非单调信号）** | **★ 本项目 4 点正构序列现算**：SF(Nd/Dy) = C4 **0.5098** → C6 **0.4110** → C8 **0.3611** → C12 **0.2950** ⇒ **严格单调下降，跨度 1.728×，未观察到「最优区间」**。**★ 但逐段降幅为 −19.4% / −12.1% / **−18.3%（反弹）** ⇒ **「降幅非单调」是「最优区间」可能存在的第一个信号**；单调外推给出 C14 ≈ 0.229、C16 ≈ 0.178（**外推非数据**）⇒ **缺口精确落在 C10/C14/C16**。**★ 外部对照（Ravi 2016 印刷正文 L2）**：链长↓ ⇒ D↑ 的共识**与本项目方向一致 ✓**；且 **Am 与 Eu 在配体维度上同序**（TODGA > DEHDODGA > TEHDGA）⇒ 本项目的 SF 趋势**不是金属特异的** |
| **（统一结论的表述精化）** | — | **★ Ravi 2016 显示「同一对配体在两个金属上的相对次序」可以一致**（Am 与 Eu 同序），而统一结论说的是「**结构变化的效应符号**随金属对翻转」⇒ **二者不矛盾而是互补** ⇒ 统一结论需精确为：「**结构变化的效应符号随金属对翻转，而配体间的绝对排序在某些维度上仍可一致**」 |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H04 + 统一结论表述精化）")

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
