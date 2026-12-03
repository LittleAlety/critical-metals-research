#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec993.py — 记录 Stamberga 2020（PE-G12）的成果（DEC-993~996）+ 台账 C471-C474
============================================================
CALIBER_CARD
  C  Context      : 取得 Stamberga et al. 2020 (Inorg. Chem.) 全文，其 SAR 研究
                    （15 DGA × 14 镧系，triplicate，SF_Lu/La 同定义）是本项目
                    H01/H02 一直缺少的「不对称 DGA × 全镧系 SF」外部参照。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 四条 DEC + 四条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec993.py
"""
import re

DECS = [
    ("DEC-993",
     "【★★★★★★ 取得 Stamberga et al. 2020 (Inorg. Chem.)：15 DGA × 14 镧系的 SAR 研究，"
     "且 SF_Lu/La 定义与本项目完全一致】 "
     "**Stamberga, Healy, Bryantsev, Albisser, Karslyn, Reinhart, Paulenova, Foster, Popovs, "
     "Lyon, Moyer, Jansone-Popova, 「Structure Activity Relationship Approach toward the "
     "Improved Separation of Rare-Earth Elements Using Diglycolamides」, *Inorg. Chem.* 2020, "
     "DOI `10.1021/acs.inorgchem.0c02861`**（scihub 获取；PNNL + 爱达荷国家实验室）。"
     "**★ 规模与条件**：**15 个 DGA**（1=TODGA、2=TEHDGA、**3=DMDODGA=本项目 LI 配体**、"
     "4–15 为新合成）× **14 个镧系**（除 Pm）；0.1 M DGA / Isopar L + 30 vol% Exxal 13；"
     "**3 M HCl**；示踪 0.5 mM；**全部 triplicate 且给误差棒**；"
     "**★ 指标定义「SF_Lu/La = D_Lu/D_La」与本项目完全相同**。"
     "**★ 这正是本项目 H01 一直在找的「不对称 DGA × 全镧系 SF」，且含本项目 LI 本身。**",
     "PLAN_E/g12_stamberga2020/",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-994",
     "【★★★★★★ ★ H01 获得外部定位：立体位阻的定量排序 DMDODGA < TODGA < TEHDGA】 "
     "**Stamberga 2020 印刷 p.5 原文**：「the reduction of the steric hindrance around the metal "
     "center (**DMDODGA < TODGA < TEHDGA**) results in a dramatic increase in the extraction "
     "strength」。"
     "**⇒ 立体位阻越小（甲基 > 辛基 > 2-乙基己基）⇒ 结合越强。**"
     "**★ 这正是 H01「两端取代基均衡」的量化表述**，"
     "而且**直接以本项目的 LI（DMDODGA）作为位阻最小的一端** ⇒ "
     "**本项目「LI vs LII 的 9.47×」在外部文献中有了位阻维度的定位**。"
     "**★ 与本项目 DEC-886/958 的对照**：本项目曾因「两文献配位表述不一致」而下过结论，"
     "后由 DEC-892 纠正为「14/14 一致」；本条独立来源进一步确认 "
     "**DMDODGA 的位阻确实最低**，故 LI 的高选择性有明确的结构基础。",
     "PLAN_E/g12_stamberga2020/stamberga2020_key_quotes.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-995",
     "【★★★★★ ★ H03 的表述获得原作者层面的支持：亲脂性与位阻是**张力**而非二选一】 "
     "**Stamberga 2020 印刷 p.3 原文**：「It has been shown that the **shortening** of N,N′-alkyl "
     "substituents leads to **reduced steric hindrance** around the metal binding site, which "
     "results in an **improved extraction efficiency**. However, shortening the alkyl "
     "substituents can **negatively affect the solubility of DGAs in hydrocarbon solvents and "
     "phase disengagement**.」"
     "「The incorporation of **branched** alkyl substituents … addresses these shortcomings by "
     "virtue of **increased van der Waals dispersion forces**, which lead to poor alignment of "
     "such molecules in the liquid phase. However, these **spacious groups, if placed too close "
     "to the DGA oxygen atoms, sterically reduce the binding strength**.」"
     "**⇒ 原文作者自己就把「亲脂性/相分离」与「位阻/结合强度」表述为两个相反方向的效应**，"
     "**而非二选一** ⇒ **完全支持本项目 DEC-988 的结论（表述须修正为「烷基的具体结构」）**。"
     "**★ 并且给出「支化位置比支化程度更重要」**：支化只有在**远离配位氧**时才改善相分离；"
     "靠近氧则反而降低结合强度 ⇒ 与本项目 DEC-957（支化含「端数」与「基团性质」两因子）"
     "**外部一致**。"
     "**★ 另一条独立支持**：Ravi 2016 的同 C/O 比实验证明亲脂性不足以决定选择性"
     "（DEC-987）——两条证据方向一致。",
     "PLAN_E/g12_stamberga2020/STAMBERGA2020_FINDINGS.md",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-996",
     "【★★★★★ 非单调与 n 的两个驱动因素：H12 与 H08 的外部机制支持】 "
     "**① 非单调（Stamberga Fig.5e/f，L1）**：取代位置序列的 log D_Gd 呈非单调 —— "
     "**3(2.35) → 4(1.75) → 5(0.9) → 6(1.1)** 与 **12(1.6) → 13(0.55) → 14(0.25) → 15(1.1)**；"
     "**⇒ 「结构 → 结合强度」不是单调映射** ⇒ 与 Ravi 2012 的"
     "「选择性排序随配体浓度反转」（DEC-991）**同源**：**结构变量与结果之间是非单调关系**。"
     "**② n（斜率）的两个可分离驱动因素（Fig.5h/i，L1）**："
     "**斜率随取代基「尺寸」增大而下降**、**斜率随「立体位阻」增大而下降** "
     "⇒ **n 由两个可分离的结构因素共同决定 ⇒ n 不是固定物性**"
     "（与本项目 DEC-950「n 对酸度不敏感」、DEC-992「n 对链长敏感」形成三个维度）。"
     "**★ 对 H12**：非单调现象在**第三个独立体系**中被观测到"
     "（Swami 2018 镧系、Swami 2020 硝酸、Ravi 2012 浓度、Stamberga 2020 HCl）"
     "⇒ **「聚集/结合强度对结构非单调」是跨体系的普遍现象**，"
     "但**在镧系体系中直接测得分离因子的非单调性，仍是本项目尚缺的**",
     "PLAN_E/g12_stamberga2020/stamberga2020_fig5_findings.csv",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C471",
     "★ Stamberga 2020 的 SAR 体系：15 个 DGA（含 TODGA、TEHDGA、DMDODGA=本项目 LI）× "
     "14 个镧系，triplicate，3 M HCl，Isopar L + 30% Exxal 13，SF_Lu/La = D_Lu/D_La",
     "OBSERVED（原文方法节明示，L2）",
     "PLAN_E/g12_stamberga2020/stamberga2020_15_DGA_inventory.csv; DEC-993",
     "★★ **指标定义与本项目完全一致**，且含本项目 LI 本身 ⇒ H01 的外部参照"),
    ("C472",
     "★ 立体位阻排序 DMDODGA < TODGA < TEHDGA ⇒ 位阻越小结合越强（萃取强度显著增加）",
     "OBSERVED（正文明示，L2）",
     "PLAN_E/g12_stamberga2020/stamberga2020_key_quotes.csv; DEC-994",
     "★★ H01「两端取代基均衡」的量化；直接以本项目 LI 为位阻最小端"),
    ("C473",
     "★ 链长缩短的双面效应：位阻↓（萃取↑）但溶解度/相分离↓；支化则分散力↑（相分离改善）"
     "但若太靠近氧则位阻↑（结合强度↓）",
     "OBSERVED（正文明示，L2）",
     "PLAN_E/g12_stamberga2020/stamberga2020_key_quotes.csv; DEC-995",
     "★★ 亲脂性与位阻是**张力**而非二选一 ⇒ 支持 DEC-988 的表述修正；"
     "「支化位置比支化程度更重要」"),
    ("C474",
     "★ 非单调：Fig.5e 取代位置 log D_Gd 3(2.35)/4(1.75)/5(0.9)/6(1.1)；"
     "Fig.5f 12(1.6)/13(0.55)/14(0.25)/15(1.1)；斜率随取代基尺寸与立体位阻增大而下降",
     "OBSERVED（图内读数，L1）",
     "PLAN_E/g12_stamberga2020/stamberga2020_fig5_findings.csv; DEC-996",
     "★ 非单调在第三个独立体系出现；n 由两个可分离因素决定"),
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
    new = """#### 判定更新（PE-G12，2026-12-04，DEC-993~996）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H01 两端取代基均衡** | **PENDING（维持；★ 获得外部定位与「同指标全镧系」参照）** | **★ Stamberga et al. 2020 (Inorg. Chem.)** 给出 **15 个 DGA（含本项目 LI=DMDODGA）× 14 个镧系**、**triplicate**、且 **SF_Lu/La = D_Lu/D_La 与本项目同一指标定义**。**★ 原文给出立体位阻的定量排序「DMDODGA < TODGA < TEHDGA」** ⇒ **位阻越小结合越强**，即 H01 的量化表述，且**直接以本项目 LI 为位阻最小端**。**但介质为 3 M HCl ≠ 本项目 3 M HNO₃ ⇒ 数值不可直接比较，仅趋势可参照** |
| **H03 亲脂性 vs 位阻** | **PENDING（维持；★ 获得原作者层面的支持）** | **★ Stamberga 2020 原文自己就把两者表述为相反方向的效应**：缩短链长 ⇒ 位阻↓（萃取↑）**但**溶解度/相分离↓；支化 ⇒ 分散力↑（相分离改善）**但**靠近氧则位阻↑（结合↓）⇒ **亲脂性与位阻是「张力」而非二选一**，**完全支持 DEC-988 的表述修正**；且给出「**支化位置比支化程度更重要**」 |
| **H12 聚集非单调** | **NOT_IDENTIFIABLE（维持）** | **非单调在第三个独立体系出现**（Swami 2018 镧系、Swami 2020 硝酸、Ravi 2012 浓度、Stamberga 2020 HCl）⇒ **「结构/条件 → 结合强度非单调」是跨体系普遍现象**；但**镧系中直接测得分离因子的非单调性，本项目仍缺** |
| **H08 1:2/1:3 物种** | **SUPPORTED_WEAK（维持）** | **★ n 的第三个驱动维度**：Stamberga Fig.5h/i 显示**斜率随取代基「尺寸」与「立体位阻」增大而下降** ⇒ **n 由两个可分离结构因素共同决定**（与本项目已知的「对酸度不敏感」「对链长敏感」合计三个维度）⇒ n 非固定物性再次坐实 |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H01/H03/H12/H08）")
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
