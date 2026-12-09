#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_probe_frame.py — 打印暗行/暗列分布，用于人工确定面板框与坐标轴像素位置
=====================================================================
CALIBER_CARD
  C  Context      : pd_digitize.py 的自动边框检测把多面板图当成单面板，需先看清
                    长暗线（绘图框/面板分隔线）与刻度带的实际像素位置。
  A  Assumption   : 绘图框为贯穿面板的直线；刻度为短暗段。
  L  Limitation   : 仅诊断输出，不产生数据。
  I  Input        : PLAN_D/raw/figure_crops/_extracted/*.png
  B  Bounds       : 只读
  E  Expectation  : 打印每条长暗线的像素坐标与长度，及若干条扫描线的暗段区间。
  R  Reproduce    : python scripts/pd_probe_frame.py
"""
import numpy as np
from PIL import Image

SRC = "PLAN_D/raw/figure_crops/_extracted/"
FIGS = [
    ("Liu2020_Fig2", "LIU2020_obj095_969x815.png"),
    ("Liu2020_Fig3", "LIU2020_obj221_2032x598.png"),
    ("Liu2022_Fig3", "LIU2022_obj010_916x436.png"),
    ("Liu2022_Fig4", "LIU2022_obj021_1743x540.png"),
]
DARK = 128


def runs(idx):
    """把索引数组压成连续区间"""
    if len(idx) == 0:
        return []
    out = [[idx[0], idx[0]]]
    for v in idx[1:]:
        if v - out[-1][1] <= 1:
            out[-1][1] = v
        else:
            out.append([v, v])
    return out


def main():
    for tag, fn in FIGS:
        img = np.asarray(Image.open(SRC + fn).convert("L"), dtype=np.uint8)
        b = img < DARK
        H, W = b.shape
        print("\n" + "=" * 76)
        print("%s  %dx%d" % (tag, W, H))
        rows = b.sum(1)
        cols = b.sum(0)
        # 长暗行：占宽 >=45%
        rl = np.where(rows >= 0.45 * W)[0]
        cl = np.where(cols >= 0.45 * H)[0]
        print("  长暗行 (>=45%%宽): %s" % ["%d-%d(%d)" % (a, z, rows[a]) for a, z in runs(rl)])
        print("  长暗列 (>=45%%高): %s" % ["%d-%d(%d)" % (a, z, cols[a]) for a, z in runs(cl)])
        # 中等长度线，用于找面板框
        rl2 = np.where((rows >= 0.18 * W) & (rows < 0.45 * W))[0]
        cl2 = np.where((cols >= 0.18 * H) & (cols < 0.45 * H))[0]
        print("  中暗行: %s" % ["%d-%d" % (a, z) for a, z in runs(rl2)][:20])
        print("  中暗列: %s" % ["%d-%d" % (a, z) for a, z in runs(cl2)][:20])
        # 采样几条水平扫描线，看暗段
        for yy in (int(H * 0.15), int(H * 0.5), int(H * 0.85)):
            seg = runs(np.where(b[yy])[0])
            seg = [s for s in seg if s[1] - s[0] >= 0]
            print("    y=%-4d 暗段数=%-4d 首尾: %s" % (
                yy, len(seg), ["%d-%d" % (a, z) for a, z in seg[:8]]))


if __name__ == "__main__":
    main()
