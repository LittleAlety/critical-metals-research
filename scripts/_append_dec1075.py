#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1075.py — 记录旧资产审计的三处修正（DEC-1075~1078）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 「用新方法学扫旧资产」的第一轮结果：查出三处需修正的内容。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 四条 DEC + 四条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1075.py
"""
import re

DECS = [
    ("DEC-1075",
     "【★★★★★★ ★★ 旧资产审计第一轮：H16 的核心证据表述**不准确**，须限定为 "
     "「在 La–Sm 段」】 "
     "**★ 起因**：Stamberga 2020 的 **Figure 4 图注（印刷正文，此前未被本项目读取）**"
     "明确记载：「The log D value for **europium(III) using 3** is missing due to "
     "**analytically complete extraction** (i.e., the aqueous-phase Eu³⁺ concentration "
     "is **below the detection limit** by ICP-OES). The same is true for "
     "**dysprosium(III) and erbium(III)−lutetium(III) using 9**」"
     "**★ ⇒ 配体 9 的 Dy–Lu 段在原文中是「缺失」而非有值。**"
     "**★ ⇒ 本项目此前记录的「配体 9 vs 10 差值**全程为正** ⇒ 不交叉」"
     "实际上只覆盖 **La–Sm 五点**（实测差值 +0.965 … +2.118，全为正）"
     "⇒ **表述必须限定为「在可观测区间（La–Sm）内不交叉」**。"
     "**★ ⇒ H16 的总体结论方向不变**（同总组成对不交叉 ⇒ 对称性不是唯一决定因素），"
     "**但证据强度削弱一档**，其缺口清单中「≥2 对独立同分异构体的逐元素交叉区间」更加必要。",
     "PLAN_E/g78_h16_missing/H16_CORRECTION.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1076",
     "【★★★★★★ ★★ ★ 配体 9 的 Dy–Lu 缺失有两层解释，而第二层使「D 极大」的推断必须撤回】 "
     "**★ 图注层（测量事实）**：「analytically complete extraction … below the detection limit」"
     "⇒ 水相浓度低于 ICP-OES 检测限。"
     "**★ 正文层（物理解释）**：「Among all compounds, **only 9 formed a third phase** "
     "at the 0.1 M DGA concentration when contacted with a 3 M HCl solution containing "
     "lanthanides(III)」；「Analysis of the aqueous phase after extraction shows a steady "
     "increase in D from lanthanum(III) to terbium(III) and an **absence of heavier elements "
     "(dysprosium and erbium−lutetium) assumed to reside as a white precipitate at the "
     "oil and water interface**」"
     "**★ ⇒ 配体 9 的 Dy–Lu 段是「三相/界面沉积」区**。"
     "**★ ⇒ 因此 PE-G78 中「缺失 = D 极大 ⇒ 可推断差值符号」的推断必须撤回** —— "
     "**该段的真值不是「D 极大」而是「D 未测得（可能为三相沉积）」**。"
     "**★ ⇒ 修正后的判据①**：「配体 9 vs 10 的 log D 差值在 **La–Sm 段**为正"
     "（+0.965…+2.118）⇒ **在该区间不交叉**；**配体 9 的 Dy–Lu 因三相/界面沉积而缺失，"
     "该段既不能用于交叉判定，也不能用于 D 的定量比较**。」"
     "**★ 附带**：「配体 9 是该体系唯一形成三相的配体」这一印刷事实，"
     "**是外部体系里「三相确实发生」的干净实例**（本项目 PM24 测的是自己的体系）。",
     "PLAN_E/g82_lig9_vs_dl/lig9_missing_dual_explanation.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1077",
     "【★★★★★★ ★★ H14 获得来自外部体系的正面证据：第三相确实发生，但表现为"
     "「数据缺失」而非「D 虚高」⇒ 对本项目核心结论是加固而非削弱】 "
     "**★ 事实**：在 Stamberga 2020 的体系中，**配体 9 是唯一形成三相的配体**，"
     "且其 Dy–Lu 的 log D **确实缺失**。"
     "**★ 关键判读**：H14 担心「检测限和第三相造成**表观高选择性**」；"
     "而此处三相的表现形式是 **「数据缺失」**（真值未测得），"
     "**不是「D 被虚高」** ⇒ **再次确认 DEC-1051 的方向性结论**"
     "（**DL/三相伪影使 D 低估或缺失，不会造成 D 虚高**）。"
     "**★ 对本项目的具体影响**：被三相影响的正是**重端**（D 极大 ⇒ 缺失），"
     "而本项目的 SF_Lu/La **恰恰依赖重端的 D** ⇒ **必须核查本项目体系是否同类**；"
     "**核查结果**：Liu 2022 印刷原文「**Third phase formation was not observed**」"
     "（0.5–6 M HNO₃ 全程）⇒ **本项目体系无三相 ⇒ 该风险不适用 ✓**。"
     "**★ ⇒ 本项目的核心结论（SF_Lu/La 差 9.47×）因本轮的外部核查而**加固**。**",
     "PLAN_E/g82_lig9_vs_dl/lig9_missing_dual_explanation.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1078",
     "【★★★★★ 旧资产审计的一处次要冲突：配体 9 的臂写法的两个版本，"
     "以结构图与原文为准】 "
     "**★ 冲突**：`PLAN_E/g32_cross_check/cross_check.csv` 记配体 9 为 "
     "「octyl+methyl, octyl+methyl，**δ=0.0000**」"
     "（⇒ 与配体 3 完全相同）；"
     "而 **DEC-1029（读 Figure 2 结构图）**记配体 9 为"
     "「左 N 两条正辛基链、右 N 两条短甲基链（**δ=0.7778**）」。"
     "**★ 裁决依据（两条独立证据）**："
     "**① Stamberga 原文**：「**The structural isomer of 3, compound 9**」"
     "⇒ 配体 9 与配体 3（Me×2+Oct×2）**确为同分异构体**，"
     "**总组成相同** ⇒ DEC-1029 的臂写法（Me×2+Oct×2）与原文一致；"
     "**② DEC-1029 的读图路径是 Figure 2 的结构图**（DEC-1029 已确立「结构图优先」纪律）"
     "⇒ **DEC-1029 正确，`cross_check.csv` 的 δ=0.0000 有误**。"
     "**★ ⇒ 该错误只影响「配体 9 与 3 是否构成同分异构体对」的表述，"
     "不影响 H16 的判据①（9 vs 10 的比较）**；"
     "但**「配体 3 vs 9 是同分异构体对」这一说法本身是成立的**（原文确证）"
     "⇒ **H01/H15 的「同分异构体对」清单可加入 Stamberga 的 3 vs 9**。"
     "**★ 处置**：**不静默改写历史 CSV**（DEC-961），"
     "改为在台账中登记该冲突与裁决，并在此登记。",
     "PLAN_E/g81_lig9_identity/lig9_identity.md",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C552",
     "★ **H16 核心证据的表述修正**：配体 9 的 Dy–Lu 在原文中**缺失**"
     "（图注：萃取完全 ⇒ 水相浓度低于 ICP-OES 检测限；正文：可能以白色沉淀留在油水界面），"
     "⇒ **「9 vs 10 不交叉」只能限定在 La–Sm 段**（实测差值 +0.965…+2.118）",
     "OBSERVED（印刷图注 + 正文，L2）",
     "PLAN_E/g78_h16_missing/H16_CORRECTION.md; DEC-1075; DEC-1076",
     "★★ H16 总体结论方向不变，证据强度削弱一档；"
     "★ **「缺失 = D 极大 ⇒ 可推断差值符号」的推断已撤回**"),
    ("C553",
     "★ **H14 的外部正面证据**：Stamberga 体系中配体 9 是**唯一形成三相的配体**，"
     "其 Dy–Lu 的 log D 确实缺失 ⇒ **三相表现为「数据缺失」而非「D 虚高」** "
     "⇒ 再次确认 DEC-1051 的方向性结论 ⇒ **对本项目核心结论是加固**"
     "（本项目 Liu 2022 原文「全程未观察到三相」⇒ 风险不适用）",
     "OBSERVED（印刷正文）+ DERIVED（方向性论证）",
     "PLAN_E/g82_lig9_vs_dl/lig9_missing_dual_explanation.md; DEC-1077",
     "★★ 首次用**外部体系的三相实例**检验 H14"),
    ("C554",
     "★ 配体 9 的臂写法冲突裁决：`cross_check.csv` 的 δ=0.0000 有误；"
     "**DEC-1029（Figure 2 结构图）+ 原文「The structural isomer of 3, compound 9」** 双证 ⇒ "
     "配体 9 = Me×2+Oct×2（δ=0.7778，与配体 3 为同分异构体对）",
     "DERIVED（两处独立证据裁决）",
     "PLAN_E/g81_lig9_identity/lig9_identity.md; DEC-1078",
     "★★ 不静默改写历史 CSV（DEC-961）；★ **「配体 3 vs 9 是同分异构体对」成立** ⇒ "
     "H01/H15 的同分异构体对清单可加入该对"),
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
    new = """#### 判定更新（PE-G76~G82，2026-12-04，DEC-1075~1078）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H16 交叉位置** | **PENDING（★ 证据强度削弱一档：表述须限定）** | **★ 旧资产审计发现**：Stamberga 2020 Figure 4 图注（印刷，此前未被读取）记载**配体 9 的 Dy–Lu 的 log D 缺失**（图注：萃取完全 ⇒ 水相浓度低于 ICP-OES 检测限；正文：**配体 9 是该体系唯一形成三相的配体**，Dy–Lu「assumed to reside as a white precipitate at the oil and water interface」）⇒ **「配体 9 vs 10 差值全程为正」不准确，只能限定为「在可观测区间（La–Sm）内为正（+0.965…+2.118）⇒ 不交叉」**；该段既不能用于交叉判定也不能用于 D 的定量比较 ⇒ **H16 的总体结论方向不变，但证据强度削弱一档** |
| **H14 检测限与三相** | **PENDING（★ 获得外部正面证据 ⇒ 核心结论被加固）** | **★ 在 Stamberga 体系中，第三相确实发生（配体 9 是唯一形成三相者）且确实导致 Dy–Lu 的 D 缺失** ⇒ 但表现形式是**「数据缺失」而非「D 虚高」** ⇒ **再次确认 DEC-1051 的方向性结论（DL/三相伪影使 D 低估或缺失，不会造成 D 虚高）**；**核查本项目**：Liu 2022 原文「Third phase formation was not observed」（0.5–6 M 全程）⇒ **本项目体系无三相 ⇒ 风险不适用 ✓ ⇒ 本项目的 9.47× 被加固** |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H16 限定 + H14 加固）")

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
