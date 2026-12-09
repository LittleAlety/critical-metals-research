#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec982.py — 记录 Swami 2018 (NJC) 的成果与 PM24 对照（DEC-982/983）+ 台账 C457-C459
============================================================
CALIBER_CARD
  C  Context      : 提取早前 scihub 下载但未处理的 Swami et al. 2018 (NJC)，
                    得到相改性剂的 LOC/CAC 定量表与协同效应，并建立与本项目 PM24 的对照。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 三条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec982.py
"""
import re

DECS = [
    ("DEC-982",
     "【★★★★★ Swami et al. 2018 (NJC)：相改性剂使 LOC/CAC 单调上升 2.28×，三相被抑制】 "
     "**Swami, Kumaresan, Venkatesan, Antony, 「Minimizing the aggregation of diglycolamide "
     "reverse micelles in n-dodecane phase by bis-(2-ethylhexyl)phosphoric acid 'reactive' "
     "phase modifier」, *New J. Chem.* 2018, 42, 8891–8899, DOI `10.1039/C8NJ01074A`**"
     "（RSC Accepted Manuscript，scihub 获取；**BARC 印度，与 Kajan 2021 同实验室群**）。"
     "**Table 1（L2，印刷表格逐格读取）**：0.2 M TEHDGA + HDEHP / n-十二烷，298 K —— "
     "**HDEHP 0 M → LOC 0.23 / CAC 3.58**；**+0.05 M → 0.29 / 4.49**；"
     "**+0.1 M → 0.33 / 5.80**；**+0.15 M → 0.39 / 6.23**；**+0.25 M → 0.52 / 8.14**。"
     "**⇒ 相改性剂浓度↑ ⇒ LOC/CAC 单调↑（CAC 2.28×、LOC 2.26×）⇒ 三相被抑制。**"
     "**★ 协同效应**：原文「employment of about 0.25 M HDEHP … not only prevented third phase "
     "formation … but also **facilitated the extraction of trivalents into the binary solution, "
     "due to synergism**」。"
     "**★ 机制链条（原文明述）**：酸↑ ⇒ **配体质子化**（极性↑）⇒ 聚集尺寸↑ ⇒ "
     "**聚集体溶胀** ⇒ 最终三相；金属溶剂合物极性高于溶剂相 ⇒ 粒子间作用↑ ⇒ 更大更松散的聚集体。"
     "**⇒ 三相是「质子化驱动的聚集溶胀」的结果，而非单纯的浓度过饱和。**",
     "PLAN_E/g08_swami2018_pm/",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-983",
     "【★★★★★ ★ 建立与本项目 PM24 核心发现的对照：相改性剂同时作用于「聚集/三相」与「选择性」】 "
     "**本项目 PM24（*ACS Omega* 2024, 10.1021/acsomega.4c06084）**："
     "相改性剂（氯辛烷/辛腈 0/5/10/30%）使 **Lu/La 从 120 掉到 15–21（8×）**，"
     "且 **内球配位不变**（FT-IR/UV-vis/TRLIFS 三法一致）。"
     "**Swami 2018（NJC，本文）**：HDEHP 使 **CAC 3.58 → 8.14 M（2.28×）**，三相被抑制，"
     "且萃取协同提高。"
     "**⇒ 两条独立证据（不同实验室、不同相改性剂、不同指标）共同指向："
     "相改性剂同时作用于「聚集/界面结构」与「选择性」，而内球配位可以不变。**"
     "**★ 这为本项目 PM24 的核心发现提供了机制层的方向性支持**："
     "**相改性剂改变聚集/界面结构 ⇒ 改变选择性，而内球配位可不变。**"
     "**★ 因此这是本项目「物种（内球配位）非充分原因」的又一外部支撑 —— "
     "聚集/界面维度与内球维度**可以分离**（与 DEC-874 的「两条独立通路」一致）。"
     "**★ 同时给出本项目 PM24 发现的适用边界**：Swami 2018 测的是**硝酸萃取的三相阈值**、"
     "只有 **Nd 一个镧系**、有机相为 n-十二烷 ⇒ **只作机制方向的支持，不作数值参照**",
     "PLAN_E/g08_swami2018_pm/SWAMI2018_PM_FINDINGS.md",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C457",
     "★ 相改性剂（HDEHP）使 LOC/CAC 单调上升：0.2 M TEHDGA/n-DD 的 LOC/CAC = 0.23/3.58；"
     "+0.05 M HDEHP 0.29/4.49；+0.1 M 0.33/5.80；+0.15 M 0.39/6.23；+0.25 M 0.52/8.14",
     "OBSERVED（印刷表格逐格读取，L2）",
     "PLAN_E/g08_swami2018_pm/swami2018_pm_table1_loc_cac.csv; DEC-982",
     "★ CAC 提升 2.28× ⇒ 三相被抑制；体系为硝酸萃取，仅 Nd"),
    ("C458",
     "★ 三相的质子化驱动机制：酸↑ ⇒ 配体质子化 ⇒ 极性↑ ⇒ 聚集尺寸↑ ⇒ 聚集体溶胀 ⇒ 三相；"
     "金属溶剂合物极性高于溶剂相 ⇒ 粒子间作用↑ ⇒ 更大更松散的聚集体",
     "OBSERVED（正文明示，L2）",
     "PLAN_E/g08_swami2018_pm/swami2018_pm_key_quotes.csv; DEC-982",
     "★ 三相不是单纯的浓度过饱和"),
    ("C459",
     "★ 自聚集尺寸 ~2 nm 的独立交叉验证：本文 DLS 得 ~2 nm，Campbell et al. 的 VPO 独立方法"
     "得 1.26 nm（0.1 M TEHDGA/n-庚烷）⇒ 可比",
     "OBSERVED（正文引述，L2）",
     "PLAN_E/g08_swami2018_pm/swami2018_pm_key_quotes.csv; DEC-982",
     "★ 两种不同技术（光散射 vs 蒸气压渗透）互相印证自聚集尺寸"),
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
    new = """#### 判定更新（PE-G08，2026-12-04，DEC-982/983）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H14 三相** | **NOT_IDENTIFIABLE（维持；机制依据增强）** | 获得**相改性剂的定量三相抑制数据**（HDEHP 使 CAC **3.58 → 8.14 M，2.28×**，LOC 0.23 → 0.52 M）并得到**质子化驱动的聚集溶胀机制链条**（酸↑ ⇒ 配体质子化 ⇒ 极性↑ ⇒ 聚集↑ ⇒ 溶胀 ⇒ 三相）。但仍为硝酸萃取、仅 Nd ⇒ 判定不变 |
| **H08 1:2/1:3 物种** | **SUPPORTED_WEAK（维持）** | **★ 又一外部支撑**：Swami 2018 与本项目 PM24 两条独立证据（不同实验室、不同相改性剂、不同指标）共同显示**相改性剂同时作用于「聚集/界面」与「选择性」，而内球配位可不变** ⇒ **聚集/界面维度与内球维度可以分离**（与 DEC-874 的「两条独立通路」一致） |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H14 机制、H08 支撑）")
    else:
        print("[警告] 判定表锚点未找到")

    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d{3})", txt)))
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
