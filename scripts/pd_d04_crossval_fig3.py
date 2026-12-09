#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_d04_crossval_fig3.py — Liu2022 Fig3 在 3 M 处的双轴交叉验证
============================================================
CALIBER_CARD
  C  Context      : Liu2022 Fig3 无印制方程，且是双 y 轴（左 0-14 / 右 0-500），
                    归属与轴选择都需客观判据。Liu2022 Table 1 的 LII 列给出同一
                    条件下（3 M HNO3 / 0.024 M）的 14 个 D 值 ⇒ 可作为 Fig3 在
                    3 M 处的独立验证基准，同时验证「哪个金属用哪条轴」。
  A  Assumption   : Fig3 的 3 M 处标记与 Table 1 的 LII 值对应；左轴给 La-Gd（低 D），
                    右轴给 Tb-Lu（高 D）。y 轴为线性（非对数）。
  L  Limitation   : 仅 3 M 一个点；若某金属在两轴下的读数都接近真值则无法判别轴归属。
                    低 D 组（La-Ce）在左轴上像素分辨率有限（14 单位对应 386 px）。
  I  Input        : _extracted/LIU2022_obj010_916x436.png + li_lii_table1.csv
  B  Bounds       : 只读；输出到 PLAN_D/analysis/D04_acid_scan/
  E  Expectation  : 14 个金属的双轴读数 vs Table 1 LII 值，判定各用哪条轴。
  R  Reproduce    : python scripts/pd_d04_crossval_fig3.py
"""
import os
import csv
import numpy as np
from PIL import Image

IMG = "PLAN_D/raw/figure_crops/_extracted/LIU2022_obj010_916x436.png"
T1 = "PLAN_D/normalized/li_lii_table1.csv"
OUT = "PLAN_D/analysis/D04_acid_scan"
DARK = 128

# 面板与标定（Lead 实测）
PANELS = {
    "left": {"frame": (37, 4, 475, 390),
             "xcal": (37.0, 0.0, 442.0, 6.0),
             "y_left": (390.0, 0.0, 4.0, 14.0),
             "y_right": (390.0, 0.0, 4.0, 500.0)},
    "right": {"frame": (475, 4, 910, 390),
              "xcal": (476.0, 0.0, 881.0, 6.0),
              "y_left": (390.0, 0.0, 4.0, 14.0),
              "y_right": (390.0, 0.0, 4.0, 500.0)},
}
ORDER = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]


def px2v(p, cal):
    p0, v0, p1, v1 = cal
    return v0 + (p - p0) / (p1 - p0) * (v1 - v0)


def m2px(hno3, xcal):
    p0, v0, p1, v1 = xcal
    return p0 + (hno3 - v0) / (v1 - v0) * (p1 - p0)


def peaks_in_column(mask, px, y0, y1, half=2, thr=2, min_sep=5):
    col = mask[y0:y1, int(px) - half:int(px) + half + 1].sum(1)
    idx = np.where(col >= thr)[0]
    if len(idx) == 0:
        return []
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
    return merged


def load_t1():
    d = {}
    with open(T1, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            d[r["metal"]] = float(r["D_LII"])
    return d


def main():
    os.makedirs(OUT, exist_ok=True)
    t1 = load_t1()
    mask = np.asarray(Image.open(IMG).convert("L"), dtype=np.uint8) < DARK

    print("=" * 88)
    print("Liu2022 Fig3 在 3 M 处的双轴交叉验证")
    print("=" * 88)
    print("  基准：Table 1 的 LII 列（条件相同：3 M HNO3 / 0.024 M / 40:60 辛醇煤油 / 3 mM）")
    print("  预期：La–Gd 用左轴 0–14；Tb–Lu 用右轴 0–500")
    print("\n  Table 1 的 LII 值：")
    for m in ORDER:
        print("    %-4s D=%9.2f" % (m, t1[m]))

    for pname, cfg in PANELS.items():
        fx0, fy0, fx1, fy1 = cfg["frame"]
        px = m2px(3.0, cfg["xcal"])
        print("\n" + "-" * 88)
        print("面板 %s   HNO3=3 M -> px=%.0f" % (pname, px))
        peaks = peaks_in_column(mask, px, fy0 + 3, fy1 - 3)
        print("  检出标记 %d 个" % len(peaks))
        if not peaks:
            continue
        print("\n  %-6s %8s %12s %12s %12s" % ("py", "左轴值", "右轴值", "左轴偏差", "右轴偏差"))
        rows = []
        for py in sorted(peaks):
            vl = px2v(py, cfg["y_left"])
            vr = px2v(py, cfg["y_right"])
            # 找最接近的 Table1 金属（在两条轴下分别比）
            best_l = min(ORDER, key=lambda m: abs(vl - t1[m]))
            best_r = min(ORDER, key=lambda m: abs(vr - t1[m]))
            dl = abs(vl - t1[best_l])
            dr = abs(vr - t1[best_r])
            print("  %6d %12.2f %12.1f   %-4s(%.2f) %-4s(%.1f)"
                  % (py, vl, vr, best_l, dl, best_r, dr))
            rows.append(dict(panel=pname, py=py,
                             value_left="%.3f" % vl, value_right="%.2f" % vr,
                             nearest_left=best_l, dev_left="%.3f" % dl,
                             nearest_right=best_r, dev_right="%.2f" % dr,
                             axis_preferred="left" if dl <= dr else "right"))

        if rows:
            fp = os.path.join(OUT, "crossval_3M_Fig3_%s.csv" % pname)
            with open(fp, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
                w.writeheader()
                w.writerows(rows)
            print("  -> %s" % fp)

    print("\n" + "=" * 88)
    print("判读说明")
    print("=" * 88)
    print("  · 左轴 0–14 分辨率：386 px / 14 单位 = 27.6 px per unit")
    print("  · 右轴 0–500 分辨率：386 px / 500 单位 = 0.77 px per unit")
    print("  ⇒ **右轴的分辨率比左轴低 36 倍**：若把低 D 组（La–Gd）误用右轴，")
    print("    所有值会被压缩到 0–14 内，几乎无法区分（误差可达数十单位）")
    print("  ⇒ 反之若把高 D 组误用左轴，值会超出 14 的轴范围而被截断")
    print("  ⇒ **因此「轴选择」可以通过「值是否落在合理区间」来客观判定**")


if __name__ == "__main__":
    main()
