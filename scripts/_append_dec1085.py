#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1085.py — 记录 Mowafy 2014 审计与 H04 的原文依据（DEC-1085~1087）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 审计 H04 的数据来源 Mowafy 2014（原项目此前只有转录表、无原文），
                    取得原文并发现**原文自带 H04 的结论**，本项目此前完全未用。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1085.py
"""
import re

DECS = [
    ("DEC-1085",
     "【★★★★★★ ★★★ ★★ H04 的【原文依据】被找到：Mowafy 2014 的 Table 1 表注与正文"
     "本就给出了「最优区间」的结论，本项目此前【只用了表格数值、未用这段结论】】 "
     "**★ 原文（印刷，Table 1 表注，逐字）**：「**Except for La(III) and Sm(III)**, "
     "the extracting power of the **first group (TBDGA, THDGA, TODGA, TDDGA)** for the "
     "investigated trivalent lanthanides was found to **increase slightly** when increasing "
     "the carbon chain length R and R0 from **C4H9 to C6H13** (R = R0). On the other hand, "
     "the extraction … was found to **suffer a notable decrease** when increasing in the "
     "alkyl chain length from **C4H9 to C8H17 or C12H25**. It was also found that, the "
     "extraction of trivalent lanthanides appears to be **less sensitive** to the changes "
     "in R and R0 **from C8H17 to C12H25 compared to C4H9**.」"
     "**★ 正文（印刷，逐字）**：「the sequence for Ln(III) extraction with **symmetrical "
     "linear chain alkyl group** diglycolamides in toluene at 1.5 M HNO3 is "
     "**TBDGA > THDGA > TDDGA ≈ TODGA**」"
     "**★ ⇒ 原文明确给出「TDDGA ≈ TODGA」（C12 与 C8 基本持平）"
     "⇒ **★ 这正是 H04「存在最优区间而非无条件单调」的原文依据**："
     "**C4→C6 上升、C6→C8 下降、C8→C12 基本持平**。"
     "**★ ⇒ 本项目此前用「现算的 SF 序列」得出「严格单调」，"
     "而原文的 D 序列给出「TDDGA ≈ TODGA」的持平 ⇒ "
     "**★ 二者的差异源于指标不同（D vs SF）且元素集不同（8 vs 14）⇒ 必须并列陈述，不得互相替代。**"
     "**★ 原文还给了机制**：「the decrease in complexing ability of diglycolamides with "
     "long alkyl chains can be explained by **steric hindrance caused by bulky substituents**」",
     "PLAN_E/g88_mowafy_audit/MOWAFY_AUDIT.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1086",
     "【★★★★★★ ★★ 口径核对：Mowafy 2014 的 Table 1 与 Figure 4 是【两个不同实验】，"
     "本项目引用 Table 1 ⇒ 口径正确，但引用时必须写明条件】 "
     "**★ Table 1（本项目转录表的数据来源）**（原文逐字）：「The extraction of La(III), "
     "Nd(III), Sm(III), Eu(III), Gd(III), Dy(III), Er(III) and Lu(III) from **1.5 M HNO3** "
     "solution by **0.1 M** of the different four groups of diglycolamides in **toluene**」"
     "；实验部分另载「Unless otherwise stated **toluene** was used as diluent for the ten "
     "diglycolamides」「aqueous feed contained **5 × 10⁻³ M** of metal nitrate」「about "
     "**15 min** (equilibrium)」「**25 ± 0.5 °C**」。"
     "**★ Figure 4（原子序数曲线）图注**：「Organic phase is **0.12 M TODGA** or "
     "**0.1 M TDDGA in n-dodecane**; aqueous phase is 1.5 M HNO3」"
     "**★ ⇒ 二者是不同实验（稀释剂：甲苯 vs 正十二烷；TODGA 浓度：0.1 vs 0.12 M）"
     "⇒ 本项目使用 Table 1 而非 Figure 4 ⇒ **口径正确 ✓**；"
     "**★ 但今后引用必须写「Table 1 / 甲苯 / 1.5 M HNO₃ / 0.1 M DGA」，不可笼统说「Mowafy 2014 的结果」**。"
     "**★ 转录覆盖度**：10 配体 × 8 金属 = **80 行，完整 ✓**；"
     "**★ 金属集为 8 个（La, Nd, Sm, Eu, Gd, Dy, Er, Lu）——非全镧系**（本项目的 SF(Nd/Dy) 只用其中两个）。",
     "PLAN_E/g89_mowafy_verify/MOWAFY_CONDITION_VERIFY.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1087",
     "【★★★★★ 限定语审计的第三次应用：Mowafy 2014 同样自述「不聚集」假设 —— "
     "「不聚集前提」在外部文献中是【普遍做法】而非本项目的独创要求】 "
     "**★ 原文逐字**：「From dilute nitric acid solution, 1 M HNO3, where the activity "
     "coefficient is almost unity and **neglecting the aggregation of the TDDGA**, "
     "the slopes obtained in Table 2 can be taken as **stoichiometric numbers** of the "
     "extracted species.」"
     "**★ ⇒ 这是第三处外部文献自述的「不聚集」假设**"
     "（另两处：Stamberga 2020 的「assuming that aggregation and organic-phase nonideality "
     "can be neglected in interpretation of the slopes」；"
     "Swami 2018 引述的「Previous studies have shown that organic phases and metal ions "
     "do not aggregate when lanthanide ions are extracted by DGA ligands」）"
     "**★ ⇒ 统一结论**：**「n = 配位数」的解释在 DGA 文献中普遍依赖「不聚集」假设，"
     "且文献自身会明说** ⇒ **本项目 DEC-969/973 要求的「凡引用须附带该声明」"
     "与外部文献的惯例一致 ✓**"
     "**★ ⇒ 另注**：Mowafy 的假设还附带「activity coefficient is almost unity」（1 M HNO₃）"
     "⇒ **该假设只在稀酸（1 M）下成立** ⇒ 本项目在 3 M HNO₃ 下引用斜率时"
     "**这一附加限定同样需要声明**。",
     "PLAN_E/g88_mowafy_audit/MOWAFY_AUDIT.md",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C561",
     "★ **H04 的原文依据（此前完全未用）**：Mowafy 2014 的 Table 1 表注给出"
     "「C4→C6 上升、C6→C8 下降、**C8→C12 持平**（less sensitive）」，"
     "正文给出排序「**TBDGA > THDGA > TDDGA ≈ TODGA**」⇒ "
     "**原文本身即支持 H04 的「最优区间」**",
     "OBSERVED（印刷表注 + 正文，逐字，L2）",
     "PLAN_E/g88_mowafy_audit/MOWAFY_AUDIT.md; DEC-1085",
     "★★ **本项目现算的 SF 序列（严格单调）与原文的 D 序列（TDDGA≈TODGA）并列陈述**，"
     "差异源于指标（D vs SF）与元素集（8 vs 14）不同"),
    ("C562",
     "★ **Mowafy 2014 口径核对**：Table 1（1.5 M HNO₃ / 0.1 M DGA / **甲苯** / 25±0.5 °C / "
     "O:A=1:1 / 15 min / 进料 5 mM）与 Figure 4（**正十二烷** / 0.12 M TODGA）"
     "**是两个不同实验** ⇒ 本项目用 Table 1 **口径正确 ✓**；"
     "转录 **10 配体 × 8 金属 = 80 行完整 ✓**（**金属集非全镧系**）",
     "OBSERVED（印刷图注 + 实验部分，逐字）",
     "PLAN_E/g89_mowafy_verify/MOWAFY_CONDITION_VERIFY.md; DEC-1086",
     "★ **今后引用必须写明「Table 1 / 甲苯 / 1.5 M HNO₃ / 0.1 M DGA」**"),
    ("C563",
     "★ **第三处外部文献自述的「不聚集」假设**：Mowafy 2014「neglecting the aggregation of "
     "the TDDGA, the slopes … can be taken as stoichiometric numbers」"
     "⇒ **「n = 配位数」依赖「不聚集」是 DGA 文献的普遍做法，且文献自身会明说** "
     "⇒ 本项目 DEC-969/973 的要求与外部惯例一致 ✓；"
     "**附加限定：该假设只在稀酸（1 M HNO₃，活度系数近 1）下成立** ⇒ 3 M 下引用需另行声明",
     "OBSERVED（印刷正文，逐字）",
     "PLAN_E/g88_mowafy_audit/MOWAFY_AUDIT.md; DEC-1087",
     "★★ 三处外部印证：Stamberga 2020 / Swami 2018 / Mowafy 2014"),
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
    new = """#### 判定更新（PE-G88/G89，2026-12-04，DEC-1085~1087）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H04 正构链长的最优区间** | **PENDING（★ 性质再变：★ 原文依据被找到）** | **★★ Mowafy 2014 的【原文依据】被找到**（本项目此前只有转录表、无原文）：**Table 1 表注**「Except for La(III) and Sm(III), the extracting power of the first group (TBDGA, THDGA, TODGA, TDDGA) … **increase slightly** when increasing the carbon chain length from **C4H9 to C6H13** … **suffer a notable decrease** from C4H9 to **C8H17 or C12H25** … **less sensitive** from **C8H17 to C12H25** compared to C4H9」；**正文**「the sequence … is **TBDGA > THDGA > TDDGA ≈ TODGA**」⇒ **★ 原文本身即给出「C8 与 C12 持平」⇒ 支持 H04 的「最优区间」**。**★ 口径**：本项目用 Table 1（**甲苯** / 1.5 M HNO₃ / 0.1 M DGA），Figure 4 是不同实验（**正十二烷** / 0.12 M TODGA）⇒ **口径正确 ✓**；转录 **10 配体 × 8 金属 = 80 行完整**。**★ 并列陈述义务**：本项目现算的 SF(Nd/Dy) 序列为**严格单调**，而原文的 D 序列给出 **TDDGA ≈ TODGA** ⇒ **差异源于指标（D vs SF）与元素集（8 vs 14）不同，不得互相替代** |
| **H08 的「不聚集」前提** | **SUPPORTED_WEAK（★ 第三处外部印证）** | **★ Mowafy 2014 原文**：「**neglecting the aggregation of the TDDGA**, the slopes obtained in Table 2 can be taken as **stoichiometric numbers**」⇒ **三处外部文献（Stamberga 2020 / Swami 2018 / Mowafy 2014）都自述该假设** ⇒ **「n = 配位数」依赖「不聚集」是 DGA 文献的普遍做法**，本项目 DEC-969/973 的「凡引用须附带该声明」与外部惯例一致 ✓；**★ 附加限定：该假设附带「活度系数近 1」（1 M HNO₃）⇒ 在 3 M HNO₃ 下引用斜率时这一附加限定同样需要声明** |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H04 原文依据 + H08 第三处印证）")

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
