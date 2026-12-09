#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_fig3_v2.py — Fig3 重做 v2：排除图例后，用真实列 + 单调性归属
=============================================================
CALIBER_CARD
  C  Context      : v1 用竖直厚度法测真实列，但未排除图例区，导致 px=100 处读到
                    图例文字（13.4-9.1 明显错误，0.93 M 时 La 的 D 应约 0.5）。
                    本版先精确排除图例与轴标签，再测真实列。
  A  Assumption   : Fig3 左面板图例在 x[40..165] y[10..185]；右面板在 x[478..600] y[10..185]。
                    排除后曲线区才可测。y 轴线性；双轴 0-14 / 0-500。
  L  Limitation   : 排除图例会连带删掉该区域内的数据点（若曲线经过图例下方）。
                    Fig3 曲线在多数位置挤成一片，仍会有大量「不可分离」。
  I  Input        : LIU2022_obj010_916x436.png + li_lii_table1.csv
  B  Bounds       : 只读；输出到 PLAN_D/analysis/D04_acid_scan/
  E  Expectation  : 排除图例后的真实列 + 峰数 + 3M 验证
  R  Reproduce    : python scripts/pd_fig3_v2.py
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
             "legend": (40, 8, 170, 190),
             "y": (390.0, 0.0, 4.0, 14.0),
             "xcal": (37.0, 0.0, 442.0, 6.0),
             "metals": ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd"]},
    "right": {"frame": (475, 4, 910, 390),
              "legend": (478, 8, 610, 190),
              "y": (390.0, 0.0, 4.0, 500.0),
              "xcal": (476.0, 0.0, 881.0, 6.0),
              "metals": ["Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]},
}


def px2v(p, cal):
    p0, v0, p1, v1 = cal
    return v0 + (p - p0) / (p1 - p0) * (v1 - v0)


def thick_profile(sub, minlen=5):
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


def peaks(mask, px, y0, y1, half=2, thr=2, min_sep=5):
    col = mask[y0:y1, int(px) - half:int(px) + half + 1].sum(1)
    idx = np.where(col >= thr)[0]
    if len(idx) == 0:
        return []
    groups = [[idx[0]]]
    for v in idx[1:]:
        if v - groups[-1][-1] <= 1:
            groups[-1].append(v)
        else:
            groups.append([v])
    pk = [y0 + g[0] + int(np.argmax(col[g[0]:g[-1] + 1])) for g in groups]
    out = []
    for p in pk:
        if out and p - out[-1] < min_sep:
            if col[p - y0] > col[out[-1] - y0]:
                out[-1] = p
            continue
        out.append(p)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    g = np.asarray(Image.open(IMG).convert("L"), dtype=np.uint8)
    m = g < DARK
    t1 = {}
    with open(T1, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            t1[r["metal"]] = float(r["D_LII"])

    print("=" * 80)
    print("Fig3 v2：排除图例后重测真实列")
    print("=" * 80)

    allrows = []
    for pname, cfg in PANELS.items():
        fx0, fy0, fx1, fy1 = cfg["frame"]
        lx0, ly0, lx1, ly1 = cfg["legend"]
        nm = len(cfg["metals"])

        sub = m[fy0 + 3:fy1 - 3, fx0 + 3:fx1 - 3].copy()
        # 排除图例
        sub[max(0, ly0 - fy0 - 3):max(0, ly1 - fy0 - 3),
            max(0, lx0 - fx0 - 3):max(0, lx1 - fx0 - 3)] = False

        thick = thick_profile(sub, 5)
        idx = np.where(thick >= 8)[0]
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
            if seg.max() < 8:
                continue
            real.append(fx0 + 3 + gp[0] + int(np.argmax(seg)))
        real.sort()

        print("\n" + "-" * 80)
        print("面板 %s（%d 金属）  排除图例后真实列：%s" % (pname, nm, real))
        for px in real:
            hno3 = px2v(px, cfg["xcal"])
            pk = peaks(m, px, fy0 + 3, fy1 - 3)
            ok = len(pk) >= nm
            print("  px=%3d (%.2f M)  峰数=%d/%d  %s"
                  % (px, hno3, len(pk), nm, "" if ok else "⇒ 不可分离"))
            if not ok:
                continue
            use = sorted(pk)[:nm]
            vals = [px2v(p, cfg["y"]) for p in use]
            print("        值：%s" % " ".join("%.1f" % v for v in vals))
            for mname, v in zip(cfg["metals"][::-1], vals):
                allrows.append(dict(fig="Liu2022_Fig3", panel=pname, metal=mname,
                                    HNO3="%.2f" % hno3, D="%.4f" % v,
                                    axis="right" if pname == "right" else "left",
                                    px=px, note="排除图例后真实列采样"))

    if allrows:
        fp = os.path.join(OUT, "fig3_v2.csv")
        with open(fp, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(allrows[0].keys()))
            w.writeheader()
            w.writerows(allrows)
        print("\n共 %d 行 -> %s" % (len(allrows), fp))

        print("\n" + "=" * 80)
        print("与 Table 1 的 LII 列对比（若 HNO3 接近 3 M）")
        print("=" * 80)
        cand = [r for r in allrows if abs(float(r["HNO3"]) - 3.0) < 0.2]
        if cand:
            for r in cand:
                ref = t1.get(r["metal"])
                if ref:
                    rel = abs(float(r["D"]) - ref) / ref * 100 if ref else 999
                    print("  %-4s Fig3=%8.2f  Table1=%8.2f  相对差=%5.0f%%"
                          % (r["metal"], float(r["D"]), ref, rel))
        else:
            print("  3 M 附近无可用数据点")

    print("\n" + "=" * 80)
    print("结论")
    print("=" * 80)
    print("· v1 的错误：未排除图例，px=100 处读到图例文字（值 13.4-9.1 明显偏高）")
    print("· v2 排除图例后，真实列数与峰数应大幅下降 ⇒ 反映 Fig3 本身的可分性")
    print("· 若可用数据点极少，则 Table 1 仍是 LII 酸度依赖的唯一来源")


if __name__ == "__main__":
    main()
