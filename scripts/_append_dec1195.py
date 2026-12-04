#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1195.py — U033 修正版审议：通过，且我撤回自己的一处误判（DEC-1195/1196）+ 台账
============================================================
CALIBER_CARD
  C  Context      : statistician 采纳「端点最大值不是峰」的修正，交付新版（10 行），
                    与我的 VERIFIED 版逐行一致。但我核对它的 C_aq 论证时
                    先误判了它一次，随后自己纠正。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账
  R  Reproduce    : python scripts/_append_dec1195.py
"""
import re

DECS = [
    ("DEC-1195",
     "【★★★★★★ ★★★ **U033 修正版：通过** —— 队员完全采纳了「端点最大值不是峰」的修正，"
     "且做得比我要求的更彻底】 "
     "**★ 判定一致性（逐行核对）**：新版 `ut03_peak_audit.csv` 与我的 VERIFIED 版"
     "**完全一致**："
     "**`SIGNIFICANT` 2**（Toluene 的 Dy/Nd 与 Dy/Pr，均在 0.05 M）、"
     "**`MONOTONIC_NOT_A_PEAK` 6**、**`NOT_SIGNIFICANT` 2**。"
     "**★ 它做的比要求更多**："
     "**① 新增 `max_position` 列**（leftmost 6 / internal 3 / none 1）—— "
     "**把我诊断出的「端点 vs 内部」变成了数据字段**，而不只是改结论文字；"
     "**② 在报告里逐条标注「(endpoint)」** 并把 6 行改判为 `MONOTONIC_NOT_A_PEAK`；"
     "**③ 把 `NOT_SIGNIFICANT` 的理由写清**（Cyclohexanone Dy/Nd："
     "「P_pointwise>0 but P_conservative<0 due to left neighbor within error」）。"
     "**★ ⇒ 这是本项目第一次「修正被完整采纳且落进数据结构」的案例** "
     "（上一轮 U032 的修正是部分采纳）。",
     "PLAN_U/december_sprint/outputs/U033/ut03_peak_audit.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1196",
     "【★★★★★★ ★★★ **我撤回自己对 U033 的一处误判** —— "
     "我把 1,354 ppb 说成「不是 ppm 级」，而我自己的表格已标「ppm 级」】 "
     "**★ 事件**：U033 说「0.05 M 处 C_aq is in the µM range … well above instrument "
     "detection limits」。**我第一版核验写**：「µM 在摩尔单位上对，"
     "但按质量单位 1,354 ppb = 1.3544 ppm ⇒ **这是 ppb 级，不是 ppm 级** ⇒ "
     "它的论证不成立」。"
     "**★★ 这是错的**：**1,354.4 ppb = 1.3544 ppm，这就是 ppm 级。**"
     "**而我自己在同一脚本的表格里已经把这一行标为「**ppm 级**」** ⇒ "
     "**判读文字与我自己的表格直接矛盾。**"
     "**★ 纠正后的事实**：**0.05 M 处 Dy 的 C_aq = 8.33 µM = 1,354 ppb = 1.354 ppm** "
     "⇒ **无论按摩尔还是按质量单位，都在 ppm 量级或以上** ⇒ "
     "**U033 的「well above detection limits」【成立】。**"
     "**而 0.40 M 处 = 34.7 ppb = 0.035 ppm ⇒ 那才在 ppm 之下。**"
     "**★ ⇒ U033 关于「0.05 M 的峰不受检测限影响」的论断是正确的，"
     "且它的量级论证也站得住。**"
     "**★★ 教训**：**这是本项目第九/十次「单位换算方向性错误」**"
     "（DEC-1168 比值方向、DEC-1171 ppm 当 LOD、DEC-1186 等碳数、DEC-1190 斜率诊断）——"
     "**共同特征都是「在一个方向上算对了，在换算/比较时把方向弄反」**。"
     "**⇒ 纪律第十二条：凡「A 在 X 量级之上/之下」这类判断，必须写出 A 的数值 + 两个单位下的换算，"
     "并与表格里的量级标签【逐字对照】后再下结论。**",
     "PLAN_U/december_sprint/outputs/U033/UT03_CAQ_CHECK.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C670",
     "★★★ **U033 修正版通过**：新版 10 行与我的 VERIFIED 版**逐行一致**"
     "（SIGNIFICANT 2 / MONOTONIC_NOT_A_PEAK 6 / NOT_SIGNIFICANT 2）；"
     "**且做得比要求更彻底**：新增 `max_position` 列（leftmost 6/internal 3/none 1）"
     "把「端点 vs 内部」变成数据字段、报告逐条标「(endpoint)」、"
     "并把 NOT_SIGNIFICANT 的理由写清 ⇒ **本项目第一次「修正被完整采纳且落进数据结构」**",
     "OBSERVED（逐行核对）",
     "PLAN_U/december_sprint/outputs/U033/ut03_peak_audit.csv; DEC-1195",
     "★★★ 比 U032 的部分采纳更彻底"),
    ("C671",
     "★★ **我撤回对 U033 的一处误判**：我把「1,354 ppb」说成「不是 ppm 级」，"
     "而 **1,354.4 ppb = 1.3544 ppm 就是 ppm 级**，且**我自己表格里已标「ppm 级」** ⇒ "
     "**判读文字与自己的表格矛盾**；"
     "**纠正后：0.05 M 处 Dy 的 C_aq = 8.33 µM = 1,354 ppb = 1.354 ppm ⇒ 在 ppm 量级或以上 ⇒ "
     "U033 的「well above detection limits」成立**；"
     "**（0.40 M 处 34.7 ppb = 0.035 ppm 才在 ppm 之下）**；"
     "**⇒ 纪律第十二条：凡「在 X 量级之上/之下」的判断，须写出数值 + 两单位换算 + "
     "与表格量级标签逐字对照后再下结论**",
     "DERIVED（纠错记录）",
     "PLAN_U/december_sprint/outputs/U033/UT03_CAQ_CHECK.md; DEC-1196",
     "★★ 第九/十次单位换算方向性错误")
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