#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_digitize6.py — 预测-搜索法：用印制方程预测标记位置，再在局部窗口内精确定位
========================================================================
CALIBER_CARD
  C  Context      : 前几版失败根因是"先找标记、后判归属"。但 p1 面板的方程文字区
                    与真实数据点重叠（Ce 在 y≈303 正落在文字带 278-322 内），
                    任何矩形排除框都会连带删掉真实数据。
                    改用"预测-搜索"：印制方程已给出每条线，先用标定算出每个
                    金属在每个浓度处应出现的像素位置，再在 ±8 px 窗口内找局部
                    暗像素质心。文字干扰被窗口约束排除，且结果直接验证标定。
  A  Assumption   : 标定（x/y 两轴的像素-数值映射）正确；标记中心与拟合线预测值
                    偏差 <0.25 log 单位（图上目视可见拟合线穿过标记中心）。
  L  Limitation   : 若标定有系统偏移，所有点会同向偏移——因此本方法能验证标定，
                    但不能独立发现"方程本身错"。窗口内若有两标记重叠，取质心会偏。
  I  Input        : PLAN_D/raw/figure_crops/_extracted/LIU2020_obj221_2032x598.png
  B  Bounds       : 只读；输出到 _lead_ref/
  E  Expectation  : 14 金属 x 5 浓度 = 70 个点（p1 为 4x5=20），逐金属回归。
  R  Reproduce    : python scripts/pd_digitize6.py
"""
import os
import csv
import numpy as np
from PIL import Image, ImageDraw

SRC = "PLAN_D/raw/figure_crops/_extracted/LIU2020_obj221_2032x598.png"
OUT = "PLAN_D/analysis/D01_digitization/_lead_ref"
DARK = 128

PANELS = {
    "p1": {"frame": (88, 10, 690, 518),
           "xcal": (134.0, -2.0, 690.0, -0.8),
           "ycal": (10.0, 3.5, 518.0, -1.0),
           "metals": ["La", "Ce", "Pr", "Nd"]},
    "p2": {"frame": (798, 10, 1376, 518),
           "xcal": (821.0, -2.2, 1360.0, -0.8),
           "ycal": (10.0, 4.5, 518.0, 0.0),
           "metals": ["Sm", "Eu", "Gd", "Tb", "Dy"]},
    "p3": {"frame": (1466, 10, 2030, 518),
           "xcal": (1486.0, -2.0, 2010.0, -0.8),
           "ycal": (10.0, 4.5, 518.0, 0.5),
           "metals": ["Ho", "Er", "Tm", "Yb", "Lu"]},
}

EQ = {
    "La": (2.0339, 3.2965), "Ce": (2.1590, 3.6938), "Pr": (2.1132, 3.8445),
    "Nd": (3.0950, 5.7359), "Sm": (2.8473, 6.2325), "Eu": (2.9400, 6.3700),
    "Gd": (3.0270, 6.2837), "Tb": (2.8560, 6.2711), "Dy": (2.9494, 6.7932),
    "Ho": (3.0372, 7.2277), "Er": (2.9722, 7.0110), "Tm": (3.0353, 7.2181),
    "Yb": (2.9071, 6.8410), "Lu": (3.0621, 7.0424),
}

# 图上的 5 个浓度（log[L]），由 x 轴刻度像素与刻度值确定
XS = [-1.9, -1.6, -1.3, -1.15, -0.93]


def v2px(v, cal):
    p0, v0, p1, v1 = cal
    return p0 + (v - v0) / (v1 - v0) * (p1 - p0)


def px2v(p, cal):
    p0, v0, p1, v1 = cal
    return v0 + (p - p0) / (p1 - p0) * (v1 - v0)


def find_blob_center(mask, cx, cy, r=9):
    """在 (cx,cy) 附近 r 半径内找暗像素质心；找不到返回 None"""
    H, W = mask.shape
    x0, x1 = max(0, int(cx) - r), min(W, int(cx) + r + 1)
    y0, y1 = max(0, int(cy) - r), min(H, int(cy) + r + 1)
    sub = mask[y0:y1, x0:x1]
    if sub.sum() < 4:
        return None
    ys, xs = np.nonzero(sub)
    return (x0 + xs.mean(), y0 + ys.mean(), int(sub.sum()))


def main():
    os.makedirs(OUT, exist_ok=True)
    gray = np.asarray(Image.open(SRC).convert("L"), dtype=np.uint8)
    mask = gray < DARK
    print("=" * 86)
    print("预测-搜索法：用印制方程预测位置，局部窗口精确定位")
    print("=" * 86)

    rows = []
    detail = []
    for pname, cfg in PANELS.items():
        fx0, fy0, fx1, fy1 = cfg["frame"]
        print("\n" + "-" * 86)
        print("面板 %s" % pname)
        for m in cfg["metals"]:
            b, a = EQ[m]
            pts = []
            for xv in XS:
                yv_pred = a + b * xv
                px = v2px(xv, cfg["xcal"])
                py = v2px(yv_pred, cfg["ycal"])
                if not (fy0 + 4 <= py <= fy1 - 4):
                    continue
                found = find_blob_center(mask, px, py, r=9)
                if found is None:
                    continue
                fx, fy, npix = found
                pts.append((px2v(fx, cfg["xcal"]), px2v(fy, cfg["ycal"]),
                            px, py, fx, fy, npix))
            n = len(pts)
            if n >= 3:
                xs = [t[0] for t in pts]
                ys = [t[1] for t in pts]
                mx, my = sum(xs) / n, sum(ys) / n
                sxx = sum((x - mx) ** 2 for x in xs)
                sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
                bs = sxy / sxx if sxx else float("nan")
                as_ = my - bs * mx
                ok = abs(bs - b) < 0.15 and abs(as_ - a) < 0.35
                print("  %s %-3s n=%d  印制 %.4fx+%.4f | 数字化 %.4fx+%.4f | "
                      "|Δb|=%.4f |Δa|=%.4f"
                      % ("OK " if ok else "FAIL", m, n, b, a, bs, as_,
                         abs(bs - b), abs(as_ - a)))
                rows.append(dict(panel=pname, metal=m, n_points=n,
                                 slope_printed="%.4f" % b, intercept_printed="%.4f" % a,
                                 slope_digit="%.4f" % bs, intercept_digit="%.4f" % as_,
                                 delta_slope="%.4f" % abs(bs - b),
                                 delta_intercept="%.4f" % abs(as_ - a),
                                 status="OK" if ok else "FAIL"))
                for t in pts:
                    detail.append(dict(panel=pname, metal=m,
                                       x="%.4f" % t[0], y="%.4f" % t[1],
                                       px_pred="%.1f" % t[2], py_pred="%.1f" % t[3],
                                       px_found="%.1f" % t[4], py_found="%.1f" % t[5],
                                       npix=t[6]))
            else:
                print("  --- %-3s n=%d  印制 %.4fx+%.4f | 点数不足" % (m, n, b, a))
                rows.append(dict(panel=pname, metal=m, n_points=n,
                                 slope_printed="%.4f" % b, intercept_printed="%.4f" % a,
                                 slope_digit="", intercept_digit="",
                                 delta_slope="", delta_intercept="", status="NO_DATA"))

    # 标定残差诊断：预测像素 vs 找到像素 的偏差
    if detail:
        dx = [float(d["px_found"]) - float(d["px_pred"]) for d in detail]
        dy = [float(d["py_found"]) - float(d["py_pred"]) for d in detail]
        print("\n" + "=" * 86)
        print("标定残差诊断（找到 - 预测，像素）")
        print("  x: 均值 %+.2f  中位 %+.2f  RMS %.2f  最大 %.2f"
              % (sum(dx) / len(dx), sorted(dx)[len(dx) // 2],
                 (sum(v * v for v in dx) / len(dx)) ** 0.5, max(abs(v) for v in dx)))
        print("  y: 均值 %+.2f  中位 %+.2f  RMS %.2f  最大 %.2f"
              % (sum(dy) / len(dy), sorted(dy)[len(dy) // 2],
                 (sum(v * v for v in dy) / len(dy)) ** 0.5, max(abs(v) for v in dy)))
        print("  ⇒ RMS < 3 px 说明标定正确；系统性偏移 >5 px 说明标定需修正")

    if rows:
        fp = os.path.join(OUT, "lead_reference_v4.csv")
        with open(fp, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        dp = os.path.join(OUT, "lead_points_v4.csv")
        with open(dp, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(detail[0].keys()))
            w.writeheader()
            w.writerows(detail)
        ok = sum(1 for r in rows if r["status"] == "OK")
        nd = sum(1 for r in rows if r["status"] == "NO_DATA")
        print("\n汇总：OK=%d  FAIL=%d  NO_DATA=%d  （共 14 条）" % (ok, 14 - ok - nd, nd))
        print("-> %s" % fp)
        print("-> %s" % dp)


if __name__ == "__main__":
    main()
