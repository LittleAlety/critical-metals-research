#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1147.py — 记录逐元素 n、两路线互校、焓熵补偿（DEC-1147~1149）+ 台账
============================================================
CALIBER_CARD
  C  Context      : d1ra07020g 的两个新数据块（逐元素 n、Table 2 热力学）已提取，
                    前者加强 H08，后者给出交叉的第二条路线互校。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账
  R  Reproduce    : python scripts/_append_dec1147.py
"""
import re

DECS = [
    ("DEC-1147",
     "【★★★★★★ ★★★ ★★ H08 获得**逐元素**的物种证据："
     "**同一配体、同一介质、同一酸度、同一浓度，仅因金属不同，化学计量从 1:2 变到 1:3**】 "
     "**★ 原文（逐字，d1ra07020g 2022）**：「It can be seen that the slopes of **La, Ce, and "
     "Pr are all around 2**, indicating that the stoichiometric ratios of the extracted "
     "species are **1 : 2**. As for **other lanthanides, the slopes are around 3**; it is "
     "demonstrated that **1 : 3** of M:Lᴵᴵ complexes exist in the organic phase.」"
     "**★ ⇒ 在【同一配体（Lᴵᴵ）、同一介质（3 M HNO₃/40-60 辛醇-煤油）、同一 [L]=0.024 M】下，"
     "仅因金属不同，Lᴵᴵ 的化学计量在 La/Ce/Pr（1:2）与其余 11 个元素（1:3）之间改变** "
     "⇒ **这是 H08「物种分布随条件改变」的逐元素直接证据。**"
     "**★ 与前几轮的证据合起来，n 的依赖维度现已完整**："
     "**① 酸度：几乎不变**（本项目 28 条印刷方程）；"
     "**② 稀释剂：n 2.43 → 3.70（1.52×）**（Kajan 2021，DEC-1115）；"
     "**③ ★ 金属（逐元素）：1:2 → 1:3**（本文明述）；"
     "**④ 配体结构：小（+0.069）**（Kajan / 本项目）。"
     "**★ 但 H08 的 WEAK 等级不变** —— 「不聚集」前提仍未被直接检验（DEC-1117 已记录"
     "「n 非结构常数」，本轮再补「n 逐元素改变」）。"
     "**★ 限定（必须写清）**：**「1:2 for La/Ce/Pr」只对 Lᴵᴵ 明说**；"
     "**DMDODGA（Lᴵ）侧只说「2–3 stoichiometry for different lanthanides has also been "
     "obtained」并注明引自 ref 16** ⇒ **Lᴵ 侧的逐元素 n 是转引，不是本文新测。**",
     "PLAN_E/g129_d1ra07020g/N_AND_THERMO.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1148",
     "【★★★★★★ ★★★ ★★ **交叉位置的两条路线互校**：D 路线与 ΔG 路线给出几乎相同的 Z_cross —— "
     "**58.533 vs 58.449（差 0.084 个 Z 单位）**】 "
     "**★ 路线一（D 值）**：`log(D_Lᴵ/D_Lᴵᴵ)` 对 Z 线性插值求零点 —— "
     "Ce（Z=58）为 −0.187、Pr（Z=59）为 +0.164 ⇒ **Z_cross = 58.533**；"
     "**路线二（ΔG）**：`ΔG(Lᴵ) − ΔG(Lᴵᴵ)` 对 Z 插值求零点 —— "
     "Ce 为 **+2.33 kJ/mol**（Lᴵᴵ 更强）、Pr 为 **−2.86 kJ/mol**（Lᴵ 更强）"
     "⇒ **Z_cross = 58.449**。"
     "**★ ⇒ 两条路线的差值仅 0.084 个 Z 单位**（都落在 Ce=58 与 Pr=59 之间，且都接近中点）"
     "⇒ **交叉位置被两种不同的数据处理方式共同确定。**"
     "**★ 但必须写清这不是「独立验证」**：**ΔG 由 D 的【温度序列】经 van't Hoff 换算，"
     "与单温度 D 值【共享同一批测量】** ⇒ "
     "**一致性只证明该文数据内部自洽，不证明交叉是真的。**"
     "**★ ⇒ 若要真正独立，需另一实验室在同一介质下重测该对配体** "
     "（这与 DEC-1138 的「同物被当成两对」、DEC-1103 的「独立单位」纪律同族："
     "**「换一种算法」不等于「换一批数据」**）。",
     "PLAN_E/g129_d1ra07020g/CROSS_TWO_ROUTES.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1149",
     "【★★★★★★ ★ DEC-1119 的**新纪律在真实数据上首次触发**："
     "d1ra07020g 的 Table 2 显示 **ΔH–ΔS 的 Pearson r = +0.966（n=14）⇒ 强补偿**】 "
     "**★ 数据（Table 2，Lᴵᴵ）**：**ΔH 从 −22.82（La）单调变到 −61.22（Tm），跨度 38.40 kJ/mol**；"
     "**ΔS 从 −30.38（La）变到 −127.76（Tm），跨度 97.38 J/mol·K**；"
     "**而 ΔG 只从 −13.77 变到 −24.09（跨度 10.32 kJ/mol）。**"
     "**★ ΔH–ΔS 的 Pearson r = +0.966（n=14）** ⇒ **强焓熵补偿。**"
     "**★ ⇒ 按 DEC-1119 的新纪律：ΔH 与 ΔS 的单独解读【不可靠】，只能用 ΔG 讨论驱动力。** "
     "**若不查补偿而直接报「从 La 到 Tm 萃取焓变放热增加 38.4 kJ/mol」，"
     "会被误读为「驱动力大幅增强」—— 而真实驱动力（ΔG）只增加 10.3 kJ/mol。**"
     "**★ ⇒ 本轮是 DEC-1119 那条纪律【第一次在真实数据上触发】** "
     "（上一次是 Kajan 2021 的 r=+0.997，那条纪律正是从那里提炼的）。"
     "**★ 且这条与统一结论对齐**：**焓熵补偿是「同一性质在两条通路上的重分配」，"
     "正是「维度间交互」在热力学层的形式**。",
     "PLAN_E/g129_d1ra07020g/CROSS_TWO_ROUTES.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C622",
     "★★★ **H08 的逐元素物种证据**：d1ra07020g 明述「slopes of **La, Ce, and Pr are all "
     "around 2 ⇒ 1:2**；**other lanthanides around 3 ⇒ 1:3**」⇒ "
     "**同一配体/介质/酸度/浓度，仅因金属不同，化学计量从 1:2 变 1:3** ⇒ "
     "H08「物种分布随条件改变」获逐元素直接证据；**n 的依赖维度现已完整**"
     "（酸度≈不变 / 稀释剂 1.52× / **金属 1:2↔1:3** / 结构 +0.069）；"
     "**★ 限定：该结论只对 Lᴵᴵ 明说，Lᴵ 侧为引自 ref 16 的转引**",
     "OBSERVED（原文逐字）+ DERIVED（维度汇总）",
     "PLAN_E/g129_d1ra07020g/N_AND_THERMO.md; DEC-1147",
     "★★ H08 等级不变（不聚集前提仍未直接检验）"),
    ("C623",
     "★★★ **交叉位置两条路线互校**：**D 路线 Z_cross = 58.533**、"
     "**ΔG 路线 Z_cross = 58.449** ⇒ **差 0.084 个 Z 单位**（都在 Ce 与 Pr 之间近中点）⇒ "
     "交叉被两种数据处理方式共同确定；"
     "**★ 但不是独立验证** —— ΔG 由 D 的温度序列（van't Hoff）换算，**共享同一批测量** ⇒ "
     "**「换算法」≠「换数据」**",
     "DERIVED（两路线插值 + 差比较）",
     "PLAN_E/g129_d1ra07020g/CROSS_TWO_ROUTES.md; DEC-1148",
     "★★ 与 DEC-1103/1138 的独立性纪律同族"),
    ("C624",
     "★ **DEC-1119 的纪律首次在真实数据上触发**：d1ra07020g Table 2 —— "
     "ΔH 跨度 **38.40 kJ/mol**、ΔS 跨度 **97.38 J/mol·K**，而 ΔG 只跨 **10.32 kJ/mol**；"
     "**Pearson r = +0.966（n=14）⇒ 强补偿 ⇒ 只能用 ΔG**；"
     "**若不查补偿直接报「焓变增加 38.4 kJ/mol」会被误读为驱动力大增（实为 10.3）**",
     "DERIVED（现算跨度 + Pearson r）",
     "PLAN_E/g129_d1ra07020g/CROSS_TWO_ROUTES.md; DEC-1149",
     "★★ 焓熵补偿 = 「同一性质在两条通路上的重分配」，与统一结论对齐"),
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