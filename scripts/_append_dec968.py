#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec968.py — 记录 Sasaki 2015 的提取结果（DEC-968~970）+ 台账 C443-C446
============================================================
CALIBER_CARD
  C  Context      : Sasaki 2015（SEIX）已逐格提取：定量水溶解度序列、六稀释剂介电常数与
                    D 排序、支化的独立效应、以及一段极重要的原文自我限定。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 四条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec968.py
"""
import re

DECS = [
    ("DEC-968",
     "【★★★★★ Sasaki 2015 逐格提取完成：获得跨 4 个数量级的定量水溶解度序列（H17 的核心缺口）】 "
     "**Sasaki, Sugo, Morita, Nash, 「The Effect of Alkyl Substituents on Actinide and Lanthanide "
     "Extraction by Diglycolamide Compounds」, *Solvent Extr. Ion Exch.* 2015, 33(7), 625–641, "
     "DOI `10.1080/07366299.2015.1087209`**（10 个 DGA × 6 种稀释剂）。"
     "**① 定量水溶解度（L2，正文明示）**：**TMDGA 与 TEDGA 无限溶解**；"
     "**TPDGA 57 mM；TBDGA 2.3 mM；TADGA 0.27 mM；THDGA 0.11 mM；TODGA 与 TDDGA 0.042 mM**；"
     "TDdDGA / TEHDGA / DMDPDGA / TPhDGA「很有限」。"
     "**⇒ 水溶解度随链长单调下降 4+ 个数量级，且与 D 在同一批配体上测量。**"
     "**② 六种稀释剂的介电常数与 D(Am) 平均萃取剂依赖斜率（L2）**："
     "**NB 35.7 / DCE 10.45 / OC 10.34 / CL 4.9 / TL 2.24 / DD 2.02**；"
     "斜率 **NB=DCE=OC 2.1 < CL 2.5 < DD 3.4 < TL 3.5**；"
     "**D 值排序 NB > DCE > DD > OC > TL > CL**。"
     "**③ 支化的独立效应（L2）**：「the **D values of TEHDGA and DMDPDGA (branched or asymmetric "
     "amides) are relatively low**, compared to those of DGA derivatives that have "
     "straight-chained dialkyl amide groups」；"
     "装载容量排序 **TDdDGA > TDDGA > TODGA > TEHDGA**。"
     "**⇒ TEHDGA(C8,支化) vs TODGA(C8,直链) 是与链长分开的干净对照** ⇒ "
     "**H02 获得第三个独立支化对照**。"
     "**④ 误差**：放射性计数 2–20%（30000 count/30 min）；D 范围 0.001–1000",
     "PLAN_E/g04_sasaki2015/",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-969",
     "【★★★★★ Sasaki 2015 的原文自我限定与本项目三条独立发现相互印证 ⇒ H08 判定依据显著增强】 "
     "**原文印刷 p.12 明确写道**：「This simplified analysis **assumes that the extractants do "
     "not aggregate**, that the number of metal ions in each complex is 1, and that acid extraction "
     "does not have an effect on slopes. **Since it is not known whether these conditions are met, "
     "determination of the M:L stoichiometry of the complexes must await more detailed equilibrium "
     "analysis.**」"
     "**★ 这与本项目自己的三条独立发现完全吻合**："
     "**①** DEC-950：n 对酸度不敏感（1/2/3 M 三点斜率 2.9678/3.0646/3.0579）；"
     "**②** DEC-963：Tokheim 2020 测得酸度依赖斜率高达 **5.9 ± 0.7**（超化学计量）；"
     "**③** DEC-962：Swami 2018 测得自聚集与载金属后聚集**排序方向相反**。"
     "**⇒ 三条独立证据共同表明：「萃取剂不聚集」这一前提在真实 DGA 体系中不成立。**"
     "**★ 意义**：本项目 H08 判 **SUPPORTED_WEAK 而非 SUPPORTED**（配位数只解释选择性的 31%，"
     "故非充分原因）这一决定，**现在有了原文作者自己的保留作为外部支持**。"
     "**⇒ H08 判定本身不变**（本项目数据未变），但**依据显著增强**。"
     "**★ 另一条自我限定**：原文称「metal:extractant ratios of **1:1 and 1:2 are stable in polar "
     "solvents**, and **1:2, 1:3, and 1:4 are stable in nonpolar solvents**」"
     "⇒ **配位数依赖体系（极性/非极性）** ⇒ 又一条「n 不是固定物性」的证据",
     "PLAN_E/g04_sasaki2015/sasaki2015_key_quotes.csv",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-970",
     "【★★★ 外部文献的可得性分层再次验证：正文可得 ≠ 数值可得】 "
     "Sasaki 2015 的**镧系分配比绝对值在 Supplemental Table S1（付费墙后）**，"
     "正文只给出定性描述（Figure 7 的 D vs 链长、装载容量排序、溶解度数值）。"
     "**★ 本项目采用的是「正文可得的定量部分」**："
     "水溶解度（12 个配体）、六稀释剂介电常数与 D(Am)avg 斜率、支化的定性效应、M:L 自限定。"
     "**★ 凡涉及「D 的绝对数值」处一律标注为不可得，未做任何插值或图读估算**"
     "（DEC-932 的教训：读图必须标 L1，且不得伪装成精确测量）。"
     "**★ 结论**：本项目对外引用的每一层都标了证据等级（L2 正文 / L1 图内 / 不可得），"
     "**H04 缺口因此被精确定位为「需 Supplemental Table S1 的 D 绝对值」**",
     "PLAN_E/g04_sasaki2015/SASAKI2015_FINDINGS.md",
     "★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C443",
     "★ 定量水溶解度序列（12 个 DGA）：TMDGA/TEDGA 无限溶解；TPDGA 57 mM；TBDGA 2.3 mM；"
     "TADGA 0.27 mM；THDGA 0.11 mM；TODGA/TDDGA 0.042 mM；TDdDGA/TEHDGA/DMDPDGA/TPhDGA 很有限",
     "OBSERVED（正文明示，L2）",
     "PLAN_E/g04_sasaki2015/sasaki2015_water_solubility.csv; DEC-968",
     "★ 随链长单调下降 4+ 数量级；与 D 在同一批配体上测量 ⇒ H17 的核心缺口"),
    ("C444",
     "★ 六种稀释剂的介电常数与 D(Am)avg 萃取剂依赖斜率：NB 35.7/2.1、DCE 10.45/2.1、"
     "OC 10.34/2.1、CL 4.9/2.5、TL 2.24/3.5、DD 2.02/3.4；D 排序 NB>DCE>DD>OC>TL>CL",
     "OBSERVED（正文明示，L2）",
     "PLAN_E/g04_sasaki2015/sasaki2015_diluents.csv; DEC-968",
     "⇒ 亲脂性/极性成为**可测连续变量**（H03 的维度）"),
    ("C445",
     "★ 支化的独立效应：TEHDGA 与 DMDPDGA（支化/不对称酰胺）的 D 明显低于直链二烷基酰胺；"
     "装载容量 TDdDGA>TDDGA>TODGA>TEHDGA",
     "OBSERVED（正文明示，L2）",
     "PLAN_E/g04_sasaki2015/sasaki2015_key_quotes.csv; DEC-968",
     "⇒ TEHDGA(C8,支化) vs TODGA(C8,直链) 是与链长分开的干净对照 ⇒ H02 第三个独立对照"),
    ("C446",
     "★ Sasaki 2015 的 M:L 自我限定：「assumes that the extractants do not aggregate… "
     "must await more detailed equilibrium analysis」；且 1:1/1:2 稳定于极性溶剂、"
     "1:2/1:3/1:4 稳定于非极性溶剂",
     "OBSERVED（正文明示，L2）",
     "PLAN_E/g04_sasaki2015/sasaki2015_key_quotes.csv; DEC-969",
     "★ 与本项目三条独立发现（n 酸度不敏感、斜率 5.9、聚集排序相反）相互印证 ⇒ "
     "H08 判定依据显著增强"),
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
    new = """#### 判定更新（PE-G04，2026-12-04，DEC-968~970）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H08 1:2/1:3 物种** | **SUPPORTED_WEAK（维持，但依据显著增强）** | **★ 获得外部作者自己的支持**：Sasaki 2015 明确写道其 M:L 分析「**assumes that the extractants do not aggregate**… **must await more detailed equilibrium analysis**」。本项目三条独立发现（n 对酸度不敏感、Tokheim 斜率 5.9、Swami 2018 聚集排序相反）**共同表明该前提在真实体系中不成立** ⇒ 支持本项目「配位数非充分原因（只解释 31%）」的谨慎判定 |
| **H17 溶解度/聚集** | **NOT_IDENTIFIABLE（维持）** | 从「无任何定量溶解度数据」升级为「有**跨 4 个数量级的定量水溶解度序列**（12 个 DGA）」（L2），且与 D 值在同一批配体上测量 |
| **H03 亲脂性 vs 位阻** | **PENDING（维持）** | 获得两个新维度：**水溶解度**（亲脂性的反向指标）与**六稀释剂介电常数**（NB 35.7 … DD 2.02）及其 D 排序 ⇒ 亲脂性成为**可测连续变量**。缺口精确化为「需同一套 DGA 上配对测溶解度与 SF」 |
| **H02 支化/链长** | **NOT_IDENTIFIABLE（维持）** | 获得**第三个独立支化对照**：TEHDGA(C8,支化) 与 DMDPDGA（芳基不对称）的 D 明显低于直链；装载容量 TDdDGA>TDDGA>TODGA>**TEHDGA** |
| **H04 链长最优区间** | **PENDING（维持）** | Figure 7 直接给「D(An) vs 链长碳数」且支化配体在同图 ⇒ 缺口精确化为「需 Supplemental Table S1 的 **D 绝对值**（付费墙后），而非只有图」 |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H08/H17/H03/H02/H04 依据）")
    else:
        print("[警告] 判定表锚点未找到")

    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d{3})", txt)))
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
