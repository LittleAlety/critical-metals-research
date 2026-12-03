#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_digitizer_lib.py — 可复用的数字化库（供团队成员 import）
=========================================================
CALIBER_CARD
  C  Context      : 成员多次重写失败（A 最新版 14 条全 0 点）。与其让他们反复摸索，
                    不如提供一个经过 Lead 实测验证的库（预测-搜索法 12/14 通过），
                    成员在此之上做独立验证与改进。
  A  Assumption   : 标记为 5-14 px 实心块；拟合线 1-3 px；标定已知。
  L  Limitation   : 预测-搜索法以印制方程为输入 ⇒ 只能验证"标定+标记位置"，
                    不能独立发现"方程本身写错"。使用者必须在报告中声明此局限。
  I  Input        : 图像路径 + PANELS/EQ 配置
  B  Bounds       : 纯函数库，不写文件；不修改任何输入
  E  Expectation  : digitize_panel() 返回点表与回归结果；calibration_residual() 返回残差。
  R  Reproduce    : python scripts/pd_digitizer_lib.py   （自检）
"""
import math
import numpy as np
from PIL import Image

DARK = 128

# ---------------------------------------------------------------- 配置
LIU2020_FIG3 = "PLAN_D/raw/figure_crops/_extracted/LIU2020_obj221_2032x598.png"

PANELS_FIG3 = {
    "p1": {"frame": (88, 10, 690, 518),
           "xcal": (134.0, -2.0, 690.0, -0.8),
           "ycal": (10.0, 3.5, 518.0, -1.0),
           "metals": ["La", "Ce", "Pr", "Nd"],
           "window": 9},
    "p2": {"frame": (798, 10, 1376, 518),
           "xcal": (821.0, -2.2, 1360.0, -0.8),
           "ycal": (10.0, 4.5, 518.0, 0.0),
           "metals": ["Sm", "Eu", "Gd", "Tb", "Dy"],
           "window": 9},
    # p3 曲线更密集（5 条挤在 100 px 内），窗口需缩小到 6 px 避免吸入邻线
    "p3": {"frame": (1466, 10, 2030, 518),
           "xcal": (1486.0, -2.0, 2010.0, -0.8),
           "ycal": (10.0, 4.5, 518.0, 0.5),
           "metals": ["Ho", "Er", "Tm", "Yb", "Lu"],
           "window": 6},
}

EQ_FIG3 = {
    "La": (2.0339, 3.2965), "Ce": (2.1590, 3.6938), "Pr": (2.1132, 3.8445),
    "Nd": (3.0950, 5.7359), "Sm": (2.8473, 6.2325), "Eu": (2.9400, 6.3700),
    "Gd": (3.0270, 6.2837), "Tb": (2.8560, 6.2711), "Dy": (2.9494, 6.7932),
    "Ho": (3.0372, 7.2277), "Er": (2.9722, 7.0110), "Tm": (3.0353, 7.2181),
    "Yb": (2.9071, 6.8410), "Lu": (3.0621, 7.0424),
}

# 图上的 5 个浓度（log[L]）。由刻度与数据列位置共同确定。
XS = [-1.9, -1.6, -1.3, -1.15, -0.93]


# ---------------------------------------------------------------- 工具
def load_mask(path, dark=DARK):
    g = np.asarray(Image.open(path).convert("L"), dtype=np.uint8)
    return g < dark


def v2px(v, cal):
    p0, v0, p1, v1 = cal
    return p0 + (v - v0) / (v1 - v0) * (p1 - p0)


def px2v(p, cal):
    p0, v0, p1, v1 = cal
    return v0 + (p - p0) / (p1 - p0) * (v1 - v0)


def blob_center(mask, cx, cy, r=9, min_pix=4):
    """在 (cx,cy) 附近 ±r 窗口内取暗像素质心。找不到返回 None。"""
    H, W = mask.shape
    x0, x1 = max(0, int(round(cx)) - r), min(W, int(round(cx)) + r + 1)
    y0, y1 = max(0, int(round(cy)) - r), min(H, int(round(cy)) + r + 1)
    sub = mask[y0:y1, x0:x1]
    if sub.sum() < min_pix:
        return None
    ys, xs = np.nonzero(sub)
    return (x0 + xs.mean(), y0 + ys.mean(), int(sub.sum()))


def linfit(xs, ys):
    n = len(xs)
    if n < 2:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    if sxx == 0:
        return None
    b = sxy / sxx
    a = my - b * mx
    ss_res = sum((y - (a + b * x)) ** 2 for x, y in zip(xs, ys))
    ss_tot = sum((y - my) ** 2 for y in ys)
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    return a, b, r2, n


# ---------------------------------------------------------------- 主功能
def digitize_panel(mask, cfg, eq, xs=None, window=None):
    """对单个面板做预测-搜索数字化。

    返回 (points, per_metal)
      points    : [dict(metal,x,y,px_pred,py_pred,px_found,py_found,npix), ...]
      per_metal : {metal: dict(n_points, slope_digit, intercept_digit,
                               slope_printed, intercept_printed,
                               delta_slope, delta_intercept, status)}
    """
    xs = xs if xs is not None else XS
    if window is None:
        window = cfg.get("window", 9)
    fx0, fy0, fx1, fy1 = cfg["frame"]
    points = []
    per_metal = {}
    for m in cfg["metals"]:
        b, a = eq[m]
        pts = []
        for xv in xs:
            yv_pred = a + b * xv
            px = v2px(xv, cfg["xcal"])
            py = v2px(yv_pred, cfg["ycal"])
            if not (fy0 + 4 <= py <= fy1 - 4):
                continue
            found = blob_center(mask, px, py, r=window)
            if found is None:
                continue
            fx, fy, npix = found
            pts.append(dict(metal=m,
                            x=px2v(fx, cfg["xcal"]),
                            y=px2v(fy, cfg["ycal"]),
                            px_pred=px, py_pred=py,
                            px_found=fx, py_found=fy, npix=npix))
        points += pts
        n = len(pts)
        if n >= 3:
            f = linfit([p["x"] for p in pts], [p["y"] for p in pts])
            if f:
                a_, b_, r2, _ = f
                ok = abs(b_ - b) < 0.15 and abs(a_ - a) < 0.35
                per_metal[m] = dict(
                    n_points=n, slope_digit=b_, intercept_digit=a_, r_squared=r2,
                    slope_printed=b, intercept_printed=a,
                    delta_slope=abs(b_ - b), delta_intercept=abs(a_ - a),
                    status="OK" if ok else "FAIL")
                continue
        per_metal[m] = dict(n_points=n, slope_digit=None, intercept_digit=None,
                            r_squared=None, slope_printed=b, intercept_printed=a,
                            delta_slope=None, delta_intercept=None,
                            status="INSUFFICIENT")
    return points, per_metal


def calibration_residual(points):
    """找到位置 − 预测位置 的残差统计（像素）"""
    if not points:
        return None
    dx = [p["px_found"] - p["px_pred"] for p in points]
    dy = [p["py_found"] - p["py_pred"] for p in points]
    n = len(dx)
    return dict(
        n=n,
        x_mean=sum(dx) / n,
        x_rms=(sum(v * v for v in dx) / n) ** 0.5,
        x_max=max(abs(v) for v in dx),
        y_mean=sum(dy) / n,
        y_rms=(sum(v * v for v in dy) / n) ** 0.5,
        y_max=max(abs(v) for v in dy))


def separability(eq, m1, m2, logL=None):
    """两条曲线在给定 log[L] 处的 ΔlogD 与 D 比。用于判断"物理上能否分开"。"""
    if logL is None:
        logL = math.log10(0.024)
    b1, a1 = eq[m1]
    b2, a2 = eq[m2]
    d1 = b1 * logL + a1
    d2 = b2 * logL + a2
    return dict(logD_1=d1, logD_2=d2, delta=d1 - d2, ratio=10 ** (d1 - d2))


# ---------------------------------------------------------------- 自检
def _selftest():
    mask = load_mask(LIU2020_FIG3)
    print("=" * 80)
    print("pd_digitizer_lib 自检 — Liu2020 Fig3 预测-搜索数字化")
    print("=" * 80)
    allp = []
    for pname, cfg in PANELS_FIG3.items():
        pts, pm = digitize_panel(mask, cfg, EQ_FIG3)
        allp += pts
        print("\n[%s]" % pname)
        for m in cfg["metals"]:
            r = pm[m]
            if r["status"] == "INSUFFICIENT":
                print("  %-3s n=%d  印制 %.4fx+%.4f  (点数不足)"
                      % (m, r["n_points"], r["slope_printed"], r["intercept_printed"]))
            else:
                print("  %-4s %-3s n=%d  印制 %.4fx+%.4f | 数字化 %.4fx+%.4f | "
                      "|Δb|=%.4f |Δa|=%.4f"
                      % (r["status"], m, r["n_points"],
                         r["slope_printed"], r["intercept_printed"],
                         r["slope_digit"], r["intercept_digit"],
                         r["delta_slope"], r["delta_intercept"]))
    res = calibration_residual(allp)
    print("\n标定残差（像素）：")
    print("  x: 均值 %+.2f  RMS %.2f  最大 %.2f" % (res["x_mean"], res["x_rms"], res["x_max"]))
    print("  y: 均值 %+.2f  RMS %.2f  最大 %.2f" % (res["y_mean"], res["y_rms"], res["y_max"]))
    print("  点数 %d" % res["n"])

    print("\n可分离性检验（[L]=0.024 M）：")
    for a, b in [("Sm", "Eu"), ("Ho", "Tm"), ("Er", "Tm")]:
        s = separability(EQ_FIG3, a, b)
        verdict = "★不可分" if abs(s["delta"]) < 0.03 else "可分"
        print("  %-7s ΔlogD=%+.5f  D比=%.4f  %s"
              % ("%s/%s" % (a, b), s["delta"], s["ratio"], verdict))
    print("\n⇒ Ho/Tm 不可分是数据性质，非算法缺陷")


if __name__ == "__main__":
    _selftest()
