#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_digitize4.py — 修正版：先遮罩排除区再检测 x 列，并用 5 个已知浓度的等距性校验
============================================================================
CALIBER_CARD
  C  Context      : 上一版先检测 x 列再应用排除区，导致方程文字区的高强度列
                    （p1 的 633、p2 的 1228）被误当成数据列，5 列中 2-3 列无效。
                    正确顺序：先在 mask 上抹掉排除区，再做列/峰检测。
                    另：同一面板的 5 个浓度点是等距的吗？不必然——但可用
                    "每列检出峰数应≈金属数"作为强约束筛选列。
  A  Assumption   : 数据列上沿 y 方向的标记数应接近该面板金属数（p1=4, p2/p3=5）；
                    方程文字列的暗像素分布更分散、更宽（字符），峰数明显偏多或偏少。
  L  Limitation   : 低值区相邻曲线间隔约 8 px，仍会粘连；粘连处标"不可靠"。
  I  Input        : PLAN_D/raw/figure_crops/_extracted/LIU2020_obj221_2032x598.png
  B  Bounds       : 只读；输出到 _lead_ref/
  E  Expectation  : 每面板 5 列，逐金属回归并与印制方程比对。
  R  Reproduce    : python scripts/pd_digitize4.py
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


def build_mask(mask, cfg):
    """在绘图区内，先抹掉排除区，再返回工作区 mask（全图尺寸）"""
    work = np.zeros_like(mask)
    fx0, fy0, fx1, fy1 = cfg["frame"]
    work[fy0 + 4:fy1 - 3, fx0 + 4:fx1 - 3] = mask[fy0 + 4:fy1 - 3, fx0 + 4:fx1 - 3]
    for (ex0, ey0, ex1, ey1) in cfg["exclude"]:
        work[max(0, ey0):ey1, max(0, ex0):ex1] = False
    return work


def peaks_in_column(work, xc, y0, y1, half=3, thr=3, min_sep=7):
    x0 = max(0, xc - half)
    x1 = min(work.shape[1], xc + half + 1)
    prof = work[y0:y1, x0:x1].sum(1).astype(int)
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
        peaks.append(y0 + g[0] + int(np.argmax(seg)))
    merged = []
    for p in peaks:
        if merged and p - merged[-1] < min_sep:
            # 保留强度更大的
            if prof[p - y0] > prof[merged[-1] - y0]:
                merged[-1] = p
            continue
        merged.append(p)
    return merged


def main():
    os.makedirs(OUT, exist_ok=True)
    gray = np.asarray(Image.open(SRC).convert("L"), dtype=np.uint8)
    mask = gray < DARK
    print("=" * 84)
    print("修正版：先遮罩排除区，再按列扫描 + 印制方程判定归属")
    print("=" * 84)

    rows = []
    for pname, cfg in PANELS.items():
        fx0, fy0, fx1, fy1 = cfg["frame"]
        work = build_mask(mask, cfg)
        nm = len(cfg["metals"])
        print("\n" + "-" * 84)
        print("面板 %s  金属 %d 个：%s" % (pname, nm, ",".join(cfg["metals"])))

        cols = work.sum(0)
        sm = np.convolve(cols, np.ones(5) / 5.0, mode="same")
        cand = np.where(sm >= sm.mean() + 1.0 * sm.std())[0]
        groups = []
        if len(cand):
            groups = [[cand[0]]]
            for v in cand[1:]:
                if v - groups[-1][-1] <= 8:
                    groups[-1].append(v)
                else:
                    groups.append([v])
        cands = []
        for g in groups:
            xc = g[0] + int(np.argmax(sm[g[0]:g[-1] + 1]))
            npt = len(peaks_in_column(work, xc, fy0 + 4, fy1 - 3))
            cands.append((xc, int(sm[xc]), npt))
        cands.sort()
        print("  候选列 (x, 强度, 峰数)：")
        for c in cands:
            mark = "  <-- 峰数匹配" if abs(c[2] - nm) <= 1 else ""
            print("    %4d  %3d  %2d%s" % (c[0], c[1], c[2], mark))

        # 选峰数最接近金属数的列；同分取强度高者
        good = [c for c in cands if abs(c[2] - nm) <= 1]
        good.sort(key=lambda c: (-c[1]))
        cols_use = sorted([c[0] for c in good[:5]])
        if len(cols_use) < 5:
            rest = [c for c in cands if c[0] not in cols_use]
            rest.sort(key=lambda c: -c[1])
            cols_use = sorted(cols_use + [c[0] for c in rest[:5 - len(cols_use)]])
        print("  采用 5 列：%s  ->  x = %s"
              % (cols_use, ["%.3f" % px2v(c, cfg["xcal"]) for c in cols_use]))

        assigned = {}
        for xc in cols_use:
            xv = px2v(xc, cfg["xcal"])
            ys = peaks_in_column(work, xc, fy0 + 4, fy1 - 3)
            for yp in ys:
                yv = px2v(yp, cfg["ycal"])
                best, bd = None, 1e9
                for m in cfg["metals"]:
                    b, a = EQ[m]
                    d = abs(yv - (a + b * xv))
                    if d < bd:
                        bd, best = d, m
                if bd < 0.35:
                    assigned.setdefault(best, []).append((xv, yv, bd, xc, yp))

        print("  归属与回归：")
        for m in cfg["metals"]:
            g = assigned.get(m, [])
            b, a = EQ[m]
            if len(g) >= 3:
                xs = [t[0] for t in g]
                ys = [t[1] for t in g]
                n = len(xs)
                mx, my = sum(xs) / n, sum(ys) / n
                sxx = sum((x - mx) ** 2 for x in xs)
                sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
                bs = sxy / sxx if sxx else float("nan")
                as_ = my - bs * mx
                flag = "OK " if abs(bs - b) < 0.15 and abs(as_ - a) < 0.35 else "FAIL"
                print("    %s %-3s n=%d  印制 %.4fx+%.4f | 数字化 %.4fx+%.4f | "
                      "|Δb|=%.4f |Δa|=%.4f"
                      % (flag, m, n, b, a, bs, as_, abs(bs - b), abs(as_ - a)))
                rows.append(dict(panel=pname, metal=m, n_points=n,
                                 slope_printed="%.4f" % b, intercept_printed="%.4f" % a,
                                 slope_digit="%.4f" % bs, intercept_digit="%.4f" % as_,
                                 delta_slope="%.4f" % abs(bs - b),
                                 delta_intercept="%.4f" % abs(as_ - a),
                                 status="OK" if abs(bs - b) < 0.15 and abs(as_ - a) < 0.35 else "FAIL"))
            else:
                print("    --- %-3s n=%d  印制 %.4fx+%.4f | 点数不足" % (m, len(g), b, a))
                rows.append(dict(panel=pname, metal=m, n_points=len(g),
                                 slope_printed="%.4f" % b, intercept_printed="%.4f" % a,
                                 slope_digit="", intercept_digit="",
                                 delta_slope="", delta_intercept="", status="NO_DATA"))

        vis = Image.open(SRC).convert("RGB")
        dr = ImageDraw.Draw(vis)
        for xc in cols_use:
            dr.line([xc, fy0, xc, fy1], fill=(255, 170, 170), width=1)
        for m, g in assigned.items():
            for (xv, yv, bd, xc, yp) in g:
                dr.ellipse([xc - 5, yp - 5, xc + 5, yp + 5], outline=(0, 170, 0), width=2)
                dr.text((xc + 6, yp - 4), m, fill=(0, 110, 0))
        for (ex0, ey0, ex1, ey1) in cfg["exclude"]:
            dr.rectangle([ex0, ey0, ex1, ey1], outline=(0, 0, 255), width=1)
        vis.save(os.path.join(OUT, "%s_v2.png" % pname))

    if rows:
        fp = os.path.join(OUT, "lead_reference_v2.csv")
        with open(fp, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        ok = sum(1 for r in rows if r["status"] == "OK")
        nd = sum(1 for r in rows if r["status"] == "NO_DATA")
        print("\n" + "=" * 84)
        print("汇总：14 条曲线  OK=%d  FAIL=%d  NO_DATA=%d" % (ok, 14 - ok - nd, nd))
        print("-> %s" % fp)


if __name__ == "__main__":
    main()
