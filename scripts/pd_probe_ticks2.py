#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_probe_ticks2.py — 短刻度检测（按暗像素计数而非贯穿率）
=======================================================
CALIBER_CARD
  C  Context      : 上一版要求刻度贯穿 >=55% 的 12px 带，短刻度(3-6px)全部漏检。
                    改为在窄带内按"暗像素计数 >= k"检测，并打印强度以便人工确认。
  A  Assumption   : 刻度与轴垂直，长度 >=3px，且比同一带内的文字/曲线更规整（成等距序列）。
  L  Limitation   : 图例文字、内嵌小图、数据曲线会混入候选；靠"等距序列"人工剔除。
  I  Input        : PLAN_D/raw/figure_crops/_extracted/*.png + PANELS 常量
  B  Bounds       : 只读
  E  Expectation  : 每条轴打印候选像素、暗像素计数，以及相邻间距序列。
  R  Reproduce    : python scripts/pd_probe_ticks2.py
"""
import numpy as np
from PIL import Image

SRC = "PLAN_D/raw/figure_crops/_extracted/"
DARK = 128

PANELS = [
    ("Liu2020_Fig2", "LIU2020_obj095_969x815.png",
     [("p1", 91, 962, 2, 701)]),
    ("Liu2020_Fig3", "LIU2020_obj221_2032x598.png",
     [("p1", 88, 690, 10, 518),
      ("p2", 798, 1376, 10, 518),
      ("p3", 1466, 2030, 10, 518)]),
    ("Liu2022_Fig3", "LIU2022_obj010_916x436.png",
     [("p1", 37, 475, 4, 390),
      ("p2", 475, 910, 4, 390)]),
    ("Liu2022_Fig4", "LIU2022_obj021_1743x540.png",
     [("p1", 68, 616, 9, 478),
      ("p2", 616, 1167, 9, 478),
      ("p3", 1167, 1725, 9, 478)]),
]


def groups(idx, gap=2):
    if len(idx) == 0:
        return []
    out = [[int(idx[0]), int(idx[0])]]
    for v in idx[1:]:
        v = int(v)
        if v - out[-1][1] <= gap:
            out[-1][1] = v
        else:
            out.append([v, v])
    return out


def cand(b, lo, hi, axis, k=3):
    lo, hi = int(lo), int(hi)
    if hi <= lo:
        return []
    if axis == "x":
        cnt = b[lo:hi, :].sum(0)
    else:
        cnt = b[:, lo:hi].sum(1)
    idx = np.where(cnt >= k)[0]
    res = []
    for a, z in groups(idx):
        c = cnt[a:z + 1].max()
        res.append(((a + z) / 2.0, int(c)))
    return res


def fmt(rs, lo, hi):
    rs = [r for r in rs if lo <= r[0] <= hi]
    if not rs:
        return "        (无)"
    ps = [r[0] for r in rs]
    s = "        " + "  ".join("%.0f(k%d)" % r for r in rs)
    if len(ps) > 1:
        d = np.diff(ps)
        s += "\n        间距: " + " ".join("%.0f" % v for v in d)
    return s


def report(tag, fn, panels):
    img = np.asarray(Image.open(SRC + fn).convert("L"), dtype=np.uint8)
    b = img < DARK
    H, W = b.shape
    print("\n" + "=" * 78)
    print("%s  %dx%d" % (tag, W, H))
    for name, x0, x1, y0, y1 in panels:
        print("  --- %s  框 x[%d..%d] y[%d..%d]" % (name, x0, x1, y0, y1))
        print("    [x 轴] 轴上内带 y%d..%d" % (max(y1 - 8, 0), y1 - 1))
        print(fmt(cand(b, max(y1 - 8, 0), y1 - 1, "x", 3), x0 - 3, x1 + 3))
        print("    [x 轴] 轴下外带 y%d..%d" % (y1 + 1, min(y1 + 9, H)))
        print(fmt(cand(b, y1 + 1, min(y1 + 9, H), "x", 3), x0 - 3, x1 + 3))
        print("    [y 轴] 轴左内带 x%d..%d" % (x0 + 1, min(x0 + 9, W)))
        print(fmt(cand(b, x0 + 1, min(x0 + 9, W), "y", 3), y0 - 3, y1 + 3))
        print("    [y 轴] 轴右内带 x%d..%d" % (max(x1 - 8, 0), x1 - 1))
        print(fmt(cand(b, max(x1 - 8, 0), x1 - 1, "y", 3), y0 - 3, y1 + 3))


def main():
    for tag, fn, panels in PANELS:
        report(tag, fn, panels)


if __name__ == "__main__":
    main()
