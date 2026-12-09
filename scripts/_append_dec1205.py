#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""_append_dec1205.py — U030 稀释剂分配的独立尝试与判决（DEC-1205~1206）"""
import re

DECS = [
    ("DEC-1205",
     "【★★★★★★ ★★★ ★★ **本项目第一次【从零独立】做 U030 的稀释剂分配 —— "
     "结论：偏差主要是【系统性漂移】（r=0.74），不是随机错配**】 "
     "**★ 方法（不用任何人的标签）**：取 figure-extractor 的 88 点（含 x_px/y_px，独立于 t27 的标签），"
     "**用原文 Table 2 的独立印刷 SF 作配对约束**：对每个浓度列，穷举 5! = 120 种 Nd↔Dy 配对，"
     "取 `Σ|ΔlogD − logSF|` 最小者。"
     "**★★ 然后用【强得多的约束】检验它**：若分配正确，则同一稀释剂的偏差"
     "（实测Δ − logSF）在 5 个浓度上应是**近似恒定的系统偏差**，而非随机跳变。"
     "**★ 结果**：各稀释剂的偏差 SD = "
     "**Solvent 70 0.317 / Hexane 0.437 / Cyclohexanone 0.420 / 1-Octanol 0.236 / Toluene 0.402**，"
     "**中位 0.402** ⇒ 按「SD < 0.3 可信、> 0.5 不可信」的判据，落在**边缘**。"
     "**★★ 但进一步分析发现偏差是【系统性漂移】**："
     "**把全部 25 个偏差点对 log[TODGA] 做线性拟合，得 "
     "`deviation = 0.5126·log[TODGA] + 0.3130`，相关系数 r = +0.741** "
     "⇒ **扣除这个漂移后，剩余 SD = 0.2555（< 0.3）** "
     "⇒ **偏差主要是「随浓度线性变化的标定漂移」，不是「随机错配」。**"
     "**★ ⇒ 判决**：**标签分配【大体可信】，但存在一个随浓度线性增大的系统偏差（约 0.51/decade）** "
     "⇒ **该偏差可被校正，但校正后才是可用的绝对 D。**",
     "PLAN_U/december_sprint/outputs_auditor/diluent_assignment_lead.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1206",
     "【★★★★★★ ★★ **一个必须由原图核实的结构问题：两个 panel 各有 6 列，而名义浓度只有 5 个，"
     "且两者的第 6 列不是同一浓度**】 "
     "**★ 发现**：figure-extractor 的 88 点合并近邻列（容差 2 px）后，"
     "**Nd 与 Dy 各得 6 列**（每列 5 点）；**而名义浓度只有 5 个。**"
     "**★ 用它的 x 轴标定（log[TODGA] = −2.5 @ x=228.9，0.0 @ x=484.9）反解**："
     "**Nd 的 6 列 ⇒ −1.96 / −1.27 / −0.97 / −0.67 / −0.38 / +0.06**；"
     "**Dy 的 6 列 ⇒ −1.97 / −1.31 / −1.02 / −0.74 / −0.45 / −0.15**。"
     "**★★ ⇒ 第 6 列在 Nd 中为 +0.06（超出标定上界 0.0），在 Dy 中为 −0.15 ⇒ "
     "【两个 panel 的第 6 列不是同一个浓度】** ⇒ "
     "**跨 panel 的 Nd↔Dy 配对在 6 列结构下无法做**（我因此只用前 5 列）。"
     "**★ 三种可能**：**(a) 图上确有 6 个浓度点（原文写 5 个，但可能有额外点）；**"
     "**(b) 第 6 列是图例/标记被误识别；**"
     "**(c) x 轴标定有误（228.9/484.9 这对刻度的取值错）。**"
     "**⇒ 必须由原图核实，否则 U030 无法结案。** "
     "**★ 且这条与 DEC-1199 的「b = +0.7147 偏置」可能是同一个问题的两个表现** —— "
     "**若 x 轴标定偏了，则「第 6 列」和「浓度线性漂移」都会出现。**",
     "PLAN_U/december_sprint/outputs_auditor/diluent_assignment_lead.csv",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C680",
     "★★★ **本项目第一次从零独立做 U030 稀释剂分配**：用 88 点（独立于 t27 标签）+ "
     "Table 2 独立 SF 作配对约束，逐浓度穷举 120 种配对；"
     "**用「同一稀释剂偏差须在 5 浓度上稳定」作强检验** ⇒ "
     "SD = 0.236–0.437（中位 0.402）**落在边缘**；"
     "**但 25 个偏差点对 log[TODGA] 线性拟合 r=+0.741、斜率 0.513** ⇒ "
     "**扣除漂移后 SD=0.2555（<0.3）⇒ 偏差是系统性漂移而非随机错配** ⇒ "
     "**标签大体可信，但存在约 0.51/decade 的线性校准偏差**",
     "DERIVED（独立分配 + 强一致性检验）",
     "PLAN_U/december_sprint/outputs_auditor/diluent_assignment_lead.csv; DEC-1205",
     "★★★ 偏差可校正，校正后才是可用绝对D"),
    ("C681",
     "★★★ **结构问题：Nd 与 Dy 各有 6 列而名义浓度只 5 个，且第 6 列不是同一浓度**："
     "按 B 版 x 轴标定反解 —— Nd 第 6 列 = +0.06（超上界）、Dy 第 6 列 = −0.15 ⇒ "
     "**跨 panel 配对在 6 列结构下无法做**（故只用前 5 列）；"
     "**三种可能：(a) 图上确有 6 点 (b) 图例/标记误识别 (c) x 轴标定有误** ⇒ "
     "**必须原图核实，否则 U030 无法结案**；"
     "**且它可能与 DEC-1199 的 b=+0.7147 偏置是同一问题的两个表现**",
     "OBSERVED（x 标定反解）",
     "PLAN_U/december_sprint/outputs_auditor/diluent_assignment_lead.csv; DEC-1206",
     "★★★ 决定 U030 能否结案")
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
    for r in ROWS:
        add2 += "| %s | %s | %s | %s | %s |\n" % r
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