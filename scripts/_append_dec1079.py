#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1079.py — 记录图注审计的系统化与三条限定的核实（DEC-1079~1081）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 把「读图注」系统化为可复用的筛查流程，并对筛出的三条限定逐一核实。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1079.py
"""
import re

DECS = [
    ("DEC-1079",
     "【★★★★★★ ★★ 「图注/脚注审计」成为本项目的一条独立审计路径 —— "
     "并已系统化为可复用脚本】 "
     "**★ 动机**：PE-G76~G82 发现 Stamberga 2020 的 Figure 4 图注里藏着"
     "**决定 H16 证据强度**的信息，而本项目此前从未读过它 "
     "⇒ **「图注不是附属说明，它常含关键限定」。**"
     "**★ 系统化**：`scripts/pe_g83_caption_audit.py` —— "
     "**批量提取本项目 11 篇关键文献的全部图注/表注**，"
     "并用**限定语关键词集**（missing / absent / below the detection limit / "
     "analytically complete / not observed / excluded / except / beyond the range / "
     "estimated / extrapolat / assumption / neglect / only … formed / "
     "contaminat / replicate / precision / accuracy 等 32 条）**自动筛查**。"
     "**★ 产出**：**11 篇 × 约 130 条图注**，筛出 **13 条含限定语**，"
     "其中 **3 条具有实质影响**，其余为假阳性（如「represent」仅用于描述颜色符号）。"
     "**★ 方法学定位**：这是一条**独立于「新数据」**的审计路径 —— "
     "**它不需要任何新数据，只需要把原文的图注、脚注、结论段完整读一遍。**",
     "PLAN_E/g83_caption_audit/caption_audit.json",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1080",
     "【★★★★★★ ★ 三条高价值图注限定的逐一核实结果：两条零影响、一条保留为长期限定】 "
     "**① Stamberga 2020 Figure 3 图注**：「Data points above the red dotted line "
     "represent **greater than 97% extraction**」"
     "⇒ 该红线标记的是**「>97% 萃取」的下界点** ⇒ "
     "**像素提取若未识别它，会把下界点当作实测值**。"
     "**★ 核实结果：本项目未转录 Figure 3**（只转录了 Figure 4d 的配体 1/9/10）"
     "⇒ **影响为零 ✓**（但该风险已登记为「未来若提取 Figure 3 必须处理红线」）。"
     "**② Ellis 2020 Figure 2 图注**：「as a function of ionic radii "
     "**assuming coordination numbers of nine**」"
     "⇒ **★ 该曲线建立在「全部镧系按 CN=9 取半径」的约定上**"
     "（而 La 的常见配位数为 8）。"
     "**★ 核实结果：影响有限** —— 本项目使用的是 **Zhao 2026 的 DFT 数据 + 本项目的实验 logD**，"
     "**不依赖 Ellis 的曲线本身**；且 Shannon 半径的 CN 约定已在 PE-G62 中显式标注为「外部常数」。"
     "**③ Swami 2018 Figure 6 图注**：「Since **THDGA forms the third phase with 2 M nitric acid**, "
     "its aggregation behavior is **not shown in the plot**」"
     "⇒ **★ 核实结果：零影响**，理由有二："
     "**ⓐ Figure 6 本身的条件是 3 M HNO₃**（obtained after contacting the organic phase with 3 M nitric acid）⇒ **THDGA 在该条件下未形成三相**；"
     "**ⓑ 本项目转录的「自聚集倾向」排序来自正文结论段，其语境为"
     "「0.2 M 烷基 DGA/n-DD 的**自聚集**（未载金属/酸）」"
     "⇒ **与 Figure 6（3 M HNO₃ 载酸后）是不同实验** ⇒ 本项目已分别标注 "
     "`self_aggregation_tendency` 与 `acid_or_Nd_loaded_aggregate_size` ⇒ **标注正确**。"
     "**★ ⇒ 保留一条长期限定**：**THDGA 在 2 M HNO₃ 会形成三相** ⇒ "
     "**任何涉及 THDGA 且酸度 ≤ 2 M 的聚集数据都不可用**。",
     "PLAN_E/g85_swami_check/swami_caption_limit.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1081",
     "【★★★★★ ★ 核实过程中发现 H12 子命题的**原文自证**：Swami 2018 原文用 "
     "「**In contrast to this**」明确指出两个方向相反】 "
     "**★ 原文逐字**：「The tendency of self-aggregation increased in the order "
     "**THDGA < TODGA < TDDGA < TDdDGA**. **In contrast to this**, the aggregation tendency "
     "of acid or Nd(III) extracted organic phase increased in order "
     "**TDdDGA < TDDGA < TODGA < THDGA**」"
     "**★ ⇒ 本项目此前对该证据的表述（「**与自聚集方向相反**」）**准确**，"
     "且**原文本身就用了「In contrast to this」这一对比措辞**"
     "⇒ **H12 的子命题「结构/条件 → 聚集量与性能量均非单调」有了原文级的自证**"
     "（而不仅是本项目的解读）。"
     "**★ 附带核实**：本项目的五条 Swami 排序转录与原文**逐条对应，无误**"
     "（`self_aggregation_tendency` / `acid_or_Nd_loaded_aggregate_size` / "
     "`dispersion_of_loaded_aggregates` / `Nd_loading_in_organic` / `third_phase_tendency`）。",
     "PLAN_E/g85_swami_check/swami_caption_limit.md",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C555",
     "★ **图注审计系统化**：`scripts/pe_g83_caption_audit.py` 批量提取 11 篇关键文献的 "
     "~130 条图注/表注，用 32 条限定语关键词自动筛查 ⇒ 筛出 13 条，"
     "**3 条有实质影响、其余为假阳性**",
     "DERIVED（自动筛查 + 人工核实）",
     "PLAN_E/g83_caption_audit/caption_audit.json; DEC-1079",
     "★★ **独立于「新数据」的审计路径**：只需完整读一遍图注/脚注/结论段"),
    ("C556",
     "★ 三条高价值图注限定的核实："
     "**① Stamberga Fig.3 的「>97% 萃取」红线 —— 影响为零**（本项目未转录该图）；"
     "**② Ellis Fig.2 的「CN=9 假设」—— 影响有限**（本项目不依赖其曲线）；"
     "**③ Swami Fig.6 的「THDGA 在 2 M 形成三相」—— 影响为零**"
     "（Figure 6 本身用 3 M；且本项目两条排序已分别标注）",
     "OBSERVED（印刷图注）+ DERIVED（影响核实）",
     "PLAN_E/g85_swami_check/swami_caption_limit.md; DEC-1080",
     "★ **保留长期限定：THDGA 在 2 M HNO₃ 形成三相 ⇒ 酸度 ≤ 2 M 的 THDGA 聚集数据不可用**"),
    ("C557",
     "★ **H12 子命题的原文自证**：Swami 2018 用「**In contrast to this**」明确指出"
     "自聚集倾向（THDGA<TODGA<TDDGA<TDdDGA）与载酸/载金属后的聚集倾向"
     "（TDdDGA<TDDGA<TODGA<THDGA）**方向相反**；本项目五条排序转录与原文逐条对应无误",
     "OBSERVED（印刷结论段，逐字，L2）",
     "PLAN_E/g85_swami_check/swami_caption_limit.md; DEC-1081",
     "★★ 从「本项目解读」升级为「原文级自证」"),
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
    new = """#### 判定更新（PE-G83~G85，2026-12-04，DEC-1079~1081）

**★ 「图注/脚注审计」成为独立于新数据的审计路径，并已系统化。**
11 篇关键文献 × 约 130 条图注 ⇒ 32 条限定语关键词筛查 ⇒ 13 条命中（3 条有实质影响）。

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H12 聚集与性能非单调** | **NOT_IDENTIFIABLE（维持；★ 子命题获原文级自证）** | **★ 原文逐字**：「The tendency of self-aggregation increased in the order **THDGA < TODGA < TDDGA < TDdDGA**. **In contrast to this**, the aggregation tendency of acid or Nd(III) extracted organic phase increased in order **TDdDGA < TDDGA < TODGA < THDGA**」⇒ **★ 原文本身用「In contrast to this」指出两方向相反** ⇒ 子命题「结构/条件 → 聚集量与性能量均非单调」由「本项目解读」升级为**原文级自证**；本项目五条排序转录与原文逐条对应无误 |
| **（全局）** | — | **★ 三条高价值图注限定的核实**：①Stamberga Fig.3 的「>97% 萃取」红线 —— **影响为零**（本项目未转录该图，但风险已登记）；②Ellis Fig.2 的「**CN=9 假设**」—— **影响有限**（本项目用 Zhao 2026 DFT + 自有实验 logD，不依赖其曲线；Shannon 的 CN 约定已在 PE-G62 标注为外部常数）；③Swami Fig.6 的「**THDGA 在 2 M HNO₃ 形成三相**」—— **影响为零**（Figure 6 本身用 3 M；两条排序已分别标注）⇒ **★ 保留长期限定：酸度 ≤ 2 M 的 THDGA 聚集数据不可用** |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H12 原文自证 + 全局限定核实）")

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
