# -*- coding: utf-8 -*-
"""u37_record_ledger.py — 把 U3.7 成果登记进台账"""
import io

DECS = [
 ("PLAN U3.7：恢复 Stamberga2020 独立 DGA 矩阵（15 配体×14 镧系×186 观测），P0 达成",
  "★★★ 独立第二矩阵：**Stamberga2020, DOI 10.1021/acs.inorgchem.0c02861**，"
  "Figure 4 (p.4) 8 子图 + Table 1 (p.6)。**15 配体 × 14 镧系 × 186 有效观测**，"
  "共同条件块：0.1 M DGA / 3 M HCl / Isopar L+30% Exxal13 / 25 °C / 1 h。"
  "**与 Mowafy2014 完全不同体系**（3M HCl vs 1.5M HNO3；Isopar L vs 甲苯；ORNL vs Hail）。"
  "★★ **数字化不是自证**：对 Table 1 印刷值校验，panel a 中位 |ΔlogD|=**0.011**，14/15 项≤0.044；"
  "配体1 跨 7 子图极差中位 **0.054**。★ 唯一离群（配体3-Nd）系**原文 Table 1 印刷矛盾**"
  "（印 D=482 但同行 SF=2.8，应≈48；Figure 4 与 SF 均支持数字化值）——真实发现，未改原文。"
  "★ 删失点（Eu@lig3；Dy,Er–Lu@lig9）标 RIGHT_CENSORED，**未赋数值**。",
  "outputs/u37/U37_DISTRIBUTION_MATRIX.csv ; outputs/u37/U37_VALIDATION_REPORT.md ; "
  "outputs/u37/U37_DATA_PROVENANCE.json",
  "★★★★★★ P0 达成"),

 ("U3.7 核心负结果：交互效应方向【不】可跨酸体系迁移（H37-1 被否定）",
  "★★★ **同配体对 (TODGA→DMDODGA) 严格比较**：5 个预注册金属对中 **4 个符号翻转**"
  "（Nd-Gd: +3.85 vs −2.54；Sm-Gd: +3.23 vs −1.85；La-Lu: +4.69 vs −0.04；Nd-Dy: +5.48 vs −1.19；"
  "仅 Eu-Gd 一致）。⇒ Mowafy 的交互方向**不能外推到不同酸体系**。"
  "★★ 更根本：两来源**配体强度顺序相反**——Stamberga 中 DMDODGA≫TODGA（3M HCl），"
  "仓库转录 Mowafy 中 TODGA>DMDODGA（1.5M HNO3）。无论真反转还是转录问题，"
  "**跨来源定量双差比较不可靠**。★ 保留负结果，不得宣称「统一理论获外部验证」。",
  "outputs/u37/U37_CROSS_LIGANDPAIR_CHECK.csv ; outputs/u37/U37_FINAL_VERDICT.md",
  "★★★★★★ 核心否定"),

 ("U3.7 低秩结构在独立源内成立（留一配体 CV，非累计方差）",
  "★★ 双中心化 logD，10 完整配体×14 元素：Rank1 累计解释 85.6% 但**留一配体 CV-RMSE "
  "0.126→Rank2 0.100→Rank3 0.077→Rank4 0.053**（降 58%）。⇒ **Rank1 不足以描述，"
  "低秩结构在独立来源内成立**。★ 但仅属**描述性**，不构成物理机制证据（无独立配位数据）。"
  "★ 跨来源秩比较不可行（仅 2 共同配体）。",
  "outputs/u37/U37_STATS.json ; outputs/u37/U37_LOW_RANK_VALIDATION.py",
  "★★★★ 描述性支持"),

 ("U3.7 P1 配体结构档案：15 配体 RDKit 15/15 解析",
  "★★ 从 Figure 2 结构图 + Table 1 取代基构建 DGA 骨架 SMILES，**RDKit 2026.09.2 全部解析"
  "（15/15）**，给出分子式/MW/InChIKey。例 TODGA C36H72N2O3 MW580.98；DMDODGA C22H44N2O3 MW384.61。"
  "全部三齿 O_amide/O_ether/O_amide。★ 诚实：SMILES 为**构造性重建**（骨架+取代基），"
  "非同分异构体逐键转录，属同分异构级确认。",
  "outputs/u37/U37_LIGAND_IDENTITY_AUDIT.csv ; research/validation/u37/fig2_struct.png",
  "★★★★ 结构身份"),

 ("U3.7 总判定 PARTIALLY_SUPPORTED（矩阵/秩成立，迁移性 NOT_SUPPORTED）",
  "★★★ 分项：P0 独立矩阵 `SUPPORTED`；P1 结构 `SUPPORTED`（同分异构级）；"
  "两来源各自可算双差 `SUPPORTED`；**交互方向跨来源可迁移 `NOT_SUPPORTED`**；"
  "低秩结构源内 `PARTIALLY_SUPPORTED`（描述性）；机制 `DESCRIPTIVE_ONLY`。"
  "★★ **不是 BLOCKED_INDEPENDENT_MATRIX_UNAVAILABLE**（矩阵确实恢复）；"
  "**不是 SUPPORTED**（热点不迁移）。★ 10 个科学问题逐条作答（见 U37_RESEARCH_PLAN §五）。"
  "★ 未上传受版权论文；只留派生数据+SHA256+渲染图；未覆盖冻结数据。"
  "★ 独立 Reviewer 未对 U37 产出 verdict ⇒ 标 `UNREVIEWED_BY_INDEPENDENT`。",
  "outputs/u37/U37_FINAL_VERDICT.md ; outputs/u37/U37_RESEARCH_PLAN.md",
  "★★★★★★ 总判定"),
]

lines = []
start = 1472
for i, (title, body, ev, stars) in enumerate(DECS, start=start):
    lines.append(("| DEC-%d | 【%s】%s | `%s` | %s 已记录（2026-12-09） |"
                  % (i, title, body, ev, stars)).replace("\n", " "))

with io.open('DECISIONS.md', 'a', encoding='utf-8', newline='\n') as f:
    f.write("\n")
    for ln in lines:
        f.write(ln + "\n\n")
print("DEC-%d .. DEC-%d appended" % (start, start + len(DECS) - 1))

LED = [
 ("★★★ U3.7 恢复 Stamberga2020 独立矩阵 15×14×186（P0 达成）",
  "DOI 10.1021/acs.inorgchem.0c02861；Fig4 数字化 + Table1 校验（中位 0.011 logD）；"
  "跨子图中位极差 0.054；右删失点未赋数值；与 Mowafy 体系完全不同。", "SUPPORTED", "DEC-1472"),
 ("★★★ U3.7 交互方向不可跨酸体系迁移（4/5 符号翻转）",
  "同配体对 TODGA→DMDODGA，5 预注册金属对 4 个 FLIP；且两来源配体强度顺序相反。"
  "⇒ 跨来源定量比较不可靠，不得宣称统一理论获验证。", "NEGATIVE_RESULT", "DEC-1473"),
 ("★★★ U3.7 低秩结构源内成立（留一配体 CV 0.126→0.053）", "描述性支持，非机制证据", "PARTIALLY_SUPPORTED", "DEC-1474"),
 ("★★★ U3.7 原文 Table 1 印刷错误：DMDODGA D_Nd=482 与 SF=2.8 矛盾（应≈48）",
  "Figure 4 数字化与 SF 均指向 ~48；未改原文，仅记录。", "FINDING", "DEC-1472"),
]
with io.open('EVIDENCE_LEDGER.md', 'a', encoding='utf-8', newline='\n') as f:
    for i, (title, body, st, dec) in enumerate(LED, start=949):
        f.write("| C%d | %s —— %s | %s | %s | ★★★★★ |\n" % (i, title, body, st, dec))
print("C949 .. C952 appended")
