#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec977.py — 记录 Zhao 2026 的成果与一次「险些误升级」的自我纠错（DEC-977~979）
============================================================
CALIBER_CARD
  C  Context      : Zhao et al. 2026 (NET) 给出 DMDODGA（=本项目 LI 配体）与 La/Eu/Yb 的
                    键长、键级、预组织能、ESI-MS 与轨道机制。初看可让 H05 从
                    PARTIAL_DESCRIPTIVE 升 SUPPORTED_WEAK，但核对假说原始定义后
                    **不能升级** —— 须记录这一纠错。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 四条台账 + 判定表更新（H05 明确维持）
  R  Reproduce    : python scripts/_append_dec977.py
"""
import re

DECS = [
    ("DEC-977",
     "【★★★★★ Zhao et al. 2026 (NET，开放获取)：测的正是本项目的 LI 配体 DMDODGA】 "
     "**Zhao, Song, Li, Gao, Liu, Zhou, Hou, Zhang, Jiao, Wu, Zheng, 「Study on the structure "
     "and coordination properties of Ln(III) complexes of asymmetric diglycolamide DMDODGA」, "
     "*Nuclear Engineering and Technology* 2026, 58(2), 103927, DOI `10.1016/j.net.2025.103927`**"
     "（**开放获取 CC BY-NC-ND，从 Koreascience 直接下载**，PII S1738573325004954；"
     "Harbin Engineering + CIAE）。**★ 研究的正是本项目的 LI 配体**。"
     "**Table 1（DFT B3LYP/6-311G(d)/RECP，L2）**：平均 Ln–O 键长与 Mayer 键级 —— "
     "**O_ether 2.724(La) → 2.548(Eu) → 2.464(Yb)**（收缩 **0.260 Å**）；"
     "**O_carbonyl 2.507 → 2.396 → 2.316**；MBO 平均 **0.208 → 0.215 → 0.221**"
     "（**弱共价**，范围 0.100–0.321）⇒ **配位主要经 O_carbonyl**"
     "（与本项目 PC05「醚氧配位弱于酰胺氧」方向一致）。"
     "**Table 2（DFT PBE0，L2）：预组织能 381.784(La) → 378.659(Eu) → 364.189(Yb) kJ/mol**"
     "（**随原子序数单调下降**）。"
     "**ESI-MS（L1，图内峰位）**：m/z 385 = [L−H]⁺；**668 / 672 / 685 = "
     "[La-L3-NO3]²⁺ / [Eu-L3-NO3]²⁺ / [Yb-L3-NO3]²⁺** ⇒ **DMDODGA 与三者均形成 1:3**。"
     "**★ 机制（摘要）**：「For **light** lanthanides, the interaction mainly occurs between the "
     "**5d** orbitals … for **heavy** lanthanides, it mainly involves the **4f** orbitals」"
     "⇒ **H06「镧系收缩 vs 应变」的机制层答案**；重稀土配位共价性更强 ⇒ 配合物更稳定",
     "PLAN_E/g07_zhao2026/",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-978",
     "【★★★★★ ★ 一次「险些误升级」的自我纠错：预组织能 ≠ 预组织构象占比，H05 不能升级】 "
     "初读 Zhao 2026 的「预组织能」数值后，我一度认为 H05 可从 **PARTIAL_DESCRIPTIVE** "
     "升为 SUPPORTED_WEAK。**核对假说原始定义后发现这是错的**。"
     "**H05 的原始定义是「配位预组织**构象占比**优于单最低能构象」**，"
     "其 `new_data_required` 明确写着「**conformer ensembles** and independent spectral evidence」。"
     "**而 Zhao 2026 给的是「pre-organization energy」= 配体为更好配位而调整自身结构所需的能量**"
     "（DFT 能量差），**这是配体-金属相互作用能，不是构象集合内部的布居占比**。"
     "**⇒ 二者口径不同（DEC-921）⇒ H05 维持 PARTIAL_DESCRIPTIVE，不升级。**"
     "**★ 教训（与 DEC-952 同族但更严重）**："
     "**「获得了一个名字相近的量」不等于「检验了原假说」**。"
     "本项目上一轮记录的是「验证判据必须先确认其前提」，"
     "本轮暴露的是更前置的一层：**必须先确认「这个量是不是假说问的那个量」**。"
     "**⇒ 规则追加：任何判定升级前，必须逐字引用假说的 `historical_definition` 与 "
     "`new_data_required`，并写出「新证据是否逐项覆盖」的对照表**；"
     "名称相近（如 pre-organization energy vs 预组织构象占比）**不构成覆盖**。",
     "PLAN_E/H01_H17_PLAN_D_frozen.csv (H05 定义); PLAN_E/g07_zhao2026/",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-979",
     "【★★★★★ 原文一处诚实且关键的表述，独立确认本项目的「La 是 2:1、其余是 3:1」】 "
     "**Zhao 2026 印刷 p.3**：「in the previous extraction experiments, it was found through the "
     "slope method that **DMDODGA forms a 2:1 complex with La**. This may be due to the "
     "formation of complexes with various structures in the extraction system. However, during "
     "the preparation of the complex for ESI-MS testing, the complex **transformed into a more "
     "stable 3:1 complex over time**」。"
     "**⇒ 同一配体、同一元素，萃取体系中是 2:1，而溶液/ESI-MS 体系中是 3:1。**"
     "**★ 这与本项目完全对应**：本项目 LI 的 **n(La)=2.0339（≈2）**、其余 11 个 ≈3"
     "（DEC-886/950），**且是独立来源的确认** —— 本项目从图内印制方程得到，"
     "该文从斜率法 + ESI-MS 得到。"
     "**★ 这同时说明「1:2/1:3 之分是体系依赖的」**："
     "**萃取体系中 La 是 2:1，溶液体系中是 3:1** ⇒ "
     "H08 的「1:2/1:3 物种竞争导致浓度依赖选择性」这一表述获得了机制支持 —— "
     "**物种分配确实随体系而变**。"
     "**★ 但仍不改变 H08 的 SUPPORTED_WEAK**：配位数只解释选择性的 31%（DEC-930），"
     "且 Sasaki/Tokheim 均自认依赖「萃取剂不聚集」前提（DEC-969/973）",
     "PLAN_E/g07_zhao2026/zhao2026_key_quotes.csv",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C453",
     "★ DMDODGA–Ln 的 DFT 键长与键级：O_ether 2.724(La)/2.548(Eu)/2.464(Yb)（收缩 0.260 Å）；"
     "O_carbonyl 2.507/2.396/2.316；MBO 平均 0.208/0.215/0.221（弱共价）",
     "DERIVED（DFT 计算，L2）",
     "PLAN_E/g07_zhao2026/zhao2026_table1_bondlength_mbo.csv; DEC-977",
     "★ 键长单调收缩；配位主要经 O_carbonyl ⇒ 与本项目 PC05 一致"),
    ("C454",
     "★ 预组织能（DFT PBE0）：La 381.784、Eu 378.659、Yb 364.189 kJ/mol（随原子序数单调下降）",
     "DERIVED（DFT 计算，L2）",
     "PLAN_E/g07_zhao2026/zhao2026_table2_preorg_energy.csv; DEC-977",
     "★ **注意口径**：这是「配体调整为预组织构象所需能量」，**不是** H05 定义的"
     "「预组织构象占比」⇒ H05 不升级（DEC-978）"),
    ("C455",
     "★ ESI-MS 直接测得 DMDODGA 与 La/Eu/Yb 的 1:3 复合物：m/z 668/672/685 "
     "= [La/Eu/Yb-L3-NO3]2+；自由配体 m/z 385",
     "OBSERVED（ESI-MS 图内峰位，L1）",
     "PLAN_E/g07_zhao2026/zhao2026_esims_peaks.csv; DEC-977",
     "★ H08 的第四条独立路径，且针对本项目的 LI 配体"),
    ("C456",
     "★ 机制：轻稀土成键主要经 5d 轨道，重稀土主要经 4f 轨道；重稀土配位共价性更强、配合物更稳定",
     "OBSERVED（IGMH/EDA/ETS-NOCV 分析，正文明示，L2）",
     "PLAN_E/g07_zhao2026/zhao2026_key_quotes.csv; DEC-977",
     "⇒ H06 的机制层答案；与本项目 PC05「Ln–O 以离子性为主」相容"),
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
    new = """#### 判定更新（PE-G07，2026-12-04，DEC-977~979）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H05 构象预组织** | **PARTIAL_DESCRIPTIVE（维持；★ 本轮专门核查后明确不升级）** | **★ 一次「险些误升级」的纠错**：Zhao 2026 给出**预组织能**（381.784/378.659/364.189 kJ/mol，DFT），初看可升级；但 H05 的原始定义是「**配位预组织构象占比**优于单最低能构象」，其所需数据为「**conformer ensembles** and independent spectral evidence」——**预组织能是配体-金属相互作用能，不是构象集合内部的布居占比** ⇒ **口径不同，不升级**（DEC-978） |
| **H06 镧系收缩 vs 应变** | **PENDING（维持；缺口收窄）** | 获得**机制层答案**：轻稀土成键主要经 **5d** 轨道、重稀土主要经 **4f** 轨道；键长单调收缩（O_ether 2.724→2.464，**0.260 Å**）；预组织能单调下降。但 `new_data_required` 要求的 **deformation energies**（形变能）仍缺（预组织能与之相关但不等同），且**收缩与应变两个变量未被分离** |
| **H08 1:2/1:3 物种** | **SUPPORTED_WEAK（维持；证据链达四条独立路径）** | **★ 第四条路径**：Zhao 2026 的 **ESI-MS 直接测得** DMDODGA 与 La/Eu/Yb 的 1:3（m/z 668/672/685）。**★ 且原文独立确认「萃取体系中 DMDODGA 与 La 是 2:1」** ⇒ 与本项目 n(La)=2.0339、其余≈3 **完全对应** ⇒ 「1:2/1:3 之分是**体系依赖**的」这一机制获得支持 |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H05 维持/H06 收窄/H08 四路径）")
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
