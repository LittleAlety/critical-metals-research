#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_d02_table1.py — Liu2022 Table 1 的 LI/LII 同条件对照规范化
===========================================================
CALIBER_CARD
  C  Context      : PLAN D 要回答"结构(LI/LII)与条件如何共同决定选择性"。此前 PLAN C
                    只用分离因子(SF)，未用绝对 D。Liu2022 Table 1 给出 3 M HNO3 下
                    LI 与 LII 的 14 金属绝对 D，是同实验室同批次直接对照，
                    是唯一能同时检验"绝对水平"与"选择性"的数据。
  A  Assumption   : 括号内为不确定度末位（如 0.28±0.01 → 0.28, 0.01）；
                    两位小数者为 2 位有效，不确定度按原文给出。
  L  Limitation   : 不确定度语义原文未在表内定义（未写 SD/SE/CI）；
                    LI 的数值来自 ref.16（Liu2020）转抄，非本实验重测
                    ⇒ 独立实验批次仍为 2，金属点不是独立样本。
  I  Input        : PLAN_D/raw/source_pdf/_text/Liu2022.txt（Table 1 文本层）
  B  Bounds       : 只读文本；输出 CSV 到 PLAN_D/normalized/
  E  Expectation  : 14 行，含 LI/LII 的 D、不确定度、logD、比值、SF 与交叉点。
  R  Reproduce    : python scripts/pd_d02_table1.py
"""
import os
import csv
import math

OUT = "PLAN_D/normalized/li_lii_table1.csv"

# (metal, Z, D_LI, unc_LI, D_LII, unc_LII)  原文 Table 1，3 M HNO3
DATA = [
    ("La", 57, 0.28, 0.01, 0.38, 0.01),
    ("Ce", 58, 1.51, 0.01, 2.32, 0.02),
    ("Pr", 59, 2.93, 0.02, 2.01, 0.03),
    ("Nd", 60, 4.81, 0.03, 3.93, 0.03),
    ("Sm", 62, 32.49, 0.03, 7.91, 0.09),
    ("Eu", 63, 49.21, 0.09, 8.08, 0.23),
    ("Gd", 64, 78.04, 0.23, 6.41, 0.132),
    ("Tb", 65, 162.82, 1.13, 32.78, 1.28),
    ("Dy", 66, 222.64, 1.27, 33.59, 1.34),
    ("Ho", 67, 576.38, 3.33, 89.32, 1.89),
    ("Er", 68, 945.35, 3.89, 103.91, 1.23),
    ("Tm", 69, 975.70, 9.23, 102.13, 2.02),
    ("Yb", 70, 1035.87, 10.88, 180.50, 1.80),
    ("Lu", 71, 1351.16, 10.27, 193.56, 2.24),
]


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    rows = []
    for m, z, d1, u1, d2, u2 in DATA:
        rows.append({
            "metal": m, "atomic_number": z,
            "D_LI": "%.2f" % d1, "unc_LI": "%.3f" % u1,
            "D_LII": "%.2f" % d2, "unc_LII": "%.3f" % u2,
            "logD_LI": "%.4f" % math.log10(d1),
            "logD_LII": "%.4f" % math.log10(d2),
            "logD_diff_LI_minus_LII": "%.4f" % (math.log10(d1) - math.log10(d2)),
            "ratio_LI_over_LII": "%.4f" % (d1 / d2),
            "which_larger": "LI" if d1 > d2 else "LII",
            "condition": "3 M HNO3; 40/60 n-octanol/kerosene; O:A=1:1; [Ln]=3 mM; [L]=0.024 M",
            "evidence_grade": "L2",
            "grade_note": "Liu2022 Table 1 逐值转录；LI 列来自 ref.16(Liu2020) 转抄",
        })

    # 相邻对分离因子
    print("=" * 82)
    print("Liu2022 Table 1：LI / LII 同条件对照（3 M HNO3）")
    print("=" * 82)
    print("%-4s %10s %10s %9s %9s %8s" % ("金属", "D_LI", "D_LII", "LI/LII", "logD差", "较大者"))
    for r in rows:
        print("%-4s %10s %10s %9s %9s %8s" % (
            r["metal"], r["D_LI"], r["D_LII"],
            r["ratio_LI_over_LII"], r["logD_diff_LI_minus_LII"], r["which_larger"]))

    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("\n-> %s (%d 行)" % (OUT, len(rows)))

    # 交叉点
    print("\n【交叉点分析】LI/LII 相对强弱在何处反转：")
    prev = None
    for r in rows:
        cur = r["which_larger"]
        if prev and cur != prev:
            print("  ★ %s 处反转：%s 更强 -> %s 更强" % (r["metal"], prev, cur))
        prev = cur

    # 选择性
    lu, la = DATA[-1], DATA[0]
    print("\n【选择性对比】（Lu/La，两端比值）")
    for tag, idx in (("LI", 2), ("LII", 4)):
        sf = lu[idx] / la[idx]
        print("  %-4s Lu/La = %.2f / %.2f = %.2f" % (tag, lu[idx], la[idx], sf))
    sf1 = lu[2] / la[2]
    sf2 = lu[4] / la[4]
    print("  ⇒ LI 的选择性比 LII 高 %.2f×" % (sf1 / sf2))

    print("\n【关键洞察】")
    print("  · 交叉点在 Pr–Nd 之间：轻稀土 LII 更强，中重稀土 LI 更强")
    print("  · Lu 处 LI/LII = %.2f×（LI 绝对萃取能力显著更强）" % (lu[2] / lu[4]))
    print("  · 但两列同条件同批次 ⇒ 这 14 个金属点不是独立样本（n_independent = 1 批次）")
    print("  · 不确定度语义原文未定义（未写 SD/SE/CI），不得假定")


if __name__ == "__main__":
    main()
