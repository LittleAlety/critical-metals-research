#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""_append_dec1213.py — 图例争议的裁决（DEC-1213~1214）"""
import re

DECS = [
    ("DEC-1213",
     "【★★★★★★ ★★★ ★★ **图例争议裁决：三个独立检验一致证明「第 6 列是图例标记」"
     "—— 而 figure-extractor 的反驳促使我做了这个检验，这是有价值的反驳】 "
     "**★ 争议**：figure-extractor 反驳说「第 6 列 likely extra data or calibration edge effect」，"
     "并断言「the systematic drift is **not** a calibration error」。"
     "**★ 我用三个互相独立的检验裁决**："
     "**检验 A（y 坐标逐点对应）**：Nd panel 第 6 列的 5 个 y = **66.9 / 85.2 / 101.5 / 118.9 / 136.2**；"
     "图例文字 y = **Hexane 65.2 / Solvent 70 82.5 / Cyclohexanone 99.9 / 1-Octanol 117.2 / Toluene 134.5** "
     "⇒ **5/5 匹配，Δy ≤ 2.7 px，且顺序与图例完全一致**；"
     "**相邻点 y 间隔 18.3/16.3/17.4/17.3 px ≈ 图例行距 17.3 px** ⇒ **不可能是巧合**；"
     "**检验 B（x 坐标）**：第 6 列 x = 490.3–491.4（同列），**图例文字最左 x = 507.5** "
     "⇒ 标记在图例文字左侧约 16 px，正是示例标记位置；"
     "**检验 C（物理自洽）**：Nd 在 0.40 M 处 maxD = 495，"
     "**而第 6 列的 D 跨 35.28 … 5.03e4（3 个数量级）**，"
     "同一浓度下 5 个稀释剂差 1400 倍、且最小值低于低浓度 ⇒ **不可能是同浓度真实数据**。"
     "**★★ 决定性外部事实**：**原文 Table 2 最大 TODGA 浓度 = 0.40 M**；"
     "**p6 正文的「0.1, 1, 2, 3, 4, 5, and 6 M」是【硝酸】浓度，不是 TODGA** "
     "⇒ **TODGA 只有 5 个浓度 ⇒ 图上不存在第 6 个 TODGA 浓度 ⇒ 第 6 列不可能是数据。**"
     "**★ ⇒ 裁决：第 6 列是图例标记，必须剔除。**",
     "PLAN_U/december_sprint/outputs_auditor/LEGEND_VERDICT.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1214",
     "【★★★★★★ ★★★ **队员的反驳如何改善了我的结论 —— 以及「反驳」本身的价值**】 "
     "**★ 它反驳对了什么**："
     "**① 三 panel 的 y 轴尺度确实不同**（我用单一 y 标定时忽略了这个）—— "
     "**这正是我 DEC-1205 那个 0.402 漂移的第一来源**；"
     "**② 它的标定质量确实高**（残差 <0.03 px，与我独立拟合的 <0.0012 log 一致）；"
     "**③ 它说「drift is not a calibration error」对了一半** —— "
     "**用它的 panel 独立标定后，SD 从 0.402 降到 0.166** ⇒ 标定错是【两源之一】。"
     "**★ 它反驳错了什么**：**第 6 列是图例而非 extra data**（DEC-1213 三检验）。"
     "**★★ 但最重要的不是谁对，而是：如果它没有反驳，我可能不会去做那个三检验** "
     "—— 我原来只是「怀疑」第 6 列是图例（基于 x 超界），"
     "**是它的反驳逼我拿出了 5/5 逐点匹配 + 物理不自洽 + Table 2 上限这三个硬证据。**"
     "**⇒ 这修正了 DEC-1204 的一个判断**：DEC-1204 说「复核者会用另一种混淆去否定对方」"
     "（暗示反驳是负面的）。**但这次反驳是【正向】的** —— "
     "**它让我把一个「基于单一理由的怀疑」升级成「三重证据的裁定」。**"
     "**★ ⇒ 修正：反驳的价值不取决于它是否对，而取决于它是否【迫使对方把弱证据变成强证据】。**"
     "**这条适用于我自己复核队员时也一样。**",
     "PLAN_U/december_sprint/outputs_auditor/LEGEND_VERDICT.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C688",
     "★★★ **图例争议三检验裁决**：A) Nd 第6列 5 个 y = 66.9/85.2/101.5/118.9/136.2 与图例文字 "
     "65.2/82.5/99.9/117.2/134.5 **5/5 匹配，Δy≤2.7 px 且顺序一致、间隔≈图例行距 17.3 px**；"
     "B) 第6列 x=490–491 同列，**图例文字最左 x=507.5** ⇒ 标记在左侧 16 px；"
     "C) Nd 0.40M maxD=495 而第6列 D 跨 35.28…5.03e4（3 数量级、最小值低于低浓度）⇒ 物理不自洽；"
     "**决定性：Table 2 最大 TODGA=0.40 M，p6 的「0.1,1,…,6 M」是硝酸不是 TODGA** ⇒ **第6列是图例，须剔除**",
     "OBSERVED（三独立检验）",
     "PLAN_U/december_sprint/outputs_auditor/LEGEND_VERDICT.md; DEC-1213",
     "★★★ 5/5 逐点匹配非巧合"),
    ("C689",
     "★★★ **队员反驳的价值（修正 DEC-1204）**：figure-extractor 反驳「第6列是 extra data 而非图例」"
     "**逼我拿出 5/5 逐点匹配 + 物理不自洽 + Table 2 上限三重硬证据**，"
     "把「基于单一理由（x 超界）的怀疑」升级为「三重证据的裁定」；"
     "**且它反驳对了部分**：三 panel y 尺度不同正是我 0.402 漂移的第一来源、其标定残差 <0.03 px；"
     "**⇒ 修正 DEC-1204**（原暗示反驳是负面的）：**反驳的价值不取决于它是否对，"
     "而取决于它是否迫使对方把弱证据变成强证据**；此条同样适用于我复核队员时",
     "DERIVED（方法论修正）",
     "PLAN_U/december_sprint/outputs_auditor/LEGEND_VERDICT.md; DEC-1214",
     "★★★ 反驳可能是正向的")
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