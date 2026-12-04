#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1118.py — 记录 Kajan 热力学与焓熵补偿（DEC-1118~1120）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 提取 Kajan 2021 的热力学表，发现强焓熵补偿，
                    并由此得出两条关于温度的可检验推论。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账
  R  Reproduce    : python scripts/_append_dec1118.py
"""
import re

DECS = [
    ("DEC-1118",
     "【★★★★★★ ★★ 温度维度作为「第三个单变量隔离」在本数据源上**不成立** —— "
     "且必须区分「温度改变驱动力」与「温度改变选择性排序」两件事】 "
     "**★ Kajan 2021 的温度设计**：**288 / 298 / 308 K 三点**（表 1），"
     "由此得到逐稀释剂的 ΔH/ΔS ⇒ **温度维度被系统研究**。"
     "**★ 但「温度维度」有两种完全不同的含义，不可混用**："
     "**① 「温度改变热力学驱动力」** —— 由 ΔH/ΔS 刻画，**该文有**；"
     "**② 「温度改变选择性的排序/交叉」** —— 需要**每个温度下的完整 D/SF 曲线**，"
     "**而该文未给逐温度的 D/SF 表**（只有 298 K 的斜率与热力学量）。"
     "**★ ⇒ 温度维度作为「单变量隔离」的第三个案例，在本数据源上不成立** —— "
     "缺的是**「逐温度 × 逐稀释剂 × 逐金属的 D/SF」矩阵**。"
     "**★ 这与此前两个案例的对照**："
     "酸根（Narita 2013）有逐酸度的 E%（✓ 可隔离）；"
     "稀释剂（Kajan 2021 的 n 表）有逐稀释剂的 n（✓ 可隔离）；"
     "**温度则只有热力学量，没有逐温度的选择性**（✗ 不可隔离）。"
     "**★ ⇒ 「维度隔离」不是有数据就能做，还要看数据是否在「同其他维度下」覆盖该维度。**",
     "PLAN_E/g108_kajan_diluent/KAJAN_THERMO.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1119",
     "【★★★★★★ ★★★ ★★ 强焓熵补偿：**ΔH 的 5.5 倍差异被熵抵消，真实驱动力只差 1.7 倍** —— "
     "一次避免了「表面差异」误导的方法学案例】 "
     "**★ 数据（Kajan 2021，23 个稀释剂）**："
     "**ΔH 跨度 103.6 kJ/mol**（−126.7（Hexane）… −23.1（2-Octanone），**比值 5.48×**）；"
     "**ΔS 跨度 284.2 J/mol/K**（−273.9 … **+10.3**，**符号不一致**）；"
     "**ΔG 跨度仅 24.6 kJ/mol**（−48.4 … −23.8，**比值 1.72×**）；"
     "**★ ΔH 与 ΔS 的 Pearson r = +0.997（n=23）⇒ 强焓熵补偿**。"
     "**★ ⇒ 若直接报「烷烃的萃取放热是 2-Octanone 的 5.5 倍」，会严重误导** —— "
     "**焓的大幅差异几乎全部被熵抵消，真实驱动力只差 1.7 倍。**"
     "**★ ⇒ 方法学纪律（本项目新增）**：**凡报告 ΔH/ΔS 的差异，必须先查焓熵补偿**"
     "（计算 ΔH–ΔS 的相关系数）；**若 |r| > 0.9，则 ΔH 与 ΔS 的单独解读不可靠，"
     "只能用 ΔG 讨论「驱动力」。**"
     "**★ 附带的一条真发现**：**ΔS 的符号不一致**（2-Octanone 是**唯一 ΔS > 0** 的稀释剂）"
     "⇒ **该体系里存在「熵驱动」的个案**，而其余 22 个都是焓驱动 —— "
     "这本身是「驱动力类型随介质改变」的一个实例。",
     "PLAN_E/g108_kajan_diluent/KAJAN_COMPENSATION.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1120",
     "【★★★★★★ ★ 温度维度的两条**可检验推论**（基于 van't Hoff 外推，明确标注为推论而非实测）】 "
     "**★ 方法**：ΔG(T) = ΔH − T·ΔS（van't Hoff 假设 ΔH/ΔS 在 288–308 K 内恒定）；"
     "**只用于排序判断，不用于数值结论**。"
     "**★ 推论①（排序改变）**：**2-Octanone 是唯一 ΔS > 0 的稀释剂** ⇒ "
     "随温度升高所有其他稀释剂都变弱、**只有它变强**（ΔG：−26.1 → −26.2 → −26.3 kJ/mol）"
     "⇒ **它的排名随温度上升**（288 K 第 13 位 → 308 K 第 11 位）"
     "⇒ **完整排序在三个温度下不相同**（288 vs 298 有 4 处交换、288 vs 308 有 4 处）。"
     "**★ 推论②（差异压缩）**：**最强与最弱的 ΔG 跨度随温度缩小**"
     "（288 K 26.6 → 298 K 24.7 → 308 K 22.7 kJ/mol）"
     "⇒ **升温削弱「稀释剂」这一维度的效应幅度** ⇒ "
     "**★ 这为统一结论增加一层：不仅维度间有交互，各维度的「相对权重」也随条件改变。**"
     "**★ 边界（必须守着）**：①这是 van't Hoff 外推，**不是逐温度实测**；"
     "②交换发生在排序中部（ΔG 彼此相差 <2 kJ/mol 的醇/酮之间）⇒ **幅度小、易受误差影响**；"
     "③该文未给逐温度 D/SF ⇒ **推论未经独立检验**（DEC-1118 已记录该缺口）。",
     "PLAN_E/g108_kajan_diluent/KAJAN_COMPENSATION.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C593",
     "★ **温度维度不可作为第三个单变量隔离**（Kajan 2021）：该文有 288/298/308 K 三点与"
     "逐稀释剂 ΔH/ΔS，但**没有逐温度 × 逐稀释剂 × 逐金属的 D/SF 矩阵** ⇒ "
     "只能回答「温度改变驱动力」，不能回答「温度改变选择性排序」；"
     "**⇒ 维度隔离需要「在他维固定下覆盖该维」的数据**",
     "OBSERVED（表结构核查）",
     "PLAN_E/g108_kajan_diluent/KAJAN_THERMO.md; DEC-1118",
     "★★ 三个维度：酸根 ✓ 可隔离 / 稀释剂 ✓ 可隔离 / 温度 ✗ 不可隔离"),
    ("C594",
     "★★ **强焓熵补偿（r = +0.997，n=23）**：ΔH 跨度 103.6 kJ/mol（**5.48×**）"
     "但 ΔG 跨度仅 24.6 kJ/mol（**1.72×**）⇒ **焓的大幅差异几乎全部被熵抵消**；"
     "**★ 新纪律：报告 ΔH/ΔS 差异前必须查补偿（|r|>0.9 则只能用 ΔG）**；"
     "★ 附带真发现：**2-Octanone 是唯一 ΔS > 0（熵驱动）的稀释剂**",
     "DERIVED（现算跨度和 + Pearson r）",
     "PLAN_E/g108_kajan_diluent/KAJAN_COMPENSATION.md; DEC-1119",
     "★★ 避免「表面差异」误导；★ 驱动力类型随介质改变的一个实例"),
    ("C595",
     "★ **温度维度的两条可检验推论（van't Hoff 外推，非实测）**："
     "①**2-Octanone 因 ΔS>0 随温度变强、排名上升**（288 K 第 13 → 308 K 第 11）"
     "⇒ 三温度完整排序不同；②**最强/最弱 ΔG 跨度随温度缩小**（26.6→24.7→22.7 kJ/mol）"
     "⇒ **升温削弱「稀释剂」维度** ⇒ 各维度的相对权重也随条件改变",
     "DERIVED（van't Hoff 外推）",
     "PLAN_E/g108_kajan_diluent/KAJAN_COMPENSATION.md; DEC-1120",
     "★★ 幅度小（中部交换 <2 kJ/mol）、未经独立检验 ⇒ 已标注为推论"),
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