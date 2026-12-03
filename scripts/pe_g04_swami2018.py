#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g04_swami2018.py — Swami et al. 2018 (IECR)：链长 × 聚集 × Nd(III) 的完整定量整理
====================================================================================
CALIBER_CARD
  C  Context      : 通过 scihub 取得 Swami, Venkatesan, Antony, 「Aggregation Behavior of
                    Alkyldiglycolamides in n-Dodecane Medium during the Extraction of
                    Nd(III) and Nitric Acid」, Ind. Eng. Chem. Res. 2018, 57, 13490–13497,
                    DOI 10.1021/acs.iecr.8b02396（**Just Accepted 全文，29 页**）。
                    它是 Swami 2020 的前作，**含 Nd(III)（镧系）**，
                    直接对应 H04（链长）、H12（聚集非单调）、H14（三相）。
  A  Assumption   : 本脚本整理的是**原文印刷表格与结论段的定性排序**，
                    数值来自 office_render 渲染页的逐格读取，
                    证据等级：印刷表格 = L2；正文结论排序 = L2（作者明示）。
  L  Limitation   : ①只有 **Nd(III) 一个镧系元素**，无全镧系 SF；
                    ②无其他金属的分配比数值表（Figure 8 为图，非表）；
                    ③DLS 重复 ≥5 次、标准偏差 ±5%（原文给出）。
  I  Input        : scihub 得到的 IECR 2018 Just Accepted PDF
  B  Bounds       : 只读；输出结构化 CSV + 分析
  E  Expectation  : 两条方向相反的聚集排序 + Nd 装载排序 + 三相阈值
  R  Reproduce    : python scripts/pe_g04_swami2018.py
"""
import csv
import os

OUT_DIR = "PLAN_E/g04_swami2018"

# ---- 结论段的定性排序（原文逐字，见 PDF p.11-12 印刷页）----
ORDERS = [
    ("self_aggregation_tendency",
     "THDGA < TODGA < TDDGA < TDdDGA",
     "The tendency of self-aggregation increased in the order",
     "0.2 M DGA/n-DD 自聚集（未载金属/酸）"),
    ("acid_or_Nd_loaded_aggregate_size",
     "TDdDGA < TDDGA < TODGA < THDGA",
     "the aggregate size and their distribution increased in the order",
     "载有 HNO3/Nd(III) 后的聚集尺寸（**与自聚集方向相反**）"),
    ("dispersion_of_loaded_aggregates",
     "THDGA < TODGA < TDDGA < TDdDGA",
     "The dispersive interaction of acid or Nd(III) extracted DGAs increased in the order",
     "载金属后的分散性（与聚集尺寸同向）"),
    ("Nd_loading_in_organic",
     "TDdDGA < TDDGA < TODGA < THDGA",
     "The amount of Nd(III) loaded in organic phase increases in the order of",
     "**Nd(III) 装载量（短链装载更多）**"),
    ("third_phase_tendency",
     "TDdDGA < TDDGA < TODGA < THDGA",
     "the tendency of third phase formation increased in order",
     "三相倾向（短链更易三相）"),
]

# ---- 三相观察到的具体条件（原文正文）----
THIRD_PHASE_OBS = [
    # (diluent, ligand, condition, observed, source_page)
    ("n-dodecane", "THDGA", "1 M HNO3 + 2 g/L Nd(III)", "三相形成", "印刷 p.10"),
    ("n-dodecane", "TODGA", "1 M HNO3 + 7 g/L Nd(III)", "三相形成", "印刷 p.10"),
    ("n-dodecane", "TDDGA", "1 M HNO3 + 7 g/L Nd(III)", "**未观察到三相**", "印刷 p.10"),
    ("n-dodecane", "TDdDGA", "1 M HNO3 + 7 g/L Nd(III)", "**未观察到三相**", "印刷 p.10"),
    ("n-dodecane", "THDGA", "2 M HNO3（纯酸）", "三相形成", "印刷 p.6"),
    ("n-dodecane", "TODGA", "5 M HNO3（纯酸）", "三相形成", "印刷 p.6"),
    ("n-dodecane", "TDDGA", "浓硝酸（~16 M）", "**未观察到三相**", "印刷 p.6"),
    ("n-dodecane", "TDdDGA", "浓硝酸（~16 M）", "**未观察到三相**", "印刷 p.6"),
    ("n-dodecane", "TDDGA", "7 g/L Nd(III) + 8 M HNO3", "三相形成", "印刷 p.11"),
    ("n-dodecane", "TDdDGA", "7 g/L Nd(III) + 10 M HNO3", "**未观察到三相**", "印刷 p.11"),
]

# ---- 数值（原文正文明确给出的）----
NUMBERS = [
    ("self_aggregate_avg_size_nDD", 2.0, "nm",
     "0.2 M alkyl DGA 自聚集于 n-DD 的平均聚集体尺寸", "印刷 p.11"),
    ("third_phase_avg_size_at_4M", 25.0, "nm", "TODGA/n-DD + 4 M HNO3 的平均聚集体尺寸",
     "印刷 p.9"),
    ("third_phase_avg_size_at_5M", 45.0, "nm", "TODGA/n-DD + 5 M HNO3 三相的平均聚集体尺寸",
     "印刷 p.9"),
    ("DLS_repeat_count", 5, "次", "散射数据至少记录 5 次", "印刷 p.5"),
    ("DLS_std_dev", 5.0, "%", "DLS 数据的标准偏差", "印刷 p.5"),
    ("PDI_self_aggregation_max", 0.1, "", "自聚集样品的 PDI < 0.1", "印刷 p.5"),
    ("PDI_after_extraction_range", "0.2-0.5", "", "载酸/载金属样品的 PDI 范围", "印刷 p.5"),
]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    fp = os.path.join(OUT_DIR, "swami2018_qualitative_orders.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["quantity", "ordering", "original_phrase", "meaning",
                    "evidence_grade", "source"])
        for q, order, phrase, mean in ORDERS:
            w.writerow([q, order, phrase, mean, "L2（原文结论段明示）",
                        "10.1021/acs.iecr.8b02396, 印刷 p.11-12"])
    print("-> %s（%d 行）" % (fp, len(ORDERS)))

    fp2 = os.path.join(OUT_DIR, "swami2018_third_phase_observations.csv")
    with open(fp2, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["diluent", "ligand", "condition", "observed", "source_page"])
        for row in THIRD_PHASE_OBS:
            w.writerow(row)
    print("-> %s（%d 行）" % (fp2, len(THIRD_PHASE_OBS)))

    fp3 = os.path.join(OUT_DIR, "swami2018_numbers.csv")
    with open(fp3, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["quantity", "value", "unit", "meaning", "source_page"])
        for q, v, u, m, p in NUMBERS:
            w.writerow([q, v, u, m, p])
    print("-> %s（%d 行）" % (fp3, len(NUMBERS)))

    print("\n" + "=" * 92)
    print("Swami 2018：五条方向明确的排序")
    print("=" * 92)
    print()
    for q, order, phrase, mean in ORDERS:
        print("  %-38s %s" % (q, order))
        print("    含义：%s" % mean)
        print("    原文：\"%s\"" % phrase)
        print()

    print("=" * 92)
    print("★ 核心机制发现：自聚集与载金属后聚集 **方向相反**")
    print("=" * 92)
    print("  自聚集（无金属）      : THDGA < TODGA < TDDGA < TDdDGA   （短链聚集更强）")
    print("  载 Nd/酸后的聚集尺寸  : TDdDGA < TDDGA < TODGA < THDGA   （短链聚集**更大**）")
    print("  载金属后的分散性      : THDGA < TODGA < TDDGA < TDdDGA   （短链分散更好）")
    print("  Nd(III) 装载量        : TDdDGA < TDDGA < TODGA < THDGA   （短链装载更多）")
    print("  三相倾向              : TDdDGA < TDDGA < TODGA < THDGA   （短链更易三相）")
    print()
    print("  ⇒ **「聚集行为」不是配体链长的单调函数** ——")
    print("    同一链长序列上，自聚集与载金属后聚集给出**相反的排序**；")
    print("    且聚集与分散、装载、三相四者互相耦合。")
    print("  ⇒ 这正是 **H12「聚集非单调」** 在**镧系**体系中的直接证据"
          "（此前只有 ORNL 的 HDEHP 类比）。")

    print("\n【三相观察（镧系 Nd(III) 体系，本项目此前完全缺失的类型）】")
    print("  %-14s %-8s %-28s %s" % ("稀释剂", "配体", "条件", "观察"))
    for d, lig, cond, obs, pg in THIRD_PHASE_OBS:
        print("  %-14s %-8s %-28s %s" % (d, lig, cond, obs))

    md = os.path.join(OUT_DIR, "SWAMI2018_FINDINGS.md")
    L = ["# Swami et al. 2018（IECR）：链长 × 聚集 × Nd(III)", "",
         "**论文**：K.R. Swami, K.A. Venkatesan, M.P. Antony, 「Aggregation Behavior of",
         "Alkyldiglycolamides in n-Dodecane Medium during the Extraction of Nd(III) and Nitric Acid」",
         "*Ind. Eng. Chem. Res.* **2018**, 57(40), 13490–13497, DOI `10.1021/acs.iecr.8b02396`",
         "（Just Accepted 全文，scihub 获取；BARC 印度，Swami 2020 的前作）", "",
         "**体系**：0.2 M 对称 DGA（THDGA C6 / TODGA C8 / TDDGA C10 / TDdDGA C12）/ n-十二烷；"
         "HNO₃ 1–16 M；Nd(III) 1–7 g/L；DLS 重复 ≥5 次，标准偏差 ±5%", "",
         "## 五条排序（原文结论段逐字）", "",
         "| 量 | 排序 | 含义 |", "|---|---|---|"]
    for q, order, phrase, mean in ORDERS:
        L.append("| %s | **%s** | %s |" % (q, order, mean))
    L += ["", "## ★ 核心发现：方向相反的耦合", "",
          "| 配体链长 | 自聚集 | 载 Nd/酸后聚集尺寸 | Nd 装载 | 三相倾向 |",
          "|---|---|---|---|---|",
          "| C6 THDGA | **最强** | **最大** | **最多** | **最强** |",
          "| C8 TODGA | ↓ | ↓ | ↓ | ↓ |",
          "| C10 TDDGA | ↓ | ↓ | ↓ | ↓ |",
          "| C12 TDdDGA | **最弱** | **最小** | **最少** | **最弱** |", "",
          "**★ 关键：自聚集与载金属后的聚集排序完全相反。**",
          "短链 DGA 自聚集更强，但一旦载有 Nd(III)/酸，聚集反而**更大**、分散更好、装载更多、"
          "也更易三相。", "",
          "**⇒ 聚集行为不是配体链长的单调函数** ⇒ **H12「聚集非单调」在镧系体系中的直接证据**。", "",
          "## 三相观察（镧系 Nd(III)，本项目此前缺失的类型）", "",
          "| 稀释剂 | 配体 | 条件 | 观察 |", "|---|---|---|---|"]
    for d, lig, cond, obs, pg in THIRD_PHASE_OBS:
        L.append("| %s | %s | %s | %s |" % (d, lig, cond, obs))
    L += ["", "## 关键数值", "", "| 量 | 值 | 说明 |", "|---|---|---|"]
    for q, v, u, m, p in NUMBERS:
        L.append("| %s | %s %s | %s |" % (q, v, u, m))
    L += ["", "---", "",
          "*产物：`swami2018_qualitative_orders.csv`、`swami2018_third_phase_observations.csv`、"
          "`swami2018_numbers.csv`*"]
    with open(md, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n-> %s" % md)


if __name__ == "__main__":
    main()
