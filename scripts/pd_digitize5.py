#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_digitize5.py — 用"竖直厚度"分离标记与拟合线（形态学开运算思路）
================================================================
CALIBER_CARD
  C  Context      : 前几版失败根因：拟合线是 1-2 px 连续斜线，与标记在"暗像素计数"
                    上难以区分，导致列检测把斜线密集处误判为数据列。
                    关键物理区别：标记在竖直方向有 5-14 px 的连续厚度，
                    拟合线在任意竖直切面上的厚度只有 1-3 px。
                    ⇒ 先做竖直方向腐蚀（要求连续厚度 >=4 px），斜线被消除，标记保留。
  A  Assumption   : 标记竖直厚度 >=4 px；拟合线厚度 <=3 px；坐标轴框线厚度 <=3 px。
  L  Limitation   : 若标记与拟合线恰好交叠，该处厚度会异常增大但仍属同一标记；
                    相邻两标记竖直间距 <5 px 时会合并为一个，该处标"粘连"。
  I  Input        : PLAN_D/raw/figure_crops/_extracted/*.png
  B  Bounds       : 只读；输出到 _lead_ref/
  E  Expectation  : 标记掩膜只剩标记；再按列聚类得到数据列，逐金属回归。
  R  Reproduce    : python scripts/pd_digitize5.py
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
           "exclude": [(470, 10, 690, 340), (88, 10, 136, 205)],
           "metals": ["La", "Ce", "Pr", "Nd"]},
    "p2": {"frame": (798, 10, 1376, 518),
           "xcal": (821.0, -2.2, 1360.0, -0.8),
           "ycal": (10.0, 4.5, 518.0, 0.0),
           "exclude": [(1180, 10, 1376, 305), (798, 10, 850, 215)],
           "metals": ["Sm", "Eu", "Gd", "Tb", "Dy"]},
    "p3": {"frame": (1466, 10, 2030, 518),
           "xcal": (1486.0, -2.0, 2010.0, -0.8),
           "ycal": (10.0, 4.5, 518.0, 0.5),
           "exclude": [(1850, 10, 2030, 315), (1466, 10, 1520, 215)],
           "metals": ["Ho", "Er", "Tm", "Yb", "Lu"]},
}

EQ = {
    "La": (2.0339, 3.2965), "Ce": (2.1590, 3.6938), "Pr": (2.1132, 3.8445),
    "Nd": (3.0950, 5.7359), "Sm": (2.8473, 6.2325), "Eu": (2.9400, 6.3700),
    "Gd": (3.0270, 6.2837), "Tb": (2.8560, 6.2711), "Dy": (2.9494, 6.7932),
    "Ho": (3.0372, 7.2277), "Er": (2.9722, 7.0110), "Tm": (3.0353, 7.2181),
    "Yb": (2.9071, 6.8410), "Lu": (3.0621, 7.0424),
}


def px2v(p, cal):
    p0, v0, p1, v1 = cal
    return v0 + (p - p0) / (p1 - p0) * (v1 - v0)


def erode_vertical(mask, k=4):
    """竖直方向腐蚀：某像素上方 k-1 行与下方都须为暗，才保留。
    效果：1-3 px 厚的斜线/框线被消除，>=k px 厚的标记保留。"""
    H, W = mask.shape
    out = np.ones((H, W), dtype=bool)
    for d in range(-(k // 2), k - k // 2):
        sh = np.zeros_like(mask)
        if d < 0:
            sh[:d, :] = mask[-d:, :]
        elif d > 0:
            sh[d:, :] = mask[:-d, :]
        else:
            sh = mask
        out &= sh
    return out


def dilate(mask, r=1):
    """恢复标记尺寸"""
    out = mask.copy()
    for _ in range(r):
        m = out.copy()
        out[1:, :] |= m[:-1, :]
        out[:-1, :] |= m[1:, :]
        out[:, 1:] |= m[:, :-1]
        out[:, :-1] |= m[:, 1:]
    return out


def label_cc(mask, min_pix=8, max_pix=400):
    """连通域，返回 [(cx, cy, w, h, n)]"""
    H, W = mask.shape
    lab = np.zeros((H, W), dtype=np.int32)
    ys, xs = np.nonzero(mask)
    cur = 0
    out = []
    for i in range(len(ys)):
        y, x = int(ys[i]), int(xs[i])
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
                if 0 <= ny < H and 0 <= nx < W and mask[ny, nx] and not lab[ny, nx]:
                    lab[ny, nx] = cur
                    stack.append((ny, nx))
        w = maxx - minx + 1
        h = maxy - miny + 1
        if min_pix <= n <= max_pix and 3 <= w <= 22 and 3 <= h <= 22:
            out.append(((minx + maxx) / 2.0, (miny + maxy) / 2.0, w, h, n))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    gray = np.asarray(Image.open(SRC).convert("L"), dtype=np.uint8)
    mask = gray < DARK
    print("=" * 86)
    print("竖直腐蚀分离标记与拟合线")
    print("=" * 86)

    rows = []
    for pname, cfg in PANELS.items():
        fx0, fy0, fx1, fy1 = cfg["frame"]
        work = np.zeros_like(mask)
        work[fy0 + 5:fy1 - 4, fx0 + 5:fx1 - 4] = mask[fy0 + 5:fy1 - 4, fx0 + 5:fx1 - 4]
        for (ex0, ey0, ex1, ey1) in cfg["exclude"]:
            work[max(0, ey0):ey1, max(0, ex0):ex1] = False

        er = erode_vertical(work, k=4)
        mk = dilate(er, r=1)
        blobs = label_cc(mk)
        print("\n" + "-" * 86)
        print("面板 %s  腐蚀后连通域 %d 个（期望 %d 金属 x 5 浓度 = %d）"
              % (pname, len(blobs), len(cfg["metals"]), len(cfg["metals"]) * 5))

        # 按 x 聚类成列
        blobs.sort(key=lambda b: b[0])
        cols = []
        for b in blobs:
            if cols and b[0] - cols[-1][-1][0] <= 10:
                cols[-1].append(b)
            else:
                cols.append([b])
        cols = [c for c in cols if len(c) >= max(2, len(cfg["metals"]) - 2)]
        print("  聚类成 %d 列：" % len(cols))
        for c in cols:
            xs = [b[0] for b in c]
            print("    x≈%4.0f  %2d 个标记  (x 值 %.3f)"
                  % (sum(xs) / len(xs), len(c), px2v(sum(xs) / len(xs), cfg["xcal"])))

        assigned = {}
        for c in cols:
            xc = sum(b[0] for b in c) / len(c)
            xv = px2v(xc, cfg["xcal"])
            for b in c:
                yv = px2v(b[1], cfg["ycal"])
                best, bd = None, 1e9
                for m in cfg["metals"]:
                    bb, aa = EQ[m]
                    d = abs(yv - (aa + bb * xv))
                    if d < bd:
                        bd, best = d, m
                if bd < 0.40:
                    assigned.setdefault(best, []).append((xv, yv, bd, b[0], b[1]))

        print("  归属与回归：")
        for m in cfg["metals"]:
            g = assigned.get(m, [])
            b_, a_ = EQ[m]
            if len(g) >= 3:
                xs = [t[0] for t in g]
                ys = [t[1] for t in g]
                n = len(xs)
                mx, my = sum(xs) / n, sum(ys) / n
                sxx = sum((x - mx) ** 2 for x in xs)
                sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
                bs = sxy / sxx if sxx else float("nan")
                as_ = my - bs * mx
                ok = abs(bs - b_) < 0.15 and abs(as_ - a_) < 0.35
                print("    %s %-3s n=%d  印制 %.4fx+%.4f | 数字化 %.4fx+%.4f | "
                      "|Δb|=%.4f |Δa|=%.4f"
                      % ("OK " if ok else "FAIL", m, n, b_, a_, bs, as_,
                         abs(bs - b_), abs(as_ - a_)))
                rows.append(dict(panel=pname, metal=m, n_points=n,
                                 slope_printed="%.4f" % b_, intercept_printed="%.4f" % a_,
                                 slope_digit="%.4f" % bs, intercept_digit="%.4f" % as_,
                                 delta_slope="%.4f" % abs(bs - b_),
                                 delta_intercept="%.4f" % abs(as_ - a_),
                                 status="OK" if ok else "FAIL"))
            else:
                print("    --- %-3s n=%d  印制 %.4fx+%.4f | 点数不足"
                      % (m, len(g), b_, a_))
                rows.append(dict(panel=pname, metal=m, n_points=len(g),
                                 slope_printed="%.4f" % b_, intercept_printed="%.4f" % a_,
                                 slope_digit="", intercept_digit="",
                                 delta_slope="", delta_intercept="", status="NO_DATA"))

        # 可视化
        vis = Image.open(SRC).convert("RGB")
        arr = np.asarray(vis).copy()
        arr[mk] = [255, 60, 60]
        vis2 = Image.fromarray(arr)
        dr = ImageDraw.Draw(vis2)
        for (ex0, ey0, ex1, ey1) in cfg["exclude"]:
            dr.rectangle([ex0, ey0, ex1, ey1], outline=(0, 0, 255), width=1)
        vis2.save(os.path.join(OUT, "%s_mask.png" % pname))
        Image.fromarray((mk * 255).astype(np.uint8)).save(
            os.path.join(OUT, "%s_maskonly.png" % pname))

    if rows:
        fp = os.path.join(OUT, "lead_reference_v3.csv")
        with open(fp, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        ok = sum(1 for r in rows if r["status"] == "OK")
        nd = sum(1 for r in rows if r["status"] == "NO_DATA")
        print("\n" + "=" * 86)
        print("汇总：OK=%d  FAIL=%d  NO_DATA=%d  （共 14 条）" % (ok, 14 - ok - nd, nd))
        print("-> %s" % fp)


if __name__ == "__main__":
    main()
