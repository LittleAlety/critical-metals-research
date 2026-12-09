#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_d04_fig3_full.py — Liu2022 Fig3 数字化（双 y 轴，仅 LII）
==========================================================
CALIBER_CARD
  C  Context      : Liu2022 Fig3 是唯一的 LII 酸度扫描数据源。无印制方程，
                    且为双 y 轴（左 0-14 给 La-Gd，右 0-500 给 Tb-Lu）。
                    验证基准 = Table 1 的 LII 列（同为 3 M HNO3 / 0.024 M）。
  A  Assumption   : 数据点位于整数酸度处（0.5, 1, 2, 3, 4, 6 M），曲线为直线连接；
                    ⇒ 必须在数据点列上取峰，不能任意 x 扫描（否则落在线段上）。
                    y 轴为线性；左轴 0-14（386 px）、右轴 0-500（386 px）。
  L  Limitation   : 左轴分辨率 27.6 px/单位、右轴 0.77 px/单位（差 36 倍）；
                    低 D 组（La/Ce）在左轴上仅占几个像素，精度差。
                    标记与连线同色，粘连处可能多检/漏检。
  I  Input        : _extracted/LIU2022_obj010_916x436.png + li_lii_table1.csv
  B  Bounds       : 只读；输出到 PLAN_D/analysis/D04_acid_scan/
  E  Expectation  : 7 金属/面板 x 6 浓度点的 (HNO3, D) 表 + 双轴声明 + 3M 验证。
  R  Reproduce    : python scripts/pd_d04_fig3_full.py
"""
import os
import csv
import numpy as np
from PIL import Image

IMG = "PLAN_D/raw/figure_crops/_extracted/LIU2022_obj010_916x436.png"
T1 = "PLAN_D/normalized/li_lii_table1.csv"
OUT = "PLAN_D/analysis/D04_acid_scan"
DARK = 128

PANELS = {
    "left": {"frame": (37, 4, 475, 390),
             "xcal": (37.0, 0.0, 442.0, 6.0),
             "y_left": (390.0, 0.0, 4.0, 14.0),
             "y_right": (390.0, 0.0, 4.0, 500.0),
             "metals_left": ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd"],
             "metals_right": []},
    "right": {"frame": (475, 4, 910, 390),
              "xcal": (476.0, 0.0, 881.0, 6.0),
              "y_left": (390.0, 0.0, 4.0, 14.0),
              "y_right": (390.0, 0.0, 4.0, 500.0),
              "metals_left": [],
              "metals_right": ["Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]},
}

# ★ 数据点在整数酸度处（从图目视确认）
CONCS = [0.5, 1.0, 2.0, 3.0, 4.0, 6.0]


def px2v(p, cal):
    p0, v0, p1, v1 = cal
    return v0 + (p - p0) / (p1 - p0) * (v1 - v0)


def v2px(v, cal):
    p0, v0, p1, v1 = cal
    return p0 + (v - v0) / (v1 - v0) * (p1 - p0)


def peaks_in_column(mask, px, y0, y1, half=2, thr=2, min_sep=5):
    col = mask[y0:y1, int(px) - half:int(px) + half + 1].sum(1)
    idx = np.where(col >= thr)[0]
    if len(idx) == 0:
        return [], col
    groups = [[idx[0]]]
    for v in idx[1:]:
        if v - groups[-1][-1] <= 2:
            groups[-1].append(v)
        else:
            groups.append([v])
    peaks = [y0 + g[0] + int(np.argmax(col[g[0]:g[-1] + 1])) for g in groups]
    merged = []
    for p in peaks:
        if merged and p - merged[-1] < min_sep:
            if col[p - y0] > col[merged[-1] - y0]:
                merged[-1] = p
            continue
        merged.append(p)
    return merged, col


def load_t1():
    d = {}
    with open(T1, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            d[r["metal"]] = float(r["D_LII"])
    return d


def main():
    os.makedirs(OUT, exist_ok=True)
    mask = np.asarray(Image.open(IMG).convert("L"), dtype=np.uint8) < DARK
    t1 = load_t1()

    print("=" * 90)
    print("Liu2022 Fig3 数字化（LII，双 y 轴）")
    print("=" * 90)
    print("  ★ 数据点在整数酸度处：%s" % CONCS)
    print("  ★ 双轴：La-Gd 用左轴 0-14；Tb-Lu 用右轴 0-500")
    print("  ★ 验证基准：3 M 处 vs Table 1 的 LII 列")

    rows = []
    verify = []

    for pname, cfg in PANELS.items():
        fx0, fy0, fx1, fy1 = cfg["frame"]
        nm = len(cfg["metals_left"]) or len(cfg["metals_right"])
        use_right = bool(cfg["metals_right"])
        ycal = cfg["y_right"] if use_right else cfg["y_left"]
        metals = cfg["metals_right"] or cfg["metals_left"]
        print("\n" + "-" * 90)
        print("面板 %s  金属 %d 个（%s轴）  %s"
              % (pname, nm, "右" if use_right else "左", ",".join(metals)))

        for hno3 in CONCS:
            px = v2px(hno3, cfg["xcal"])
            if not (fx0 + 3 <= px <= fx1 - 3):
                continue
            best = None
            for half in (2, 3, 4):
                for thr in (2, 3):
                    pk, _ = peaks_in_column(mask, px, fy0 + 3, fy1 - 3, half=half, thr=thr)
                    if len(pk) < nm:
                        continue
                    score = (len(pk) - nm, half)
                    if best is None or score < best[0]:
                        best = (score, half, thr, pk)
            if best is None:
                print("  HNO3=%.1f M (px=%.0f): 峰数不足 %d，跳过" % (hno3, px, nm))
                continue
            _, half, thr, pk = best
            use = pk[:nm] if len(pk) >= nm else pk
            print("  HNO3=%.1f M (px=%.0f)  峰数=%d 采用前%d  %s"
                  % (hno3, px, len(pk), len(use), use))
            for m, py in zip(metals[::-1], use):     # 顶部=重
                v = px2v(py, ycal)
                rows.append(dict(fig="Liu2022_Fig3", panel=pname, metal=m,
                                 HNO3="%.1f" % hno3, D="%.4f" % v,
                                 axis="right" if use_right else "left",
                                 px=px, py=py,
                                 note="双轴：%s" % ("右轴 0-500" if use_right else "左轴 0-14")))
                if abs(hno3 - 3.0) < 0.01:
                    verify.append((m, v, t1[m], v - t1[m]))

    if rows:
        fp = os.path.join(OUT, "fig3_acid_scan.csv")
        with open(fp, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print("\n共 %d 行 -> %s" % (len(rows), fp))

    if verify:
        print("\n" + "=" * 90)
        print("3 M 处交叉验证（vs Table 1 的 LII 列）")
        print("=" * 90)
        print("  %-4s %12s %12s %10s %8s" % ("金属", "Fig3 读数", "Table 1", "Δ", "判定"))
        diffs = []
        for m, v, ref, d in verify:
            rel = abs(d) / ref if ref else 9e9
            ok = "OK" if rel < 0.30 else ("接近" if rel < 0.60 else "★偏离")
            diffs.append(rel)
            print("  %-4s %12.2f %12.2f %+10.2f %8s" % (m, v, ref, d, ok))
        if diffs:
            print("\n  ★ 相对偏差中位 %.1f%%，<30%% 的有 %d/%d"
                  % (100 * sorted(diffs)[len(diffs) // 2],
                     sum(1 for r in diffs if r < 0.30), len(diffs)))


if __name__ == "__main__":
    main()
