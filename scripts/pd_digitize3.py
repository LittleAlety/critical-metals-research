#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_digitize3.py — 按 x 列扫描 + 用印制方程判定归属（Lead 参考实现）
================================================================
CALIBER_CARD
  C  Context      : 成员首轮用"曲线追踪"思路失败（7/14 曲线、Dy 斜率算成负、
                    每条线仅 3-7 点）。改用更稳的思路：图上的 x 只有 5 个离散浓度，
                    先定位这 5 个像素列，再在每列上沿 y 找所有标记中心，
                    最后用图内印制方程反推归属——归属有客观依据，且能同时验证标定。
  A  Assumption   : 同一面板内所有曲线共享同一组 x 位置（同一批浓度点）；
                    标记中心在竖直方向上彼此至少相隔 6 px（14 条曲线分布在 500 px 内，
                    平均间隔 35 px，低值区最密处约 8-10 px）。
  L  Limitation   : 相邻曲线在低值区（p1 的 La/Ce 附近）可能只隔 8 px，会粘连；
                    该区域标记为"不可靠"。不做 OCR，刻度值来自人工核对。
  I  Input        : PLAN_D/raw/figure_crops/_extracted/LIU2020_obj221_2032x598.png
  B  Bounds       : 只读图像；输出到 PLAN_D/analysis/D01_digitization/_lead_ref/
  E  Expectation  : 每面板 5 列 x 14 金属（p1 4 个）的点表，逐金属回归并与印制方程比对。
  R  Reproduce    : python scripts/pd_digitize3.py
"""
import os
import csv
import math
import numpy as np
from PIL import Image, ImageDraw

SRC = "PLAN_D/raw/figure_crops/_extracted/LIU2020_obj221_2032x598.png"
OUT = "PLAN_D/analysis/D01_digitization/_lead_ref"
DARK = 128

# 面板配置：(x0,y0,x1,y1) 绘图框；x/y 标定；排除区
PANELS = {
    "p1": {
        "frame": (88, 10, 690, 518),
        "xcal": (134.0, -2.0, 690.0, -0.8),
        "ycal": (10.0, 3.5, 518.0, -1.0),
        "exclude": [(470, 10, 690, 340), (88, 10, 135, 200)],
        "metals": ["La", "Ce", "Pr", "Nd"],
    },
    "p2": {
        "frame": (798, 10, 1376, 518),
        "xcal": (821.0, -2.2, 1360.0, -0.8),
        "ycal": (10.0, 4.5, 518.0, 0.0),
        "exclude": [(1180, 10, 1376, 300), (798, 10, 848, 210)],
        "metals": ["Sm", "Eu", "Gd", "Tb", "Dy"],
    },
    "p3": {
        "frame": (1466, 10, 2030, 518),
        "xcal": (1486.0, -2.0, 2010.0, -0.8),
        "ycal": (10.0, 4.5, 518.0, 0.5),
        "exclude": [(1850, 10, 2030, 310), (1466, 10, 1518, 210)],
        "metals": ["Ho", "Er", "Tm", "Yb", "Lu"],
    },
}

EQ = {
    "La": (2.0339, 3.2965), "Ce": (2.1590, 3.6938),
    "Pr": (2.1132, 3.8445), "Nd": (3.0950, 5.7359),
    "Sm": (2.8473, 6.2325), "Eu": (2.9400, 6.3700),
    "Gd": (3.0270, 6.2837), "Tb": (2.8560, 6.2711),
    "Dy": (2.9494, 6.7932), "Ho": (3.0372, 7.2277),
    "Er": (2.9722, 7.0110), "Tm": (3.0353, 7.2181),
    "Yb": (2.9071, 6.8410), "Lu": (3.0621, 7.0424),
}


def px2v(p, cal):
    p0, v0, p1, v1 = cal
    return v0 + (p - p0) / (p1 - p0) * (v1 - v0)


def load_mask():
    img = np.asarray(Image.open(SRC).convert("L"), dtype=np.uint8)
    return img < DARK, img


def column_profile(mask, x, y0, y1, half=3):
    """在 x±half 的窄条内，按行统计暗像素数"""
    x0 = max(0, int(x) - half)
    x1 = min(mask.shape[1], int(x) + half + 1)
    seg = mask[y0:y1, x0:x1]
    return seg.sum(1).astype(int)


def find_peaks(prof, y0, thr, min_sep=6):
    """在竖直剖面里找局部峰（标记中心）"""
    idx = np.where(prof >= thr)[0]
    if len(idx) == 0:
        return []
    groups = [[idx[0]]]
    for v in idx[1:]:
        if v - groups[-1][-1] <= 2:
            groups[-1].append(v)
        else:
            groups.append([v])
    peaks = []
    for g in groups:
        seg = prof[g[0]:g[-1] + 1]
        k = int(np.argmax(seg))
        peaks.append(y0 + g[0] + k)
    # 合并过近的峰
    merged = []
    for p in peaks:
        if merged and p - merged[-1] < min_sep:
            continue
        merged.append(p)
    return merged


def detect_columns(mask, cfg):
    """找到 5 个 x 列：在绘图区内，标记列处竖直暗像素计数显著高于其他列"""
    fx0, fy0, fx1, fy1 = cfg["frame"]
    work = mask[fy0 + 4:fy1 - 3, fx0 + 4:fx1 - 3].copy()
    cols = work.sum(0)
    # 平滑
    k = np.ones(5) / 5.0
    sm = np.convolve(cols, k, mode="same")
    thr = sm.mean() + 1.2 * sm.std()
    cand = np.where(sm >= thr)[0]
    if len(cand) == 0:
        return []
    groups = [[cand[0]]]
    for v in cand[1:]:
        if v - groups[-1][-1] <= 6:
            groups[-1].append(v)
        else:
            groups.append([v])
    out = []
    for g in groups:
        seg = sm[g[0]:g[-1] + 1]
        out.append((fx0 + 4 + g[0] + int(np.argmax(seg)), float(seg.max())))
    out.sort(key=lambda t: -t[1])
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    mask, gray = load_mask()
    print("=" * 82)
    print("按 x 列扫描 + 印制方程判定归属")
    print("=" * 82)

    all_rows = []
    for pname, cfg in PANELS.items():
        print("\n" + "-" * 82)
        print("面板 %s  金属 %s" % (pname, ",".join(cfg["metals"])))
        cols = detect_columns(mask, cfg)
        print("  候选 x 列（像素, 强度）：%s" % ["%d(%.0f)" % c for c in cols[:12]])

        # 取强度最高的 5 个，按 x 排序
        cols5 = sorted([c[0] for c in cols[:5]])
        print("  采用 5 列：%s" % cols5)
        print("  换算 x 值：%s" % ["%.3f" % px2v(c, cfg["xcal"]) for c in cols5])

        # 在每个 x 列上找标记
        fx0, fy0, fx1, fy1 = cfg["frame"]
        pts = []
        for xc in cols5:
            prof = column_profile(mask, xc, fy0 + 4, fy1 - 3, half=3)
            peaks = find_peaks(prof, fy0 + 4, thr=3, min_sep=6)
            # 排除区
            keep = []
            for yp in peaks:
                bad = False
                for (ex0, ey0, ex1, ey1) in cfg["exclude"]:
                    if ex0 <= xc <= ex1 and ey0 <= yp <= ey1:
                        bad = True
                if not bad:
                    keep.append(yp)
            pts.append((xc, keep))
            print("    x=%4d  检出 %2d 个标记 y=%s" % (xc, len(keep), keep))

        # 用印制方程判定归属
        assigned = {}
        for xc, ys in pts:
            xv = px2v(xc, cfg["xcal"])
            for yp in ys:
                yv = px2v(yp, cfg["ycal"])
                best, bd = None, 1e9
                for m in cfg["metals"]:
                    b, a = EQ[m]
                    d = abs(yv - (a + b * xv))
                    if d < bd:
                        bd, best = d, m
                if bd < 0.30:
                    assigned.setdefault(best, []).append((xv, yv, bd, xc, yp))

        print("  归属结果：")
        for m in cfg["metals"]:
            g = assigned.get(m, [])
            b, a = EQ[m]
            if len(g) >= 3:
                xs = [t[0] for t in g]
                ys = [t[1] for t in g]
                n = len(xs)
                mx = sum(xs) / n
                my = sum(ys) / n
                sxx = sum((x - mx) ** 2 for x in xs)
                sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
                bs = sxy / sxx if sxx else float("nan")
                as_ = my - bs * mx
                print("    %-3s n=%d  印制 %.4fx+%.4f | 数字化 %.4fx+%.4f | "
                      "|Δb|=%.4f |Δa|=%.4f  残差max=%.3f"
                      % (m, n, b, a, bs, as_, abs(bs - b), abs(as_ - a),
                         max(t[2] for t in g)))
                all_rows.append(dict(panel=pname, metal=m, n_points=n,
                                     slope_printed="%.4f" % b, intercept_printed="%.4f" % a,
                                     slope_digit="%.4f" % bs, intercept_digit="%.4f" % as_,
                                     delta_slope="%.4f" % abs(bs - b),
                                     delta_intercept="%.4f" % abs(as_ - a),
                                     max_resid="%.4f" % max(t[2] for t in g)))
            else:
                print("    %-3s n=%d  印制 %.4fx+%.4f | 点数不足" % (m, len(g), b, a))
                all_rows.append(dict(panel=pname, metal=m, n_points=len(g),
                                     slope_printed="%.4f" % b, intercept_printed="%.4f" % a,
                                     slope_digit="", intercept_digit="",
                                     delta_slope="", delta_intercept="",
                                     max_resid=""))

        # 叠加图
        vis = Image.open(SRC).convert("RGB")
        dr = ImageDraw.Draw(vis)
        for xc in cols5:
            dr.line([xc, fy0, xc, fy1], fill=(255, 180, 180), width=1)
        for m, g in assigned.items():
            for (xv, yv, bd, xc, yp) in g:
                dr.ellipse([xc - 5, yp - 5, xc + 5, yp + 5], outline=(0, 180, 0), width=2)
                dr.text((xc + 6, yp - 4), m, fill=(0, 120, 0))
        for (ex0, ey0, ex1, ey1) in cfg["exclude"]:
            dr.rectangle([ex0, ey0, ex1, ey1], outline=(0, 0, 255), width=1)
        vis.save(os.path.join(OUT, "%s_assigned.png" % pname))
        print("  叠加图 -> %s/%s_assigned.png" % (OUT, pname))

    if all_rows:
        fp = os.path.join(OUT, "lead_reference.csv")
        with open(fp, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
            w.writeheader()
            w.writerows(all_rows)
        ok = sum(1 for r in all_rows if r["delta_slope"] and float(r["delta_slope"]) < 0.15)
        print("\n" + "=" * 82)
        print("汇总：%d 条曲线，|Δslope|<0.15 的有 %d 条" % (len(all_rows), ok))
        print("-> %s" % fp)


if __name__ == "__main__":
    main()
