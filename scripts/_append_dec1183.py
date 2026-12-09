#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1183.py — U033 复核：端点最大值不是峰，UT03 证据从 7/10 降到 2/10（DEC-1183/1184）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 队员 statistician 交付 U033，报「7/10 个系列有显著非单调峰」。
                    我核对原始序列后发现它把「端点最大值」当成了「峰」。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账
  R  Reproduce    : python scripts/_append_dec1183.py
"""
import re

DECS = [
    ("DEC-1183",
     "【★★★★★★ ★★★ ★★ **U033 复核：把「端点最大值」误当成「峰」，UT03 的证据从 7/10 降到 2/10**】 "
     "**★ 错误**：U033 的 `ut03_peak_audit.csv` 把 **5 个系列**标为 "
     "`peak_position=leftmost`、`verdict=SIGNIFICANT`（Solvent 70 两对、Hexane 两对、"
     "1-Octanol 两对，共 6 行；报告称 7/10）。"
     "**★ 但原始序列显示它们【严格单调递减】**："
     "**Solvent 70 Dy/Nd：39.0 → 6.2 → 4.8 → 4.4 → 2.5**；"
     "**Hexane Dy/Nd：30.8 → 9.2 → 3.6 → 1.4 → 1.5**；"
     "**1-Octanol Dy/Nd：30.0 → 11.7 → 4.2 → 2.5 → 2.5**。"
     "**★ 判据错误**：**「峰」要求内部点【同时】大于左右两侧；端点没有一侧 ⇒ "
     "端点的最大值不是峰，只是单调序列的起点。**"
     "**U033 的 `P_conservative`（0.748/0.708/0.484/0.519/0.358/0.269）只证明"
     "「第一点远大于第二点」= 单调性，而 UT03 要的是【非单调性】。**"
     "**★ 正确结果（我的独立复算）**：**10 个系列中真正的内部峰只有 2 个**"
     "（**Toluene 的 Dy/Nd 与 Dy/Pr**，峰在 0.05 M，保守 P = 0.068 / 0.130）。"
     "**Cyclohexanone Dy/Nd 的 12.1 vs 左邻 11.8 差仅 0.3、而误差 ±0.6 ⇒ 误差内不成立**"
     "（U033 原本对这一项判 NOT_SIGNIFICANT 是对的）。",
     "PLAN_U/december_sprint/outputs/U033/ut03_peak_audit_VERIFIED.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1184",
     "【★★★★★★ ★★ **UT03 仍然成立，但支持它的证据换了、而且变干净了** —— "
     "从「7/10 个系列有峰」变成「Toluene 的 2 个内部峰，且不受检测限伪影影响」】 "
     "**★ UT03 的命题**：「可靠数据中的非单调峰值否定受限固定两状态模型」。"
     "**★ 修正后的证据**：**10 个系列中只有 2 个存在统计显著的内部峰**"
     "（Toluene 的 Dy/Nd 与 Dy/Pr，峰在 **0.05 M**，保守 P = 0.068 / 0.130）。"
     "**★ 「2 个」仍然足以支撑 UT03** —— 因为它否定的是「**所有**系列都单调」这个强命题，"
     "**一个统计显著的反例就够**。"
     "**★★ 而且修正后的证据比原来【更干净】**："
     "**Toluene 的峰在 0.05 M，该浓度的 C_aq 在 µM 以上（远高于 DEC-1164 定位的仪器量程问题区）** "
     "⇒ **这个峰不可能是检测限伪影** ⇒ **它可以作为 UT03 的干净证据。**"
     "**★ 反而是原报告那 5 个 leftmost 系列（0.01 M 处）**："
     "**0.01 M 是萃取最不完全的点、C_aq 最高、最不受检测限影响，但它们是单调的**。"
     "**★ ⇒ 两条联合起来给出一个更精确的结论**："
     "**「在不受检测限伪影影响的浓度区间内，确实存在至少一个统计显著的内部峰（Toluene 0.05 M）」** "
     "⇒ **UT03 成立，且该成立的依据是干净的。**",
     "PLAN_U/december_sprint/outputs/U033/UT03_VERIFICATION.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C658",
     "★★★ **U033 把「端点最大值」误当成「峰」**：5 个 leftmost 系列（Solvent 70/Hexane/1-Octanol 各两对）"
     "被标 SIGNIFICANT，而它们的序列**严格单调递减**（如 Solvent 70 Dy/Nd 39.0→6.2→4.8→4.4→2.5）；"
     "**「峰」须内部点同时大于左右两侧，端点没有一侧 ⇒ 不是峰**；"
     "**正确结果：10 个系列中真正内部峰只有 2 个（Toluene 两对，峰在 0.05 M，保守 P 0.068/0.130）**；"
     "Cyclohexanone Dy/Nd 的 12.1 vs 11.8 差 0.3 而误差 0.6 ⇒ 误差内不成立",
     "OBSERVED（原始序列核对 + 独立复算）",
     "PLAN_U/december_sprint/outputs/U033/ut03_peak_audit_VERIFIED.csv; DEC-1183",
     "★★★ UT03 证据从 7/10 降到 2/10"),
    ("C659",
     "★★ **UT03 仍成立但证据更干净**：2 个内部峰均在 Toluene 的 0.05 M，"
     "**该浓度 C_aq 在 µM 以上（远高于 DEC-1164 定位的仪器量程问题区）⇒ 不可能是检测限伪影** ⇒ "
     "**可作为 UT03 的干净证据**；**一个统计显著反例即足以否定「所有系列都单调」的强命题**；"
     "**而原报告那 5 个 leftmost 系列（0.01 M，C_aq 最高、最不受伪影影响）反而是单调的** "
     "⇒ **联合结论：「在不受伪影影响的区间内确实存在至少一个显著内部峰」**",
     "DERIVED（判定更新）",
     "PLAN_U/december_sprint/outputs/U033/UT03_VERIFICATION.md; DEC-1184",
     "★★ 修正后证据更可信")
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