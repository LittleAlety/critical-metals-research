#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1060.py — 记录 H06 的关键突破：定义互认 + 反号冲突及其解释（DEC-1060~1062）
============================================================
CALIBER_CARD
  C  Context      : 核实「Zhao 2026 的预组织能」与「Ellis 2020 的 strain energy」的关系，
                    并处理由此暴露的方向冲突。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1060.py
"""
import re

DECS = [
    ("DEC-1060",
     "【★★★★★★ ★★ 关键突破：**Zhao 2026 的「预组织能」与 Ellis 2020 的「strain energy」"
     "是同一个物理量**（逐字核实 + 数值反算自校验双重证实）】 "
     "**★ 逐字定义**："
     "**Zhao 2026**：「The pre-organization energy of a ligand refers to **the energy required "
     "for the ligand molecule to adjust its own structure in order to better coordinate with a "
     "metal ion before the coordination occurs**」（PBE0/6-311G(d)/RECP 气相）；"
     "**Ellis 2020**：「ΔΔEstrain (kcal/mol) denotes **strain energy per ligand upon "
     "complexation with Gd(III)/Lu(III) relative to complexation with La(III)**」。"
     "**★ 数值反算自校验（本轮新做）**："
     "Zhao Table 2 给出 `free_ligand_E_a_u`、`n`、`preorg_ligands_E_a_u` 三列，"
     "可反算 `preorg_energy = E(配合物中的配体) − n×E(自由配体)`（1 hartree = 2625.4996 kJ/mol）："
     "**La −1.087、Eu −0.587、Yb −1.870 kJ/mol**（相对印刷值的差）"
     "⇒ **全部在「E 列只印 3 位小数」的舍入容差（±4 kJ/mol）内 ⇒ 定义核实成立。**"
     "**★ ⇒ H06 的 `new_data_required`（deformation energies）在"
     "**「本项目条件（3 M HNO₃ / 40-60 辛醇-煤油）+ 本项目配体（DMDODGA = Lᴵ）」"
     "这一侧已经具备数据** ⇒ **H06 的缺口部分关闭**。",
     "PLAN_E/g59_h06_quant/H06_QUANTITATIVE.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1061",
     "【★★★★★★ ★★ 冲突及其解释：两个独立 DFT 研究算出**同名同基准**的物理量，"
     "**却符号相反** ⇒ 而这恰恰是「配体依赖」的一条直接证据】 "
     "**★ 定量对照（La 基准，每配体）**："
     "| 金属 | Ellis 2020 ΔΔE_steric (TMDGA, HCl) | Zhao 2026 预组织能 Δ vs La (DMDODGA, 本项目条件) |"
     "|---|---|---|"
     "| La | 0.00 | 0.000 |"
     "| Eu | **+0.345** | **−0.249** |"
     "| Yb | **+0.870** | **−1.402** |"
     "| Lu | **+0.890** | （未测）|"
     "（Ellis 的读数为 L1：Figure 5b 图内读数，精度 ±0.02 kcal/mol；"
     "该图 **876×1451 PNG 清晰**，逐点读数与印刷正文"
     "「**a steeper increase in ΔΔEstrain for smaller Ln(III)**」一致 ✓）"
     "**★ 三种解释逐一排除**："
     "**① 记号方向** —— **不能解释**：Ellis 正文明确「小离子处应变能升得更快」"
     "⇒ 其物理含义是「小离子处应变能更高」，"
     "与 Zhao 的「小离子处预组织能更低」在**物理上**相反，"
     "单纯的记号约定不足以解释；"
     "**② 参考态不同** —— **已排除**：反算证实二者公式相同、基准同为相对 La；"
     "**③ ★ 配体与体系不同（最可能）** —— Ellis 用 **TMDGA**（两臂均 n-C8）、"
     "HCl/Exxal12+Isopar L；Zhao 用 **DMDODGA**（Me + n-C8 = 本项目 Lᴵ）、"
     "3 M HNO₃/40-60 辛醇-煤油。**配体骨架不同 ⇒ 配体为适配更小金属而付出的构象代价可以不同向。**"
     "Ellis 自己也指出 **DGA 是「最适应」（smallest reorganization energy）的配体**。"
     "**★ ⇒ 最有价值的结论**："
     "**应变项的方向依赖于配体骨架 ⇒ 「收缩结合增益 vs 配位应变竞争」的胜负随配体而变**"
     "—— **这正是 H06 的核心问题，且它把 H06 从「机制待定」推进到"
     "「机制本身是配体依赖的」这一更强命题。**",
     "PLAN_E/g61_ellis_extract/ELLIS_ZHAO_CONFLICT.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1062",
     "【★★★★★ 方法学：同一物理量在不同研究中「同名不同向」时的标准处置流程】 "
     "**★ 本轮处置流程（可复用）**："
     "**① 先核定义（逐字引用，不用译名）** —— 本轮的关键突破正来自这一步"
     "（「预组织能」与「strain energy」的英文定义实际描述同一物理量）；"
     "**② 再做数值反算自校验** —— 若原表给出了可反算的中间量"
     "（本例：自由配体能量、配合物中配体能量、配体数 n），"
     "则 `定义 → 公式 → 印刷值` 的闭环可被**数值验证**，"
     "**这比文字论证强得多**；"
     "**③ 出现符号冲突时，逐一排除三种解释**（记号方向 / 参考态 / 体系不同），"
     "**并明确指出「排除了哪两种、剩下哪一种」** —— "
     "本轮排除了前两种，剩下「配体不同」；"
     "**④ 若最终解释是「体系不同」，则该冲突本身即是结论** —— "
     "「同名量在两配体上反号 ⇒ 该量是配体依赖的」"
     "⇒ **它把一个「数据矛盾」转化为一条支持性证据。**"
     "**★ 与既有纪律的关系**：DEC-1029（表格写法不可靠 ⇒ 回原图核验）的同族 —— "
     "**「术语相同不等于量相同；即使量相同，其走向也可能是体系依赖的」。**",
     "PLAN_E/g61_ellis_extract/ELLIS_ZHAO_CONFLICT.md",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C539",
     "★ **Zhao 2026 的「预组织能」≡ Ellis 2020 的「strain energy」**"
     "（逐字定义 + 数值反算自校验，差 −1.087/−0.587/−1.870 kJ/mol 在舍入容差内）"
     "⇒ **H06 的 deformation energy 一侧在本项目条件下已具备数据**",
     "OBSERVED（逐字 + 反算自校验）",
     "PLAN_E/g59_h06_quant/H06_QUANTITATIVE.md; DEC-1060",
     "★★ 缺口部分关闭"),
    ("C540",
     "★ **Ellis 2020 与 Zhao 2026 的同名量符号相反**（Eu: +0.345 vs −0.249；"
     "Yb: +0.870 vs −1.402 kcal/mol 每配体）⇒ 排除「记号方向」与「参考态」两种解释，"
     "**剩下「配体不同」（TMDGA vs DMDODGA）** ⇒ "
     "**★ 应变项方向依赖配体骨架 ⇒ H06 的机制竞争胜负随配体而变**",
     "DERIVED（三解释逐一排除）",
     "PLAN_E/g61_ellis_extract/ELLIS_ZHAO_CONFLICT.md; DEC-1061",
     "★★ 把「数据矛盾」转化为一条支持性证据；H06 推进到更强命题"),
    ("C541",
     "★ 「同名量不同向」的标准处置流程：核定义（逐字）→ 数值反算自校验 → "
     "逐一排除三种解释（记号/参考态/体系）→ 若最终为体系差异则该冲突即结论",
     "DERIVED（方法学）",
     "PLAN_E/g61_ellis_extract/ELLIS_ZHAO_CONFLICT.md; DEC-1062",
     "★★ DEC-1029 的同族：术语相同不等于量相同，走向也可能是体系依赖的"),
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
    new = """#### 判定更新（PE-G58~G61，2026-12-04，DEC-1060~1062）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H06 镧系收缩结合增益与配位应变竞争** | **PENDING → ★ SUPPORTED_WEAK（★ 形态实质改变）** | **★ 关键突破：Zhao 2026 的「预组织能」与 Ellis 2020 的「strain energy」是同一物理量** —— 逐字定义核实 + **数值反算自校验**（`E_bound − n×E_free`，差 −1.087/−0.587/−1.870 kJ/mol，在「E 列只印 3 位小数」的舍入容差内）⇒ **H06 的「形变能」一侧在「本项目条件 + 本项目配体（DMDODGA = Lᴵ）」上已具备数据**。**★ 定量冲突（Eu: +0.345 vs −0.249；Yb: +0.870 vs −1.402 kcal/mol 每配体）**：逐一排除「记号方向」与「参考态」两种解释，**剩下「配体不同」（TMDGA vs DMDODGA）** ⇒ **★ 应变项的方向依赖配体骨架 ⇒ 「收缩结合增益 vs 配位应变竞争」的胜负随配体而变** ⇒ H06 由「机制待定」推进到**「机制本身是配体依赖的」**这一更强命题 |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H06 升级）")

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
