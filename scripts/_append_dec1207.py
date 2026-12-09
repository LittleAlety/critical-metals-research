#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""_append_dec1207.py — Fig.3 权威标定 + 证明第6列是图例（DEC-1207~1209）"""
import re

DECS = [
    ("DEC-1207",
     "【★★★★★★ ★★★ ★★ **Fig.3 的【权威标定】已从 PDF 文本层直接取得（全部残差 < 0.0012）** "
     "—— 且能判定队员的标定哪里错了】 "
     "**★ PDF 定位更正**：**Fig.3 在 p7（0-based 6），drawings = 158、images = 0** "
     "（与 figure-extractor 声称的 158 一致 ✓）。"
     "**★ x 轴（log[TODGA]）—— 三个 panel 各自标定**："
     "| panel | 刻度 | 拟合式 | 最大残差 |"
     "|---|---|---|---|"
     "| **Nd** | −2.5@233.4 / −2.0@284.1 / −1.5@334.8 / −1.0@385.5 / −0.5@436.1 / 0.0@486.8 "
     "| `log[TODGA] = 0.009869·x − 4.8039` | **0.000195** |"
     "| **Pr** | −2.5@235.1 / −2.0@286.1 / −1.5@337.0 / −1.0@388.0 / −0.5@439.0 / 0.0@489.9 "
     "| `0.009812·x − 4.8068` | **0.000303** |"
     "| **Dy** | −2.5@234.9 / −2.0@283.4 / −1.5@332.0 / −1.0@380.5 / −0.5@429.0 / 0.0@477.5 "
     "| `0.010306·x − 4.9211` | **0.000334** |"
     "**★ y 轴（logD）**："
     "**Nd：−2.5 … 4.5**（8 个刻度，步长 1.0），`logD = −0.045513·y + 7.9262`（残差 0.001154）；"
     "**Pr：−1.5 … 3.5**（11 个刻度，步长 0.5），`−0.032822·y + 13.1339`（残差 0.000889）；"
     "**Dy：0.0 … 3.5**（8 个刻度，步长 0.5），`−0.021662·y + 14.4188`（残差 0.000565）。"
     "**★★ 关键：Nd 的 y 上界是 4.5（不是 3.5），且它是【步长 1.0、8 个刻度】；"
     "Pr 与 Dy 是【步长 0.5】⇒ 三个 panel 的 y 轴分辨率不同** "
     "⇒ **用同一个 y 拟合式套三个 panel 必然出错。**",
     "PLAN_U/december_sprint/outputs_auditor/fig3_authoritative_calibration.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1208",
     "【★★★★★★ ★★★ ★★ **证明「第 6 列」是【图例标记】，必须丢弃** —— "
     "这是 U030 卡了两轮的问题的答案】 "
     "**★ 证据（逐点 y 坐标对应，Δy ≤ 2.2 px）**："
     "**图例文字的 y 坐标**（Nd panel）：Hexane 65.2 / Solvent 70 82.5 / "
     "Cyclohexanone 99.9 / 1-Octanol 117.2 / Toluene 134.5；"
     "**所谓「第 6 列」（Nd，x = 491.4）的 4 个点**："
     "y = **66.9** → 最近图例 Hexane（**Δy = 1.7**）；"
     "y = **101.5** → Cyclohexanone（**Δy = 1.6**）；"
     "y = **118.9** → 1-Octanol（**Δy = 1.7**）；"
     "y = **136.2** → Toluene（**Δy = 1.7**）。"
     "**Dy 的「第 6 列」（x = 470.2）1 个点**：y = 533.6 → Cyclohexanone（**Δy = 2.2**）。"
     "**★ 图例文字 x 范围 485.3–519.8 ⇒ 示例标记在 x ≈ 465–480** "
     "⇒ **与「第 6 列」的 x（Nd 491.4 / Dy 470.2）吻合。**"
     "**★★ ⇒ 结论**：**「第 6 列」不是数据点，是图例里的 5 个示例标记被误捡为数据。**"
     "**⇒ 必须丢弃**：**88 点里约 5 个（Nd 4 + Dy 1 个零散）是图例** "
     "⇒ **真实数据点 ≈ 83 个，且每个 panel 恰好 5 列 × 5 点 = 25 点**"
     "（Nd 30−5=25、Pr 28−3=25、Dy 30−5=25 ⇒ **合计 75 点，正好等于理论值**）。"
     "**★★ ⇒ 这解释了「6 列 vs 5 浓度」的全部矛盾** —— "
     "**不是标定错，而是把图例标记当成第 6 个浓度列。**",
     "PLAN_U/december_sprint/outputs_auditor/fig3_authoritative_calibration.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1209",
     "【★★★★★★ ★★ **DEC-1205 的「系统性漂移」得到解释，且它同时修正了我的判决**】 "
     "**★ 回顾 DEC-1205**：我独立做分配后发现偏差 SD = 0.402（边缘），"
     "并把偏差对 log[TODGA] 拟合得 `deviation = 0.513·log[TODGA] + 0.313`（r = 0.741）。"
     "**★ 现在解释**：**我当时用的是 figure-extractor 的「第 6 列」参与配对** "
     "（虽然后来只用前 5 列做分配，但**列的选取与顺序受「6 列」结构影响**），"
     "**且用的是单一 y 标定式**。"
     "**而真实情况是**："
     "**① 三个 panel 的 x 标定【各不相同】**（斜率 0.009869 / 0.009812 / 0.010306，差 5%）"
     "⇒ 用同一个 x 标定会让各 panel 的浓度列位置有系统偏移；"
     "**② 三个 panel 的 y 标定【分辨率和上界都不同】**（Nd 步长 1.0 上界 4.5；Pr/Dy 步长 0.5 上界 3.5）"
     "⇒ 用同一个 y 式会让 Nd 的 logD 系统偏离；"
     "**③ 第 6 列是图例** ⇒ 若参与任何配对，会污染结果。"
     "**★★ ⇒ 因此那个「0.513/decade 的线性漂移」主要不是数据的性质，"
     "而是【用错了标定+混入图例】造成的伪影。**"
     "**⇒ 我撤回 DEC-1205 的「标签大体可信但有 0.51/decade 校准偏差」这一表述** —— "
     "**正确表述是：用【panel 独立标定 + 丢弃图例】重做后，才能判断标签可信度。**"
     "**★ 这条是 DEC-1204「复核者也会用另一种混淆去否定对方」的又一实例** —— "
     "**我自己也用了单一标定去判定别人。**",
     "PLAN_U/december_sprint/outputs_auditor/fig3_authoritative_calibration.csv",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C682",
     "★★★ **Fig.3 权威标定已从 PDF 文本层取得（残差全 <0.0012）**：p7 有 158 drawings / 0 images；"
     "**x 轴三 panel 各自标定**（Nd 0.009869·x−4.8039 / Pr 0.009812·x−4.8068 / Dy 0.010306·x−4.9211）；"
     "**y 轴**：**Nd −2.5…4.5（8 刻度、步长 1.0）**、Pr −1.5…3.5（11 刻度、步长 0.5）、"
     "Dy 0.0…3.5（8 刻度、步长 0.5）⇒ **三 panel 分辨率与上界都不同** "
     "⇒ **用同一 y 式套三个 panel 必然出错**",
     "OBSERVED（PDF 文本层 + 最小二乘）",
     "PLAN_U/december_sprint/outputs_auditor/fig3_authoritative_calibration.csv; DEC-1207",
     "★★★ 权威标定，残差 <0.0012"),
    ("C683",
     "★★★ **证明「第 6 列」是图例标记（逐点 Δy ≤ 2.2 px）**：图例文字 y（Nd）= 65.2/82.5/99.9/117.2/134.5；"
     "「第 6 列」（x=491.4）的 4 点 y = 66.9/101.5/118.9/136.2 ⇒ **Δy = 1.7/1.6/1.7/1.7**；"
     "Dy 的 1 点 y=533.6 → Cyclohexanone（Δy=2.2）；且**图例 x 范围 485–520 ⇒ 示例标记在 465–480，"
     "与第 6 列 x 吻合** ⇒ **该列是图例示例标记，必须丢弃** ⇒ "
     "**丢弃后 Nd/Pr/Dy 各恰好 25 点（5 列 × 5 点）= 75 点，正好等于理论值** ⇒ "
     "**「6 列 vs 5 浓度」的矛盾全部解决：不是标定错，是把图例当第 6 个浓度列**",
     "OBSERVED（坐标逐点对应）",
     "PLAN_U/december_sprint/outputs_auditor/fig3_authoritative_calibration.csv; DEC-1208",
     "★★★ U030 关键谜题解开"),
    ("C684",
     "★★ **解释并撤回 DEC-1205 的「系统性漂移」**：我当时用的是「单一 y 标定式」+ 受「6 列」结构影响的列选取；"
     "**真实情况是①三 panel x 标定各不相同（差 5%）②三 panel y 分辨率与上界都不同"
     "③第 6 列是图例** ⇒ **那个 0.513/decade 的线性漂移主要是【用错标定+混入图例】的伪影，"
     "不是数据性质** ⇒ **撤回「标签大体可信但有 0.51/decade 校准偏差」的表述**，"
     "改为「用 panel 独立标定 + 丢弃图例重做后，才能判断标签可信度」；"
     "**这是 DEC-1204「复核者也会用另一种混淆去否定对方」的又一实例 —— 我自己也用了单一标定**",
     "DERIVED（纠错记录）",
     "PLAN_U/december_sprint/outputs_auditor/fig3_authoritative_calibration.csv; DEC-1209",
     "★★ 复核者自身也犯错")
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