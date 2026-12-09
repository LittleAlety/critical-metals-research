#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec990.py — 记录 Ravi 2012/2013 的成果（DEC-990~992）+ 台账 C467-C470
============================================================
CALIBER_CARD
  C  Context      : Ravi 2012/2013 (JRNC) 提供三张完整表格与三条对本项目直接相关的结果，
                    其中「选择性排序随配体浓度反转」是本项目「条件→选择性」通路的
                    最直接外部证据。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 四条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec990.py
"""
import re

DECS = [
    ("DEC-990",
     "【★★★★★★ Ravi et al. 2012/2013 (JRNC)：用链长替代相改性剂抑制三相，三张完整表格】 "
     "**Ravi, Venkatesan, Antony, Srinivasan, Vasudeva Rao, 「Tuning the diglycolamides for "
     "modifier-free minor actinide partitioning」, *J. Radioanal. Nucl. Chem.* 2013, 295, "
     "1283–1292, DOI `10.1007/s10967-012-1905-9`**（scihub 获取，BARC 印度）。"
     "**体系：0.03 或 0.1 M DGA / n-十二烷（无辛醇、无相改性剂）**。"
     "**★ Table 3（L2）**：DHDODGA / TODGA / D²DODGA / D³DODGA 的 "
     "**[HNO₃]ini = 4 / 6 / 7 / 12 M，LOC = 0.08 / 0.18 / 0.20 / 0.28，"
     "CAC = 3.2 / 5.1 / 5.6 / 9.3**"
     "**⇒ 链长↑ ⇒ LOC/CAC 单调↑（CAC 2.91×）⇒ 三相起始酸度 4 → 12 M。**"
     "**★ 同时**：**DGA:HNO₃ 的化学计量随链长从 1:1 → 1:2 → 1:3 变化**"
     "（原文归因：**链长↑ ⇒ 酰胺羰基质子化↑ ⇒ 极性↑**）"
     "——**与 DEC-982 的质子化驱动机制相互印证**。"
     "**★ 这是一条不用相改性剂的路线的完整定量示范**，"
     "正是本项目 H12/H14 所缺的方法学参照。",
     "PLAN_E/g11_ravi2012/",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-991",
     "【★★★★★★ ★ 最重要的新证据：「结构 → 选择性」不是单值映射 —— 选择性排序随配体浓度反转】 "
     "**Ravi 2012 印刷 p.1289 原文**：「the distribution ratio of Am(III) **increases in the "
     "order D³DODGA < D²DODGA < DHDODGA when the concentration of DGA is 0.1 M**. The order "
     "**changes to D³DODGA < DHDODGA < D²DODGA when the concentration of DGA is 0.03 M**. … "
     "the study thus shows that **depending upon the concentration of DGA employed for "
     "extraction, the order of selectivity is different**.」"
     "**⇒ 同样的三个配体，仅把配体浓度从 0.1 M 降到 0.03 M，相对次序就交换了。**"
     "**★ 这是本项目「条件 → 选择性」通路最直接的外部证据之一** —— "
     "它与本项目 PM24 的发现（相改性剂使 Lu/La 从 120 变到 15–21，**8×**）"
     "**方向一致、机理同源**：**配体浓度/条件是选择性的主导变量，"
     "而「配体身份」的排序本身是条件依赖的**。"
     "**★ 由此得到一条对全项目表述都重要的纪律**："
     "**任何「配体 A 优于配体 B」的陈述，必须同时写明配体浓度与酸度**；"
     "否则该陈述不成立（可被同一篇文献的反转数据直接推翻）。"
     "**★ 配套数据（Table 1，L2）**：SF(Eu/Am) 在 [HNO₃]=0.1/0.5/1/2 M 下分别为 "
     "DHDODGA 39/14/4/1.8、TODGA 11/9/5/2、D²DODGA 38/21/6/2、D³DODGA 10/7/9/5 "
     "⇒ **SF 随酸度单调下降，且 >2 M 时所有配体都趋于 1**（与 DEC-976 的「最优酸度 3–4 M」"
     "在不同酸度区间上相容）",
     "PLAN_E/g11_ravi2012/RAVI2012_FINDINGS.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-992",
     "【★★★★★ n 对「链长」敏感、对「酸度」不敏感 —— 两个不同的维度】 "
     "**Ravi 2012 Figure 5 的配体浓度依赖斜率（L1，图内拟合方程）**："
     "**DHDODGA 斜率 4（R²=0.994）、D²DODGA 斜率 3（0.998）、D³DODGA 斜率 3（0.996）** "
     "⇒ **金属-溶剂合物的 n 随链长下降而升高（3 → 4）**；"
     "原文称「the number of DGA molecules associated with Am(III) **increases with decreasing "
     "the chain length**」。"
     "**★ 与本项目对照**：本项目 DEC-950 测得 **n 对酸度不敏感**（1/2/3 M 三点斜率 "
     "2.9678/3.0646/3.0579）⇒ **n 对「链长」敏感、对「酸度」不敏感** —— "
     "**这是两个互相独立的维度**，本项目此前只识别了后者。"
     "**★ 对 H08 的意义**：n 的「可变量」属性再次坐实"
     "（与 DEC-937 的 Kajan 稀释剂改变 n 跨度 0.96–1.45 同源）；"
     "**H08 维持 SUPPORTED_WEAK**（本项目数据未变），"
     "但「n 是固定物性」这一隐含假设被进一步排除。"
     "**★ 方法学副产品**：本轮 DGA 数据源 **10 篇已取得 5 篇**"
     "（Ravi 2012、Ravi 2016、Stamberga 2020、Tokheim 2020、+ 2 篇本轮新取）"
     "⇒ **H01「需镧系 SF」的候选来源过半已到手**",
     "PLAN_E/g11_ravi2012/ravi2012_fig5_slopes.csv",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C467",
     "★ Ravi 2012 Table 3 的 LOC/CAC（modifier-free）：DHDODGA 0.08/3.2（起始 4 M）、"
     "TODGA 0.18/5.1（6 M）、D²DODGA 0.20/5.6（7 M）、D³DODGA 0.28/9.3（12 M）",
     "OBSERVED（印刷表格逐格读取，L2）",
     "PLAN_E/g11_ravi2012/ravi2012_table3_LOC_CAC.csv; DEC-990",
     "★ CAC 2.91×；**用链长替代相改性剂**的完整示范；DGA:HNO₃ 化学计量随链长 1:1→1:2→1:3"),
    ("C468",
     "★ **选择性排序随配体浓度反转**：0.1 M DGA 时 D³DODGA < D²DODGA < DHDODGA；"
     "0.03 M DGA 时 D³DODGA < DHDODGA < D²DODGA",
     "OBSERVED（正文明示，L2）",
     "PLAN_E/g11_ravi2012/RAVI2012_FINDINGS.md; DEC-991",
     "★★ 「结构→选择性」不是单值映射；与本项目 PM24 的 8× 同源 ⇒ "
     "**任何配体优劣陈述必须附配体浓度与酸度**"),
    ("C469",
     "★ 配体浓度依赖斜率（=n）：DHDODGA 4、D²DODGA 3、D³DODGA 3（R²=0.994–0.998）",
     "OBSERVED（图内拟合方程标注，L1）",
     "PLAN_E/g11_ravi2012/ravi2012_fig5_slopes.csv; DEC-992",
     "★ **n 对链长敏感、对酸度不敏感**（两个独立维度）"),
    ("C470",
     "★ Ravi 2012 Table 1 的 SF(Eu/Am) 酸度序列：DHDODGA 39/14/4/1.8、TODGA 11/9/5/2、"
     "D²DODGA 38/21/6/2、D³DODGA 10/7/9/5（[HNO3]=0.1/0.5/1/2 M）",
     "OBSERVED（印刷表格逐格读取，L2）",
     "PLAN_E/g11_ravi2012/ravi2012_table1_SF_Eu_Am.csv; DEC-991",
     "★ SF 随酸度单调下降，>2 M 趋于 1"),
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
    new = """#### 判定更新（PE-G11，2026-12-04，DEC-990~992）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H12 聚集非单调 / H14 三相** | **NOT_IDENTIFIABLE（维持；获得方法学路线）** | **★ Ravi 2012/2013 的「modifier-free」完整示范**：**链长↑ ⇒ LOC/CAC 单调↑**（CAC 3.2 → 9.3 M，**2.91×**；三相起始酸度 4 → 12 M）⇒ **不用相改性剂也能压住三相**；机制为「**链长↑ ⇒ 酰胺羰基质子化↑ ⇒ 极性↑**」，与 DEC-982 的质子化驱动机制**相互印证** |
| **（全项目表述纪律）** | — | **★ 「结构 → 选择性」不是单值映射**：Ravi 2012 实测 **D_Am 的配体排序随配体浓度反转**（0.1 M：D³DODGA<D²DODGA<DHDODGA；0.03 M：**D³DODGA<DHDODGA<D²DODGA**）⇒ **任何「配体 A 优于配体 B」的陈述必须同时写明配体浓度与酸度**，否则会被同一篇文献的反转数据直接推翻 |
| **H08 1:2/1:3 物种** | **SUPPORTED_WEAK（维持）** | **★ n 对「链长」敏感、对「酸度」不敏感** —— Ravi 2012 Fig.5 斜率 DHDODGA **4** > D²DODGA = D³DODGA **3**；而本项目 DEC-950 测得 n 对酸度不敏感 ⇒ **两个互相独立的维度**，「n 是固定物性」被进一步排除 |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H12/H14 方法学、表述纪律、H08）")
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
