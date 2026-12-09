#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1193.py — U034（UT02）审议：结论对、理由要换（DEC-1193/1194）+ 台账
============================================================
CALIBER_CARD
  C  Context      : independent-auditor 交付 U034（UT02 低维曲线）。
                    结论方向正确（数据不足），但论证链有一个口径混淆。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账
  R  Reproduce    : python scripts/_append_dec1193.py
"""
import re

DECS = [
    ("DEC-1193",
     "【★★★★★★ ★★★ **U034（UT02）审议：结论对，但论证链混淆了「水平」与「形状」** —— "
     "这不是它错了，是它的理由不成立、结论另有理由】 "
     "**★ 它的结论（正确）**：「以现有数据无法验证 UT02，因为只有 4 条曲线、2 个来源」。"
     "**★ 它的论证（有问题）**：「留出 RMSE ≈1.5 vs 重构 RMSE 0.12 ⇒ 差 10 倍 ⇒ 过拟合」。"
     "**★ 我发现的问题**：读它的代码 —— SVD 前减的是**每条曲线自己的均值**，"
     "但留出预测时加的是**训练集的均值**（`+ np.mean(X_train)`）⇒ "
     "**预测值与真值之间的【绝对水平差】被完整算进了 RMSE**。"
     "**而 Liu2022（3 M HNO₃/辛醇-煤油，logD 可达 +3.1）与 Flores2022"
     "（3 M HCl/Isopar+Exxal，logD −2.3…+2.1）的【绝对水平本来不同】** ⇒ "
     "**1.5 log 的 RMSE 主要来自「水平差」，不是「形状差异」。**"
     "**★★ 而 UT02 命题说的是「可迁移的【低维形状】」，不是「可预测的绝对水平」。**"
     "**⇒ 必须把两件事分开。**"
     "**★ 我重做的结果（k=1 留出，4 条曲线）**："
     "**水平+形状：平均 RMSE = 0.6705**；"
     "**形状-only（减每条曲线自己的均值）：平均 RMSE = 0.3201** ⇒ **比值 2.1×** "
     "⇒ **形状-only 显著更好 ⇒ 1.5 里的大部分确实是水平差。**"
     "**★ 且我复现不出它的 1.5（得 0.67）**，两者差 2.3 倍 —— "
     "**可能出在「平均」取在哪一层**（它对训练曲线的预测取平均，我对重建的平均形状取平均）。"
     "**⇒ 但无论谁的数值对，【方向结论不变】：分母（重构 0.12）与分子（留出 1.5 或 0.67）"
     "不是同一个量，不能相除。**",
     "PLAN_U/december_sprint/outputs/U034/UT02_SHAPE_VS_LEVEL.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1194",
     "【★★★★★★ ★★★ **U034 的「诚实评估」部分是本项目最规范的自我限制之一** —— "
     "它主动引用了任务书里的三条红线来否定自己的结果】 "
     "**★ 它做对了什么（这一段应作为范例保留）**："
     "**① 主动报「只有 4 条曲线，2 个来源」**，并明确「far below the 'multiple sources' requirement」；"
     "**② 主动列出三条 Red Flags，逐条对应任务书的红线**："
     "「不要把同源的图/表/D/SF 重复计为独立证据」（4 条曲线来自 2 个来源）；"
     "「如果只有 2–3 个来源，PCA 的低维很可能是数据太少的必然结果」（正是本例）；"
     "「维数选择只在训练折内完成」（做了，但只有 2 个训练样本，无意义）；"
     "**③ 明确写「Current status: Insufficient data for UT02 validation」**，"
     "**没有把「98.3% 方差在第一个成分」包装成「低维形状成立」** —— "
     "**这是最容易犯的错（98.3% 看起来很像成功），它没有犯。**"
     "**④ 列出「Requires for meaningful analysis」**（≥8–10 条曲线、≥4 个独立来源、"
     "相同金属覆盖、记录条件以评估混淆）⇒ **把缺口变成可执行的采购清单。**"
     "**★ ⇒ 即使它的数值论证有口径问题（DEC-1193），"
     "【它拒绝把一个 98.3% 的漂亮数字当成结论】这个判断是对的，且比数值本身重要。**",
     "PLAN_U/december_sprint/outputs/U034/UT02_REPORT.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C668",
     "★★★ **U034（UT02）的论证链混淆「水平」与「形状」**：它的留出预测加的是【训练集均值】，"
     "而 Liu2022 与 Flores2022 的绝对水平本就不同 ⇒ 1.5 log RMSE 主要来自水平差；"
     "**我重做（k=1）：水平+形状 0.6705 vs 形状-only 0.3201（比值 2.1×）⇒ 形状-only 显著更好**；"
     "**即「形状能否迁移」与「绝对水平能否预测」是两件事**；"
     "**且我复现不出它的 1.5（得 0.67），差 2.3 倍，可能出在「平均」取的层级** "
     "⇒ **但方向结论不变：分母（重构 0.12）与分子（留出）不是同一个量，不能相除**",
     "DERIVED（独立复算 + 口径分解）",
     "PLAN_U/december_sprint/outputs/U034/UT02_SHAPE_VS_LEVEL.md; DEC-1193",
     "★★★ DEC-921 口径纪律的又一实例"),
    ("C669",
     "★★★ **U034 的「诚实评估」是本项目最规范的自我限制之一**：主动报「4 条曲线/2 来源 far below "
     "requirement」、**逐条引用任务书三条红线否定自己的结果**、"
     "**明确写「Insufficient data」，没有把「98.3% 方差在第一成分」包装成「低维形状成立」**、"
     "并列出「≥8–10 条曲线/≥4 独立来源」的可执行采购清单 ⇒ "
     "**拒绝把漂亮数字当结论，这个判断比数值本身重要**",
     "OBSERVED（文档核验）",
     "PLAN_U/december_sprint/outputs/U034/UT02_REPORT.md; DEC-1194",
     "★★ 可作为范例")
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