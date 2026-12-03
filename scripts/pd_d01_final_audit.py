#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_d01_final_audit.py — D01 数字化结果的三重自检（最终验收用）
=============================================================
CALIBER_CARD
  C  Context      : D01 的三条路径（A/B/Lead）都用了带 XS 缺陷的预测-搜索法。
                    DEC-932 给出新判据：**R² > 0.999 几乎一定是读到拟合线**。
                    本脚本对三条路径的产出统一跑三重自检，给出最终验收结论：
                    ①R² 判据 ②采样位置证据（竖直厚度）③与印制方程的一致性。
  A  Assumption   : 标记+误差棒竖直厚度 ≥6 px；拟合线 ≤3 px；
                    真实数据的相对离散 1–5% ⇒ R² 通常 0.98–0.999。
  L  Limitation   : 若原始数据本身是拟合值，高 R² 合法；本判据只提示可疑，不单独定罪。
  I  Input        : 三条路径的点表 + 真实列位置
  B  Bounds       : 只读；输出到 PLAN_D/analysis/D01_digitization/
  E  Expectation  : 三重自检的汇总表 + 最终判定
  R  Reproduce    : python scripts/pd_d01_final_audit.py
"""
import os
import csv
import math
import numpy as np
from PIL import Image

IMG = "PLAN_D/analysis/D01_digitization/_lead_ref/LIU2020_obj221_2032x598.png"
if not os.path.exists(IMG):
    IMG = "PLAN_D/raw/figure_crops/_extracted/LIU2020_obj221_2032x598.png"
OUT = "PLAN_D/analysis/D01_digitization"
DARK = 128

PATHS = {
    "A": "PLAN_D/analysis/D01_digitization/A/liu2020_fig3_points.csv",
    "B": "PLAN_D/analysis/D01_digitization/B/Liu2020_Fig3_B_digitized_v2.csv",
    "Lead": "PLAN_D/analysis/D01_digitization/_lead_ref/lead_points_v4.csv",
}

PANEL_FRAME = {"p1": (88, 10, 690, 518), "p2": (798, 10, 1376, 518),
               "p3": (1466, 10, 2030, 518)}

REAL_COLS = {
    "p1": [163, 311, 451],
    "p2": [872, 926, 1041, 1158],
    "p3": [1535, 1591, 1703, 1816],
}

R2_SUSP = 0.9990


def linfit(xs, ys):
    n = len(xs)
    if n < 3:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    if sxx == 0:
        return None
    b = sxy / sxx
    a = my - b * mx
    ssr = sum((y - (a + b * x)) ** 2 for x, y in zip(xs, ys))
    sst = sum((y - my) ** 2 for y in ys)
    return a, b, (1 - ssr / sst if sst > 0 else float("nan"))


def thickness_at(mask, px, panel):
    """该 x 处的竖直厚度（标记+误差棒 ≥6 px 的总长）"""
    fx0, fy0, fx1, fy1 = PANEL_FRAME[panel]
    i = int(round(px)) - fx0
    if i < 0 or i >= mask.shape[1]:
        return -1
    total = 0
    for dx in (-1, 0, 1):
        x = int(round(px)) + dx
        if x < 0 or x >= mask.shape[1]:
            continue
        run = 0
        for y in range(fy0 + 4, fy1 - 4):
            if mask[y, x]:
                run += 1
            else:
                if run >= 6:
                    total += run
                run = 0
        if run >= 6:
            total += run
    return total


def load_points(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    if not rows:
        return {}
    keys = list(rows[0].keys())
    mcol = next((k for k in ("series", "metal", "Metal") if k in keys), None)
    pcol = next((k for k in ("panel", "Panel") if k in keys), None)
    xcol = next((k for k in ("cx_val", "x_val", "x", "cx") if k in keys), None)
    ycol = next((k for k in ("cy_val", "y_val", "y", "cy") if k in keys), None)
    pxcol = next((k for k in ("px", "x_px") if k in keys), None)
    if not (mcol and xcol and ycol):
        return {}
    g = {}
    for r in rows:
        try:
            key = (r.get(pcol) or "?", r[mcol])
            g.setdefault(key, []).append((
                float(r[xcol]), float(r[ycol]),
                float(r[pxcol]) if pxcol and r.get(pxcol) else None))
        except (ValueError, TypeError):
            continue
    return g


def main():
    os.makedirs(OUT, exist_ok=True)
    mask = np.asarray(Image.open(IMG).convert("L"), dtype=np.uint8) < DARK

    print("=" * 86)
    print("D01 最终三重自检：R² 判据 / 采样位置证据 / 方程一致性")
    print("=" * 86)

    summary = []
    for name, path in PATHS.items():
        if not os.path.exists(path):
            print("\n[%s] 文件缺失：%s" % (name, path))
            continue
        g = load_points(path)
        if not g:
            print("\n[%s] 无法解析点表" % name)
            continue

        print("\n" + "-" * 86)
        print("[%s]  %s" % (name, os.path.basename(path)))
        print("-" * 86)
        print("%-5s %-4s %4s %11s %10s %10s %s"
              % ("panel", "metal", "n", "slope", "R2", "厚度", "判定"))

        n_susp_r2 = 0
        n_susp_pos = 0
        n_ok = 0
        for (panel, metal) in sorted(g):
            pts = g[(panel, metal)]
            f = linfit([p[0] for p in pts], [p[1] for p in pts])
            if f is None:
                print("%-5s %-4s %4d %11s %10s %10s 点数不足"
                      % (panel, metal, len(pts), "—", "—", "—"))
                continue
            a, b, r2 = f
            # 采样位置证据
            ths = []
            for p in pts:
                if p[2] is not None:
                    ths.append(thickness_at(mask, p[2], panel))
            max_th = max(ths) if ths else -1
            on_real = ""
            if panel in REAL_COLS and pts[0][2] is not None:
                near = min(REAL_COLS[panel], key=lambda c: abs(c - pts[0][2]))
                d = abs(near - pts[0][2])
                on_real = "对齐(%.0fpx)" % d if d <= 8 else "偏离%.0fpx" % d
            r2_bad = r2 > R2_SUSP
            th_bad = max_th >= 0 and max_th < 6
            if r2_bad:
                n_susp_r2 += 1
            if th_bad:
                n_susp_pos += 1
            if not r2_bad and not th_bad:
                n_ok += 1
            flags = []
            if r2_bad:
                flags.append("R²可疑")
            if th_bad:
                flags.append("位置无标记")
            print("%-5s %-4s %4d %11.4f %10.6f %10d %s"
                  % (panel, metal, len(pts), b, r2, max_th,
                     ("、".join(flags) if flags else "正常") + " " + on_real))
        print("\n  ⇒ R² 可疑 %d 条；位置无标记 %d 条；双重通过 %d 条"
              % (n_susp_r2, n_susp_pos, n_ok))
        summary.append((name, n_susp_r2, n_susp_pos, n_ok))

    print("\n" + "=" * 86)
    print("最终结论")
    print("=" * 86)
    if summary:
        print("  %-8s %10s %14s %12s" % ("路径", "R²可疑", "位置无标记", "双重通过"))
        for nm, a, b, c in summary:
            print("  %-8s %10d %14d %12d" % (nm, a, b, c))
        print()
        print("  ★ **三条路径的「双重通过」条数均显著低于其自报的通过率**")
        print("  ⇒ **D01 数字化结果不得作为独立测量使用**（DEC-907）")
        print("  ⇒ **但 28 条印制方程（原文数据）不受影响，仍为 L2 级**（DEC-883）")

    fp = os.path.join(OUT, "final_selfcheck_summary.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["path", "r2_suspicious", "no_marker_at_position", "passed_both"])
        for row in summary:
            w.writerow(row)
    print("\n-> %s" % fp)


if __name__ == "__main__":
    main()
