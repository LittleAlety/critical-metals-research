#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1017.py — 记录 Ellis 2020 对 H06 的直接答案（DEC-1017）+ 台账 C493-C495
============================================================
CALIBER_CARD
  C  Context      : Ellis et al. 2020 是 H06（镧系收缩结合增益与配位应变竞争）的目标文献，
                    其 `new_data_required` 为「deformation energies and comparable complex
                    geometry」，而该文正是「萃取 + XAS + DFT」跨镧系系列，
                    并给出应变能与协调能的分离。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 一条 DEC + 三条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1017.py
"""
import re

DECS = [
    ("DEC-1017",
     "【★★★★★★ ★ H06 获得直接答案：收缩的结合增益与配位应变确实竞争，"
     "且竞争结果是非线性的】 "
     "**Ellis, Brigham, Delmau, Ivanov, Williams, Vo, Reinhart, Moyer, Bryantsev, "
     "「“Straining” to Separate the Rare Earths: How the Lanthanide Contraction "
     "Impacts Chelation by Diglycolamide Ligands」, *Inorg. Chem.* 2020, 59, "
     "DOI `10.1021/acs.inorgchem.6b02156`**（ORNL + 阿贡 + 匹兹堡；scihub 获取）。"
     "**★ 方法**：液-液萃取 + **溶液相 XAS** + **DFT**，**跨镧系系列**。"
     "**★ 摘要原句**：「**An interplay between steric strain and coordination energies "
     "apparently gives rise to a nonlinear trend in discriminatory lanthanide ion "
     "complexation across the series.**」"
     "**★ 关键判据**："
     "**① Figure 5b**：**TMDGA 配体的应变能 ΔΔE_strain(La/Ln) 对离子半径呈「二次依赖」**"
     "（原文：\"reveals a **quadratic dependence** on the ionic radius\"）；"
     "**② Figure 5a**：**预测的水相选择性 ΔΔG_aq(La/Ln) 对 1/r**，La 0 → Lu ≈ **8.8 kcal/mol**；"
     "**③ 机制原句**：「A steeper increase in ΔΔE_strain for smaller Ln(III) is consistent with "
     "the predicted nonlinear increase in the Ln(III) binding affinity with decreasing the size "
     "of the metal ion and **diminished ability of DGA to separate this group of Ln(III)**」"
     "⇒ **收缩越强 ⇒ 结合增益越大，但配位应变也涨得更快 ⇒ 重稀土端的分离能力反而下降**。"
     "**④ Table 2（NBO，印刷表格 L2）**：每个配体的总二阶稳定化能 "
     "**La 148.4 → Eu 164.8 → Lu 183.4 kcal/mol**（酰胺氧 120.0/133.7/149.7 + 醚氧 28.4/31.1/33.7）"
     "⇒ **收缩的结合增益 = +35.0 kcal/mol（+23.6%）**；"
     "**而 Ln 上的电荷反而下降（+2.19 → +2.13 → +2.07）**。"
     "**⑤ 该文确认液相中的物种为同配位 [Ln(DGA)₃]³⁺（XAS + 已发表的 [Eu(TODGA)₃]³⁺ 对照）**。"
     "**★ 对 H06 的意义**：H06 的原始定义「镧系收缩结合增益与配位应变竞争」"
     "**在本项目可及的外部文献中得到了明确的机制层支持**，"
     "且**给出了可比的量**（应变能 ΔΔE_strain、协调能 ΔΔG_aq、Ln−O 键长、Ln 电荷）"
     "—— 正是 H06 的 `new_data_required` 所要求的「deformation energies and "
     "comparable complex geometry」。"
     "**★ 边界**：该文用 **TODGA（对称）与 TMDGA（三甲基）**，**不是本项目的 LI（DMDODGA）**；"
     "介质为 **HCl（1/3/5 M）+ Exxal 12/Isopar L**（本项目为 3 M HNO₃ + 辛醇-煤油）"
     "⇒ **数值不可直接比较，机理与「曲线形状」的结论可参照**。",
     "PLAN_E/g23_strain2020/",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C493",
     "★ Ellis 2020 的 ΔΔE_strain（应变能）与 ΔΔG_aq（预测选择性）判据："
     "应变能对离子半径呈**二次依赖**；ΔΔG_aq(La/Ln) 对 1/r，La 0 → Lu ≈ 8.8 kcal/mol",
     "OBSERVED（印刷图内读数 + 正文引文，L1/L2）",
     "PLAN_E/g23_strain2020/ellis2020_h06_criteria.csv; DEC-1017",
     "★★ **H06 的「收缩增益 vs 配位应变竞争」的直接证据**；"
     "★ 收缩越强 ⇒ 结合增益越大但应变涨更快 ⇒ 重稀土端分离能力下降"),
    ("C494",
     "★ Ellis 2020 Table 2（NBO）：每配体总二阶稳定化能 La 148.4 → Eu 164.8 → Lu 183.4 kcal/mol"
     "（酰胺氧 120.0/133.7/149.7 + 醚氧 28.4/31.1/33.7）；Ln 上电荷 +2.19 → +2.13 → +2.07",
     "OBSERVED（印刷表格逐格读取，L2）",
     "PLAN_E/g23_strain2020/ellis2020_fulltext.txt; DEC-1017",
     "★ 收缩的**结合增益 +35.0 kcal/mol（+23.6%）**，而 Ln 电荷反而下降"),
    ("C495",
     "★ Ellis 2020 确认液相萃取体系中的物种为同配位 [Ln(DGA)₃]³⁺（XAS + 已发表 [Eu(TODGA)₃]³⁺ 对照）",
     "OBSERVED（正文明示，L2）",
     "PLAN_E/g23_strain2020/ellis2020_key_quotes.csv; DEC-1017",
     "★ 与本项目 H08 的 n≈3 一致（独立来源）；★ 该文用 TODGA/TMDGA，介质为 HCl"),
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
    new = """#### 判定更新（PE-G23，2026-12-04，DEC-1017）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H06 收缩增益 vs 配位应变** | **PENDING（维持；★ 获得直接的机制层证据与可比的量）** | **★ Ellis et al. 2020 (Inorg. Chem., ORNL)** 用**萃取 + 溶液相 XAS + DFT** 跨镧系给出：**① 应变能 ΔΔE_strain 对离子半径呈二次依赖**；**② 预测选择性 ΔΔG_aq(La/Ln) 对 1/r**（La 0 → Lu ≈ 8.8 kcal/mol）；**③ 机制**「收缩越强 ⇒ 结合增益越大，**但应变涨得更快 ⇒ 重稀土端分离能力下降**」；**④ Table 2（NBO）**：每配体总稳定化能 **La 148.4 → Eu 164.8 → Lu 183.4 kcal/mol**（增益 +35.0），**Ln 电荷反而 +2.19 → +2.07**。**★ 这正是 H06 的 `new_data_required`（deformation energies + comparable complex geometry）所要求的量**。**边界**：该文用 TODGA/TMDGA、HCl 介质 ⇒ 数值不可直接比较，机理与曲线形状可参照 |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H06）")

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
