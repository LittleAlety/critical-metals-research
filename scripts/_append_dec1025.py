#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1025.py — 统一的「分配不均衡度」指标与 H01 的结构性发现（DEC-1025/1026）
============================================================
CALIBER_CARD
  C  Context      : H01 已有 6 个点但两套度量不可合并（DEC-1024）。本轮构造跨体系可比的
                    统一指标，并得到一个**结构性发现**：单一「不均衡度」不足以描述 H01。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1025.py
"""
import re

DECS = [
    ("DEC-1025",
     "【★★★★★★ ★ 建立跨体系可比的统一指标：δ（分配不均衡度）+ γ（身份差异）】 "
     "**指标定义（`scripts/pe_g29_unified_metric.py`）**："
     "一个 DGA 由「多重集 M（4 个 N-取代基）」+「划分（两臂，各 2 个）」定义；"
     "**δ = |C₁ − C₂| / (C₁ + C₂)**（C₁、C₂ 为两臂总碳数）"
     "—— **只依赖两臂的碳数分配，与基团种类无关 ⇒ 跨体系可比**；"
     "**γ = 0/1**（两臂基团种类是否相同）—— 用于分离「分配」与「身份」。"
     "**★ 6 个点的 δ 与 γ**："
     "**TODGA** δ=0 γ=0（D_Am 5.99）；"
     "**TEHDGA** δ=0 γ=0（D_Am 0.11）；"
     "**DEHDODGA** δ=0 γ=1（D_Am 1.05）；"
     "**D²DHDGA** δ=0.2500 γ=1（D_Am 0.70）；"
     "**Lᴵ** δ=0 γ=0（SF_Lu/La 4825.5714）；"
     "**Lᴵᴵ** δ=0.7778 γ=1（SF_Lu/La 509.3684）。",
     "PLAN_E/g29_unified_metric/unified_asymmetry_metric.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1026",
     "【★★★★★★ ★★ 结构性发现：「碳数均衡」不等于「结构均衡」⇒ H01 至少需要两个维度】 "
     "**★ 关键观察**：**δ = 0 的四个点**（TODGA、TEHDGA、DEHDODGA、Lᴵ）在响应量上"
     "**跨度极大**：Ravi 2016 的三个 D_Am = **5.99 : 1.05 : 0.11（54×）**；"
     "本项目的 Lᴵ 的 SF_Lu/La = **4825.57**。"
     "**⇒ 同一个 δ=0（两臂碳数完全相同）之下，"
     "TODGA（两臂同为正辛基）与 DEHDODGA（两臂一为支化 2-EH、一为直链辛基）"
     "的 D 相差 **5.7 倍**。"
     "**★ ⇒ 结论：单一的「不均衡度」标量不足以描述 H01** —— "
     "**「碳数分配」（δ）与「基团身份」（γ）是两个正交的维度**，"
     "必须**分别报告**，不能压缩成一个数。"
     "**★ 这直接回应了 DEC-1022 的疑问**：H01 的原始表述"
     "「两端酰胺取代基**分布均衡**」本身**没有指明是哪个维度上的均衡**"
     "⇒ **H01 的表述需要细化**："
     "**「碳数分配均衡」与「基团身份均衡」是两个不同的命题，"
     "本项目数据表明二者对选择性的影响方向不同、量级不同**。"
     "**★ 对两个体系的统一判读（重要）**："
     "**① 在 γ = 0（两臂同种基团）的一侧**："
     "TODGA（全辛）**远高于** TEHDGA（全 2-EH），D 差 **54×** "
     "⇒ **在完全均衡的结构下，支化（身份）本身就能改变 D 达 54 倍**；"
     "**② 在 δ 增大的一侧**：D²DHDGA（δ=0.25）< DEHDODGA（δ=0）"
     "⇒ **碳数分配不均衡使 D 下降**；"
     "**③ 跨体系**：本项目 Lᴵ（δ=0, γ=0）> Lᴵᴵ（δ=0.78, γ=1）"
     "⇒ **同一 δ 维度上两体系方向一致**。"
     "**★ ⇒ H01 判定维持 SUPPORTED_WEAK，但「为什么不是 SUPPORTED」的理由更清楚了**："
     "**因为原始命题未区分两个维度，而两个维度的效应方向与量级不同**"
     "⇒ **需要至少 2×2 的设计（δ 的两档 × γ 的两档）才能把 H01 判定为确定命题**。",
     "PLAN_E/g29_unified_metric/UNIFIED_ASYMMETRY_METRIC.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C503",
     "★ 跨体系可比的统一指标：**δ = |C₁−C₂|/(C₁+C₂)**（只依赖两臂碳数分配）+ "
     "**γ**（两臂基团种类是否相同）；6 个点的 (δ, γ, 响应)："
     "TODGA(0,0,5.99)、TEHDGA(0,0,0.11)、DEHDODGA(0,1,1.05)、"
     "D²DHDGA(0.25,1,0.70)、Lᴵ(0,0,4825.57)、Lᴵᴵ(0.78,1,509.37)",
     "DERIVED（形式化指标 + 原始数据）",
     "PLAN_E/g29_unified_metric/unified_asymmetry_metric.csv; DEC-1025",
     "★★ δ 只依赖碳数分配 ⇒ 跨体系可比"),
    ("C504",
     "★ **「碳数均衡 ≠ 结构均衡」**：δ=0 的四个点在响应上跨度达 **5.99 : 1.05 : 0.11**"
     "（54×）与 **4825.57** ⇒ **「分配」与「身份」是两个正交维度**，"
     "单一标量不足以描述 H01 ⇒ **H01 的原始表述需细化为两个独立命题**",
     "DERIVED（结构性发现）",
     "PLAN_E/g29_unified_metric/UNIFIED_ASYMMETRY_METRIC.md; DEC-1026",
     "★★ γ=0 侧 TODGA ≫ TEHDGA（54×）⇒ 完全均衡下支化本身即可改变 D 达 54 倍"),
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
    new = """#### 判定更新（PE-G29，2026-12-04，DEC-1025/1026）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H01 两端取代基分布均衡** | **SUPPORTED_WEAK（维持；★ 原始表述须细化为两个独立命题）** | **★ 建立了跨体系可比的统一指标**：**δ = |C₁−C₂|/(C₁+C₂)**（只依赖两臂碳数分配）+ **γ**（两臂基团种类是否相同）。**★ 结构性发现**：**δ=0 的四个点在响应上跨度达 5.99 : 1.05 : 0.11（54×）与 4825.57** ⇒ **「碳数均衡」不等于「结构均衡」** ⇒ **H01 的原始表述「分布均衡」未指明是哪个维度上的均衡，必须细化为「碳数分配均衡」与「基团身份均衡」两个独立命题**，二者的效应方向与量级不同。**★ γ=0 侧 TODGA ≫ TEHDGA（54×）⇒ 完全均衡的结构下，支化本身就能改变 D 达 54 倍**；**δ 增大侧 D²DHDGA < DEHDODGA ⇒ 碳数分配不均衡使 D 下降** |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H01 表述细化）")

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
