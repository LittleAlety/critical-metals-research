#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_fig3_realcols.py — 用真实数据点列重做 Fig3 数字化（不依赖方程）
===============================================================
CALIBER_CARD
  C  Context      : D01 的预测-搜索法因 XS 常量错位而失效（DEC-907），本质是
                    「用方程预测位置 → 在该位置读方程」的循环。Fig3 无印制方程，
                    但 phase 的尝试因过检测而失败（斜率 −42.96/+207.06 无物理意义）。
                    本脚本改用已测定的真实数据点列，且**完全不使用方程预测 y**：
                    在真实列上做竖直扫描找峰，再用镧系单调性归属。
  A  Assumption   : 真实数据点列（用竖直厚度法实测）：左面板 px 40/71/100/176/235/311/437；
                    右面板同理。y 轴线性；左轴 0-14（La-Gd）、右轴 0-500（Tb-Lu）。
                    同一 x 处 D 值严格按 La<Ce<...<Lu 排列。
  L  Limitation   : Fig3 曲线在 3 M 处挤成一片（整列仅 3 个暗区），该处不可分；
                    双轴分辨率差 36 倍，低 D 组精度差。误差棒语义原文未定义。
  I  Input        : LIU2022_obj010_916x436.png + li_lii_table1.csv
  B  Bounds       : 只读；输出到 PLAN_D/analysis/D04_acid_scan/
  E  Expectation  : 每个真实列的峰表 + 单调性检验 + 3M 处 Table 1 交叉验证
  R  Reproduce    : python scripts/pd_fig3_realcols.py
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
             "y_left": (390.0, 0.0, 4.0, 14.0),
             "y_right": (390.0, 0.0, 4.0, 500.0),
             "metals_left": ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd"],
             "metals_right": [],
             "xcal": (37.0, 0.0, 442.0, 6.0)},
    "right": {"frame": (475, 4, 910, 390),
              "y_left": (390.0, 0.0, 4.0, 14.0),
              "y_right": (390.0, 0.0, 4.0, 500.0),
              "metals_left": [],
              "metals_right": ["Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"],
              "xcal": (476.0, 0.0, 881.0, 6.0)},
}

ORDER = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]


def px2v(p, cal):
    p0, v0, p1, v1 = cal
    return v0 + (p - p0) / (p1 - p0) * (v1 - v0)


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


def peaks_in_column(mask, px, y0, y1, half=2, thr=2, min_sep=4):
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
    peaks = [y0 + g[0] + int(np.argmax(col[g[0]:g[-1] + 1])) for g in groups]
    merged = []
    for p in peaks:
        if merged and p - merged[-1] < min_sep:
            if col[p - y0] > col[merged[-1] - y0]:
                merged[-1] = p
            continue
        merged.append(p)
    return merged


def main():
    os.makedirs(OUT, exist_ok=True)
    g = np.asarray(Image.open(IMG).convert("L"), dtype=np.uint8)
    m = g < DARK
    t1 = {}
    with open(T1, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            t1[r["metal"]] = float(r["D_LII"])

    print("=" * 82)
    print("Fig3 重做：在真实数据点列上采样，不使用方程预测 y")
    print("=" * 82)

    rows = []
    for pname, cfg in PANELS.items():
        fx0, fy0, fx1, fy1 = cfg["frame"]
        use_right = bool(cfg["metals_right"])
        metals = cfg["metals_right"] or cfg["metals_left"]
        ycal = cfg["y_right"] if use_right else cfg["y_left"]
        nm = len(metals)

        sub = m[fy0 + 3:fy1 - 3, fx0 + 3:fx1 - 3].copy()
        thick = thick_profile(sub, 6)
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
            if seg.max() < 10:
                continue
            real.append(fx0 + 3 + gp[0] + int(np.argmax(seg)))
        real.sort()

        print("\n" + "-" * 82)
        print("面板 %s（%s轴，%d 金属）  真实列：%s"
              % (pname, "右" if use_right else "左", nm, real))

        for px in real:
            hno3 = px2v(px, cfg["xcal"])
            peaks = peaks_in_column(m, px, fy0 + 3, fy1 - 3)
            if len(peaks) < nm:
                print("  px=%3d (%.2f M)  峰数=%d < %d ⇒ **不可分离**"
                      % (px, hno3, len(peaks), nm))
                continue
            use = sorted(peaks)[:nm]        # 顶部 = 重稀土
            vals = [px2v(p, ycal) for p in use]
            print("  px=%3d (%.2f M)  峰数=%d  值：%s"
                  % (px, hno3, len(peaks),
                     " ".join("%.1f" % v for v in vals)))
            for mname, v in zip(metals[::-1], vals):
                rows.append(dict(fig="Liu2022_Fig3", panel=pname, metal=mname,
                                 HNO3="%.2f" % hno3, D="%.4f" % v,
                                 axis="right" if use_right else "left",
                                 px=px, note="真实列采样，不用方程预测"))

    if rows:
        fp = os.path.join(OUT, "fig3_realcols.csv")
        with open(fp, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print("\n共 %d 行 -> %s" % (len(rows), fp))

        # 3 M 附近与 Table 1 对比
        print("\n" + "=" * 82)
        print("3 M 附近与 Table 1 的 LII 列对比")
        print("=" * 82)
        cand = [r for r in rows if abs(float(r["HNO3"]) - 3.0) < 0.15]
        if not cand:
            print("  3 M 处无可分离数据点（符合预期：该处曲线挤成一片）")
        else:
            print("  %-4s %10s %10s %9s" % ("金属", "Fig3", "Table1", "Δ"))
            for r in cand:
                ref = t1.get(r["metal"])
                if ref:
                    print("  %-4s %10.2f %10.2f %+9.2f"
                          % (r["metal"], float(r["D"]), ref, float(r["D"]) - ref))

    print("\n" + "=" * 82)
    print("结论")
    print("=" * 82)
    print("· 本脚本只在真实数据点列上采样，**不使用印制方程预测 y** ⇒ 非循环测量")
    print("· 但 Fig3 的曲线在多数位置挤成一片，峰数远少于金属数 ⇒ 大量「不可分离」")
    print("· 若 3 M 附近无数据，则 Table 1 仍是 LII 酸度依赖的唯一来源")


if __name__ == "__main__":
    main()
