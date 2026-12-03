#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_calibrate.py — 自动检测坐标轴刻度标签的像素中心，并生成标注图供人工配对
======================================================================
CALIBER_CARD
  C  Context      : 数字化前必须把"像素"映射到"数值"。刻度线位置已能检出，但刻度线
                    与标签的对应关系需精确。改为直接检测标签文字块（连通域）中心，
                    比目视估读更准且可复现。
  A  Assumption   : 标签为水平书写的数字串（含负号/小数点），字符高 8-20 px；
                    刻度线本身宽 1-2 px，可用"宽度>=3"与"高度>=7"过滤。
  L  Limitation   : 不识别字符内容（不做 OCR），标签数值序列由人工一次性写入配置；
                    相邻面板标签带若重叠需单独指定条带范围。
  I  Input        : PLAN_D/raw/figure_crops/_extracted/*.png + PANELS 配置
  B  Bounds       : 只读图像；输出标注图到 _debug/，标定结果写入 calibration.json
  E  Expectation  : 打印每条轴的标签簇中心（按坐标排序），并保存编号标注图。
  R  Reproduce    : python scripts/pd_calibrate.py --labels
"""
import os
import sys
import json
import numpy as np
from PIL import Image, ImageDraw

SRC = "PLAN_D/raw/figure_crops/_extracted/"
OUTD = "PLAN_D/analysis/D01_digitization"
DBG = os.path.join(OUTD, "_debug")
DARK = 128

# fig_id: (文件, {panel: (x0,y0,x1,y1)})  坐标为轴线像素位置
PANELS = {
    "Liu2020_Fig2": ("LIU2020_obj095_969x815.png",
                     {"p1": (91, 2, 962, 701)}),
    "Liu2020_Fig3": ("LIU2020_obj221_2032x598.png",
                     {"p1": (88, 10, 690, 518),
                      "p2": (798, 10, 1376, 518),
                      "p3": (1466, 10, 2030, 518)}),
    "Liu2022_Fig3": ("LIU2022_obj010_916x436.png",
                     {"p1": (37, 4, 475, 390),
                      "p2": (475, 4, 910, 390)}),
    "Liu2022_Fig4": ("LIU2022_obj021_1743x540.png",
                     {"p1": (68, 9, 616, 478),
                      "p2": (616, 9, 1167, 478),
                      "p3": (1167, 9, 1725, 478)}),
}


def components(b, maxn=20000):
    """4-连通域标记，返回 [(x0,y0,x1,y1,npix), ...]（图像坐标，含 b 的偏移）"""
    H, W = b.shape
    lab = np.zeros((H, W), dtype=np.int32)
    cur = 0
    out = []
    ys, xs = np.nonzero(b)
    for i in range(len(ys)):
        y, x = ys[i], xs[i]
        if lab[y, x]:
            continue
        cur += 1
        stack = [(y, x)]
        lab[y, x] = cur
        miny = maxy = y
        minx = maxx = x
        n = 0
        while stack:
            cy, cx = stack.pop()
            n += 1
            if cy < miny:
                miny = cy
            if cy > maxy:
                maxy = cy
            if cx < minx:
                minx = cx
            if cx > maxx:
                maxx = cx
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < H and 0 <= nx < W and b[ny, nx] and not lab[ny, nx]:
                    lab[ny, nx] = cur
                    stack.append((ny, nx))
        out.append((minx, miny, maxx, maxy, n))
        if cur > maxn:
            break
    return out


def group_labels(comps, gap=7):
    """把字符连通域按水平间距聚成标签串"""
    comps = sorted(comps, key=lambda c: c[0])
    groups = []
    for c in comps:
        placed = False
        for g in groups:
            gx0, gy0, gx1, gy1 = g["bb"]
            # 水平间隙足够小，且垂直方向有重叠
            if c[0] - gx1 <= gap and not (c[3] < gy0 or c[1] > gy1):
                g["bb"] = (min(gx0, c[0]), min(gy0, c[1]),
                           max(gx1, c[2]), max(gy1, c[3]))
                g["n"] += 1
                placed = True
                break
        if not placed:
            groups.append({"bb": (c[0], c[1], c[2], c[3]), "n": 1})
    return groups


def detect_labels(b, strip, axis):
    """strip=(x0,y0,x1,y1) 子区域；axis='x' 按列中心排序，'y' 按行中心排序"""
    x0, y0, x1, y1 = [int(v) for v in strip]
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(b.shape[1], x1), min(b.shape[0], y1)
    if x1 <= x0 or y1 <= y0:
        return []
    sub = b[y0:y1, x0:x1]
    comps = [c for c in components(sub) if (c[2] - c[0] + 1) >= 2 and (c[3] - c[1] + 1) >= 3]
    groups = group_labels(comps)
    res = []
    for g in groups:
        gx0, gy0, gx1, gy1 = g["bb"]
        h = gy1 - gy0 + 1
        w = gx1 - gx0 + 1
        if h < 7:          # 过滤刻度线残留
            continue
        cx = (gx0 + gx1) / 2.0 + x0
        cy = (gy0 + gy1) / 2.0 + y0
        res.append({"center": cx if axis == "x" else cy,
                    "cx": cx, "cy": cy, "w": w, "h": h, "n": g["n"]})
    res.sort(key=lambda r: r["center"])
    return res


def main():
    os.makedirs(DBG, exist_ok=True)
    print("=" * 78)
    print("刻度标签检测 — 供人工配对数值序列")
    print("=" * 78)
    for fig_id, (fn, panels) in PANELS.items():
        path = SRC + fn
        if not os.path.exists(path):
            print("\n[缺失] %s" % path)
            continue
        img = np.asarray(Image.open(path).convert("L"), dtype=np.uint8)
        b = img < DARK
        H, W = b.shape
        print("\n" + "=" * 78)
        print("%s  (%dx%d)" % (fig_id, W, H))
        for pname, (x0, y0, x1, y1) in panels.items():
            print("  --- %s 框 x[%d..%d] y[%d..%d]" % (pname, x0, x1, y0, y1))
            strips = {
                "x标签(下)": ((x0 - 6, y1 + 4, x1 + 6, min(y1 + 48, H)), "x"),
                "y标签(左)": ((max(x0 - 52, 0), y0 - 6, x0 - 2, y1 + 6), "y"),
                "y标签(右)": ((x1 + 2, y0 - 6, min(x1 + 52, W), y1 + 6), "y"),
            }
            for lab, (strip, axis) in strips.items():
                res = detect_labels(b, strip, axis)
                if not res:
                    print("    %-10s (无)" % lab)
                    continue
                print("    %-10s n=%d" % (lab, len(res)))
                print("        " + "  ".join("#%d@%.0f(w%d,h%d)" % (i, r["center"], r["w"], r["h"])
                                            for i, r in enumerate(res)))
            # 保存标注图
            vis = Image.open(path).convert("RGB")
            dr = ImageDraw.Draw(vis)
            for pn, (ax0, ay0, ax1, ay1) in panels.items():
                dr.rectangle([ax0, ay0, ax1, ay1], outline=(255, 0, 0), width=1)
            for lab, (strip, axis) in strips.items():
                for i, r in enumerate(detect_labels(b, strip, axis)):
                    dr.ellipse([r["cx"] - 3, r["cy"] - 3, r["cx"] + 3, r["cy"] + 3],
                               outline=(0, 0, 255), width=1)
                    dr.text((r["cx"] + 4, r["cy"] - 5), str(i), fill=(0, 0, 255))
            out = os.path.join(DBG, "%s_labels.png" % fig_id)
            vis.save(out)
            print("    标注图 -> %s" % out)


if __name__ == "__main__":
    main()
