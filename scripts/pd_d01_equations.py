#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_d01_equations.py — 把 28 条印制拟合方程转为规范化数据表（L2 级）
================================================================
CALIBER_CARD
  C  Context      : Liu2020 Fig3 与 Liu2022 Fig4 图内各印有 14 条 logD = n·log[L] + b 的
                    拟合方程，斜率 n 即配位数，属原作者报告的定量结果。这批数据应以
                    "原文印制值"（L2：逐值核对原文）身份入账，优于像素数字化估值。
  A  Assumption   : 方程为最小二乘直线拟合，斜率单位为 logD per log[L]，与配位数同义；
                    截距含 logK_ex 与条件项，不作为热力学常数直接使用。
  L  Limitation   : 无 OCR；方程数字由人工在 6-9 倍放大下逐字读取后写入常量，
                    并与 x=-1.6 / 图内数据点做自洽性验证。不提供拟合优度（原文未给）。
  I  Input        : 本文件 EQ 常量（源自 _FIGURE_REGISTRY.csv 已核对列）
  B  Bounds       : 只读常量；输出 CSV 到 PLAN_D/normalized/
  E  Expectation  : 28 行（14 金属 × 2 文献），含 slope/intercept/自洽性检查列。
  R  Reproduce    : python scripts/pd_d01_equations.py
"""
import os
import csv

OUT = "PLAN_D/normalized/printed_equations.csv"

# (fig_id, source, doi, panel, metal, slope_n, intercept)
EQ = [
    ("Liu2020_Fig3", "Liu2020", "10.1007/s10967-020-07242-1", "p1", "La", 2.0339, 3.2965),
    ("Liu2020_Fig3", "Liu2020", "10.1007/s10967-020-07242-1", "p1", "Ce", 2.1590, 3.6938),
    ("Liu2020_Fig3", "Liu2020", "10.1007/s10967-020-07242-1", "p1", "Pr", 2.1132, 3.8445),
    ("Liu2020_Fig3", "Liu2020", "10.1007/s10967-020-07242-1", "p1", "Nd", 3.0950, 5.7359),
    ("Liu2020_Fig3", "Liu2020", "10.1007/s10967-020-07242-1", "p2", "Sm", 2.8473, 6.2325),
    ("Liu2020_Fig3", "Liu2020", "10.1007/s10967-020-07242-1", "p2", "Eu", 2.9400, 6.3700),
    ("Liu2020_Fig3", "Liu2020", "10.1007/s10967-020-07242-1", "p2", "Gd", 3.0270, 6.2837),
    ("Liu2020_Fig3", "Liu2020", "10.1007/s10967-020-07242-1", "p2", "Tb", 2.8560, 6.2711),
    ("Liu2020_Fig3", "Liu2020", "10.1007/s10967-020-07242-1", "p2", "Dy", 2.9494, 6.7932),
    ("Liu2020_Fig3", "Liu2020", "10.1007/s10967-020-07242-1", "p3", "Ho", 3.0372, 7.2277),
    ("Liu2020_Fig3", "Liu2020", "10.1007/s10967-020-07242-1", "p3", "Er", 2.9722, 7.0110),
    ("Liu2020_Fig3", "Liu2020", "10.1007/s10967-020-07242-1", "p3", "Tm", 3.0353, 7.2181),
    ("Liu2020_Fig3", "Liu2020", "10.1007/s10967-020-07242-1", "p3", "Yb", 2.9071, 6.8410),
    ("Liu2020_Fig3", "Liu2020", "10.1007/s10967-020-07242-1", "p3", "Lu", 3.0621, 7.0424),
    ("Liu2022_Fig4", "Liu2022", "10.1039/d1ra07020g", "p1", "La", 1.8423, 2.1234),
    ("Liu2022_Fig4", "Liu2022", "10.1039/d1ra07020g", "p1", "Ce", 1.8623, 2.7127),
    ("Liu2022_Fig4", "Liu2022", "10.1039/d1ra07020g", "p1", "Pr", 1.9578, 3.2429),
    ("Liu2022_Fig4", "Liu2022", "10.1039/d1ra07020g", "p1", "Nd", 2.8625, 5.3611),
    ("Liu2022_Fig4", "Liu2022", "10.1039/d1ra07020g", "p2", "Sm", 2.9960, 5.74464),
    ("Liu2022_Fig4", "Liu2022", "10.1039/d1ra07020g", "p2", "Eu", 3.1106, 5.9240),
    ("Liu2022_Fig4", "Liu2022", "10.1039/d1ra07020g", "p2", "Gd", 3.1611, 5.9267),
    ("Liu2022_Fig4", "Liu2022", "10.1039/d1ra07020g", "p2", "Tb", 3.0472, 6.4171),
    ("Liu2022_Fig4", "Liu2022", "10.1039/d1ra07020g", "p2", "Dy", 2.9093, 6.0572),
    ("Liu2022_Fig4", "Liu2022", "10.1039/d1ra07020g", "p3", "Ho", 2.9756, 6.2011),
    ("Liu2022_Fig4", "Liu2022", "10.1039/d1ra07020g", "p3", "Er", 3.1151, 6.7048),
    ("Liu2022_Fig4", "Liu2022", "10.1039/d1ra07020g", "p3", "Tm", 3.0718, 6.7964),
    ("Liu2022_Fig4", "Liu2022", "10.1039/d1ra07020g", "p3", "Yb", 3.0676, 6.8517),
    ("Liu2022_Fig4", "Liu2022", "10.1039/d1ra07020g", "p3", "Lu", 3.1698, 7.1470),
]

# 自洽性检查：x=-1.6 处的预测 logD（Liu2020 p1 图上有该点，Lead 已目视核对）
SELFTEST = {
    ("Liu2020_Fig3", "p1"): -1.6,
}

Z = {"La": 57, "Ce": 58, "Pr": 59, "Nd": 60, "Sm": 62, "Eu": 63, "Gd": 64,
     "Tb": 65, "Dy": 66, "Ho": 67, "Er": 68, "Tm": 69, "Yb": 70, "Lu": 71}


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    rows = []
    for fig, src, doi, panel, metal, n, b in EQ:
        xt = SELFTEST.get((fig, panel), None)
        pred = round(n * xt + b, 4) if xt is not None else ""
        rows.append({
            "fig_id": fig, "source": src, "doi": doi, "panel": panel,
            "metal": metal, "atomic_number": Z[metal],
            "slope_n": "%.4f" % n, "intercept_b": "%.4f" % b,
            "eq_form": "logD = %.4f*log[L] + %.4f" % (n, b),
            "coordination_number_n": "%.4f" % n,
            "selftest_x": xt if xt is not None else "",
            "selftest_pred_logD": pred,
            "evidence_grade": "L2",
            "grade_note": "原文图内印制值，已 6-9 倍放大逐字核对",
            "condition_summary": ("DMDODGA 变化; 40/60 1-octanol/kerosene; O:A=1:1; "
                                  "[Ln]=3 mM; 3 M HNO3" if src == "Liu2020"
                                  else "LII 0.012-0.12 M; 40/60 n-octanol/kerosene; "
                                       "O:A=1:1; [Ln]=3 mM; 3 M HNO3"),
        })
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print("写入 %d 行 -> %s" % (len(rows), OUT))
    print("\n自洽性检查（x=-1.6 处，应与 Liu2020 Fig3 p1 图内实测点吻合）：")
    print("  金属  预测logD   图上目视")
    view = {"Nd": 0.78, "Pr": 0.46, "Ce": 0.24, "La": 0.04}
    for r in rows:
        if r["fig_id"] == "Liu2020_Fig3" and r["panel"] == "p1":
            v = view.get(r["metal"], "")
            print("  %-4s  %8s   %s" % (r["metal"], r["selftest_pred_logD"], v))

    print("\n配位数 n 汇总：")
    for src in ("Liu2020", "Liu2022"):
        ns = [n for (f, s, d, p, m, n, b) in EQ if s == src]
        print("  %-9s n = %.4f – %.4f  中位 %.4f  均值 %.4f  (14 金属)"
              % (src, min(ns), max(ns), sorted(ns)[7], sum(ns) / len(ns)))


if __name__ == "__main__":
    main()
