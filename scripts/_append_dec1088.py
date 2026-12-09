#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1088.py — 记录限定语审计收尾（DEC-1088~1090）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 完成 11 篇关键文献的限定语审计全覆盖（图注 + 正文）。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1088.py
"""
import re

DECS = [
    ("DEC-1088",
     "【★★★★★★ ★★ Ravi 2012 的限定审计：**三相边界因配体而异**，且本项目 DEC-991 的"
     "「排序反转」数据所在条件被原文再次限定】 "
     "**★ 原文（印刷）**：「The distribution ratio of Am(III) in 0.1 M DHDODGA/n-dodecane "
     "**could not be measured above 4 M nitric acid due to its third-phase formation**」；"
     "「0.1 M TODGA/n-dodecane forms third-phase with **6 M nitric acid** and with a solution "
     "of **8 mM neodymium in 3 M HNO₃** at 298 K」；"
     "「The third-phase is observed **only when** the initial concentration of nitric acid is "
     "increased above **3.6, 6, 7, and 12 M** in DHDODGA, TODGA, D2DODGA and D3DODGA systems "
     "respectively」"
     "**★ ⇒ 四个配体的三相边界各不相同（3.6 / 6 / 7 / 12 M）** "
     "⇒ **「哪个配体在什么酸度出现三相」本身是配体依赖的** —— "
     "**★ 这为统一结论（结构 → 选择性不是函数关系）提供了又一维度的例证**"
     "（连「三相边界」都是配体依赖的，而非只由 C/O 比决定）。"
     "**★ 另**：「the neodymium(III) concentration in organic phase is ~31 mM, which "
     "corresponds to the **Nd:DGA stoichiometry is 1:3**」⇒ **支持本项目 H08 的 1:3**"
     "（与 Zhao 2026 ESI-MS、本项目印刷方程一致）。"
     "**★ 口径限定（对本项目 DEC-991 的再确认）**：本项目引用的「0.1 M vs 0.03 M 排序反转」"
     "数据在 **1 M HNO₃、Am(III) 示踪、n-dodecane** 条件下测得；"
     "**该体系在 3 M HNO₃ 时 DHDODGA 已出现三相 ⇒ 跨酸度比较须注意三相边界**。",
     "PLAN_E/g90_remaining_audit/remaining_audit.json",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1089",
     "【★★★★★★ ★★ 元数据冲突澄清：scihub 缓存中的「Kolesar2024」PDF 实为另一篇文献"
     "（Liu et al. 2021, RSC Adv.），而台账引用的 Kolesar 2024 来源正确】 "
     "**★ 冲突**：`F:/…/scihub/A comparative study on the coordination of diglycolamide "
     "isomers with Nd(iii)….pdf` 的页脚为「**RSC Adv., 2021, 11, 27969–27977**」，"
     "作者 Yaoyang Liu / Sheng Liu / Zhibin Liu / Chuang Zhao / … / Yang Gao / Hui He / "
     "Shaowen Zhang（**Harbin 组**）—— 它**不是**台账引用的 Kolesar 2024（ACS Omega, "
     "`10.1021/acsomega.4c06426`）。"
     "**★ 核实**：台账的 Kolesar 2024 来源是 **Europe PMC 全文 XML（PMC11635462）**，"
     "已入库 `PLAN_E/g09_kolesar2024/` ⇒ **引用本身正确 ✓**；"
     "**★ 但缓存的 PDF 文件名具有误导性**（其标题与 Kolesar 论文无关）。"
     "**★ 处置**：**不重命名缓存文件**（它是独立获取的文献），"
     "但**登记其真实身份**：**Liu et al. 2021, RSC Adv. 11, 27969–27977**。"
     "**★ ★ 意外收获**：该 2021 论文研究的正是**本项目 Lᴵᴵ（N,N-dimethyl-N′,N′-dioctyl DGA）**"
     "（作为新配体合成与表征），且其 **Table 1 给出 LI 与 LII 的 D_Nd 对照**"
     "（LI 数据引自先前研究；条件 [Nd³⁺] = 3 mM、n-octanol/n-dodecane、298 K）"
     "⇒ **★ 这是一条与本项目 Lᴵᴵ 直接对应的新数据源，本项目此前从未登记过它** "
     "⇒ **待下一轮评估其作为「独立体系复现」的可用性**（同组、同条件 ⇒ 口径需按 DEC-921 逐项核对）。",
     "PLAN_E/g90_remaining_audit/remaining_audit.json",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1090",
     "【★★★★★★ ★★ 「限定语审计」完成 11 篇关键文献全覆盖：两条路径 × 11 篇，"
     "累计命中约 56 句/条，其中 **9 条有实质影响**】 "
     "**★ 覆盖清单**：Stamberga2020 / Ellis2020 / Ravi2016 / Zhao2025 / Zhao2026 / "
     "Liu2022 / Liu2020 / Swami2018 / Sasaki2015 / Mowafy2014（PE-G83~G89）+ "
     "Ravi2012 / Kolesar2024 缓存澄清（本轮）"
     "⇒ **全部 11 篇 + 1 个缓存澄清完成**。"
     "**★ 有实质影响的 9 条汇总**："
     "**① Stamberga Fig.4 图注**（配体 9 的 Dy–Lu 缺失 ⇒ H16 表述限定）；"
     "**② Stamberga 正文**（「only 9 formed a third phase」⇒ 外部三相实例）；"
     "**③ Stamberga 正文**（「assuming aggregation … can be neglected」⇒ H08 前提印证）；"
     "**④ Ellis Fig.2 图注**（CN=9 假设）；"
     "**⑤ Ellis 正文**（「predicted selectivity … consistently larger」⇒ 8.8 kcal/mol 为上界）；"
     "**⑥ Mowafy Table 1 表注**（C4→C6 升、C6→C8 降、C8→C12 持平 ⇒ **H04 原文依据**）；"
     "**⑦ Mowafy 正文**（「neglecting the aggregation of the TDDGA」⇒ 第三处「不聚集」假设）；"
     "**⑧ Ravi 2012 正文**（四个配体的三相边界 3.6/6/7/12 M 各不相同）；"
     "**⑨ Swami Fig.6 图注**（THDGA 在 2 M HNO₃ 形成三相 ⇒ 长期限定）。"
     "**★ ⇒ 审计的产出结构**：**3 条修正了已有结论的表述**（H16、H14 加固、H04 原文依据）、"
     "**2 条为关键前提提供外部印证**（H08 两处）、**4 条登记为长期限定**。"
     "**★ ⇒ 这条路径的成本极低（零新数据）而产出极高，已固化为两个可复用脚本。**",
     "PLAN_E/g90_remaining_audit/remaining_audit.json",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C564",
     "★ Ravi 2012 的限定审计：**四个配体的三相边界各不相同**"
     "（DHDODGA 3.6 M / TODGA 6 M / D2DODGA 7 M / D3DODGA 12 M）；"
     "DHDODGA 的 Am D 值在 >4 M 因三相无法测量；"
     "「Nd:DGA 化学计量 = 1:3」（~31 mM 有机相负载）支持本项目 H08",
     "OBSERVED（印刷正文，逐字，L2）",
     "PLAN_E/g90_remaining_audit/remaining_audit.json; DEC-1088",
     "★★ 「三相边界」本身也是配体依赖的 ⇒ 统一结论的又一维度例证"),
    ("C565",
     "★ **元数据冲突澄清**：scihub 缓存的「Kolesar2024」PDF 实为 "
     "**Liu et al. 2021, RSC Adv. 11, 27969–27977**（Harbin 组，研究对象 = 本项目 Lᴵᴵ）；"
     "台账引用的 Kolesar 2024（ACS Omega）来源正确（Europe PMC XML）✓；"
     "**★ 意外收获：该 2021 论文的 Table 1 含 LI/LII 的 D_Nd 对照**"
     "（[Nd³⁺]=3 mM，n-octanol/n-dodecane）⇒ 待评估为独立体系复现源",
     "OBSERVED（PDF 页脚 + 台账核对）",
     "PLAN_E/g90_remaining_audit/remaining_audit.json; DEC-1089",
     "★★ 缓存文件名有误导性；**Liu 2021 是本项目从未登记的新数据源**"),
    ("C566",
     "★ **限定语审计完成 11 篇全覆盖**（图注 + 正文两条路径，约 130 条图注 + "
     "2400 句正文筛选）⇒ **9 条有实质影响**：3 条修正已有结论表述、"
     "2 条为关键前提提供外部印证、4 条登记为长期限定",
     "DERIVED（审计汇总）",
     "PLAN_E/g90_remaining_audit/remaining_audit.json; DEC-1090",
     "★★ **零新数据、高产出的审计路径**；已固化为两个可复用脚本"),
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
    new = """#### 判定更新（PE-G90，2026-12-04，DEC-1088~1090）

**★ 限定语审计完成 11 篇关键文献全覆盖（图注 + 正文两条路径）。**

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H08 物种竞争** | **SUPPORTED_WEAK（★ 第四处「1:3」印证）** | **Ravi 2012 原文**：「the neodymium(III) concentration in organic phase is ~31 mM, which corresponds to the **Nd:DGA stoichiometry is 1:3**」⇒ 与 Zhao 2026 ESI-MS、本项目印刷方程、Stamberga 斜率相互印证 |
| **（统一结论的新维度例证）** | — | **★ Ravi 2012**：四个配体的**三相边界各不相同**（DHDODGA 3.6 M / TODGA 6 M / D2DODGA 7 M / D3DODGA 12 M）⇒ **「哪个配体在什么酸度出现三相」本身是配体依赖的** |
| **（新数据源登记）** | — | **★ 缓存元数据澄清**：scihub 缓存的「Kolesar2024」PDF 实为 **Liu et al. 2021, RSC Adv. 11, 27969–27977**（Harbin 组）；台账引用的 Kolesar 2024（ACS Omega，Europe PMC）来源正确 ✓。**★ 意外收获**：该 2021 论文研究**本项目 Lᴵᴵ**，Table 1 含 LI/LII 的 D_Nd 对照 ⇒ **待评估为独立体系复现源** |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H08 第四处印证 + 新数据源登记）")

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
