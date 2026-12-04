#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1135.py — 记录 H14 的彻查结果（DEC-1135~1137）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 彻查 H14 的 DL 缺口，发现：①术语冲突（MDE vs LOD）；
                    ②真正的 LOD 锚点在 BLINDING_PLAN 的 QC 规格里；
                    ③由该锚点算出 12/14 个点落在 QC 覆盖之外，且两端偏差方向相反。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账
  R  Reproduce    : python scripts/_append_dec1135.py
"""
import re

DECS = [
    ("DEC-1135",
     "【★★★★★★ ★★★ ★★ **术语冲突的发现：本项目有「可检出下限（MDE）」而【没有】「检测限（LOD）」** "
     "—— 二者名称相近但量纲与含义完全不同，且此前一直混淆】 "
     "**★ 彻查范围（可引用）**：**全仓库 1735 个文本文件**（跳过 .git/node_modules/__pycache__），"
     "扩展名 md/csv/txt/json/py/log/yml；关键词：检出限/定量限/检测限/LOD/LOQ/"
     "detection limit/censoring/n.d./bdl/ICP 方法/标线/加标回收/空白/RSD/不确定度/仪器型号。"
     "**★ 发现**：命中「可检出下限」的**全部是统计意义上的 MDE**"
     "（`outputs/c218/PREREGISTRATION_C218.md`：**可检出下限 |Δ| ≥ 0.05**，含「无先验」声明；"
     "`BLINDING_PLAN.md` 的 QC 规格），**而不是仪器意义的 LOD**。"
     "**★ 两者的区别（必须写清）**："
     "| 量 | 定义 | 单位 | 本项目 | 能否回答 H14 |"
     "|---|---|---|---|---|"
     "| **MDE（可检出下限）** | **统计设计能检出的最小效应量** | 无量纲（log）| **有**（|Δlogα| ≥ 0.05）| **不能** |"
     "| **LOD（检测限）** | **仪器能测到的最小浓度** | **浓度单位** | **未找到数值** | **正是所需** |"
     "**★ 为什么 MDE 不能回答 H14**：H14 问「异常高 D 是否来自检测限伪影」，"
     "这取决于**水相浓度是否接近仪器能测的下限**（LOD），"
     "而不是「设计能检出多大效应」（MDE）。**二者正交** —— "
     "**一个有 MDE 声明的设计，其数据仍可能整体位于 LOD 附近。**",
     "PLAN_E/g121_h14_dl/MDE_VS_LOD.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1136",
     "【★★★★★★ ★★★ ★★ **找到真正的 LOD 锚点，并由此证明本项目的 QC 覆盖不到 86% 的数据**】 "
     "**★ 锚点（`outputs/c218/BLINDING_PLAN.md` §4.2，逐字）**："
     "「空白（Blank）… **< 3×LOD**」；"
     "「低浓度 QC（Low）：**1 mM** La + 1 mM Nd + 1 mM Sm，**标称值 ±10%**」；"
     "「高浓度 QC（High）：**10 mM**，标称值 ±10%」。"
     "**⇒ 由此得到一个【可用的界】：1 mM 必须能测到 ±10% ⇒ LOD ≪ 1 mM。**"
     "**★ 用 C_feed = 3 mM（与 Liu 2022 的 3 mM 一致）算出各点的水相浓度**："
     "**La 2.34 mM、Ce 1.20 mM（两相均在 ≥1 mM）；"
     "但 Pr 0.76 mM、Nd 0.52 mM、Sm 89.6 µM、Eu 59.8 µM、Gd 38.0 µM、Tb 18.3 µM、"
     "Dy 13.4 µM、Ho 5.2 µM、Er 3.2 µM、Tm 3.1 µM、Yb 2.9 µM、Lu 2.2 µM** "
     "⇒ **12/14 个点的 C_aq < 1 mM（最低 QC）**"
     "（C_org 侧只有 La 1 个点低于 1 mM）"
     "⇒ **13/14 个点至少有一相 < 1 mM。**"
     "**★★ ⇒ 结论**：**QC 的「±10% 精度」保证只在 ≥1 mM 范围内成立，"
     "而本项目的 86% 的点在此范围之外** ⇒ **这是本项目数据质量的【系统性】问题，不是局部问题。**"
     "**★ 边界**：LOD 的**具体数值仍未知**（只知 ≪ 1 mM）⇒ 无法判定哪些点确实失效。",
     "PLAN_E/g121_h14_dl/H14_LOD_MATERIALITY.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1137",
     "【★★★★★★ ★★★ ★★ **偏差方向必须按代数算：两端的 D 偏移方向【相反】，"
     "因而不同 SF 的偏差方向也相反** —— 且此判读曾被我预写成错的】 "
     "**★ 代数（D = C_org / C_aq）**："
     "**① 高 D 端（C_aq 在 µM 量级）**：若 C_aq 因空白/噪声底被**托高** ⇒ "
     "**D 被【低估】**（分母偏大）；"
     "**② 低 D 端（C_org 在 µM 量级）**：若 C_org 被托高 ⇒ **D 被【高估】**（分子偏大）"
     "⇒ **两端方向相反。**"
     "**★ 对两个主 SF 的推论**："
     "**① SF(Lu/La) = 4826**：Lu 端 C_aq 2.2 µM（高风险）、La 端 2.34 mM（低风险）"
     "⇒ 若 Lu 的 D 被低估 ⇒ **SF 被【低估】⇒ 该值是保守的**；"
     "**② SF(Nd/Dy) = 9.47×**：Nd 端 C_aq 0.52 mM（临界）、Dy 端 13.4 µM（高风险）"
     "⇒ 若 Dy 的 D 被低估 ⇒ **比值被【高估】⇒ 该值可能是乐观的**。"
     "**★ ⇒ 关键结论**：**本项目的 SF 极值【不能一律视为「乐观」或「保守」】，须逐对分析** —— "
     "这与本项目此前的笼统说法（「高值可能被高估」）不同，是一个更精确的结论。"
     "**★ 一次自我纠正（DEC-1072 场景再现）**："
     "`pe_g123` 的判读段落**预写为**「高 D 端的 D 极可能被**高估**」，"
     "**而按 D = C_org/C_aq 的代数，C_aq 被托高 ⇒ D 被【低估】** ⇒ "
     "**方向写反了，已立即重写**。"
     "**★ ⇒ 教训**：**凡涉及「偏差方向」的判断，必须写出代数式再定符号** —— "
     "不能凭「高值看起来很好所以可能被高估」这种直觉。",
     "PLAN_E/g121_h14_dl/H14_LOD_MATERIALITY.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C610",
     "★★★ **术语冲突**：本项目有「**可检出下限（MDE）**」（`PREREGISTRATION_C218.md`："
     "|Δlogα| ≥ 0.05，统计设计的最小可检效应，无量纲），"
     "**但【没有】仪器「检测限（LOD）」的数值**（浓度单位）；二者正交、不可互替 "
     "⇒ **H14 需要 LOD，MDE 不能回答它**；已彻查 1735 个文本文件",
     "OBSERVED（全仓库检索）+ DERIVED（区分）",
     "PLAN_E/g121_h14_dl/MDE_VS_LOD.md; DEC-1135",
     "★★★ 解释了此前「搜不到 DL」的原因：搜到的恰是 MDE 的同义表述"),
    ("C611",
     "★★★ **由 QC 规格反推的界**（`BLINDING_PLAN.md` §4.2）：空白 < 3×LOD；"
     "低浓度 QC **1 mM ±10%** ⇒ **LOD ≪ 1 mM**；"
     "**用 C_feed = 3 mM 算出 12/14 个点的 C_aq < 1 mM**（重稀土段 Dy 13.4 µM → Lu 2.2 µM），"
     "**13/14 个点至少一相 < 1 mM** ⇒ **QC 的 ±10% 只覆盖 14% 的点** "
     "⇒ **数据质量的系统性问题**",
     "DERIVED（质量平衡 + 与 QC 比较）",
     "PLAN_E/g121_h14_dl/H14_LOD_MATERIALITY.md; DEC-1136",
     "★★ LOD 具体数值仍未知（只知 ≪1 mM）"),
    ("C612",
     "★★★ **偏差方向按代数算（且此前曾写反）**：D = C_org/C_aq ⇒ "
     "**高 D 端 C_aq 被托高 ⇒ D 被低估**；**低 D 端 C_org 被托高 ⇒ D 被高估** ⇒ 两端相反；"
     "**⇒ SF(Lu/La)=4826 若 Lu 端被低估则该值【保守】；"
     "SF(Nd/Dy)=9.47× 若 Dy 端被低估则该值【乐观】** "
     "⇒ **SF 极值不能一律视为乐观或保守，须逐对分析**",
     "DERIVED（代数 + 逐对推论）",
     "PLAN_E/g121_h14_dl/H14_LOD_MATERIALITY.md; DEC-1137",
     "★★ DEC-1072 场景再现：预写方向错，已重写；★ 偏差方向必须写代数再定符号"),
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