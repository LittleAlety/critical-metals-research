#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1010.py — 记录 Liu2022 Table 1 核对、身份精化与两条新判据（DEC-1010~1012）
============================================================
CALIBER_CARD
  C  Context      : 对 Liu 2022 (RSC Adv 12, 790) 的印刷 Table 1 做本介质逐值核对，
                    澄清它与 Liu 2020 的身份关系，并提取两条此前未收录的原文判据。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账 + 判定表更新（H07/H14 依据）
  R  Reproduce    : python scripts/_append_dec1010.py
"""
import re

DECS = [
    ("DEC-1010",
     "【★★★★★ Liu 2022 Table 1 的本介质逐值核对完成（28/28 偏差 0.0000）并精化身份关系】 "
     "**核对结果**：Liu 2022 (RSC Adv 12, 790) 的**印刷 Table 1**"
     "（3 M HNO₃ / 40-60 (v/v)% n-辛醇/煤油 / O:A=1:1 / [L]=0.024 M / [Ln]=3 mM）的 "
     "**28 个 D 值（14 元素 × LI/LII，误差 ±1σ）与本项目 `li_lii_table1.csv` "
     "偏差全部为 0.0000** ⇒ 转录无误。**★ 交叉点 Ce–Pr 与 SF_Lu/La 比 9.4736× 全部复现。**"
     "**★ 身份关系精化（重要）**：核查发现 **Liu 2020 全文没有任何印刷的「全镧系 D 值表」**"
     "（其 Table 1 = 斜率分析、Table 2 = 热力学），D 值在**图 1/2**；"
     "而 **Liu 2022 的 Table 1 是同一实验的印刷表格版本**"
     "（Lᴵ 列标注 'Literature: 16' = Liu 2020；Lᴵᴵ 列标注 'Previous study'）。"
     "**⇒ 因此两者是「同一实验的两种呈现」（图 vs 印刷表），不是独立重复。**"
     "**★ 与既有记录的对照**：本项目 **PC01 审计的 CL-001 已记录「Liu2022 的 LI 列 = Liu2020 转录 "
     "⇒ 独立批次 = 2，不是 3」** ⇒ **本条不是新发现，而是对已有结论的高精度复核与精化**，"
     "**不包装为新发现**。"
     "**★ 本轮补上的新一环**：**Lᴵᴵ 列同样是 'Previous study'** ⇒ "
     "**Lᴵ 与 Lᴵᴵ 的 9.47× 对照，其两个数据点来自同一批次、同一张实验表**，"
     "即「**一次实验中的两组配体对比**」，而非「两次独立实验的对比」。"
     "⇒ **该对照的数值本身不受影响**（仍是同条件直接对照），"
     "**但「经独立实验交叉验证」这类表述强度需下调**。",
     "PLAN_E/g19_liu2022/LIU2022_TABLE1_VERIFICATION.md",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-1011",
     "【★★★★★ ★ H07 获得本介质的直接实测判据：平台在 3.0–4.0 M HNO₃，机理为盐析 + H+ 竞争】 "
     "**Liu 2022 印刷 p.792 原文**：「The variation trends of the distribution ratio of Ln(iii) with "
     "acidity in the range of **0.5 M to 6 M HNO₃** are shown in Fig. 3, and the results show that "
     "**D_Ln increases and then slightly decreases**, and the **maximum value of D_Ln appears at "
     "about 3.0 M or 4.0 M HNO₃**. The increasing trends in the distribution ratio are caused by the "
     "**salting out of NO₃⁻** when the acidity is not very high. The **competitive effect of H⁺** plays "
     "an important role in inhibiting the extraction of Ln(iii) when the concentration of HNO₃ is high.」"
     "**★ 意义**：这是**本项目介质下**对 H07「平台位置」的直接实测 —— "
     "**平台存在，位置在 3.0–4.0 M HNO₃**，且给出了**机理解释（盐析 + H+ 竞争）**。"
     "**★ 与本项目已有结论的相容性**：本项目 DEC-950 测得 **n 对酸度不敏感**"
     "（1/2/3 M 斜率 2.9678/3.0646/3.0579）⇒ **平台的成因是自由配体浓度/竞争，"
     "而非配位数变化** —— 两者合起来构成 H07 的完整回答。",
     "PLAN_E/g19_liu2022/LIU2022_TABLE1_VERIFICATION.md",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-1012",
     "【★★★★ ★ H14 获得本介质的直接实测判据：本体系全程未观察到三相】 "
     "**Liu 2022 印刷 p.792 原文**：「**Third phase formation was not observed during all the "
     "extraction processes.**」（条件：0.5–6 M HNO₃ 范围，3 M HNO₃ 的 Table 1 数据）"
     "**★ 意义**：本项目主体系（3 M HNO₃ / 40-60 辛醇-煤油）**全程无三相** ⇒ "
     "**H14 关心的「第三相造成表观高选择性」在本体系内被直接排除** —— "
     "**本项目的 9.47× 不可能是三相伪影**。"
     "**★ 与本项目 PM24 的对照**：PM24 的 8× 变化是在**无相改性剂**的体系下测得的，"
     "而本体系**含 40–60% 辛醇**（辛醇本身即相改性剂）⇒ "
     "**两个体系的「相改性剂效应」不可直接比较**（PM24 改的是辛醇/辛腈的比例，本项目已是高辛醇）。"
     "**★ 这明确了 H14 的剩余缺口**：缺的不是「本体系的三相数据」，"
     "而是「**改变辛醇含量时三相边界如何移动**」的实测。",
     "PLAN_E/g19_liu2022/LIU2022_TABLE1_VERIFICATION.md",
     "★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C457",
     "★ Liu 2022 Table 1 的 28 个 D 值与本项目转录逐值一致（最大偏差 0.0000）；"
     "交叉点 Ce–Pr；SF_Lu/La：LI 4825.5714、LII 509.3684、比 9.4736×",
     "OBSERVED（印刷表格逐格读取，L2）",
     "PLAN_E/g19_liu2022/liu2022_table1_vs_project.csv; DEC-1010",
     "★ 身份：Liu2022 Table 1 是 Liu2020 同一实验的**印刷表格版本**（LI 列标 'Literature: 16'）"),
    ("C458",
     "★ H07 本介质直接实测：D_Ln 随酸度（0.5–6 M HNO₃）先升后微降，**峰值在 3.0–4.0 M HNO₃**；"
     "机理为盐析（NO₃⁻）+ H+ 竞争",
     "OBSERVED（正文明示，L2）",
     "PLAN_E/g19_liu2022/LIU2022_TABLE1_VERIFICATION.md; DEC-1011",
     "★ 与本项目「n 对酸度不敏感」相容 ⇒ 平台成因非配位数变化"),
    ("C459",
     "★ H14 本介质直接实测：**全程未观察到三相**（0.5–6 M HNO₃）",
     "OBSERVED（正文明示，L2）",
     "PLAN_E/g19_liu2022/LIU2022_TABLE1_VERIFICATION.md; DEC-1012",
     "★ 本项目 9.47× 不可能是三相伪影；剩余缺口为「改变辛醇含量时的三相边界」"),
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
    new = """#### 判定更新（PE-G19，2026-12-04，DEC-1010~1012）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H07 平台位置** | **NOT_IDENTIFIABLE（维持；★ 本介质获得直接实测 + 机理解释）** | **★ Liu 2022 原文实测**：D_Ln 随酸度（0.5–6 M HNO₃）**先升后微降，峰值在 3.0–4.0 M HNO₃**；机理为**盐析（NO₃⁻）+ H+ 竞争**。**★ 与本项目「n 对酸度不敏感」相容 ⇒ 平台成因是自由配体浓度/竞争，而非配位数变化** |
| **H14 三相** | **NOT_IDENTIFIABLE（维持；★ 本体系被直接排除）** | **★ Liu 2022 原文**：「**Third phase formation was not observed during all the extraction processes**」（0.5–6 M HNO₃）⇒ **本项目的 9.47× 不可能是三相伪影**。**剩余缺口明确为**：「**改变辛醇含量时三相边界如何移动**」的实测 |
| **（表述强度修订）** | — | **★ Liu 2022 的 Table 1 与 Liu 2020 是同一实验的两种呈现**（Liu2020 无 D 值印刷表，D 值在图 1/2；Liu2022 Table 1 为印刷表格版，Lᴵ 列标 'Literature: 16'）⇒ **不构成独立验证**。**★ 且 Lᴵᴵ 列亦标 'Previous study' ⇒ 9.47× 对照的两个数据点来自同一批次、同一张表**（是「一次实验中的两组配体对比」）⇒ **数值不变，但「经独立实验交叉验证」的表述强度需下调**。**★ 注**：此项 PC01 审计的 **CL-001 已记录**（独立批次 = 2，不是 3），本条为高精度复核与精化，非新发现 |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H07/H14 依据 + 表述强度修订）")
    else:
        print("[警告] 判定表锚点未找到")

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
