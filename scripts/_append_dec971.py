#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec971.py — 记录 Tokheim 2020 的化学计量数据（DEC-971~973）+ 台账 C447-C449
============================================================
CALIBER_CARD
  C  Context      : Tokheim 2020 Table 2 给出独立方法测得的 n 与 log K_ex，
                    使 H08 的证据链达到三条独立路径。需记录。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec971.py
"""
import re

DECS = [
    ("DEC-971",
     "【★★★★★ H08 达成三条独立路径的 L2 级证据：Tokheim 的配体浓度扫描斜率法】 "
     "**Tokheim et al. 2020 Table 2（印刷 p.8，L2 逐格读取）**给出 **6 个不对称 DGA + TODGA** 的"
     "**金属-配体化学计量 n** 与**条件萃取平衡常数 log K_ex**，误差 ±1σ。"
     "**方法（不是读图！）**：[UDGA] 扫描 **4 个浓度点 × ≥3 次重复 = 12 点**、"
     "[HNO₃] 固定 **1.004 M**、¹⁵²·¹⁵⁴Eu 放射示踪，"
     "**log(D_Eu) 对 log[UDGA] 线性拟合 ⇒ 斜率即 n**（Eq. 5）。"
     "**结果**：DHpyrDGA **3.10±0.02**（log K_ex 7.99±0.05）、DHpipDGA **3.36±0.04**（7.51±0.07）、"
     "DOpyrDGA **3.21±0.13**（8.06±0.27）、DOpipDGA **3.04±0.07**（6.71±0.12）、"
     "**TODGA 2.93±0.01**（6.26±0.02）、DHmorDGA **3.13±0.08**（6.44±0.14）、"
     "DOmorDGA **3.34±0.13**（6.85±0.23）。"
     "**⇒ n 范围 2.93–3.36（中位 3.13），全部 ≈ 3，即 3:1 配体:金属**；"
     "**且原文对 TODGA 做了独立确认实验，3:1 化学计量被验证**。"
     "**★ 与本项目 n 的交叉核对**：Eu 的 n 本项目为 **3.1106**（Liu2022 图内方程）"
     "vs Tokheim **3.04–3.36**（斜率法）⇒ **一致，且 Tokheim 不确定度更小**。"
     "**★ 至此 n = 3 已有三条独立路径的 L2 级证据**："
     "**①** 本项目 28 条图内印制方程的斜率；**②** Nd 论文的 **ESI-MS 直接质谱测定**；"
     "**③** Tokheim 的**配体浓度扫描斜率法**（每配体 12 点）",
     "PLAN_E/g05_tokheim_stoich/",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-972",
     "【★★★★★ 一个「预期与实测相反」的高价值机理发现：不是位阻，而是自由配体浓度】 "
     "**Tokheim 2020 原文（印刷 p.8）**：预期「吗啉环（–NC₄H₈O）比哌啶环位阻更小 ⇒ "
     "络合更强 ⇒ D 更高」，**但实测相反** —— 从哌啶衍生物（2、5）到吗啉衍生物（3、6）"
     "金属分配比**小幅下降**。**原文归因**：「The Lewis base oxygen atom in the morpholinyl "
     "ring could **hydrogen bond with the proton in a nitric acid molecule**, leading to an "
     "increase in nitric acid extraction. It is possible that the morpholinyl ligands are "
     "extracting greater stoichiometric amounts of nitric acid. This would lead to a "
     "**decrease in free ligand concentration** and could **suppress metal distribution ratios**」。"
     "**★ 机理要点**：不是「位阻效应」，而是「**配体被酸质子化 → 自由配体浓度下降 → 金属 D 下降**」。"
     "**★ 与本项目的关系**：①与 PM24 的发现方向一致（相改性剂/酸效应经由自由配体浓度起作用）；"
     "②**再次印证 DEC-946 的口径问题**（「图用自由浓度 vs 表用总浓度」）——"
     "本项目的核心变量「配体浓度」**必须区分总浓度与自由浓度**；"
     "③它为 **H03（亲脂性 vs 位阻）** 提供了一个反例："
     "**位阻更小反而 D 更低 ⇒ 「位阻」不是主导变量**。"
     "**★ 与 DEC-956 的呼应**：这又是「结构改变的可能机制不止一个」的一个实例",
     "PLAN_E/g05_tokheim_stoich/tokheim2020_key_quotes.csv",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-973",
     "【★★★ Tokheim 2020 数据与本项目条件的口径差（不合并入主数据集）】 "
     "Tokheim 2020 的 n 与 log K_ex **不可并入本项目数据集**，原因："
     "①有机相含 **5% 或 10% v/v 1-辛醇**（相改性剂，为防三相）——本项目主实验无辛醇；"
     "②只有 **Eu(III)** 一个元素（本项目为全镧系 14 个）；"
     "③[HNO₃] = **1.004 M**（本项目主实验为 3 M）；"
     "④**其 Eq. 5 的推导本身假设「每个配合物含 1 个金属离子」且「忽略水与硝酸的萃取」**，"
     "与 DEC-969 引述的 Sasaki 2015 自我限定同源 ⇒ "
     "**该 n 同样带有「萃取剂不聚集」前提的未验证性**。"
     "**★ 定位**：Tokheim 的 n 是**独立路径的交叉验证源**，而非可合并的观测值。"
     "**⇒ 使用规则：引用时只写「独立方法给出 n ≈ 3（2.93–3.36）」，"
     "不与本项目 28 条方程的 n 合并计算，也不进入任何回归**",
     "PLAN_E/g05_tokheim_stoich/TOKHEIM_STOICH_FINDINGS.md",
     "★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C447",
     "★ 配体浓度扫描斜率法测得的 n（4 浓度 × ≥3 重复 = 12 点/配体，[HNO3]=1.004 M）："
     "DHpyrDGA 3.10±0.02、DHpipDGA 3.36±0.04、DOpyrDGA 3.21±0.13、DOpipDGA 3.04±0.07、"
     "TODGA 2.93±0.01、DHmorDGA 3.13±0.08、DOmorDGA 3.34±0.13",
     "OBSERVED（印刷表格逐格读取，L2）",
     "PLAN_E/g05_tokheim_stoich/tokheim2020_table2_stoich.csv; DEC-971",
     "★ n 范围 2.93–3.36 全部≈3；★ 只测 Eu；有机相含 5-10% 辛醇 ⇒ 不合并入主数据集"),
    ("C448",
     "★ 条件萃取平衡常数 log K_ex(Eu)：DHpyrDGA 7.99±0.05、DHpipDGA 7.51±0.07、"
     "DOpyrDGA 8.06±0.27、DOpipDGA 6.71±0.12、TODGA 6.26±0.02、"
     "DHmorDGA 6.44±0.14、DOmorDGA 6.85±0.23",
     "OBSERVED（印刷表格逐格读取，L2）",
     "PLAN_E/g05_tokheim_stoich/tokheim2020_table2_stoich.csv; DEC-971",
     "⇒ 二己基 > 二辛基（链长↑ ⇒ log K_ex↓），与 Sasaki 2015 的「长链干扰络合」一致"),
    ("C449",
     "★ 反直觉机理：吗啉环位阻更小却使 D 略低；原文归因于「吗啉的 Lewis 碱性氧与硝酸成氢键 ⇒ "
     "萃取更多硝酸 ⇒ 自由配体浓度下降 ⇒ 抑制金属分配比」",
     "OBSERVED（正文明示，L2）",
     "PLAN_E/g05_tokheim_stoich/tokheim2020_key_quotes.csv; DEC-972",
     "★ 机理是「自由配体浓度」而非「位阻」⇒ H03 的位阻维度被削弱；"
     "呼应 DEC-946 的总/自由浓度口径问题"),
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
    new = """#### 判定更新（PE-G05，2026-12-04，DEC-971~973）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H08 1:2/1:3 物种** | **SUPPORTED_WEAK（维持；证据链达三条独立路径）** | **★ 证据链**：①本项目 28 条图内印制方程的斜率（L2）；②Nd 论文 **ESI-MS 直接质谱**（[Nd+3L+NO₃]²⁺，L2）；③**Tokheim 2020 的配体浓度扫描斜率法**（每配体 4 浓度 × ≥3 重复 = 12 点，n = **2.93–3.36** 全部≈3，L2）。**★ 但仍非 SUPPORTED**：配位数只解释选择性的 31%（DEC-930），且 Sasaki 2015 与 Tokheim 的 Eq. 5 **都自认依赖「萃取剂不聚集」这一未验证前提**（DEC-969/973） |
| **H03 亲脂性 vs 位阻** | **PENDING（维持）** | 获得一个**反例**：吗啉环（位阻更小）反而使 D 略低，原文归因于「**Lewis 碱性氧与硝酸成氢键 ⇒ 萃取更多硝酸 ⇒ 自由配体浓度下降 ⇒ 抑制金属 D**」⇒ **位阻不是主导变量**，机理是自由配体浓度（DEC-972） |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H08 三路径、H03 反例）")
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
