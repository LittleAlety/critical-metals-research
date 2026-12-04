#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1176.py — U032 独立复核：多状态参数「病态」而非「不可辨识」（DEC-1176/1177）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 队员 qm-conformer 交付 U032，报告「n=[2,3] 与 [2,3,4] 的
                    Jacobian 最小奇异值 = 0 ⇒ 参数不可辨识」。
                    我独立复算后**得到不同的数值**（1.7e-2 / 4.1e-4，非 0），
                    并补上了队员未做的「l 取值范围」检查，由此得到一个更准确的结论。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账
  R  Reproduce    : python scripts/_append_dec1176.py
"""
import re

DECS = [
    ("DEC-1176",
     "【★★★★★★ ★★★ ★★ **PLAN U v0.2 的核心定量结果被独立复核推翻其解释**："
     "「三状态优于一状态（RMSE 降低 62.7%）」**不能作为多物种存在的证据** —— "
     "因为多状态参数【严重病态】**】 "
     "**★ 复核对象**：队员提交的 U032 可辨识性预检（`identifiability_precheck.csv`）。"
     "**★ 队员的报告**：n=[2] min SV 0.2199；**n=[2,3] min SV = 0、cond = inf；"
     "n=[2,3,4] min SV = 0、cond = inf** ⇒ 结论「参数不可辨识」。"
     "**★ 我的独立复算（另写实现：二分法求根 + 有限差分 Jacobian，不复用队员代码）**："
     "**n=[2] ⇒ 9.65e-01（cond 1）；n=[2,3] ⇒ 1.72e-02（cond 55）；"
     "n=[2,3,4] ⇒ 4.08e-04（cond 2.3×10³）** ⇒ "
     "**趋势一致（随状态数急剧恶化），但【没有】「精确为 0」**。"
     "**★ ⇒ 必须区分两件不同的事**："
     "**「精确不可辨识（min SV=0）」= 结构性冗余（参数可任意取值而预测不变）"
     "⇒ 说明模型写错或多了一个无用参数 ⇒ 下一步是【删参数】；**"
     "**「严重病态（cond 2.3e3）」= 数学上有唯一解但被数据约束得很弱"
     "⇒ 说明数据设计不足 ⇒ 下一步是【扩数据范围】。**"
     "**★ 我判为后者**（并已请队员自查 min SV=0 的来源：是否有某列 Jacobian 恒为零）。",
     "PLAN_U/december_sprint/outputs/U032/independent_sv_check.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1177",
     "【★★★★★★ ★★★ ★★ **病态的结构性原因已定量定位：`l/L_T ≈ 0.99` ⇒ "
     "自由配体只跨 1.5 个数量级 ⇒ `l²` 与 `l³` 形状几乎相同** —— "
     "由此得到一条**可推广的判据**】 "
     "**★ 补充计算（队员未做）**：在所有浓度（0.01–0.4 M）与所有状态数下，"
     "**自由配体 l 与总配体 L_T 的比值 ≈ 0.991–0.9997** ⇒ "
     "**l 随 L_T 只跨约 40 倍（1.5 个数量级）。**"
     "**★ ⇒ 后果**：在这么窄的范围内，`l²` 与 `l³` 两个基函数的**形状高度相似** ⇒ "
     "**它们的线性组合可用单状态幂律近似到很高精度 ⇒ 参数之间必然强补偿 ⇒ "
     "病态是【结构性】的，不是数值问题。**"
     "**★★ 可推广判据（本项目新增）**："
     "**「要辨识 n 个不同配位数的状态，自由配体浓度必须跨足够宽的区间，"
     "使 `l^n` 之间的形状差异超过测量误差；对 n=2 vs 3，需至少跨 2–3 个数量级。」**"
     "**★ 而本项目的实验设计只做了 1.5 个数量级**（0.01→0.4 M，含 Gergoric 与本项目）⇒ "
     "**这是【数据设计的硬限制】，不是分析方法的缺陷。**"
     "**★★ ⇒ 直接后果（必须写进 PLAN U 的结论）**："
     "**PLAN U v0.2 报告的「三状态 RMSE 0.1180 优于一状态 0.3161（降低 62.7%）」**"
     "**不能作为「存在多个物种」的证据** —— 三状态多出的自由度在病态条件下"
     "**只能吸收噪声**，不能说明物理。"
     "**★ 这与包内红线完全一致**：「优化器收敛不等于参数可辨识；拟合改善不等于机制成立」"
     "「不可辨识参数不做机制解释」⇒ **本轮把这条红线从「原则」变成了【实测证据】。**",
     "PLAN_U/december_sprint/outputs/U032/independent_sv_check.csv",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C651",
     "★★★ **独立复核 U032 的可辨识性**：队员报 min SV = 0 / cond = inf（n=[2,3] 与 [2,3,4]）；"
     "我另写实现（二分法 + 有限差分 Jacobian）得 **1.72e-02（cond 55）/ 4.08e-04（cond 2.3e3）** ⇒ "
     "**趋势一致但非「精确为 0」** ⇒ 须区分「结构性冗余（删参数）」与「严重病态（扩数据）」；"
     "已请队员自查是否有零列",
     "OBSERVED（独立复算）",
     "PLAN_U/december_sprint/outputs/U032/independent_sv_check.csv; DEC-1176",
     "★★ 两种情形的下一步完全不同"),
    ("C652",
     "★★★ **病态的结构性原因**：`l/L_T ≈ 0.991–0.9997` ⇒ 自由配体只跨 **1.5 个数量级**（40×）⇒ "
     "`l²` 与 `l³` 形状几乎相同 ⇒ 强共线 ⇒ 病态是结构性的；"
     "**可推广判据：辨识 n 个配位数需 l 跨 2–3 个数量级**；"
     "**⇒ PLAN U v0.2 的「三状态优于一状态 62.7%」不能作为多物种存在的证据（只能吸收噪声）** "
     "—— 与包内红线「拟合改善不等于机制成立」完全一致",
     "DERIVED（补算 l 范围 + 判据推广）",
     "PLAN_U/december_sprint/outputs/U032/independent_sv_check.csv; DEC-1177",
     "★★★ 本轮最重要的方法学结论"),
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