#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1121.py — 记录 Gergoric 2017 的二维矩阵（DEC-1121~1123）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 找到带不确定度的 SF(稀释剂 × 浓度) 矩阵，并把「维度权重可变」
                    从外推推论变为实测结论。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账
  R  Reproduce    : python scripts/_append_dec1121.py
"""
import re

DECS = [
    ("DEC-1121",
     "【★★★★★★ ★★★ ★★ 新增数据源：Gergoric 2017 的 **SF(Dy/Nd) 二维矩阵**"
     "（5 稀释剂 × 5 浓度，**每格带 ± 不确定度**）】 "
     "**★ 文献**：M. Gergoric, C. Ekberg, M. Foreman et al., "
     "*Journal of Sustainable Metallurgy* **2017, 3(3), 638–645**，"
     "`10.1007/s40831-017-0122-8`（**Chalmers 开放获取**，9 页）。"
     "**★ Table 2（逐格，SF(Dy/Nd)）**："
     "**Solvent 70**：0.01 **39.0±1.1**、0.05 6.2±0.6、0.10 4.8±0.4、0.20 4.4±0.6、"
     "0.40 **2.5±0.4**；"
     "**Hexane**：0.01 **30.8±0.5**、0.05 9.2±0.2、0.10 3.6±0.5、0.20 1.4±0.1、"
     "0.40 **1.5±0.2**。"
     "**★ 该文表还含 1-Octanol / Cyclohexanone / Toluene 三列**（本轮只提取了两列，"
     "其余列待续；已在脚本中标注）。"
     "**★ 方向换算（DEC-921）**：该文用 **SF(Dy/Nd)**，本项目用 **SF(Nd/Dy)** ⇒ "
     "**互为倒数**；两者都是「Dy 更易萃取」，**方向一致，仅定义相反**。"
     "**★ 体系边界**：该文是 **NdFeB 磁体浸出液（真实料液，含 Fe/Al/Ni 基体）** "
     "⇒ 与本项目纯镧系体系不同，**不可数值合并**，只作结构性证据。",
     "PLAN_E/g113_chalmers_sf/GERGORIC_MATRIX.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1122",
     "【★★★★★★ ★★★ ★★ **实测**证实「两个维度的相对权重不是常数」，"
     "且其形式不是「单调压缩」而是「**排序反转 + 尖峰**」】 "
     "**★ ① 浓度维度的效应极大**：同一稀释剂内 SF(Dy/Nd) —— "
     "Solvent 70：**39.0 → 6.2 → 4.8 → 4.4 → 2.5**（单调下降，**15.6×**）；"
     "Hexane：**30.8 → 9.2 → 3.6 → 1.4 → 1.5**（**非单调**，末端回升，**20.5×**）。"
     "**★ ② 稀释剂间的比值非单调**：**1.27× → 1.48× → 1.33× → 3.14× → 1.67×**"
     "（0.01 → 0.40 M），**峰值 3.14× 出现在 0.20 M**（Solvent70 4.4 vs Hexane 1.4）。"
     "**★ ③ ★★★ 稀释剂排序在 0.05 M 处反转，并在 0.10 M 又反转回来**："
     "**0.01 M**：Solvent70 **39.0±1.1** > Hexane **30.8±0.5**（差 8.2，远超不确定度）；"
     "**0.05 M**：Hexane **9.2±0.2** > Solvent70 **6.2±0.6**（**反转**，差 3.0 远超 0.8）；"
     "**0.10 / 0.20 / 0.40 M**：Solvent70 重新领先（4.8>3.6、4.4>1.4、2.5>1.5）。"
     "**★ ⇒ 结论**：**「哪个稀释剂更好」不仅不是常数，而且在浓度轴上反转两次** "
     "⇒ **★ 这比 DEC-1120 的 van't Hoff 推论强得多**："
     "**DEC-1120 只是「推论级」（外推、无实测）**，"
     "**本数据是「实测级」（每格带不确定度，且反转幅度远超误差）。**"
     "**★ ⇒ 本项目统一结论由此获得一条「实测的二阶交互」证据**："
     "**稀释剂维度的排序随配体浓度反转**（这与 DEC-991 的「配体排序随浓度反转」同型，"
     "但**主体从「配体」换成了「稀释剂」**，说明该现象不是配体特有的）。",
     "PLAN_E/g113_chalmers_sf/GERGORIC_MATRIX.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1123",
     "【★★★★★★ 一次「结论先于数据」的即时纠正（DEC-1072 的**第三次**应用）】 "
     "**★ 事件**：`pe_g114_gergoric_matrix.py` 的判读段落**预写为**"
     "「稀释剂间的差距随浓度**压缩**（1.27× → 1.67×）」；"
     "**而实测数据显示比值是 1.27 → 1.48 → 1.33 → **3.14** → 1.67**，"
     "**即非单调、且有 3.14× 的尖峰** ⇒ **与「压缩」完全不符**。"
     "**★ 处置**：立即改写判据与结论文本 —— "
     "①把「是否压缩」的判据显式化为「比值序列是否单调」；"
     "②增加「逐浓度的稀释剂排序是否反转」这一检查；"
     "③结论改为「**非单调 + 排序反转 + 尖峰**」。"
     "**★ 纠错后的真实结论更强**：原本我预期「压缩」（一个较弱的表述），"
     "而数据给出的是「**反转两次**」—— **更强的表述**。"
     "**★ ⇒ 教训（第三次）**：**预写的结论不仅可能「过强」，也可能「过弱」或「方向错」** —— "
     "**都必须由数据重写，而不是把数据往结论上凑**。",
     "PLAN_E/g113_chalmers_sf/GERGORIC_MATRIX.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C596",
     "★★★ **新增数据源 Gergoric 2017**（*J. Sustainable Metallurgy* 3(3), 638–645，Chalmers 开放获取）："
     "**SF(Dy/Nd) 的二维矩阵（5 稀释剂 × 5 浓度，每格带 ±）** —— "
     "Solvent70 0.01→0.40 M：39.0±1.1 → 2.5±0.4（**15.6×**）；"
     "Hexane：30.8±0.5 → 1.5±0.2（**20.5×，且末端回升**）",
     "OBSERVED（PDF 文本层 Table 2，逐格含不确定度）",
     "PLAN_E/g113_chalmers_sf/GERGORIC_MATRIX.md; DEC-1121",
     "★★ 体系为 NdFeB 真实料液 ⇒ 不可数值合并；★ SF(Dy/Nd) 与本项目 SF(Nd/Dy) 互为倒数"),
    ("C597",
     "★★★ **实测的二阶交互（优于 DEC-1120 的外推推论）**：稀释剂间 SF 比值 "
     "**1.27 → 1.48 → 1.33 → 3.14 → 1.67**（非单调，峰值 3.14× @0.20 M）；"
     "**稀释剂排序在 0.05 M 处反转**（0.01 M：Solvent70 39.0>Hexane 30.8；"
     "0.05 M：Hexane 9.2>Solvent70 6.2，差 3.0 远超不确定度 0.8），0.10 M 起又反转回来 "
     "⇒ **「哪个稀释剂更好」在浓度轴上反转两次**",
     "DERIVED（逐浓度比值 + 排序检查 + 不确定度判据）",
     "PLAN_E/g113_chalmers_sf/GERGORIC_MATRIX.md; DEC-1122",
     "★★ 与 DEC-991「配体排序随浓度反转」同型，但主体换成稀释剂 ⇒ 非配体特有"),
    ("C598",
     "★ **DEC-1072 第三次应用**：预写结论「差距随浓度压缩」与实测（非单调 + 3.14× 尖峰 + 两次反转）"
     "完全不符，已即时重写判据与结论；**纠错后结论更强**（反转 > 压缩）⇒ "
     "**预写结论不仅可能过强，也可能过弱或方向错**",
     "DERIVED（纠错记录）",
     "PLAN_E/g113_chalmers_sf/GERGORIC_MATRIX.md; DEC-1123",
     "★★ 必须由数据重写，不得把数据往结论上凑"),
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