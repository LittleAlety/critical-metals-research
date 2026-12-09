#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec956.py — 记录 H02/H01 的重新检验结果（DEC-956~958）+ 台账 C432-C434
============================================================
CALIBER_CARD
  C  Context      : 用 Mowafy 的 10 配体做支化 × 链长因子分解，得到 H02 的决定性证据，
                    并查清 H01 与 H02 是否为同一对比。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账 + H02 判定依据更新
  R  Reproduce    : python scripts/_append_dec956.py
"""
import re

DECS = [
    ("DEC-956",
     "【★★★★★ H02 的决定性证据：支化效应按金属对符号不同，是「改变曲线形状」而非「平移曲线」】 "
     "用 Mowafy 2014 的 **10 个配体**（正构 TBDGA/THDGA/TODGA/TDDGA；一端支化 "
     "TIBDGA/T2EHDGA/DMDPhDGA；两端支化 DMDODGA/DIBDODGA/D2EHDODGA）做因子分解，"
     "以「同链长正构配体为基准」的 ΔlogD 为响应。**★ DMDODGA 相对 TODGA 的 ΔlogD 按金属对符号不同**："
     "Nd/Dy **−0.2049**、Sm/Eu **−0.2003**、Eu/Gd **−0.1238**、Lu/La **+0.0062**、"
     "Lu/Dy **+0.1039**、La/Nd **+0.3026** ⇒ **正 2 / 负 3 / 近零 1**。"
     "**⇒ 支化的效应不是系统性平移选择性曲线，而是按金属对改变曲线的形状**"
     "（有的变陡、有的变缓、有的不变）⇒ **「支化」不构成一个可分离的一维变量，无法归因**。"
     "**★ 这与 H09（Eu/Gd 反转）的逻辑同源：方向随条件翻转 ⇒ 不可归因于结构。**"
     "**★ H02 判定维持 NOT_IDENTIFIABLE，但理由从「效应依赖链长」升级为"
     "「效应符号随金属对翻转」——后者更强。**",
     "PLAN_D/analysis/D05_structure_condition/h01_h02_interaction.csv",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-957",
     "【★★★★★ 「支化」被证明至少含两个因子：端数 与 支化基团本身】 "
     "C8 处**同为「两端支化」**的三个配体，支化效应却相差数倍："
     "**DMDODGA（甲基×2）−0.2049**、**DIBDODGA（异丁基×2）−0.0628**、"
     "**D2EHDODGA（2-乙基己基×2）−0.0684**（相对 TODGA）⇒ 相差 **3.3 倍**。"
     "**⇒ 「支化端数」不足以刻画支化效应；支化基团的体积/极性同样在起作用。**"
     "**⇒ H02 的原始表述「支化距离/程度」过粗**，实际至少是"
     "**「支化端数」×「支化基团性质」**两个因子。"
     "**★ 另注**：DMDODGA（甲基）是极端值，且**正是本项目的 LI 配体**；"
     "这提示本项目此前归入「结构效应」的 9.47× 里，"
     "可能混有「甲基 ↔ 辛基」这一**特殊对比**的贡献，而不只是「两端取代基不对称」。",
     "PLAN_D/analysis/D05_structure_condition/h02_branch_taxonomy.csv",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-958",
     "【★★★★★ H01 与 H02 不是同一个对比（口径对齐澄清，DEC-921 的又一实例）】 "
     "**量 A（项目核心，H01）**：Liu2020/Liu2022 的 **LI(=DMDODGA，对称，两端等价) vs LII"
     "（不对称，两端不等价）**，Lu/La = **9.47×**；条件 3 M HNO₃/[L]=0.024 M/1-辛醇-煤油。"
     "**量 B（H02 参照）**：Mowafy 的 **TODGA(2×辛基) vs DMDODGA(2×甲基+2×辛基)**，"
     "Lu/La = **1.06×**（几乎无效应）；条件 1.5 M HNO₃/0.1 M/甲苯/O:A=1:1/25±0.5 °C。"
     "**★ 两者不可相减**：配体不同、条件不同、文献不同；"
     "**量 B 不能否定量 A**。"
     "**★ 更重要的是两组对比改变的不是同一个维度**："
     "量 B 改的是「**支化基团大小**（甲基↔辛基）而两端仍等价」；"
     "量 A 改的是「**两端是否等价**」而支化程度不是控制变量。"
     "**⇒ H01 与 H02 是两个不同假说，判定分别维持**（H01 PENDING / H02 NOT_IDENTIFIABLE）。"
     "**★ 教训**：看到「同为 DMDODGA 的配体」就以为在讨论同一对比，是**配体名相同≠对比相同**；"
     "**必须同时核对「改的是哪个维度」**",
     "scripts/pd_h01_h02_interact.py",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C432",
     "★ DMDODGA 相对 TODGA 的 ΔlogD 按金属对符号不同：Nd/Dy −0.2049、Sm/Eu −0.2003、"
     "Eu/Gd −0.1238、Lu/La +0.0062、Lu/Dy +0.1039、La/Nd +0.3026（正2/负3/近零1）",
     "OBSERVED（Mowafy 2014 Table 1 换算）",
     "PLAN_D/analysis/D05_structure_condition/h01_h02_interaction.csv; DEC-956",
     "⇒ 支化改变选择性曲线的**形状**而非平移 ⇒ H02 不可归因的决定性证据"),
    ("C433",
     "★ C8 处同为两端支化的三配体支化效应相差 3.3 倍：DMDODGA(甲基) −0.2049 / "
     "DIBDODGA(异丁基) −0.0628 / D2EHDODGA(2-乙基己基) −0.0684",
     "OBSERVED（同上）",
     "PLAN_D/analysis/D05_structure_condition/h02_branch_taxonomy.csv; DEC-957",
     "⇒ 支化含「端数」与「基团性质」两个因子"),
    ("C434",
     "★ 链长主效应（正构系列 C4→C12，支化恒 0）：ΔlogD(Nd/Dy) 0.510→0.295 的对应 log "
     "差 −0.2376；支化效应 C4 处 −0.2426 vs C8 处 −0.1017（比 2.4×）",
     "DERIVED（因子分解）",
     "scripts/pd_h02_redo.py; DEC-956",
     "★ 每格 n=1 ⇒ 仅确定性分解，无显著性检验"),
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

    # --- 判定表：更新 H02 的依据 ---
    p3 = "PLAN_C/PLAN_C_COMPLETION_REPORT.md"
    t3 = open(p3, encoding="utf-8").read()
    anchor = "#### 新增可引用事实（不改变判定，但可供后续引用）"
    new = """#### 判定依据更新（PE-G03，2026-12-04，DEC-956~958）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H02 支化距离/程度** | **NOT_IDENTIFIABLE（维持）** | **依据升级**：不只是「效应依赖链长」，而是 **支化的 ΔlogD 按金属对符号不同**（Nd/Dy −0.2049、Sm/Eu −0.2003、Eu/Gd −0.1238、Lu/La +0.0062、Lu/Dy +0.1039、La/Nd +0.3026）⇒ 支化**改变选择性曲线的形状而非平移曲线** ⇒ 不构成可分离的一维变量。另：**「支化」至少含「端数」与「基团性质」两个因子**（同为两端支化的三配体效应相差 3.3 倍）|
| **H01 两端取代基均衡** | **PENDING（维持）** | **口径澄清**：H01 的 9.47× 是「对称 LI vs 不对称 LII」，H02 的参照是「TODGA vs DMDODGA（两端仍等价）」⇒ **两者改的不是同一维度，不可相减**（DEC-958）|

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H02 依据升级、H01 口径澄清）")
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
