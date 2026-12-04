#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1199.py — t27（U030 第4/7轮）审议：退回（DEC-1199/1200）+ 台账
============================================================
CALIBER_CARD
  C  Context      : table-extractor 提交 t27（U030）新版：75 行、5 稀释剂全部有真实名称、
                    ligand_M 不再为空、图 3 确认为矢量图。
                    **★ 进步是真的**（稀释剂名与 75 行齐全），**但有两个硬问题。**
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账
  R  Reproduce    : python scripts/_append_dec1199.py
"""
import re

DECS = [
    ("DEC-1199",
     "【★★★★★★ ★★★ **t27（U030 新版）审议：退回 —— 稀释剂名已补齐，但 `ligand_M` 字段"
     "全填 0.1（错误率 80%）+ 标定仍有偏置**】 "
     "**★ 确认的进步（真的）**："
     "**① 75 行齐全**；**② 5 稀释剂全部有真实名称**（不再是 `Diluent_1..4`）——"
     "**这解决了我上轮指出的核心缺陷**；"
     "**③ `ligand_M` 不再是空值**；"
     "**④ 图 3 确认为矢量图**（158 drawings / 0 images），用「文本层刻度 + 矢量标记」；"
     "**⑤ 无不可读曲线（自称 75/75）。**"
     "**★★ 但问题一（硬缺陷）：`ligand_M` 列【全部填 0.1】**，"
     "**而 notes 里的 log[TODGA] 有 5 个不同值（−2.0/−1.3/−1.0/−0.7/−0.4）** ⇒ "
     "**与 notes 不一致的行占 60/75 = 80%**（只有 log[TODGA]=−1.0 那 15 行恰好对）。"
     "**⇒ 真实浓度是 0.01–0.40 M，`ligand_M` 填 0.1 会让任何「按配体浓度分组/排序」的下游分析出错。**"
     "**★ 但可修**：notes 里的 log[TODGA] 是对的，回填即可。"
     "**★★ 问题二：标定仍有偏置**。"
     "**用已知甲苯 Nd 序列（−1.225/0.225/1.15/2.225/2.75）对提取的甲苯曲线做拟合**："
     "**a = 0.9381、b = +0.7147、RMS = 0.4692** ⇒ "
     "**尺度 a 已从上一版的 0.754 改善到 0.938（接近 1，好）**，"
     "**但【偏置 b = +0.71】仍在** ⇒ **零点/截距错，导致整条曲线被抬高约 0.7 log。**"
     "**★ 且 5 个稀释剂对已知甲苯的 RMS 分别为：1-Octanol 0.605（最小）、"
     "Hexane 0.763、Toluene 0.946、Cyclohexanone 0.958、Solvent 70 1.096** ⇒ "
     "**连「甲苯自己的曲线」对甲苯的 RMS 都高达 0.946 ⇒ 说明匹配本身（`SF_rank_match`）也不可靠。**",
     "PLAN_U/december_sprint/outputs/UT27_AUDIT_BY_LEAD.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1200",
     "【★★★★★★ ★★★ **一个必须澄清的方法论问题：`SF_rank_match` 是不是循环论证** —— "
     "且数据里有一个可疑的佐证】 "
     "**★ 它的匹配方法**：`method=SF_rank_match`（从 notes 字段读出）⇒ "
     "**用 SF 的排序去决定「哪条曲线是哪个稀释剂」。**"
     "**★ 若 SF 来自原文 Table 2（独立的印刷数值）⇒ 这是【合法的】："
     "用独立信息给图读曲线定标签，不是循环。**"
     "**★ 若 SF 由【同一批 D】算得（D_Dy/D_Nd，而两条 D 都是待分配的图读曲线）⇒ 【循环论证】。**"
     "**★★ 数据里有一个可疑的佐证支持「有问题」**："
     "**它提取的「甲苯」Nd 曲线对【已知甲苯 Nd】的 RMS = 0.946** —— "
     "**如果标签分配正确、标定正确，甲苯曲线对甲苯参照应该是最吻合的（RMS 最小）。"
     "但实测最小的是 1-Octanol（0.605），甲苯只排第 3。** "
     "⇒ **这强烈提示：`SF_rank_match` 的标签分配【不可靠】，"
     "或者标定的偏置（b=+0.71）把排序弄乱了。**"
     "**★ ⇒ 必须要求它回答三个具体问题**："
     "**① SF 的来源是原文 Table 2 还是由 D 算得？**"
     "**② 标签分配的完整过程**（哪些点参与匹配、用什么距离度量）？"
     "**③ 若用 Table 2 的 SF，为什么「甲苯」不是最吻合的？**"
     "**★★ 这直接关系 U030 能否结案** —— 因为 U030 的全部价值就是"
     "「给出可跨稀释剂比较的绝对 D」，"
     "**若标签不可靠，那 75 个点只是一堆没有身份的曲线。**",
     "PLAN_U/december_sprint/outputs/UT27_AUDIT_BY_LEAD.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C674",
     "★★★ **t27（U030 新版）的进步与问题**：进步 = 75 行齐全、**5 稀释剂全部有真实名称**、"
     "ligand_M 不再为空、图 3 确认为矢量图（158/0）；"
     "**问题 1（硬缺陷）**：**`ligand_M` 列全填 0.1**，而 notes 的 log[TODGA] 有 5 个值"
     "⇒ **不一致 60/75 = 80%**（只有 −1.0 那 15 行恰好对）；"
     "**问题 2**：标定仍有偏置 —— 对已知甲苯 Nd 拟合 **a=0.9381（已从 0.754 改善）、"
     "b=+0.7147、RMS=0.4692** ⇒ 尺度接近 1 但**零点偏 +0.71 log**",
     "OBSERVED（字段核验 + 斜率诊断）",
     "PLAN_U/december_sprint/outputs/UT27_AUDIT_BY_LEAD.md; DEC-1199",
     "★★★ 稀释剂名已补齐是实质进步"),
    ("C675",
     "★★★ **`SF_rank_match` 的循环论证风险 + 一个可疑佐证**：若 SF 来自原文 Table 2 则合法、"
     "若由同一批 D 算得则循环；**可疑佐证：它提取的「甲苯」Nd 曲线对【已知甲苯】的 RMS = 0.946，"
     "而最小的是 1-Octanol（0.605）⇒ 甲苯只排第 3** ⇒ "
     "**提示标签分配不可靠或标定偏置（b=+0.71）打乱了排序** ⇒ "
     "**须要求回答：SF 来源？标签分配全过程？为何甲苯不是最吻合的？** ⇒ "
     "**若标签不可靠，75 个点只是一堆没有身份的曲线（U030 价值尽失）**",
     "DERIVED（方法论质询）",
     "PLAN_U/december_sprint/outputs/UT27_AUDIT_BY_LEAD.md; DEC-1200",
     "★★★ 直接决定 U030 能否结案")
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