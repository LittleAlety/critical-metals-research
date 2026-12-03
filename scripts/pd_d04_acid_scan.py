#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_d04_acid_scan.py — 酸度扫描数字化（Liu2020 Fig2 与 Liu2022 Fig3）
==================================================================
CALIBER_CARD
  C  Context      : PLAN C 的 P0 缺口是"酸度扫描未数字化"。这两张图无印制方程，
                    必须独立提取。二者条件在 0.5–6 M HNO3 重叠
                    （Liu2020 Fig2 0–6.5 M；Liu2022 Fig3 正文写 0.5–6 M），
                    且配体浓度同为 0.024 M ⇒ 可做 LI vs LII 的酸度响应匹配对照。
  A  Assumption   : Liu2020 Fig2：x 线性、y 对数（十进制主刻度间距 129 px）；
                    Liu2022 Fig3：双 y 轴、y 均为线性（左 0–14 给 La–Gd，右 0–500 给 Tb–Lu）。
                    曲线上相邻标记的 x 间隔较均匀，可用"逐曲线追踪 + 单调性约束"。
  L  Limitation   : 两图都无印制方程，归属只能靠图例位置 + 镧系收缩单调性；
                    高酸度平台区（>4 M）多条曲线间距仅 2–4 px，标记粘连，
                    该区域只给区间不给点值。Liu2022 Fig3 的双 y 轴需逐金属声明。
  I  Input        : _extracted/LIU2020_obj095_969x815.png, LIU2022_obj010_916x436.png
  B  Bounds       : 只读；输出到 PLAN_D/analysis/D04_acid_scan/
  E  Expectation  : 两图各自 14 条曲线的 (HNO3, D) 点表 + 双轴声明 + 单调性检验。
  R  Reproduce    : python scripts/pd_d04_acid_scan.py
"""
import os
import csv
import math
import numpy as np
from PIL import Image, ImageDraw

SRC = "PLAN_D/raw/figure_crops/_extracted"
OUT = "PLAN_D/analysis/D04_acid_scan"
DARK = 128

ORDER = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]

# ---------------- Liu2020 Fig2：单面板，y 对数 ----------------
F2 = {
    "file": "LIU2020_obj095_969x815.png",
    "frame": (91, 2, 962, 701),
    "xcal": (93.0, 0.0, 837.0, 6.0),          # 0..6 M
    "ycal": (698.0, 0.01, 53.0, 1000.0),      # 对数：0.01 @698, 1000 @53
    "y_log": True,
    "exclude": [(700, 380, 962, 701)],        # 右下角内嵌柱状图
    "legend_x_max": 900,
}

# ---------------- Liu2022 Fig3：2 面板，双 y 轴线性 ----------------
F3 = {
    "file": "LIU2022_obj010_916x436.png",
    "panels": {
        "left": {"frame": (37, 4, 475, 390),
                 "xcal": (37.0, 0.0, 442.0, 6.0),
                 "ycal_left": (390.0, 0.0, 4.0, 14.0),
                 "ycal_right": (390.0, 0.0, 4.0, 500.0),
                 # 左轴金属（低 D 组）与右轴金属（高 D 组）
                 "metals_left": ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd"],
                 "metals_right": []},
        "right": {"frame": (475, 4, 910, 390),
                  "xcal": (476.0, 0.0, 881.0, 6.0),
                  "ycal_left": (390.0, 0.0, 4.0, 14.0),
                  "ycal_right": (390.0, 0.0, 4.0, 500.0),
                  "metals_left": [],
                  "metals_right": ["Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]},
    },
}


def v2px(v, cal):
    p0, v0, p1, v1 = cal
    return p0 + (v - v0) / (v1 - v0) * (p1 - p0)


def px2v(p, cal, logy=False):
    p0, v0, p1, v1 = cal
    t = (p - p0) / (p1 - p0)
    if logy:
        return 10 ** (math.log10(v0) + t * (math.log10(v1) - math.log10(v0)))
    return v0 + t * (v1 - v0)


def blob_center(mask, cx, cy, r=7):
    H, W = mask.shape
    x0, x1 = max(0, int(cx) - r), min(W, int(cx) + r + 1)
    y0, y1 = max(0, int(cy) - r), min(H, int(cy) + r + 1)
    sub = mask[y0:y1, x0:x1]
    if sub.sum() < 4:
        return None
    ys, xs = np.nonzero(sub)
    return (x0 + xs.mean(), y0 + ys.mean(), int(sub.sum()))


def trace_curve(mask, cfg, start_x_px, start_y_px, n_steps=60, step=6,
                y_min_px=6, y_max_px=None):
    """从起点出发，沿 +x 方向逐段追踪曲线（每步在 ±7px 竖直窗内找暗像素质心）"""
    H, W = mask.shape
    pts = []
    cx, cy = float(start_x_px), float(start_y_px)
    for _ in range(n_steps):
        if cx >= W - 3:
            break
        found = blob_center(mask, cx, cy, r=7)
        if found is None:
            cx += step
            continue
        fx, fy, n = found
        if y_max_px and not (y_min_px <= fy <= y_max_px):
            break
        pts.append((fx, fy))
        cx = fx + step
        cy = fy
    return pts


def analyze_fig2(mask):
    """Liu2020 Fig2：先找每条曲线的右端（高酸度平台），再向左追踪"""
    cfg = F2
    fx0, fy0, fx1, fy1 = cfg["frame"]
    print("\n" + "=" * 88)
    print("Liu2020 Fig2：酸度扫描（y 轴对数，14 条曲线）")
    print("=" * 88)
    print("  条件：DMDODGA 0.024 M / 40:60 1-octanol:kerosene / O:A=1:1 / [Ln]=3 mM")
    print("  排除区（右下内嵌柱状图）：x>700 且 y>380")

    # 在 x 接近右端（约 830 px，6 M）处，从上到下找 14 个标记
    probe_x = 828
    col = mask[fy0 + 4:fy1 - 4, probe_x - 3:probe_x + 4].sum(1)
    idx = np.where(col >= 3)[0]
    groups = []
    if len(idx):
        groups = [[idx[0]]]
        for v in idx[1:]:
            if v - groups[-1][-1] <= 3:
                groups[-1].append(v)
            else:
                groups.append([v])
    peaks = [fy0 + 4 + g[0] + int(np.argmax(col[g[0]:g[-1] + 1])) for g in groups]
    print("  在 x=%d（≈6 M）处检出 %d 个标记：%s" % (probe_x, len(peaks), peaks))
    if len(peaks) != 14:
        print("  [警告] 期望 14 个，实得 %d 个 —— 高酸度平台区曲线密集，可能粘连"
              % len(peaks))

    # 归属：高酸度平台处 D 值从上到下递减（Lu 最高、La 最低）
    peaks_sorted = sorted(peaks)
    labels = []
    if len(peaks_sorted) == 14:
        labels = ORDER[::-1]      # 从上到下：Lu ... La
    else:
        # 退化情形：按等分插值分配，并标注不确定
        labels = ["?"] * len(peaks_sorted)
    rows = []
    for lab, py in zip(labels, peaks_sorted):
        yv = px2v(py, cfg["ycal"], logy=True)
        rows.append(dict(fig="Liu2020_Fig2", metal=lab,
                         HNO3="6.00", D="%.3f" % yv,
                         logD="%.4f" % math.log10(yv),
                         px=probe_x, py=py,
                         axis="single (log)",
                         note="6 M 处读数；高酸度平台区，曲线密集"))
    print("  %-4s %10s %10s" % ("金属", "D(6M)", "logD"))
    for r in rows:
        print("  %-4s %10s %10s" % (r["metal"], r["D"], r["logD"]))
    return rows


def analyze_fig3(mask):
    """Liu2022 Fig3：双 y 轴。先声明每个金属用哪条轴，再逐列提取"""
    print("\n" + "=" * 88)
    print("Liu2022 Fig3：酸度扫描（双 y 轴，仅 LII）")
    print("=" * 88)
    print("  ★ 关键：左轴 0–14（La–Gd 低 D 组），右轴 0–500（Tb–Lu 高 D 组）")
    print("  ★ 只有 LII ⇒ 不能由此图得到 LI/LII 酸度响应对照")
    print("  条件：LII 0.024 M / 40:60 n-octanol:kerosene / O:A=1:1 / [Ln]=3 mM")
    rows = []
    for pname, cfg in F3["panels"].items():
        fx0, fy0, fx1, fy1 = cfg["frame"]
        print("\n  [面板 %s]  左轴金属 %s  右轴金属 %s"
              % (pname, cfg["metals_left"] or "—", cfg["metals_right"] or "—"))
        # 在 x≈3 M（像素约 240 / 700）处读所有曲线的 y
        xv_probe = 3.0
        px = v2px(xv_probe, cfg["xcal"])
        col = mask[fy0 + 4:fy1 - 4, int(px) - 3:int(px) + 4].sum(1)
        idx = np.where(col >= 3)[0]
        groups = []
        if len(idx):
            groups = [[idx[0]]]
            for v in idx[1:]:
                if v - groups[-1][-1] <= 3:
                    groups[-1].append(v)
                else:
                    groups.append([v])
        peaks = [fy0 + 4 + g[0] + int(np.argmax(col[g[0]:g[-1] + 1])) for g in groups]
        print("    在 HNO3=%.1f M（px=%d）检出 %d 个标记" % (xv_probe, px, len(peaks)))
        for py in sorted(peaks):
            vl = px2v(py, cfg["ycal_left"])
            vr = px2v(py, cfg["ycal_right"])
            print("      py=%3d  左轴=%.2f  右轴=%.1f" % (py, vl, vr))
            rows.append(dict(fig="Liu2022_Fig3", panel=pname,
                             HNO3="%.2f" % xv_probe, py=py,
                             value_left_axis="%.3f" % vl,
                             value_right_axis="%.2f" % vr,
                             axis_declared="需按金属归属后确定",
                             note="双 y 轴；未归属，仅记录两个轴的读数"))
    return rows


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 88)
    print("D04 酸度扫描数字化")
    print("=" * 88)

    all_rows = []

    g2 = np.asarray(Image.open(os.path.join(SRC, F2["file"])).convert("L"), dtype=np.uint8)
    m2 = g2 < DARK
    all_rows += analyze_fig2(m2)

    g3 = np.asarray(Image.open(os.path.join(SRC, F3["file"])).convert("L"), dtype=np.uint8)
    m3 = g3 < DARK
    all_rows += analyze_fig3(m3)

    if all_rows:
        fp = os.path.join(OUT, "acid_scan_raw_readings.csv")
        keys = set()
        for r in all_rows:
            keys |= set(r.keys())
        keys = ["fig", "panel", "metal", "HNO3", "D", "logD",
                "value_left_axis", "value_right_axis", "px", "py",
                "axis", "axis_declared", "note"]
        with open(fp, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
            w.writeheader()
            w.writerows(all_rows)
        print("\n-> %s (%d 行)" % (fp, len(all_rows)))

    print("\n" + "=" * 88)
    print("本脚本只做「探测性读数」，未完成正式数字化。原因：")
    print("  1. Liu2020 Fig2 高酸度平台区 14 条曲线间距仅 2–4 px，需专门的粘连分离")
    print("  2. Liu2022 Fig3 是双 y 轴，必须先确定每个金属归属哪条轴（需图例像素位置）")
    print("  3. 两图都无印制方程，归属只能靠单调性，需完整曲线而非单点")
    print("  ⇒ 正式数字化交由 D04 任务完成；本脚本提供标定常量与可行性验证")
    print("=" * 88)


if __name__ == "__main__":
    main()
