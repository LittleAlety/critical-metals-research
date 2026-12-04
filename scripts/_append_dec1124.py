#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1124.py — 记录完整 5×5 矩阵与整体排序重排（DEC-1124/1125/1126）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 补全 Gergoric 表的其余三列后，反转的规模远大于只提取两列时的判断。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账
  R  Reproduce    : python scripts/_append_dec1124.py
"""
import re

DECS = [
    ("DEC-1124",
     "【★★★★★★ ★★★ ★★ 补全 Gergoric 表的完整 5×5 矩阵 —— "
     "**0.01 → 0.05 M 之间发生「整体排序重排」：Solvent70 第 1→第 5、Toluene 第 5→第 1**】 "
     "**★ 完整矩阵（SF(Dy/Nd)，5 稀释剂 × 5 浓度，全部含 ±）**："
     "**Solvent 70** 39.0±1.1 / 6.2±0.6 / 4.8±0.4 / 4.4±0.6 / 2.5±0.4；"
     "**Hexane** 30.8±0.5 / 9.2±0.2 / 3.6±0.5 / 1.4±0.1 / 1.5±0.2；"
     "**Cyclohexanone** 14.4±0.6 / 11.8±0.3 / 12.1±0.6 / 3.8±0.5 / 1.8±0.2；"
     "**1-Octanol** 30.0±1.5 / 11.7±0.3 / 4.2±0.5 / 2.5±0.3 / 2.5±0.4；"
     "**Toluene** 14.0±0.7 / **18.4±0.3** / 14.2±0.2 / 7.4±0.4 / 2.2±0.2。"
     "**★ 逐浓度排序**："
     "**0.01 M**：Solvent70(39.0) > Hexane(30.8) > 1-Octanol(30.0) > Cyclohexanone(14.4) > "
     "Toluene(14.0)；"
     "**0.05 M**：**Toluene(18.4) > Cyclohexanone(11.8) > 1-Octanol(11.7) > Hexane(9.2) > "
     "Solvent70(6.2)**；"
     "**0.10 M**：Toluene(14.2) > Cyclohexanone(12.1) > Solvent70(4.8) > 1-Octanol(4.2) > "
     "Hexane(3.6)；"
     "**0.20 M**：Toluene(7.4) > Solvent70(4.4) > Cyclohexanone(3.8) > 1-Octanol(2.5) > "
     "Hexane(1.4)；"
     "**0.40 M**：Solvent70(2.5) = 1-Octanol(2.5) > Toluene(2.2) > Cyclohexanone(1.8) > "
     "Hexane(1.5)。"
     "**★ 排名轨迹**：**Solvent70 [1, 5, 3, 2, 1]**（跌到第 5 又回到第 1）；"
     "**Toluene [5, 1, 1, 1, 3]**（从第 5 升到第 1 并保持 3 个浓度）。"
     "**★ ⇒ 这不是「压缩」也不是「两对交换」，而是【整体重排】—— "
     "一个一阶维度（稀释剂身份）的排序被另一个维度（[L]）完全重排。**",
     "PLAN_E/g113_chalmers_sf/GERGORIC_FULL_5x5.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1125",
     "【★★★★★★ ★★★ ★★ 反转的规模与统计检验：**40 个「浓度对 × 稀释剂对」比较中 17 个反转（42%），"
     "其中 9 个两侧幅度均超过不确定度之和**】 "
     "**★ 方法**：对每对稀释剂、每对相邻浓度，判断「谁在前」是否改变；"
     "**并对每次反转检查「两个浓度处的差值是否都超过各自不确定度之和」** "
     "（否则可能只是噪声）。"
     "**★ 结果**：**17/40 = 42% 的反转**；**其中 9 个「两侧均超不确定度」**。"
     "**★ 9 个确证反转的清单**："
     "**Solvent70 vs Hexane**（0.01→0.05 换向，0.05→0.10 **又换回**）；"
     "**Solvent70 vs Cyclohexanone / 1-Octanol / Toluene**（均在 0.01→0.05 换向）；"
     "**Hexane vs Cyclohexanone / Toluene**（0.01→0.05）；"
     "**Cyclohexanone vs 1-Octanol**（0.20→0.40）；"
     "**1-Octanol vs Toluene**（0.01→0.05）。"
     "**★ ⇒ 其中最值得注意的是「Solvent70 在 0.01 M 时优于全部其余四个稀释剂，"
     "而在 0.05 M 时劣于全部四个」** —— 四处同时反转、且全部超不确定度 ⇒ "
     "**这是一次「一对一阶维度的整体否定」，不是局部扰动。**",
     "PLAN_E/g113_chalmers_sf/GERIGORIC_FULL_5x5.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1126",
     "【★★★★★ 方法学：**「矩阵的完整性」本身影响结论的强度** —— 只提取部分列会显著低估现象】 "
     "**★ 对比**：**只提取 2 列**（Solvent70 / Hexane，PE-G114）时，"
     "看到的是「两对之间交换 + 比值非单调（峰值 3.14×）」；"
     "**补齐 5 列**（PE-G115）后，看到的是**整体重排**："
     "**Solvent70 从第 1 跌到第 5、Toluene 从第 5 升到第 1、17/40 反转、9 个确证**。"
     "**★ ⇒ 同一个数据源的结论强度，取决于提取了几列。** "
     "**这不是「提取方法」的差异，而是「覆盖度」的差异。**"
     "**★ ⇒ 纪律**：**凡是「排序/反转」类结论，必须确认矩阵已完整覆盖该维度的全部取值**；"
     "**只覆盖部分取值时，结论只能表述为「在已覆盖的取值上……」。**"
     "**★ 本轮的两次判读纠正（DEC-1123 的「压缩」→「反转」；本轮的「2 个非单调」→「3 个非单调」）"
     "都属于同一类问题：判读文字没有跟随数据的范围变化。**",
     "PLAN_E/g113_chalmers_sf/GERGORIC_FULL_5x5.md",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C599",
     "★★★ **Gergoric 2017 完整 5×5 矩阵**（SF(Dy/Nd)，每格带 ±）："
     "**0.01→0.05 M 之间发生【整体排序重排】** —— Solvent70 第 1→第 5、Toluene 第 5→第 1；"
     "排名轨迹 Solvent70 [1,5,3,2,1]、Toluene [5,1,1,1,3]；"
     "**5 个稀释剂中 3 个自身非单调**（Hexane 末端回升、Cyclohexanone 回升、Toluene 峰值 @0.05 M）",
     "OBSERVED（PDF 文本层 Table 2 全 5 列，逐格含不确定度）",
     "PLAN_E/g113_chalmers_sf/GERGORIC_FULL_5x5.md; DEC-1124",
     "★★★ **统一结论「维度间交互」最强的单条证据**"),
    ("C600",
     "★★★ **反转的统计**：40 个「浓度对 × 稀释剂对」比较中 **17 个反转（42%）**，"
     "**其中 9 个两侧幅度均超过不确定度之和**；"
     "**最强者：Solvent70 在 0.01 M 优于全部其余四个稀释剂、而在 0.05 M 劣于全部四个**"
     "（四处同时反转且全部超不确定度）⇒ **一对一阶维度的整体否定，非局部扰动**",
     "DERIVED（逐对换向检验 + 不确定度判据）",
     "PLAN_E/g113_chalmers_sf/GERGORIC_FULL_5x5.md; DEC-1125",
     "★★ 排除「噪声」解释"),
    ("C601",
     "★ **方法学：「矩阵的完整性」本身影响结论强度** —— 只提取 2 列时看到「两对交换 + 尖峰」，"
     "补齐 5 列后看到「整体重排」⇒ **同一数据源的结论强度取决于覆盖度**；"
     "**纪律：凡「排序/反转」类结论必须确认矩阵完整覆盖该维度全部取值**",
     "DERIVED（方法学）",
     "PLAN_E/g113_chalmers_sf/GERGORIC_FULL_5x5.md; DEC-1126",
     "★★ 只覆盖部分取值时，结论只能表述为「在已覆盖的取值上……」"),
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