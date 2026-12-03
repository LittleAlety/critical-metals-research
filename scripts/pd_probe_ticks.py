#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_probe_ticks.py — 精确定位各面板坐标轴刻度像素位置
===================================================
CALIBER_CARD
  C  Context      : 标定需要至少两个已知刻度像素点。此前 find_ticks 用固定 band=12
                    在刻度朝内绘制时失效。需分别试"框外"与"框内"两条带。
  A  Assumption   : 刻度为垂直于轴线的短直线，长度 4-12 px，贯穿该带的 >=55%。
  L  Limitation   : 对数轴相邻 decade 间距若 <8 px 会合并；本项目各图间距均 >30 px。
  I  Input        : PLAN_D/raw/figure_crops/_extracted/*.png + 面板框常量
  B  Bounds       : 只读
  E  Expectation  : 打印每条轴的候选刻度像素与相邻间距，供人工配对标签。
  R  Reproduce    : python scripts/pd_probe_ticks.py
"""
import numpy as np
from PIL import Image

SRC = "PLAN_D/raw/figure_crops/_extracted/"
DARK = 128

# (fig_id, file, [(panel_name, x0, x1, y0, y1), ...])  框为轴线像素位置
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


def scan_band(b, lo, hi, axis):
    """在带 [lo,hi) 内按 axis 统计贯穿率，返回候选坐标列表"""
    lo, hi = int(lo), int(hi)
    if hi <= lo:
        return []
    if axis == "row":       # 水平带 -> 找列位置（用于 x 轴刻度）
        seg = b[lo:hi, :]
        frac = seg.mean(0)
    else:                   # 竖直带 -> 找行位置（用于 y 轴刻度）
        seg = b[:, lo:hi]
        frac = seg.mean(1)
    idx = np.where(frac >= 0.55)[0]
    return [sum(g) / 2.0 for g in groups(idx)]


def report(tag, fn, panels):
    img = np.asarray(Image.open(SRC + fn).convert("L"), dtype=np.uint8)
    b = img < DARK
    H, W = b.shape
    print("\n" + "=" * 78)
    print("%s  %dx%d" % (tag, W, H))
    for name, x0, x1, y0, y1 in panels:
        print("  --- %s  框 x[%d..%d] y[%d..%d]" % (name, x0, x1, y0, y1))
        for lab, lo, hi in [("x轴刻度 框外下", y1 + 2, min(y1 + 14, H)),
                            ("x轴刻度 框内上", max(y1 - 13, 0), y1 - 1)]:
            t = [v for v in scan_band(b, lo, hi, "row") if x0 - 2 <= v <= x1 + 2]
            print("      %-14s n=%-3d %s" % (lab, len(t), ["%.0f" % v for v in t[:30]]))
        for lab, lo, hi in [("y轴 左框外", max(x0 - 14, 0), x0 - 1),
                            ("y轴 左框内", x0 + 2, min(x0 + 14, W)),
                            ("y轴 右框内", max(x1 - 13, 0), x1 - 1),
                            ("y轴 右框外", x1 + 2, min(x1 + 14, W))]:
            t = [v for v in scan_band(b, lo, hi, "col") if y0 - 2 <= v <= y1 + 2]
            print("      %-14s n=%-3d %s" % (lab, len(t), ["%.0f" % v for v in t[:30]]))


def main():
    for tag, fn, panels in PANELS:
        report(tag, fn, panels)


if __name__ == "__main__":
    main()
