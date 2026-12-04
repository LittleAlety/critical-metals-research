#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1033.py — 记录 Ravi 2016 Table 1 权威结构表与「第三维度」发现（DEC-1033~1035）
============================================================
CALIBER_CARD
  C  Context      : PE-G39 读到 Ravi 2016 自己的 Table 1（结构表，权威），
                    并用它检验 δ/γ 主效应可分离性，得到一个结构性发现。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1033.py
"""
import re

DECS = [
    ("DEC-1033",
     "【★★★★★★ Ravi 2016 自己的 Table 1 是权威结构表，并修正一处记录错误】 "
     "**★ Ravi 2016 的 Table 1 标题为「The structure of various DGAs studied in the present work」"
     "（印刷 p.33），给出每个配体的 R¹/R²（两臂的确切取代基）** —— "
     "**比摘要命名更直接，也比本项目此前的记录更可靠**。"
     "**Table 1（R¹ | R²）**："
     "TEHDGA = 2-ethylhexyl | 2-ethylhexyl；**DEHDODGA = 2-ethylhexyl | Octyl**；"
     "TODGA = Octyl | Octyl；**D²DHDGA = Decyl | Hexyl**；"
     "**DBD³DGA = Dodecyl | Butyl**；THDGA = Hexyl | Hexyl；TDDGA = Decyl | Decyl。"
     "**★ 修正**：本项目此前把 **DBD³DGA 记为「R¹=Butyl, R²=Dodecyl」**，"
     "**实际是 R¹=Dodecyl、R²=Butyl（顺序相反）** ⇒ **δ 与 γ 不受影响**（对称操作），"
     "但记录已更正。"
     "**★ 附带确认**：Ravi 2016 的酸度范围为 **0.1–6 M HNO₃**、"
     "有机相 **0.1 M DGA/n-十二烷**、**Am 与 Eu 各做、全部 duplicate**、"
     "示踪为 ²⁴¹Am / ¹⁵²⁺¹⁵⁴Eu。"
     "**★ 另一条原文判据**：「The studies on various DGAs indicate that the extraction of "
     "trivalent metal ions and third phase formation behavior in DGAs are strongly dependent "
     "on the **nature of alkyl group attached to amidic nitrogen atom**」"
     "—— 与 DEC-995 的「支化双面性」同向。",
     "PLAN_E/g39_main_effects/ravi2016_table1_truth.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1034",
     "【★★★★★★ ★ δ 与 γ 的主效应在数学上可分离（设计矩阵满秩），但模型严重失配 ⇒ "
     "存在一个未被 δ/γ 覆盖的「第三维度」】 "
     "**★ 检验（`scripts/pe_g39_main_effects.py`）**：在 Ravi 2016 的 **C32H98 同总组成子集**内"
     "（TEHDGA、DEHDODGA、TODGA、D²DHDGA 四点有 D_Am），"
     "对 **log10(D_Am) ~ [1, δ, γ]** 做最小二乘："
     "**设计矩阵秩 = 3（满秩）⇒ δ 与 γ 的主效应在数学上可分离 ✓**；"
     "拟合得 **log10(D_Am) = −0.0906 − 0.7044·δ + 0.1118·γ** "
     "⇒ **δ↑ ⇒ 绝对萃取变弱**（系数 −0.7044）。"
     "**★ 但模型失配**：**TODGA 与 TEHDGA 的 (δ, γ) 完全相同（0, 0），"
     "而 D_Am 相差 54.45×（5.990 vs 0.110）** ⇒ **残差 ±0.868 log 单位**，"
     "是全部点中最大的。"
     "**★ ⇒ 结论：「δ（碳数分配）+ γ（身份差异）」两个维度**不足以描述同总组成系列**。"
     "**★ 缺失的第三维度是「基团的绝对属性（支化程度/位阻）」** —— "
     "它**不是「两臂之间」的差异**，而是**分子整体的绝对属性**。"
     "**★ ⇒ 修正 DEC-1026 的「两维度」说法为「**两相对维度（δ, γ）+ 一绝对维度（基团属性）**」。**"
     "**★ 意义**：这与 DEC-1026 的「碳数均衡 ≠ 结构均衡」是同一件事的更精确版本 —— "
     "**结构描述至少需要三个正交坐标，而非两个。**",
     "PLAN_E/g39_main_effects/ravi2016_table1_truth.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1035",
     "【★★★★★ H01 的剩余缺口②（δ 与 γ 主效应分离）已在数学上解决，但代价是发现第三个维度】 "
     "**★ 状态更新**：H01 的三个剩余缺口中，"
     "**②「δ 与 γ 的主效应分离」已可判定为「可分离（秩 3）」**，"
     "**但同时暴露 ③「结构描述需第三维度」这一新问题**。"
     "**★ ⇒ H01 的表述须再细化一层**："
     "「两端酰胺取代基**分布均衡**有利重稀土选择性」中的「分布均衡」，"
     "**至少包含两个相对坐标（碳数分配的 δ、基团身份差异的 γ）**，"
     "**且其效应与「基团绝对属性（链长/支化）」正交** ⇒ "
     "**任何只用一个标量描述「不均衡」的模型都会失配**（TODGA/TEHDGA 的 54× 即为反例）。"
     "**★ 这与本项目 PE-G15 的统一结论（结构→选择性不是函数关系，而是多维依赖）"
     "在同总组成子集内再次印证 —— 且此处给出了**形式化的三个坐标**。",
     "PLAN_E/g39_main_effects/",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C512",
     "★ Ravi 2016 Table 1（R¹|R²，权威）：TEHDGA 2-EH|2-EH、DEHDODGA 2-EH|Octyl、"
     "TODGA Octyl|Octyl、D²DHDGA Decyl|Hexyl、**DBD³DGA Dodecyl|Butyl**（修正此前记录）、"
     "THDGA Hexyl|Hexyl、TDDGA Decyl|Decyl",
     "OBSERVED（印刷 Table 1，L2）",
     "PLAN_E/g39_main_effects/ravi2016_table1_truth.csv; DEC-1033",
     "★ 修正 DBD³DGA 的 R¹/R² 顺序（δ、γ 不受影响）"),
    ("C513",
     "★ **δ/γ 主效应可分离性**：C32H98 同总组成子集内 log10(D_Am) ~ [1,δ,γ] "
     "**设计矩阵秩 = 3（满秩）**；拟合 **−0.0906 − 0.7044·δ + 0.1118·γ**；"
     "**δ↑ ⇒ 绝对萃取变弱**",
     "DERIVED（最小二乘 + 秩检验）",
     "PLAN_E/g39_main_effects/ravi2016_table1_truth.csv; DEC-1034",
     "★★ H01 剩余缺口②已在数学上解决"),
    ("C514",
     "★ **模型失配 ⇒ 第三维度**：TODGA 与 TEHDGA 的 (δ,γ) 同为 (0,0) "
     "但 D_Am 相差 **54.45×**（5.990 vs 0.110），残差 **±0.868 log 单位**（最大）"
     "⇒ **缺失维度是「基团的绝对属性（支化/位阻）」，它不是「两臂之间」的差异**",
     "DERIVED（残差分析）",
     "PLAN_E/g39_main_effects/ravi2016_table1_truth.csv; DEC-1034",
     "★★ **结构描述需「两相对维度 + 一绝对维度」**，修正 DEC-1026 的「两维度」说法"),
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
    new = """#### 判定更新（PE-G39，2026-12-04，DEC-1033~1035）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H01 两端取代基分布均衡** | **SUPPORTED_WEAK（维持；★ 剩余缺口②已在数学上解决，同时暴露第三维度）** | **★ Ravi 2016 自己的 Table 1（结构表，权威）**给出 R¹/R²（并修正 DBD³DGA 的 R¹/R² 顺序记录）。**★ 主效应分离检验**：在 **C32H98 同总组成子集**内，**log10(D_Am) ~ [1, δ, γ] 的设计矩阵秩 = 3（满秩）⇒ δ 与 γ 的主效应可分离**；拟合 **−0.0906 − 0.7044·δ + 0.1118·γ** ⇒ **δ↑ ⇒ 绝对萃取变弱**。**★ 但模型失配**：**TODGA 与 TEHDGA 的 (δ,γ) 同为 (0,0) 而 D_Am 相差 54.45×**（残差 ±0.868 log，最大）⇒ **缺失的第三维度是「基团的绝对属性（支化/位阻）」** ⇒ **结构描述需「两相对维度（δ, γ）+ 一绝对维度」** ⇒ **修正 DEC-1026 的「两维度」说法** |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H01 第三维度）")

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
