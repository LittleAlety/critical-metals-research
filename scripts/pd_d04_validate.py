#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_d04_validate.py — 验证 Fig2 的 4 个浓度点是否真的落在数据点列上
================================================================
CALIBER_CARD
  C  Context      : D01 因 XS 常量与真实数据点列不对齐而失效（DEC-907）。
                    D04 的 Fig2 用的是"逐列扫描 + 单调性归属"，看似不依赖 XS，
                    但所用 x 像素（150/207/265/322/436/551/665/780）也是人工假设的。
                    必须用同一套竖直厚度法验证：这些 x 处是否真有标记（≥6 px）
                    而非仅拟合线（≤3 px）。
  A  Assumption   : Fig2 的标记为实心符号，竖直厚度 6-14 px；拟合线 1-3 px。
  L  Limitation   : Fig2 高酸度区曲线密集，厚度法可能把多条曲线融合判为一个厚块。
  I  Input        : LIU2020_obj095_969x815.png
  B  Bounds       : 只读；输出到 PLAN_D/analysis/D04_acid_scan/
  E  Expectation  : 8 个浓度点的厚度检验 + 3 M 处的 Table 1 交叉验证复算
  R  Reproduce    : python scripts/pd_d04_validate.py
"""
import os
import csv
import numpy as np
from PIL import Image

IMG = "PLAN_D/raw/figure_crops/_extracted/LIU2020_obj095_969x815.png"
T1 = "PLAN_D/normalized/li_lii_table1.csv"
OUT = "PLAN_D/analysis/D04_acid_scan"
DARK = 128
FRAME = (91, 2, 962, 701)
EXCLUDE = [(700, 380, 962, 701)]

COLS = [(150, 0.5), (207, 1.0), (265, 1.5), (322, 2.0),
        (436, 3.0), (551, 4.0), (665, 5.0), (780, 6.0)]
ORDER = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]


def thick_profile(sub, minlen=6):
    W = sub.shape[1]
    t = np.zeros(W)
    for x in range(W):
        total = 0
        run = 0
        for v in sub[:, x]:
            if v:
                run += 1
            else:
                if run >= minlen:
                    total += run
                run = 0
        if run >= minlen:
            total += run
        t[x] = total
    return t


def main():
    os.makedirs(OUT, exist_ok=True)
    g = np.asarray(Image.open(IMG).convert("L"), dtype=np.uint8)
    m = g < DARK
    fx0, fy0, fx1, fy1 = FRAME
    sub = m[fy0 + 4:fy1 - 4, fx0 + 4:fx1 - 4].copy()
    for (ex0, ey0, ex1, ey1) in EXCLUDE:
        sub[max(0, ey0 - fy0 - 4):max(0, ey1 - fy0 - 4),
            max(0, ex0 - fx0 - 4):max(0, ex1 - fx0 - 4)] = False

    thick = thick_profile(sub, 6)
    print("=" * 78)
    print("Fig2 浓度点列验证：这些 x 处真的有标记吗？")
    print("=" * 78)
    print("判据：竖直厚度和 >=20 视为有标记（14 条曲线的标记叠加）；")
    print("      <10 视为只有拟合线（1-3 px 厚，14 条线叠加约 14-42，需结合峰数判断）")

    # 先找真实列
    idx = np.where(thick >= 10)[0]
    groups = []
    if len(idx):
        groups = [[idx[0]]]
        for v in idx[1:]:
            if v - groups[-1][-1] <= 8:
                groups[-1].append(v)
            else:
                groups.append([v])
    real = []
    for gp in groups:
        seg = thick[gp[0]:gp[-1] + 1]
        real.append((fx0 + 4 + gp[0] + int(np.argmax(seg)), float(seg.max())))
    real.sort()
    print("\n真实列（厚度峰值）：")
    for xc, s in real:
        print("  px=%4d  峰值=%5.1f" % (xc, s))

    def th(px):
        i = int(px) - (fx0 + 4)
        return thick[max(0, i - 2):i + 3].max() if 0 <= i < len(thick) else -1

    print("\n" + "-" * 78)
    print("D04 用的 8 个浓度点 vs 真实列")
    print("-" * 78)
    rows = []
    for px, hno3 in COLS:
        s = th(px)
        if real:
            nearest = min(real, key=lambda r: abs(r[0] - px))
            near_x, dist = nearest[0], abs(nearest[0] - px)
        else:
            near_x, dist = None, 9999
        ok = dist <= 8
        print("  HNO3=%.1fM  px=%3d  厚度=%5.1f  最近真实列=%s  偏差=%5.1f  %s"
              % (hno3, px, s, near_x if near_x else "-", dist,
                 "对齐" if ok else "**不对齐**"))
        rows.append(dict(hno3="%.1f" % hno3, px=px, thickness="%.1f" % s,
                         nearest_real=near_x if near_x else "",
                         dist_px="%.1f" % dist, aligned="YES" if ok else "NO"))

    fp = os.path.join(OUT, "fig2_column_alignment.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    n_ok = sum(1 for r in rows if r["aligned"] == "YES")
    print("\n⇒ %d/8 个浓度点与真实列对齐" % n_ok)
    print("-> %s" % fp)

    # 复算 3M 的 Table 1 交叉验证
    print("\n" + "=" * 78)
    print("复算：3 M 处 vs Table 1 的 LI 列")
    print("=" * 78)
    t1 = {}
    with open(T1, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            t1[r["metal"]] = float(r["logD_LI"])
    exist = os.path.join(OUT, "fig2_acid_scan_full.csv")
    if os.path.exists(exist):
        got = {}
        with open(exist, encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if r["HNO3"] == "3.00" and r["metal"] != "ALL":
                    got[r["metal"]] = float(r["logD"])
        print("  %-4s %10s %10s %9s" % ("金属", "D04", "Table1", "Δ"))
        diffs = []
        for mm in ORDER:
            if mm in got:
                d = got[mm] - t1[mm]
                diffs.append(abs(d))
                print("  %-4s %10.4f %10.4f %+9.4f" % (mm, got[mm], t1[mm], d))
        if diffs:
            print("\n  |Δ|<0.10 的 %d/%d；中位 %.4f；最大 %.4f"
                  % (sum(1 for v in diffs if v < 0.10), len(diffs),
                     sorted(diffs)[len(diffs) // 2], max(diffs)))


if __name__ == "__main__":
    main()
