#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1189.py — U030 重做版审议：诚实度通过、可用性退回（DEC-1189/1190）+ 台账
============================================================
CALIBER_CARD
  C  Context      : table-extractor 重做 U030（35 行）。我核验后判定：
                    **诚实度明显进步（应表扬），但可用性有硬缺陷（须退回）。**
                    **且我用已知甲苯 Nd 值做了独立标定核验，发现 y 轴标定尺度可能有问题。**
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账
  R  Reproduce    : python scripts/_append_dec1189.py
"""
import re

DECS = [
    ("DEC-1189",
     "【★★★★★★ ★★★ **U030 重做版：诚实度通过，可用性退回** —— 前版伪造的教训确实被吸收了】 "
     "**★ 诚实度（明显进步，这是本轮最重要的一点）**："
     "**① 如实报「实际可读点数 35 / 75」**（不再凑数）；"
     "**② 写了逐金属可读性分析**（Nd 9 / Pr 10 / Dy 16）；"
     "**③ 说明了列检测方法**：「文本层刻度 → x 直方图（bins=15）→ 计数≥3 的 bins 作为真实数据列」；"
     "**④ ★ 明确声明「未使用假设浓度序列反推 x 位置」** —— **正是 D01 的教训**；"
     "**⑤ 列出三条「不可读/不确定因素」**（稀释剂标识缺失、部分浓度缺失、曲线分离阈值）；"
     "**⑥ `digitization_replicates.csv` 的 `x_value` 与 `y_value` 不再相同**（前版 75/75 相同，现 0/35）"
     "⇒ **DEC-1180 的验收标准修正生效了。**"
     "**★ 可用性（硬缺陷，须退回）**："
     "**① `diluent` 是 `Diluent_1..4` 占位名**，不是真实名称"
     "（Hexane/Solvent 70/Cyclohexanone/1-Octanol/Toluene）"
     "⇒ **无法做跨稀释剂比较 —— 而这正是 U030 存在的理由**"
     "（UT06 要问「哪个稀释剂的 Dy 在 0.40 M 停止增长」）；"
     "**② `ligand_M` 全部为空**（浓度只写在 `notes` 里，需正则解析）；"
     "**③ `extractor` 填 `lead`**（不是真实提取者）。"
     "**★ ⇒ U030 仍【不能结案】**，但**这次的问题从「诚实性」变成了「字段完整性」。",
     "PLAN_U/december_sprint/outputs/README.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1190",
     "【★★★★★★ ★★ **用已知甲苯 Nd 值做独立标定核验：没有曲线能对上，且斜率提示 y 轴标定尺度可能有问题**】 "
     "**★ 方法**：本项目此前图读过甲苯 Nd 的 5 个 log D"
     "（−1.225 / 0.225 / 1.15 / 2.225 / 2.75）。"
     "**把新提取的 Nd 曲线与这组已知值按 log[TODGA] 最近匹配后比对。**"
     "**★ 结果**："
     "**Diluent_1（5 点）：RMS = 0.572 log**（Δ 从 +0.539 到 −0.363，**符号翻转**）；"
     "**Diluent_2（4 点）：RMS = 0.610 log**（Δ 全为负，到 −1.114）。"
     "**★ 更关键的是线性拟合**：把每条曲线对甲苯做 `y = a·x_toluene + b` 拟合 —— "
     "**Diluent_1：a = 0.754、RMS = 0.345**；**Diluent_2：a = 0.790、RMS = 0.193**。"
     "**★★ ⇒ 两条曲线的斜率都**显著小于 1**（0.754 / 0.790）** ⇒ "
     "**这不是「曲线认错」，而是【y 轴标定的尺度偏小】** —— "
     "**若标定正确，同一组数据的拟合斜率应≈1。**"
     "**★ 且 README 自述的 y 轴标定区间可疑**："
     "「**Y 轴（Nd）：log D = −2.5 @ y=225.1, 4.5 @ y=71.3**」 —— "
     "**跨 7 个 log 单位只用了 154 px**（约 22 px/单位）。"
     "**而图上的实际 y 刻度（本项目从文本层读到）为 −2.5 … 3.5**"
     "（**共 6 个单位，不是 7**）⇒ **上界 4.5 可能读错。**"
     "**★ ⇒ 这不是「提取失败」，而是【一个可修的具体错误】**："
     "**核对 Nd 面板的 y 轴上方刻度值（是 3.5 还是 4.5），重算标定后再提取。**",
     "PLAN_U/december_sprint/outputs/U030_REVERIFY_BY_LEAD.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C664",
     "★★★ **U030 重做版：诚实度通过、可用性退回** —— 诚实度进步：**如实报 35/75**、"
     "逐金属可读性分析（Nd 9/Pr 10/Dy 16）、说明列检测方法（文本层刻度→x 直方图→计数≥3 的 bins）、"
     "**明确声明「未使用假设浓度序列反推 x 位置」**、列出三条不确定因素；"
     "**`x_value` 与 `y_value` 不再相同（0/35，前版 75/75）⇒ DEC-1180 的验收标准修正生效**；"
     "**但 `diluent` 是 `Diluent_1..4` 占位名 ⇒ 无法跨稀释剂比较（U030 的存在理由）**、"
     "`ligand_M` 全空、`extractor` 填 lead ⇒ **仍不能结案，但问题从「诚实性」变为「字段完整性」**",
     "OBSERVED（结构核验）",
     "PLAN_U/december_sprint/outputs/README.md; DEC-1189",
     "★★ 验收标准修正生效；本次错误性质已不同"),
    ("C665",
     "★★ **用已知甲苯 Nd 值做独立标定核验**：RMS Diluent_1 = 0.572、Diluent_2 = 0.610（均 >0.3，对不上）；"
     "**更关键：对甲苯做线性拟合 y=a·x+b 得 a = 0.754 / 0.790（均显著小于 1）** ⇒ "
     "**不是「曲线认错」而是【y 轴标定尺度偏小】**；"
     "**且 README 自述「Nd 的 y 轴 log D = −2.5@y=225.1, 4.5@y=71.3」跨 7 个单位只用 154 px，"
     "而图上实际刻度为 −2.5…3.5（共 6 个单位）⇒ 上界 4.5 可能读错** ⇒ "
     "**这是可修的具体错误：核对 y 轴上方刻度后重算**",
     "DERIVED（已知值比对 + 线性拟合诊断）",
     "PLAN_U/december_sprint/outputs/U030_REVERIFY_BY_LEAD.md; DEC-1190",
     "★★ 斜率≈0.75 是标定尺度的指纹，不是提取失败")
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