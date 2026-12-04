#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1181.py — U032 根因定位：退化的测试配置，并非物理结论（DEC-1181/1182）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 我此前（DEC-1176/1177）基于队员的「min SV = 0」得出
                    「多状态参数不可辨识」的结论，并据此说「PLAN U v0.2 的三状态优势
                    不能作为多物种证据」。
                    **本轮我读了他的源代码，找到真正的根因，因此必须修正我自己的结论。**
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账
  R  Reproduce    : python scripts/_append_dec1181.py
"""
import re

DECS = [
    ("DEC-1181",
     "【★★★★★★ ★★★ ★★ **U032「不可辨识」的真正根因已定位：是退化的测试配置，不是物理结论** —— "
     "**我此前（DEC-1176/1177）据此得出的结论必须修正**】 "
     "**★ 根因（读 `test_jac_debug.py` 源码定位，两条各自致命）**："
     "**① `logK = np.tile(logK_base[:n], (3, 1))`** ⇒ **三个金属共用完全相同的一套 logK** "
     "⇒ **D_Nd = D_Dy = D_Pr ⇒ SF ≡ 1 ⇒ 选择性信息为零**；"
     "**② `L_T = 0.05`（单个浓度点）** ⇒ **无浓度响应信息**。"
     "**★ 且他的 `jacobian()` 里 `J = np.zeros((n_metals, n_states))`、`dK[:, j] += eps`** "
     "⇒ **对「所有金属的同一个状态」同时扰动同一个量** ⇒ "
     "**三个金属的 logK 被绑在一起 ⇒ J 的三行逐位相同**（我已实测确认）。"
     "**★★ ⇒ 有效独立观测数 = 1（不是 3），而参数 2–3 个 ⇒ 必然秩亏。** "
     "**「min SV = 0」是【代数必然的结果】，与物理无关。**"
     "**★ 用正确配置（每金属独立 logK + 5 个浓度点 ⇒ 15 个观测）重算**："
     "**n=[2] rank 3/3、cond 1.0；n=[2,3] rank 6/6、cond 38.3（5 次试验全有限）；"
     "n=[2,3,4] rank 9/9、cond 205.8（5 次试验全有限）** "
     "⇒ **满秩 ⇒ 可辨识**。"
     "**★★ ⇒ 修正我自己的结论**："
     "**「多状态参数不可辨识」不成立**；"
     "**正确表述是「条件数随状态数上升（1→38→206），单个 K_n 的估计方差大，"
     "不宜对 K₂ 与 K₃ 分别做物理解释；但模型作为【预测】工具是合法的」。**",
     "PLAN_U/december_sprint/outputs/U032/root_cause_analysis.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1182",
     "【★★★★★★ ★★ **一次典型的「层级混淆」错误，以及它的教训** —— "
     "我在两轮里把「配置假象」「参数相关性」「不可辨识」三件不同的事混为一谈】 "
     "**★ 三件事必须分开**："
     "**① `min SV 精确 = 0`** ⇒ 成因是**共享 logK + 单浓度 ⇒ 有效观测 1 个** "
     "⇒ **❌ 配置假象，不是物理**；"
     "**② 条件数随状态数上升（1 → 38 → 206）** ⇒ 成因是**多状态参数的固有相关性**"
     "（`l²` 与 `l³` 在窄 l 区间形状相似）⇒ **✅ 真实，但程度有限**；"
     "**③ 「参数不可辨识」** ⇒ 需要「秩亏」或「条件数极大 + 观测数不足」"
     "⇒ **❌ 在 15 个观测、rank 满的情况下不成立**。"
     "**★ 我的错误链条**：DEC-1176 我复算得 1.7e-2 / 4.1e-4（非 0），"
     "**当时我说「趋势一致」——但那是因为我的参数化本就是每金属独立的（= 正确配置），"
     "所以我复现不出 0 是必然的；我没读他的源码，就把它解释成「数值不同但结论同向」** ⇒ "
     "**这是一个「用错误的方法去验证错误」的例子**。"
     "**★ 教训（本项目第九条）**：**当自己复算不出对方的数字时，第一件事是读对方的【源代码】"
     "（参数化、循环、索引），而不是猜「数值差异但结论同向」。**"
     "**「结论同向」是最容易的自我安慰，也是最容易掩盖真问题的。**"
     "**★ 与 DEC-1065（离群点先查输入）、DEC-1156（先怀疑测试而非被测对象）同族，"
     "但更进一层：不只是「查输入」，而是「读对方的实现」。**",
     "PLAN_U/december_sprint/outputs/U032/root_cause_analysis.csv",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C656",
     "★★★ **U032「不可辨识」的根因已定位**：队员的 `test_jac_debug.py` 里 "
     "**① `logK = np.tile(logK_base[:n], (3,1))`（三金属共用同一套 logK ⇒ SF≡1）**、"
     "**② `L_T=0.05` 单浓度**、**③ `jacobian()` 中 `dK[:,j] += eps` 对三金属同时扰动** "
     "⇒ **J 三行逐位相同 ⇒ 有效观测数=1 < 参数数 ⇒ 必然秩亏**；"
     "**「min SV=0」是代数必然而非物理**；"
     "**正确配置（每金属独立 logK + 5 浓度 = 15 观测）下 rank 满（3/6/9），cond 1.0/38.3/205.8**",
     "OBSERVED（读源码 + 独立复算）",
     "PLAN_U/december_sprint/outputs/U032/root_cause_analysis.csv; DEC-1181",
     "★★★ 修正 DEC-1176/1177 的结论"),
    ("C657",
     "★★ **层级混淆错误**：我把「配置假象（min SV=0）」「参数相关性（cond↑）」「不可辨识」混为一谈；"
     "**且 DEC-1176 中我复算得 1.7e-2（非 0）却解释为「趋势一致」——"
     "实际是因为我的参数化本就是正确配置，必然复现不出 0；我没读他的源码** ⇒ "
     "**教训第九条：复算不出对方数字时，第一件事是读对方的源代码（参数化/循环/索引），"
     "而不是猜「数值不同但结论同向」**",
     "DERIVED（纠错记录）",
     "PLAN_U/december_sprint/outputs/U032/root_cause_analysis.csv; DEC-1182",
     "★★ 「结论同向」是最容易的自我安慰"),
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