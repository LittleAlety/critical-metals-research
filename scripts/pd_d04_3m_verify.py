#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_d04_3m_verify.py — 严格验证 Fig2 的 3 M 数据点是否有效
=====================================================
CALIBER_CARD
  C  Context      : D04 声称「Fig2 在 3 M 处与 Table 1 吻合 13/14」，并称这是唯一
                    经交叉验证的数字化结果。但 XS 类缺陷暴露后（DEC-907/910），
                    Fig2 的 8 个浓度点中只有 2/8 对齐真实列。必须严格确认
                    3 M 这一点是否真的落在标记上，还是也读到了拟合线。
  A  Assumption   : 标记+误差棒竖直厚度 >=6 px；拟合线 <=3 px。
                    若 3 M 处厚度远大于其余点，说明该处确有 14 个标记堆叠。
  L  Limitation   : Fig2 无印制方程，故无法用"复现方程"验证；只能靠
                    (a) 厚度证据、(b) 与 Table 1 的吻合度、(c) 单调性 三重交叉。
  I  Input        : LIU2020_obj095_969x815.png + fig2_acid_scan_full.csv + li_lii_table1.csv
  B  Bounds       : 只读；输出到 PLAN_D/analysis/D04_acid_scan/
  E  Expectation  : 3 M 的有效性判定 + 三重证据
  R  Reproduce    : python scripts/pd_d04_3m_verify.py
"""
import os
import csv
import numpy as np
from PIL import Image

IMG = "PLAN_D/raw/figure_crops/_extracted/LIU2020_obj095_969x815.png"
T1 = "PLAN_D/normalized/li_lii_table1.csv"
SCAN = "PLAN_D/analysis/D04_acid_scan/fig2_acid_scan_full.csv"
OUT = "PLAN_D/analysis/D04_acid_scan"
DARK = 128
FRAME = (91, 2, 962, 701)
ORDER = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]
Y_PX_LOG0, PX_PER_DEC = 442.0, 129.0


def main():
    g = np.asarray(Image.open(IMG).convert("L"), dtype=np.uint8)
    m = g < DARK
    fx0, fy0, fx1, fy1 = FRAME

    print("=" * 80)
    print("验证 Fig2 的 3 M（px=436）是否真的落在数据标记上")
    print("=" * 80)

    # 证据 1：厚度对比
    print("\n【证据 1】各浓度点的竖直厚度（标记+误差棒 >=6 px）")
    print("  %-8s %6s %10s %s" % ("HNO3", "px", "厚度和", "判读"))
    for px, hno3 in [(150, 0.5), (207, 1.0), (265, 1.5), (322, 2.0),
                     (436, 3.0), (551, 4.0), (665, 5.0), (780, 6.0)]:
        # 该列 ±2 的厚度
        total = 0
        for x in range(max(0, px - 2), min(m.shape[1], px + 3)):
            run = 0
            for y in range(fy0 + 4, fy1 - 4):
                if m[y, x]:
                    run += 1
                else:
                    if run >= 6:
                        total += run
                    run = 0
            if run >= 6:
                total += run
        verdict = "★高（有标记）" if total > 200 else ("中" if total > 50 else "低（疑仅线）")
        print("  %-8.1f %6d %10d %s" % (hno3, px, total, verdict))

    # 证据 2：与 Table 1 的吻合
    print("\n【证据 2】3 M 处与 Table 1 的 LI 列逐金属对比")
    t1 = {}
    with open(T1, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            t1[r["metal"]] = float(r["logD_LI"])

    got = {}
    if os.path.exists(SCAN):
        with open(SCAN, encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if r["HNO3"] == "3.00" and r["metal"] != "ALL":
                    got[r["metal"]] = float(r["logD"])

    print("  %-4s %10s %10s %9s %8s" % ("金属", "D04", "Table1", "Δ", "判定"))
    diffs = []
    for mm in ORDER:
        if mm not in got:
            print("  %-4s %10s %10.4f %9s %8s" % (mm, "—", t1[mm], "—", "缺"))
            continue
        d = got[mm] - t1[mm]
        diffs.append(abs(d))
        v = "OK" if abs(d) < 0.10 else ("边界" if abs(d) < 0.20 else "★偏离")
        print("  %-4s %10.4f %10.4f %+9.4f %8s" % (mm, got[mm], t1[mm], d, v))
    if diffs:
        print("\n  |Δ|<0.10: %d/%d；中位 %.4f；最大 %.4f"
              % (sum(1 for v in diffs if v < 0.10), len(diffs),
                 sorted(diffs)[len(diffs) // 2], max(diffs)))

    # 证据 3：单调性
    print("\n【证据 3】镧系单调性（同一 HNO3 下 D 应严格递增 La->Lu）")
    if got:
        seq = [got.get(mm) for mm in ORDER]
        viol = []
        for i in range(len(ORDER) - 1):
            if seq[i] is not None and seq[i + 1] is not None and seq[i] >= seq[i + 1]:
                viol.append((ORDER[i], ORDER[i + 1]))
        print("  违反数: %d  %s" % (len(viol), viol if viol else "（零反转）"))

    print("\n" + "=" * 80)
    print("综合判定")
    print("=" * 80)
    print("三重证据必须同时成立才算「3 M 有效」：")
    print("  ①厚度显著高于其他点（说明该列有 14 个标记堆叠，而非仅拟合线）")
    print("  ②与 Table 1 的 LI 列吻合（说明 y 标定与归属正确）")
    print("  ③单调性零反转（说明 14 个峰被正确归属到 14 个金属）")
    print()
    print("★ 若三条都成立，则 3 M 是**真正独立的测量**（因为它与 Table 1 是")
    print("  同一批数据的两种发表形式，属内部一致性检验，而非循环测量）。")
    print("★ 若任一不成立，则 D04 无任何可用数据，须整体撤回。")


if __name__ == "__main__":
    main()
