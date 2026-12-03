#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1003.py — 记录「四次独立观察」的统一结论（DEC-1003/1004）+ 台账 C481-C483
============================================================
CALIBER_CARD
  C  Context      : 把四次独立观察整合为一条明确的否证式结论，并写清其成立条件与边界。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 三条台账 + 判定表更新 + 汇总报告新增核心结论节
  R  Reproduce    : python scripts/_append_dec1003.py
"""
import re

DECS = [
    ("DEC-1003",
     "【★★★★★★ 四次独立观察复现完成 ⇒ 确立统一结论：「结构/条件 → 选择性」不是函数关系】 "
     "**`scripts/pe_g15_consolidate.py` 用原始数据把四次观察全部现算复现**（不是凭印象叙述）："
     "**① 符号随金属对翻转**（Mowafy 2014，本脚本 6 对：正 3 / 负 3；"
     "DEC-956 另一集合为正 2 / 负 3 / 近零 1 ⇒ **两个独立金属对集合都成立**，本身即稳健性旁证）；"
     "**② 配体排序随配体浓度反转**（Ravi 2012：0.1 M 时 D³DODGA<D²DODGA<DHDODGA，"
     "**0.03 M 时 D³DODGA<DHDODGA<D²DODGA**）；"
     "**③ 同一配体对在不同金属对上方向相反**（Stamberga 2020 的 **SF_Sm/La：TODGA 90 > DMDODGA 63**，"
     "而本项目 **SF_Lu/La：LI(DMDODGA) 4825.57 远高于 LII 509.37**）；"
     "**④ 交叉位置由具体配体对决定**（异构体对 9 vs 10 在 La→Sm **全程不交叉**；"
     "**非**异构体对 TODGA(1) vs 9 反而在 **Ce–Pr 交叉**）。"
     "**★ 统一结论**：**在 DGA 溶剂萃取体系中，「配体结构 → 镧系选择性」不是一个函数关系**；"
     "选择性是**多维依赖**的（**金属对 × 配体浓度 × 介质 × 链长 × 支化位置 × 稀释剂**），"
     "且**这些维度之间存在交互作用**（改变一个维度会改变另一维度上的排序）。",
     "PLAN_E/g15_consolidation/FOUR_OBSERVATIONS_CONSOLIDATED.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1004",
     "【★★★★★★ 统一结论的边界必须同时写清（防止被过度引用）】 "
     "**该结论不意味着**："
     "**① 「结构对选择性无影响」** —— 结构效应确实存在且很大"
     "（LI vs LII 的 Lu/La 差 **9.47×**；结构异构体 3 vs 9 的 D_Sm 差 **>12×**）；"
     "**② 「选择性无法预测」** —— 在**固定条件**下选择性仍可被精确测量与建模"
     "（本项目的 28 条方程即在固定条件下给出）；"
     "**③ 「所有排序都会翻转」** —— 四次观察都是**特定维度**上的翻转，"
     "在固定维度上排序仍然稳定；"
     "**④ 「四个观察可以合并成一个定量关系」** —— 它们来自**不同文献、不同介质、不同元素对**，"
     "**只能作为定性结论的多个独立支撑，不能相互换算**。"
     "**★ 与本项目既有结论的相容性**："
     "本项目「**物种（内球配位）非充分原因**（配位数只解释选择性的 31%）」"
     "**与该统一结论完全相容**，并可被推广为「**任何单一结构维度都不足以解释选择性**」；"
     "本项目 PM24 的「**相改性剂使 Lu/La 变 8× 且内球配位不变**」"
     "**正是「多维依赖」的一个实例**（条件维度强烈改变选择性，结构维度不变）。"
     "**★ 对 17 个假说的影响**：H02/H03/H04 的降级理由从「测不出」变为「**多维依赖，需逐维隔离**」；"
     "H08/H12 的「n」本身是多维变量；H16 表述已修正；"
     "**H01 的结论必须限定到具体金属对**（本项目已限定为 Lu/La）。",
     "PLAN_E/g15_consolidation/FOUR_OBSERVATIONS_CONSOLIDATED.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C481",
     "★ 四次独立观察全部现算复现：①符号随金属对翻转（Mowafy 2014，正3/负3）"
     "②配体排序随配体浓度反转（Ravi 2012）③同一配体对在不同金属对方向相反"
     "（Stamberga SF_Sm/La TODGA90>DMDODGA63 vs 本项目 SF_Lu/La DMDODGA远高）"
     "④交叉位置由配体对决定（异构体对9vs10不交叉；非异构体对1vs9在Ce–Pr交叉）",
     "DERIVED（原始数据现算复现）",
     "PLAN_E/g15_consolidation/FOUR_OBSERVATIONS_CONSOLIDATED.md; DEC-1003",
     "★ 统一结论：「结构/条件 → 选择性」不是函数关系，而是多维依赖且维度间有交互"),
    ("C482",
     "★ 观察 4 的附带发现：Stamberga 的 TODGA(1) vs 配体 9 的交叉点也在 **Ce–Pr 之间**，"
     "与本项目 LI/LII 的交叉点**同一区间**（但属不同配体对）",
     "OBSERVED（图像提取，L1，自校验 0.037）",
     "scripts/pe_g15_consolidate.py; DEC-1003",
     "★ 两个不同配体对的交叉点落在同一元素区间 ⇒ 轻稀土区可能是交叉的敏感区"),
    ("C483",
     "★ 统一结论的边界（4 条「不能由此推出」）与其与本项目既有结论的相容性",
     "DERIVED（结论性整理）",
     "PLAN_E/g15_consolidation/FOUR_OBSERVATIONS_CONSOLIDATED.md; DEC-1004",
     "★ 防止该结论被过度引用；★ 与「物种非充分原因」完全相容"),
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
    new = """#### ★ 统一结论（PE-G15，2026-12-04，DEC-1003/1004）—— 本项目的核心产出之一

> **在 DGA 溶剂萃取体系中，「配体结构 → 镧系选择性」不是一个函数关系。**
>
> 选择性是**多维依赖**的：**金属对 × 配体浓度 × 介质 × 链长 × 支化位置 × 稀释剂**，
> 且**这些维度之间存在交互作用**（改变一个维度会改变另一维度上的排序）。

**四次独立观察（全部现算复现，`scripts/pe_g15_consolidate.py`）**

| # | 观察 | 数据源 | 关键数字 |
|---|---|---|---|
| 1 | 支化效应的**符号随金属对翻转** | Mowafy 2014 | 本脚本 6 对：正 3/负 3；DEC-956 另一集合：正 2/负 3/近零 1 |
| 2 | 配体相对优劣**随配体浓度反转** | Ravi 2012 | 0.1 M：D³DODGA<D²DODGA<DHDODGA；**0.03 M：D²与DH交换** |
| 3 | 同一配体对在不同金属对上**方向相反** | Stamberga 2020 + 本项目 | SF_Sm/La：TODGA **90** > DMDODGA **63**；SF_Lu/La：DMDODGA **4825.57** ≫ LII 509.37 |
| 4 | 交叉位置**由具体配体对决定** | Stamberga 2020 Fig.4d（L1，自校验 0.037） | 异构体对 9vs10 **不交叉**；非异构体对 1vs9 在 **Ce–Pr 交叉** |

**★ 边界（必须同时写清）**：①**不**意味着「结构对选择性无影响」（结构效应确实很大：9.47×、>12×）；
②**不**意味着「选择性无法预测」（固定条件下仍可精确建模）；③**不**意味着「所有排序都会翻转」；
④**四个观察不可合并成一个定量关系**（不同文献/介质/元素对）。

**★ 与本项目既有结论的相容性**：「物种（内球配位）非充分原因（只解释 31%）」与该结论完全相容，
并可推广为「**任何单一结构维度都不足以解释选择性**」；
PM24 的「相改性剂使 Lu/La 变 8× 且内球配位不变」正是「多维依赖」的一个实例。

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（统一结论）")
    else:
        print("[警告] 判定表锚点未找到")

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
