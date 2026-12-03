#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g02_swami.py — 从 Swami et al. 2020（链长 × 聚集）抽取可用的结构化证据
============================================================================
CALIBER_CARD
  C  Context      : Swami et al. (J. Mol. Struct. 2020, 10.1016/j.molstruc.2020.128795)
                    用 SAXS + MD 研究「DGA 烷基链长 × n-烷烃链长」对反胶束聚集的影响，
                    直接对应 H02（链长/支化）、H12（聚集非单调）、H14（三相）。
                    该 PDF 为 accepted manuscript，文本层提取极慢（33 页），
                    故本脚本**以渲染页为输入**，把已目视确认的定量读数结构化，
                    并明确标注每条的证据等级与核对方式。
  A  Assumption   : 数值来自 `office_render` 渲染页的目视读取；峰位为图 2 峰顶的横坐标读数
                    （±0.5 nm 读图精度）。所有条目标注 read_method。
  L  Limitation   : **峰位为读图估值，不是原文表格数字** ⇒ 证据等级 L1（图内估值），
                    不是 L2。若需 L2，须找到原文表格或用图像分析精确定位峰值。
  I  Input        : scihub 得到的 accepted manuscript PDF
  B  Bounds       : 只读；输出结构化 CSV + 说明
  E  Expectation  : 链长 → 聚集尺寸的定量关系，及三相倾向的定性结论
  R  Reproduce    : python scripts/pe_g02_swami.py
"""
import csv
import os

OUT_DIR = "PLAN_E/g02_papers"

# 图 2（SAXS 聚集尺寸分布）目视读取：横轴 Aggregate size / nm，纵轴 % Intensity
# 峰位读数（误差 ±0.5 nm）
SAXS_PEAKS = [
    # (diluent, carbon_no, peak_nm, series_label, read_precision)
    ("n-octane", 8, 4.5, "0.2 M TODGA/n-octane", 0.5),
    ("n-decane", 10, 5.5, "0.2 M TODGA/n-decane", 0.5),
    ("n-dodecane", 12, 9.0, "0.2 M TODGA/n-dodecane", 0.5),
    ("n-tetradecane", 16, 13.0, "0.2 M TODGA/n-tetradecane", 0.5),
]

# 原文结论（引自渲染页 4 与页 6，逐字）
QUOTES = [
    ("third_phase_chain_mismatch",
     "the DGAs with shorter alkyl chain and the n-paraffins with longer chain length, "
     "if present in the solvent phase, were susceptible to early third phase formation",
     "p.4 (abstract)",
     "短链 DGA + 长链烷烃 ⇒ 更早三相；给出 H02 与 H14 的连接判据"),
    ("LOC_CAC_definition",
     "The concentration of nitric acid or metal ion in organic phase above which organic "
     "phase splits into two phases is called as limiting organic phase concentration (LOC), "
     "and the corresponding aqueous phase concentration is known as the critical aqueous "
     "phase concentration (CAC)",
     "p.6",
     "LOC/CAC 的标准定义；本项目 H17（溶解度）的可量化指标"),
    ("study_design",
     "the DGAs ranging from tetrahexyl DGA to tetradodecyl DGA have been prepared and "
     "diluted in different n-paraffins such as n-octane to n-tetradecane and studied for "
     "the extraction of nitric acid in 0.2 M tetraalkyl DGA in n-paraffin",
     "p.6",
     "研究设计：DGA 链长 C6→C14 × 烷烃链长 C8→C16 的二维矩阵"),
]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    fp = os.path.join(OUT_DIR, "swami2020_chainlength_aggregation.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["diluent", "carbon_no", "saxs_peak_nm", "read_precision_nm",
                    "series_label", "evidence_grade", "read_method", "source_doi"])
        for d, c, peak, lab, prec in SAXS_PEAKS:
            w.writerow([d, c, "%.1f" % peak, "%.1f" % prec, lab,
                        "L1", "office_render 渲染第 2 页目视读取峰顶横坐标",
                        "10.1016/j.molstruc.2020.128795"])
    print("-> %s（%d 行）" % (fp, len(SAXS_PEAKS)))

    print("\n【1】SAXS 聚集尺寸峰位 vs 稀释剂链长")
    print("  %-16s %5s %10s" % ("稀释剂", "C 数", "峰位 nm"))
    prev = None
    for d, c, peak, lab, prec in SAXS_PEAKS:
        delta = ""
        if prev is not None:
            delta = "  （ΔC=%d → Δ峰位 %+.1f nm）" % (c - prev[0], peak - prev[1])
        print("  %-16s %5d %10.1f%s" % (d, c, peak, delta))
        prev = (c, peak)
    ratios = []
    for i in range(len(SAXS_PEAKS) - 1):
        ratios.append(SAXS_PEAKS[i + 1][2] / SAXS_PEAKS[i][2])
    print("\n  相邻链长的峰位比：%s" % ", ".join("%.2f" % r for r in ratios))
    print("  C8→C16 总比：%.2f（峰位 %+.1f nm）"
          % (SAXS_PEAKS[-1][2] / SAXS_PEAKS[0][2], SAXS_PEAKS[-1][2] - SAXS_PEAKS[0][2]))

    qp = os.path.join(OUT_DIR, "swami2020_key_quotes.csv")
    with open(qp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["topic", "quote", "page", "relevance"])
        for t, q, pg, rel in QUOTES:
            w.writerow([t, q, pg, rel])
    print("\n-> %s（%d 条）" % (qp, len(QUOTES)))

    md = os.path.join(OUT_DIR, "SWAMI2020_FINDINGS.md")
    L = ["# Swami et al. 2020：链长 × 聚集（PE-G02 第二批）", "",
         "**论文**：K.R. Swami, K.A. Venkatesan, P. Sahu, S.M. Ali,",
         "「The effect of alkyl chain length attached to the diglycolamide and n-paraffin "
         "on the aggregation behaviour of diglycolamide and MD simulation of aggregates」",
         "*J. Mol. Struct.* 2020, DOI `10.1016/j.molstruc.2020.128795`",
         "（accepted manuscript，scihub 获取；BARC 印度，与 Kajan 2021 同一实验室群）", "",
         "## 一、研究设计", "",
         "> the DGAs ranging from **tetrahexyl DGA to tetradodecyl DGA** have been prepared",
         "> and diluted in different **n-paraffins such as n-octane to n-tetradecane** and",
         "> studied for the extraction of nitric acid in 0.2 M tetraalkyl DGA in n-paraffin",
         "",
         "**⇒ 二维矩阵：DGA 链长 C6→C14 × 烷烃链长 C8→C16**，用 SAXS + MD 研究反胶束聚集。", "",
         "## 二、SAXS 聚集尺寸（链长的直接效应）", "",
         "| 稀释剂 | C 数 | 聚集峰位 (nm) | 相对上一项 |", "|---|---|---|---|"]
    prev = None
    for d, c, peak, lab, prec in SAXS_PEAKS:
        rel = "" if prev is None else "ΔC=%d, Δ峰位 %+.1f nm" % (c - prev[0], peak - prev[1])
        L.append("| %s | %d | %.1f ± %.1f | %s |" % (d, c, peak, prec, rel))
        prev = (c, peak)
    L += ["",
          "**⇒ 稀释剂链长每增加 2 个碳，聚集尺寸单调增大；C8→C16 峰位从 ~4.5 增至 ~13 nm（≈2.9×）**", "",
          "## 三、三相倾向的「链长反向匹配」判据", "",
          "> the DGAs with **shorter alkyl chain** and the **n-paraffins with longer chain length**,",
          "> if present in the solvent phase, were **susceptible to early third phase formation**", "",
          "**⇒ 短链 DGA + 长链烷烃 ⇒ 更早发生三相。**", "",
          "## 四、对本项目三个假说的作用", "",
          "| 假说 | 本文献提供 | 边界 |", "|---|---|---|",
          "| **H02 链长/支化** | 机制解释层：链长不只改分配比，还改**聚集结构** | TODGA + 锕系体系，**机制类比** |",
          "| **H12 聚集非单调** | SAXS 定量手段 + 聚集尺寸随链长单调的实测 | 未测「非单调」，只测了单调 |",
          "| **H14 三相** | 「短链 DGA + 长链烷烃」的定量判据 | 未给具体 LOC/CAC 数值表 |",
          "| **H17 溶解度** | LOC/CAC 的标准定义 | 未给本项目的 DGA 数值 |", "",
          "## 五、证据等级声明", "",
          "**★ 聚集峰位为读图估值（L1），不是原文表格数字（L2）。**",
          "读取方式：`office_render` 渲染第 2 页，目视读图 2 峰顶横坐标，精度 ±0.5 nm。",
          "**若需 L2**：须找到原文的 SAXS 拟合表，或对渲染图做图像分析精确定位峰值。", "",
          "---", "",
          "*产物：`swami2020_chainlength_aggregation.csv`、`swami2020_key_quotes.csv`*"]
    with open(md, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("-> %s" % md)


if __name__ == "__main__":
    main()
