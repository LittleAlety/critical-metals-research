#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_digitize2.py — 基于面密度的标记检测（不依赖连通域）
====================================================
CALIBER_CARD
  C  Context      : 连通域法失败：数据点与拟合线相连，整幅图连成一个巨块，
                    导致候选标记仅 5-25 个且位置异常。标记是 8-14 px 的密集块，
                    拟合线是 1-2 px 细线，二者"局部暗像素面密度"差异显著。
  A  Assumption   : 标记块面密度 >=0.35，细线带面密度 <=0.20；
                    用面密度峰值做非极大值抑制即可定位每个标记中心。
  L  Limitation   : 空心标记（○□△）中心面密度低，需用环形窗口；
                    两标记间距 <8 px 时会合并，此时只记一个中心并标注 merged。
  I  Input        : PLAN_D/raw/figure_crops/_extracted/*.png + CALIB 配置
  B  Bounds       : 只读图像；输出 CSV 到 PLAN_D/analysis/D01_digitization/
  E  Expectation  : --probe 打印每个面板检出的标记数与坐标范围；
                    --selftest 用印制方程校验。
  R  Reproduce    : python scripts/pd_digitize2.py --probe
"""
import os
import sys
import csv
import math
import numpy as np
from PIL import Image, ImageDraw

SRC = "PLAN_D/raw/figure_crops/_extracted"
OUTD = "PLAN_D/analysis/D01_digitization"
DBG = os.path.join(OUTD, "_debug")
DARK = 128

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pd_digitize import CALIB, PRINTED_EQ, load_gray, px2val, linfit  # noqa: E402


# ---------------------------------------------------------------- 面密度
def box_sum(a, r):
    """半径 r 的方窗求和（积分图）"""
    H, W = a.shape
    pad = np.zeros((H + 1, W + 1), dtype=np.float64)
    pad[1:, 1:] = a.cumsum(0).cumsum(1)
    ys = np.arange(H)
    xs = np.arange(W)
    y0 = np.clip(ys - r, 0, H)[:, None]
    y1 = np.clip(ys + r + 1, 0, H)[:, None]
    x0 = np.clip(xs - r, 0, W)[None, :]
    x1 = np.clip(xs + r + 1, 0, W)[None, :]
    return pad[y1, x1] - pad[y0, x1] - pad[y1, x0] + pad[y0, x0]


def density_map(mask, r=3):
    """局部暗像素数 / 窗口面积"""
    s = box_sum(mask.astype(np.float64), r)
    area = (2 * r + 1) ** 2
    return s / area


def ring_score(mask, r_in=2, r_out=6):
    """环形得分：外环暗像素多、中心暗像素少 -> 空心标记"""
    outer = box_sum(mask.astype(np.float64), r_out)
    inner = box_sum(mask.astype(np.float64), r_in)
    a_out = (2 * r_out + 1) ** 2 - (2 * r_in + 1) ** 2
    ring = (outer - inner) / max(a_out, 1)
    return ring


def nms_peaks(score, thr, min_dist=6):
    """在 score>thr 的连通峰中取局部极大值，非极大抑制"""
    H, W = score.shape
    cand = score >= thr
    ys, xs = np.nonzero(cand)
    order = np.argsort(-score[ys, xs])
    picked = []
    taken = np.zeros((H, W), dtype=bool)
    for i in order:
        y, x = int(ys[i]), int(xs[i])
        if taken[y, x]:
            continue
        picked.append((x, y, float(score[y, x])))
        y0, y1 = max(0, y - min_dist), min(H, y + min_dist + 1)
        x0, x1 = max(0, x - min_dist), min(W, x + min_dist + 1)
        taken[y0:y1, x0:x1] = True
    return picked


def detect(fig_id, pname, pc, mode="both"):
    img = load_gray(os.path.join(SRC, CALIB[fig_id]["file"]))
    mask = img < DARK
    fx0, fy0, fx1, fy1 = pc["frame"]
    work = np.zeros_like(mask)
    work[fy0 + 3:fy1 - 2, fx0 + 3:fx1 - 2] = mask[fy0 + 3:fy1 - 2, fx0 + 3:fx1 - 2]
    for (ex0, ey0, ex1, ey1) in pc["exclude"]:
        work[max(0, ey0):ey1, max(0, ex0):ex1] = False

    dens = density_map(work, 3)
    peaks_f = nms_peaks(dens, 0.34, 6)          # 实心标记
    pts = [(x, y) for (x, y, s) in peaks_f]

    if mode in ("both", "hollow"):
        ring = ring_score(work, 2, 6)
        peaks_h = nms_peaks(ring, 0.16, 7)      # 空心标记
        for (x, y, s) in peaks_h:
            if all((x - q[0]) ** 2 + (y - q[1]) ** 2 > 36 for q in pts):
                pts.append((x, y))
    return pts, img


def cmd_probe():
    for fig_id, cfg in CALIB.items():
        print("\n" + "=" * 78)
        print("%s  %s" % (fig_id, cfg["file"]))
        for pname, pc in cfg["panels"].items():
            pts, _ = detect(fig_id, pname, pc)
            if not pts:
                print("  %s: 0 点" % pname)
                continue
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            print("  %s: %d 点   x %.0f-%.0f   y %.0f-%.0f" % (
                pname, len(pts), min(xs), max(xs), min(ys), max(ys)))


def cmd_selftest():
    print("=" * 78)
    print("自洽性校验：数字化点能否复现图内印制方程")
    print("=" * 78)
    for fig_id in ("Liu2020_Fig3", "Liu2022_Fig4"):
        cfg = CALIB[fig_id]
        print("\n" + "-" * 78)
        print(fig_id)
        for pname, pc in cfg["panels"].items():
            pts, _ = detect(fig_id, pname, pc)
            conv = [(px2val(p[0], *pc["x"]), px2val(p[1], *pc["y"])) for p in pts]
            print("  %s  检出 %d 点" % (pname, len(conv)))
            for metal, (b, a) in PRINTED_EQ[fig_id][pname].items():
                best = [(x, y) for (x, y) in conv if abs(y - (a + b * x)) < 0.25]
                if len(best) < 3:
                    print("     %-3s 印制 %.4fx+%.4f  匹配点 %d (不足)" % (metal, b, a, len(best)))
                    continue
                f = linfit([p[0] for p in best], [p[1] for p in best])
                print("     %-3s 印制 %7.4fx+%7.4f | 数字化 %7.4fx+%7.4f | n=%d R2=%.4f |Δb|=%.4f"
                      % (metal, b, a, f[1], f[0], f[3], f[2], abs(f[1] - b)))


def cmd_dump(fig_id):
    cfg = CALIB[fig_id]
    os.makedirs(DBG, exist_ok=True)
    for pname, pc in cfg["panels"].items():
        pts, _ = detect(fig_id, pname, pc)
        vis = Image.open(os.path.join(SRC, cfg["file"])).convert("RGB")
        dr = ImageDraw.Draw(vis)
        fx0, fy0, fx1, fy1 = pc["frame"]
        dr.rectangle([fx0, fy0, fx1, fy1], outline=(255, 0, 0), width=1)
        for (ex0, ey0, ex1, ey1) in pc["exclude"]:
            dr.rectangle([ex0, ey0, ex1, ey1], outline=(0, 0, 255), width=1)
        for i, (x, y) in enumerate(pts):
            dr.ellipse([x - 5, y - 5, x + 5, y + 5], outline=(0, 190, 0), width=2)
        p = os.path.join(DBG, "%s_%s_detect2.png" % (fig_id, pname))
        vis.save(p)
        print("%s %s: %d 点 -> %s" % (fig_id, pname, len(pts), p))


def main():
    if len(sys.argv) < 2:
        print("用法: pd_digitize2.py [--probe|--selftest|--dump FIG]")
        return
    c = sys.argv[1]
    if c == "--probe":
        cmd_probe()
    elif c == "--selftest":
        cmd_selftest()
    elif c == "--dump":
        cmd_dump(sys.argv[2])


if __name__ == "__main__":
    main()
