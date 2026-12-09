#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1082.py — 记录正文限定句审计与 n 的厘清（DEC-1082~1084）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 正文限定句审计（PE-G86）产出两条需处理的限定。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1082.py
"""
import re

DECS = [
    ("DEC-1082",
     "【★★★★★★ ★★ 正文限定句审计：11 篇关键文献的正文经两级筛选（限定语 ∧ 与本项目相关），"
     "产出 43 条需人工核对的句子，其中 3 条有实质影响】 "
     "**★ 方法**：`scripts/pe_g86_body_audit.py` —— "
     "**第一级**：限定语关键词集（30 条：assume / only / except / not observed / however / "
     "whereas / in contrast / could not / neglect / qualify / caveat / "
     "within the range / under these conditions / in this study / "
     "for all the investigated / is not applicable / without further … 等）；"
     "**第二级**：句子须同时含本项目相关性关键词（配体名 / 金属名 / D / SF / slope / "
     "detection limit / third phase / isomer / branch / aggregation …）"
     "⇒ **只有两级都命中才保留**（否则噪声淹没信号）。"
     "**★ 三条有实质影响的命中**："
     "**① Stamberga 2020 原文自述其解释假设**：「Here we are **assuming that aggregation and "
     "organic-phase nonideality can be neglected in interpretation of the slopes**」"
     "⇒ **★ 这正是本项目 H08 的关键前提**（「n = 配位数」的解读依赖「萃取剂不聚集」，"
     "DEC-969/973）⇒ **外部文献自己明说了这条假设** ⇒ 本项目的执行方式（"
     "引用时必须附带该声明）**得到外部文献的印证**。"
     "**② Ellis 2020**：「**the magnitude of predicted selectivity pertaining to aqueous-phase "
     "systems is consistently larger than in the extraction studies**」"
     "⇒ **★ 限定了 H06 中「预测选择性 ΔΔG_aq 达 8.8 kcal/mol」的强度**"
     "（理论预测值系统性大于实测值 ⇒ 该数值是**上界性质**，不可当作实测）。"
     "**③ Ravi 2016**：「Since the distribution ratio of Am(III) and Eu(III) exceeded a value "
     "of 300 at acidities greater than 3 M … **the distribution ratios are compared only in "
     "the acidity range 0.1 M to 3 M**」"
     "⇒ **★ 限定了 Ravi 2016 的可比区间**（0.1–3 M）⇒ 本项目引用其 3 M 数据在区间内 ✓",
     "PLAN_E/g86_body_audit/body_audit.json",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1083",
     "【★★★★★★ ★★★ 「n」的两个含义必须分开：Zhao 2026 的 n_struct = 3 与 "
     "n_slope = 2:1 不矛盾，但 PE-G62 的量的物理名称须精确化】 "
     "**★ 原文（印刷，逐字）**：「it can be concluded that the three metal ions primarily form "
     "**3:1 complexes** with DMDODGA, consistent with the NMR titration results. **However**, "
     "in the previous extraction experiments, it was found through the slope method that "
     "DMDODGA forms a **2:1 complex with La**. This may be due to **the formation of complexes "
     "with various structures in the extraction system**.」"
     "**★ ⇒ 两个「n」是不同的量、且在不同条件下**："
     "| 量 | 含义 | 值 | 条件 |"
     "|---|---|---|---|"
     "| **n_struct** | 配合物中的**配体数** | **3**（[Ln·L3]³⁺，配位数 6）| **溶液**（NMR 滴定 / ESI-MS）|"
     "| **n_slope** | 斜率法的金属:配体比 | **2:1**（**只对 La 陈述**）| **萃取体系** |"
     "**★ ⇒ PE-G62 的反算 `preorg_energy = E(配合物中的配体) − n×E(自由配体)` "
     "用的是 **n_struct = 3**，且**已由反算自校验证实**"
     "（La/Eu/Yb 三点误差 −1.087 / −0.587 / −1.870 kJ/mol，在舍入容差内）"
     "⇒ **不受 n_slope 的适用范围影响 ✓**"
     "**★ ⇒ 但产生一条必须写清的限定**：由于萃取体系可能是「多种结构的复合物」"
     "（且 Zhao 自己的 EXAFS 解释指出第三个配体位置可被水/醇取代），"
     "**PE-G62 的反算式在物理上应读作「E(配合物中的 3 个配体) − 3×E(自由配体)」**，"
     "它捕捉的是「把 3 个自由配体变成配合物构象所需的能量」，"
     "**其中第三个位置的溶剂配位并未被扣除** ⇒ "
     "**该量宜称为「配合物相对于 3 个自由配体的构象重排能（含配位数假设）」，"
     "而非严格的「预组织能」。**"
     "**★ ⇒ 数值不受影响（反算自校验仍通过），但 H06 的证据强度表述须补此限定。**",
     "PLAN_E/g87_zhao2026_n/zhao2026_n_clarification.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1084",
     "【★★★★★ 「正文限定句审计」与「图注审计」合流为一条完整的「限定语审计」纪律】 "
     "**★ 两条审计路径的分工**："
     "| 层级 | 内容 | 决定什么 |"
     "|---|---|---|"
     "| **图注 / 表注** | 「数据的适用边界与缺失说明」| **哪些点不能用**（如 Stamberga 的「>97% 萃取」红线、配体 9 的 Dy–Lu 缺失）|"
     "| **正文限定句** | 「结论的前提与适用范围」| **结论能推多远**（如 Stamberga 的「假设聚集可忽略」、Ellis 的「预测选择性系统性大于实测」）|"
     "**★ ⇒ 两条路径都**不需要任何新数据**，只需完整读一遍原文的"
     "**图注 + 脚注 + 结论段 + 假设性表述**。"
     "**★ ⇒ 本项目现已把它固化为两个可复用脚本**："
     "`scripts/pe_g83_caption_audit.py`（图注/表注）与 "
     "`scripts/pe_g86_body_audit.py`（正文限定句，两级筛选）。"
     "**★ ⇒ 与既有纪律的关系**：这是 DEC-1014「自校验」、DEC-1029「结构图核验」、"
     "DEC-1072「结论不得先于数据」在**证据强度维度**上的补充 —— "
     "**前三条管「证据对不对」，本条管「证据能支持多强的结论」。**",
     "PLAN_E/g86_body_audit/body_audit.json",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C558",
     "★ **正文限定句审计**：11 篇关键文献经两级筛选（限定语 ∧ 与本项目相关）⇒ 43 条命中；"
     "**3 条有实质影响**："
     "**① Stamberga 自述「假设聚集与有机相非理想性可忽略」**（⇒ 印证本项目 H08 的执行方式）；"
     "**② Ellis「预测选择性系统性大于实测」**（⇒ 限定 H06 的 8.8 kcal/mol 为上界性质）；"
     "**③ Ravi 2016「仅在 0.1–3 M 区间比较 D」**",
     "DERIVED（自动筛查 + 人工核实）",
     "PLAN_E/g86_body_audit/body_audit.json; DEC-1082",
     "★★ **限定语审计的两条路径（图注 + 正文）合流**，均可复用"),
    ("C559",
     "★ **「n」的两个含义厘清**：Zhao 2026 的 n_struct = 3（溶液，[Ln·L3]³⁺）与 "
     "n_slope = 2:1（萃取体系，**只对 La 陈述**）**不矛盾**（原文：「the formation of "
     "complexes with various structures in the extraction system」）⇒ "
     "**PE-G62 的反算用 n_struct=3，不受影响 ✓**；"
     "**但该量宜改称「配合物相对于 3 个自由配体的构象重排能（含配位数假设）」**",
     "OBSERVED（印刷正文，逐字）+ DERIVED（影响判定）",
     "PLAN_E/g87_zhao2026_n/zhao2026_n_clarification.md; DEC-1083",
     "★★ 数值不受影响（反算自校验仍通过）；★ **H06 的证据强度表述须补此限定**"),
    ("C560",
     "★ **「限定语审计」纪律确立**：图注/表注决定「哪些点不能用」，正文限定句决定「结论能推多远」"
     "⇒ 两条路径都不需要新数据 ⇒ 已固化为两个可复用脚本"
     "（`pe_g83_caption_audit.py`、`pe_g86_body_audit.py`）",
     "DERIVED（方法学）",
     "PLAN_E/g86_body_audit/body_audit.json; DEC-1084",
     "★★ 与 DEC-1014/1029/1072 互补：**那三条管「证据对不对」，本条管「证据能支持多强的结论」**"),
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
    new = """#### 判定更新（PE-G86/G87，2026-12-04，DEC-1082~1084）

**★ 「限定语审计」的两条路径（图注 + 正文）已合流并固化。**

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H08 1:2/1:3 物种竞争** | **SUPPORTED_WEAK（★ 前提获外部印证）** | **★ Stamberga 2020 原文自述其解释假设**：「Here we are **assuming that aggregation and organic-phase nonideality can be neglected in interpretation of the slopes**」⇒ **★ 这正是本项目 H08 的关键前提**（DEC-969/973 要求：凡引用「n = 配位数」必须附带该声明）⇒ **外部文献自己明说了这条假设 ⇒ 本项目的执行方式得到印证 ✓** |
| **H06 收缩增益 vs 应变** | **SUPPORTED_WEAK（★ 表述须补两条限定）** | **★ 限定①**：Ellis 原文「**the magnitude of predicted selectivity pertaining to aqueous-phase systems is consistently larger than in the extraction studies**」⇒ **ΔΔG_aq 的 8.8 kcal/mol 是上界性质**，不可当作实测；**★ 限定②**：Zhao 2026 的「n」有两个含义（**n_struct = 3**（溶液，[Ln·L3]³⁺）／**n_slope = 2:1**（萃取体系，只对 La 陈述））⇒ PE-G62 的反算用 n_struct=3 **不受影响 ✓**（反算自校验仍通过），但该量宜改称「**配合物相对于 3 个自由配体的构象重排能（含配位数假设）**」 |
| **Ravi 2016 的引用** | — | **★ 限定**：原文「the distribution ratios are compared **only in the acidity range 0.1 M to 3 M**」⇒ 本项目引用其 3 M 数据在区间内 ✓ |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H08 印证 + H06 两条限定）")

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
