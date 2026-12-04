#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1063.py — 记录三点锚定检验与「结合增益放大」量化（DEC-1063/1064/1065）
============================================================
CALIBER_CARD
  C  Context      : Zhao 2026 的配体 = 本项目 Lᴵ、条件相同 ⇒ 首次实现
                    「用 3 个 DFT 点锚定本项目 14 个实验点」的检验，
                    并量化「结合增益的微小变化 → 巨大的萃取差异」。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1063.py
"""
import re

DECS = [
    ("DEC-1063",
     "【★★★★★★ ★★ 首次实现「用 3 个 DFT 点锚定本项目 14 个实验点」："
     "RMS 残差 0.229 log（1.69 倍）⇒ 通过】 "
     "**★ 前提**：**Zhao 2026 的配体 DMDODGA = 本项目 Lᴵ**，且条件与本项目完全相同"
     "（3 M HNO₃ / 40-60 辛醇-煤油）⇒ 其 Table 1 可直接与本项目 LI 全镧系 D 对接。"
     "**★ 方法**：以 **Ellis 2020 明确给出的先验形状**"
     "（「a quadratic dependence on the ionic radius」）为模型，"
     "即 `logD = a·(1/r)² + b·(1/r) + c`（**不是事后拟合**）；"
     "用 Zhao 的 **La / Eu / Yb 三点**定系数（a = +12.6124、b = −14.0802、c = +2.4966），"
     "再**预测其余 11 个元素**。"
     "**★ 结果**：11 个非锚点的残差为 −0.347（Nd）… +0.377（Er），"
     "**RMS 残差 = 0.2291 log 单位（1.69 倍）**，"
     "**全部残差在 0.45–2.38 倍之间，无离群点** "
     "⇒ **通过事先声明的 0.5 log（3 倍）阈值**。"
     "**★ 边界（必须写清）**：①三个锚点不是随机的（La/Eu/Yb 覆盖两端与中部）"
     "⇒ **不能声称「3 点即可预测全序列」**，只能说「**该二次形状能同时容纳 3 个 DFT 锚点与"
     "11 个独立实验点**」；②DFT 为气相、实验为液相（DEC-921）；"
     "③Shannon 八配位半径为外部常数。"
     "**★ 意义**：**这是本项目第一次把「计算化学的机制量」与「实验的萃取量」"
     "在同一配体、同一条件下定量对接**，"
     "并且**用独立实验点检验了该对接**。",
     "PLAN_E/g62_zhao_anchor/ZHAO_ANCHOR_TEST.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1064",
     "【★★★★★★ ★★ 「结合增益的微小变化 → 巨大的萃取差异」的量化："
     "**MBO 仅变 6.3%，logD 变 3.57 个数量级** ⇒ H06「竞争」命题的定量含义确立】 "
     "**★ 在本项目配体（DMDODGA = Lᴵ）与本项目条件下（Zhao 2026 的 Table 1 + 本项目印刷表格）**："
     "**MBO_avg 从 La 到 Yb 只变化 6.3%**（0.208 → 0.221）；"
     "**醚氧键长缩短 0.260 Å**（2.724 → 2.464 Å）；"
     "**而 logD 变化 3.568 个数量级**（−0.5528 → 3.0153，即 D 从 0.28 到 1035.87）。"
     "**★ ⇒ 核心结论：若只有「结合增益」一个因素，"
     "6.3% 的变化不可能产生 3.57 个数量级的差异 "
     "⇒ **必然存在另一个主导因素与之竞争或放大**。"
     "**★ ⇒ 这就是 H06「竞争」命题的定量含义，且它同时把 H06 与本项目的统一结论接上了**："
     "**竞争的结果由其他维度决定** —— 而本项目已确立的其他维度包括"
     "**分配（δ/γ）、介质、聚集、检测限伪影方向**（DEC-1003/1004、DEC-1051、DEC-1061）。"
     "**★ ⇒ H06 的正确表述（进一步精化）**："
     "**「结合增益（及其应变代价）在镧系上的变化幅度，远小于萃取选择性的变化幅度 "
     "⇒ 竞争的结果由其他维度决定；且应变项的方向依赖配体骨架。」**",
     "PLAN_E/g62_zhao_anchor/ZHAO_ANCHOR_TEST.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1065",
     "【★★★★★ 方法学：离群点必须触发**输入核查**，而不是被当作「模型的失败」】 "
     "**★ 本轮实例**：三点锚定检验的首版给出 Gd 残差 **+0.8635 log（7.3 倍）**的离群点。"
     "**★ 回查发现**：**Shannon 八配位半径表中 Gd 被误写为 1.000 Å（实为 0.938 Å，"
     "1.000 是 Nd 的值）** ⇒ Gd 的 1/r 被算成与 Nd 相同 "
     "⇒ **预测值被强制等于 Nd 的预测值** ⇒ 假离群点。"
     "**★ 修正后**：Gd 残差 +0.0718（1.18 倍），"
     "**RMS 残差由 0.3461 降至 0.2291 log（1.69 倍）**，无离群点。"
     "**★ ⇒ 纪律（DEC-961「脚本不报错 ≠ 结果正确」的同族）："
     "**一个离群点首先要怀疑输入，而不是立刻归因于模型**；"
     "**并且脚本应当内置离群点检查**（本次已加：|残差| > 0.48 log 或倍数 > 3 即触发回查）。"
     "**★ 附带教训**：**外部常数表（离子半径）同样需要核查** —— "
     "本项目的所有「按元素取值」的表都应视为**潜在的单点错误源**。",
     "PLAN_E/g62_zhao_anchor/ZHAO_ANCHOR_TEST.md",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C542",
     "★ **三点锚定检验通过**：以 Ellis 的先验二次形状 logD = a(1/r)²+b(1/r)+c，"
     "用 Zhao 2026 的 La/Eu/Yb 三点定系数，预测本项目 11 个非锚点元素 "
     "⇒ **RMS 残差 0.2291 log（1.69 倍）**，无离群点，**通过事先声明的 0.5 log 阈值**",
     "DERIVED（先验形状 + 独立点预测）",
     "PLAN_E/g62_zhao_anchor/ZHAO_ANCHOR_TEST.md; DEC-1063",
     "★★ 首次把计算化学机制量与实验萃取量在同配体同条件下定量对接并用独立点检验"),
    ("C543",
     "★ **「结合增益微小变化 → 巨大萃取差异」量化**："
     "MBO_avg La→Yb 仅变 **6.3%**（0.208→0.221）、醚氧键长缩短 0.260 Å，"
     "**而 logD 变 3.568 个数量级**（D 0.28→1035.87）",
     "DERIVED（现算）",
     "PLAN_E/g62_zhao_anchor/ZHAO_ANCHOR_TEST.md; DEC-1064",
     "★★ **H06「竞争」命题的定量含义**：必然有另一主导因素竞争/放大 ⇒ "
     "竞争结果由其他维度决定"),
    ("C544",
     "★ 方法学：离群点先查输入 —— Gd 的 Shannon 八配位半径误写为 1.000（实为 0.938）"
     "造成假离群点（+0.86 log）；修正后 RMS 残差由 0.3461 降至 0.2291 log",
     "DERIVED（纠错记录）",
     "PLAN_E/g62_zhao_anchor/ZHAO_ANCHOR_TEST.md; DEC-1065",
     "★★ **外部常数表同样需核查**；脚本已内置离群点检查"),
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

    p3 = "PLAN_C/PLAN_C_COMPLETION_REPORT.md"
    t3 = open(p3, encoding="utf-8").read()
    anchor = "#### 新增可引用事实（不改变判定，但可供后续引用）"
    new = """#### 判定更新（PE-G62，2026-12-04，DEC-1063~1065）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H06 镧系收缩结合增益与配位应变竞争** | **SUPPORTED_WEAK（★ 进一步精化表述）** | **★ 首次实现「3 个 DFT 点锚定 14 个实验点」**：以 Ellis 的**先验**二次形状 `logD = a(1/r)²+b(1/r)+c`，用 Zhao 2026 的 **La/Eu/Yb 三点**（配体 DMDODGA = 本项目 Lᴵ、条件相同）定系数 ⇒ **11 个非锚点元素的 RMS 残差 = 0.2291 log（1.69 倍）**，无离群点，**通过事先声明的 0.5 log 阈值**。**★ 「竞争」的定量含义**：**MBO_avg 从 La 到 Yb 仅变 6.3%**（0.208→0.221，醚氧键长缩短 0.260 Å），**而 logD 变 3.568 个数量级**（0.28 → 1035.87）⇒ **若只有「结合增益」一个因素，6.3% 的变化不可能产生 3.57 个数量级的差异 ⇒ 必然存在另一个主导因素与之竞争或放大** ⇒ **H06 精化为：「结合增益（及其应变代价）在镧系上的变化幅度远小于萃取选择性的变化幅度 ⇒ 竞争的结果由其他维度决定；且应变项的方向依赖配体骨架」** |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H06 精化）")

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
