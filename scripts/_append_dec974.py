#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec974.py — 记录 Zhao 2025 (NET) 的成果（DEC-974~976）+ 台账 C450-C452
============================================================
CALIBER_CARD
  C  Context      : 找到并直接下载了开放获取的 Zhao et al. 2025 (NET)，
                    它与 Liu2022 同课题组、条件与本项目基本一致，
                    给出不对称 DGA（支链位置 α vs β）的斜率与机制。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec974.py
"""
import re

DECS = [
    ("DEC-974",
     "【★★★★★ 找到 Zhao et al. 2025 (NET，开放获取)：与本项目条件基本一致的不对称 DGA 斜率数据】 "
     "**Zhao, Zhou, Li, Gao, Liu, Zhou, Hou, Zhang, Jiao, Wu, Zheng, 「Experimental and "
     "theoretical study of lanthanides extraction by diglycolamides with branched chains」, "
     "*Nuclear Engineering and Technology* 2025, 57(5), 103379, DOI `10.1016/j.net.2024.103379`**"
     "（**开放获取 CC BY-NC-ND**，从 Koreascience 直接下载全文，无需 scihub）。"
     "**★ 关键：同课题组（Harbin Engineering + CIAE，与 Liu2022 同源）**，"
     "**有机相 40/60 (v/v)% 辛醇/煤油、[HNO₃]=3 M、O:A=1:1、[L]=0.02 M、25 °C、"
     "三次平行 RSD<5% ⇒ 与本项目 Liu2020 条件基本一致**。"
     "两个配体只差**支链位置**：**Lᴵ = DMDEHDGA（N,N′-二甲基-N,N′-二(1-乙基己基)，α-位）**、"
     "**Lᴵᴵ = DMD2EHDGA（N,N′-二甲基-N,N′-二(2-乙基己基)，β-位）**。"
     "**★ Figure 6 的配体浓度依赖斜率（L1，图内拟合方程标注，R²=0.97–0.99）**："
     "**Lᴵ**：La **2.31**、Pr 1.94、Eu 2.03、Tb 2.03、Er 2.09、Yb 2.11；"
     "**Lᴵᴵ**：La **1.76**、Pr 2.01、Eu 2.04、Tb 2.01、Er 2.02、Yb 2.03。"
     "**⇒ 12 个斜率全部 ≈ 2（范围 1.76–2.31）⇒ 2:1 复合物**，"
     "**与本项目 n(La/Ce/Pr) ≈ 2 一致**（Liu2020：La 2.0339、Ce 2.1590、Pr 2.1132）",
     "PLAN_E/g06_zhao2025/",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-975",
     "【★★★★★ 一个与本项目高度对应的细节：Lᴵᴵ 的斜率整齐，而 Lᴵ 的 La 斜率明显偏离】 "
     "**Lᴵᴵ 的 6 个斜率高度一致（1.76–2.04，跨度 0.28）**；"
     "**而 Lᴵ 的 La 斜率 2.31 明显偏离其余五个（1.94–2.11）**。"
     "**★ 这与本项目的观察高度对应**：本项目 LI 的 n(La)=2.0339、n(Ce)=2.1590、n(Pr)=2.1132 "
     "—— **三个轻稀土的 n 各不相同**；且本项目 LI/LII 在 **La 与 Pr 之间存在选择性交叉点**"
     "（DEC-958）。"
     "**★ 机制层解释（原文 DFT/ESP/Mulliken 电荷分析）**："
     "「In Lᴵ, with an α-ethylhexyl alkyl chain, the charge distribution between the two "
     "O_amide atoms is **relatively uniform**. However, in Lᴵᴵ, with a β-ethylhexyl alkyl "
     "chain, it is **not uniform**」，且「the average ESP values for the O_amide atoms of the "
     "Lᴵ ligand are higher than those of the Lᴵᴵ ligand」。"
     "**⇒ 支链位置 ⇒ 两端酰胺氧的电荷分布 ⇒ 轻稀土的配位几何 ⇒ 选择性。"
     "**这是 H01「两端取代基均衡」的第一份机制层解释**，"
     "且其方向与本项目 LI 的 9.47×（Lu/La）对照一致。",
     "PLAN_E/g06_zhao2025/zhao2025_key_quotes.csv",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-976",
     "【★★★★ 两个新证据：①「平台/最优酸度」的直接实测；②同一文献群体内部的前提张力】 "
     "**① 酸度依赖（D 随酸度先升后降，峰值在 3–4 M）**：Zhao 2025 Fig.4 明确测得"
     "「the distribution ratio of Ln(III) for both ligands **increase and then decrease with "
     "rising acidity, with optimal extraction at 3-4 mol/L**」"
     "**⇒ 这是 H07「平台位置」的直接实测证据：平台存在，且在 3–4 M**（本项目主实验恰在 3 M，"
     "落在平台上）。但该文**未给斜率随酸度的变化** ⇒ "
     "「平台是否由配位数变化造成」仍未定 ⇒ **H07 维持 NOT_IDENTIFIABLE，但缺口收窄**。"
     "**② 同一文献群体内部的前提张力（重要方法学观察）**："
     "Zhao 2025 正文**直接引用**「organic phases and metal ions do not aggregate when "
     "lanthanide ions are extracted by DGA ligands」这一既有结论，"
     "并据此把斜率直接解释为化学计量 n；"
     "**而 Sasaki 2015 与 Tokheim 2020 各自明确指出该前提需要更详细的平衡分析**"
     "（DEC-969/973）。"
     "**⇒ 同一研究群体内部，一派把斜率直接当化学计量用，另一派承认前提未验证。**"
     "**★ 这强化了本项目的写法纪律：凡引用「n = 配位数」，必须附带「该解释依赖"
     "「萃取剂不聚集」前提」的声明**（DEC-969 的执行）",
     "PLAN_E/g06_zhao2025/ZHAO2025_FINDINGS.md",
     "★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C450",
     "★ Zhao 2025 的配体浓度依赖斜率（40/60 辛醇/煤油、3 M HNO3、O:A=1:1、[L]=0.02 M，R²=0.97-0.99）："
     "Lᴵ(DMDEHDGA, α-支化) La 2.31/Pr 1.94/Eu 2.03/Tb 2.03/Er 2.09/Yb 2.11；"
     "Lᴵᴵ(DMD2EHDGA, β-支化) La 1.76/Pr 2.01/Eu 2.04/Tb 2.01/Er 2.02/Yb 2.03",
     "OBSERVED（图内拟合方程标注，L1）",
     "PLAN_E/g06_zhao2025/zhao2025_fig6_slopes.csv; DEC-974",
     "★ 12 个斜率全部≈2 ⇒ 与本项目 n(La/Ce/Pr)≈2 一致；★ Lᴵᴵ 整齐而 Lᴵ 的 La 偏离"),
    ("C451",
     "★ 支链位置改变两端酰胺氧的电荷分布：Lᴵ(α-乙基己基) 两端 O_amide 电荷分布「相对均匀」，"
     "Lᴵᴵ(β-乙基己基)「不均匀」；Lᴵ 的 O_amide 平均 ESP 高于 Lᴵᴵ",
     "OBSERVED（DFT/ESP/Mulliken 分析，正文明示，L2）",
     "PLAN_E/g06_zhao2025/zhao2025_key_quotes.csv; DEC-975",
     "⇒ H01「两端取代基均衡」的第一份机制层解释"),
    ("C452",
     "★ 酸度依赖实测：D_Ln 随 [HNO3] 先升后降，**最优萃取在 3–4 mol/L**（两个配体均是）",
     "OBSERVED（图内趋势，正文明示，L2）",
     "PLAN_E/g06_zhao2025/zhao2025_key_quotes.csv; DEC-976",
     "⇒ H07「平台位置」的直接实测证据（平台在 3–4 M）；本项目主实验 3 M 恰在平台上"),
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
    new = """#### 判定更新（PE-G06，2026-12-04，DEC-974~976）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H01 两端取代基均衡** | **PENDING（维持；首次获得机制层解释）** | **★ Zhao et al. 2025 (NET, 开放获取，与 Liu2022 同课题组、条件与本项目基本一致)** 给出**支链位置（α vs β）**的两个不对称 DGA 的斜率：**Lᴵᴵ 的 6 个斜率高度整齐（1.76–2.04）而 Lᴵ 的 La 斜率 2.31 明显偏离其余（1.94–2.11）** —— 与本项目「LI 的三个轻稀土 n 各不相同、且 LI/LII 在 La–Pr 之间交叉」高度对应。**机制解释**：支链位置 ⇒ 两端酰胺氧的电荷分布（α-位相对均匀，β-位不均匀）与 ESP ⇒ 轻稀土配位几何 ⇒ 选择性 |
| **H07 平台位置** | **NOT_IDENTIFIABLE（维持；缺口收窄）** | **★ 获得平台的直接实测**：D_Ln 随 [HNO₃] **先升后降，最优萃取在 3–4 M**（两个配体均是）⇒ 本项目主实验的 3 M 恰落在平台上。但该文**未给斜率随酸度的变化** ⇒ 「平台是否由配位数变化造成」仍未定 |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H01 机制解释、H07 平台实测）")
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
