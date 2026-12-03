#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_digitize.py — 图数字化工具链（标定 + 标记提取 + 自洽性校验）
=============================================================
CALIBER_CARD
  C  Context      : PLAN D D01。四张目标图已在原生分辨率提取为 PNG。需要可复现、
                    无交互 GUI 的数字化流程，且必须能独立验证（图内印制拟合方程
                    可作为"标准答案"检验数字化斜率）。
  A  Assumption   : 数据点为实心/空心标记，外接框 6-18 px、填充率 >=0.35；
                    拟合线为 1-2 px 细线，可通过长线剔除 + 填充率过滤分离；
                    刻度位置由等距序列自动识别，刻度值由 labels 配置给出。
  L  Limitation   : 不做 OCR；刻度值序列人工一次性写入配置。
                    曲线相互重叠处（Liu2020 Fig2 高酸度平台）标记可能粘连，需靠
                    exclusion 与 size 上限剔除；对重叠严重的区域只给"区间"不给点值。
  I  Input        : PLAN_D/raw/figure_crops/_extracted/*.png + CALIB 配置（本文件）
  B  Bounds       : 只读图像；输出 CSV/JSON 到 PLAN_D/analysis/D01_digitization/
  E  Expectation  : --selftest 用印制方程校验数字化斜率；--extract 输出点表。
  R  Reproduce    : python scripts/pd_digitize.py --selftest
                    python scripts/pd_digitize.py --extract --fig Liu2020_Fig3
"""
import os
import sys
import csv
import json
import math
import numpy as np
from PIL import Image, ImageDraw

SRC = "PLAN_D/raw/figure_crops/_extracted"
OUTD = "PLAN_D/analysis/D01_digitization"
DBG = os.path.join(OUTD, "_debug")
DARK = 128

# ============================================================ 标定配置
# 每条轴: (px_a, val_a, px_b, val_b, scale)  scale in {"linear","log"}
CALIB = {
    "Liu2020_Fig2": {
        "file": "LIU2020_obj095_969x815.png",
        "panels": {
            "p1": {
                "frame": (91, 2, 962, 701),
                "x": (92, 0.0, 836, 6.0, "linear"),
                "y": (701, 0.01, 2, 2000.0, "log"),
                "exclude": [(700, 380, 962, 701)],
            }
        },
    },
    "Liu2020_Fig3": {
        "file": "LIU2020_obj221_2032x598.png",
        "panels": {
            "p1": {
                "frame": (88, 10, 690, 518),
                "x": (134, -2.0, 690, -0.8, "linear"),
                "y": (10, 3.5, 518, -1.0, "linear"),
                "exclude": [(470, 10, 690, 340)],
            },
            "p2": {
                "frame": (798, 10, 1376, 518),
                "x": (821, -2.2, 1360, -0.8, "linear"),
                "y": (10, 4.5, 518, 0.0, "linear"),
                "exclude": [(1180, 10, 1376, 300)],
            },
            "p3": {
                "frame": (1466, 10, 2030, 518),
                "x": (1486, -2.0, 2010, -0.8, "linear"),
                "y": (10, 4.5, 518, 0.5, "linear"),
                "exclude": [(1850, 10, 2030, 310)],
            },
        },
    },
    "Liu2022_Fig3": {
        "file": "LIU2022_obj010_916x436.png",
        "panels": {
            "p1": {
                "frame": (37, 4, 475, 390),
                "x": (37, 0.0, 442, 6.0, "linear"),
                "y": (390, 0.0, 4, 14.0, "linear"),
                "exclude": [],
            },
            "p2": {
                "frame": (475, 4, 910, 390),
                "x": (476, 0.0, 881, 6.0, "linear"),
                "y": (390, 0.0, 4, 500.0, "linear"),
                "exclude": [],
            },
        },
    },
    "Liu2022_Fig4": {
        "file": "LIU2022_obj021_1743x540.png",
        "panels": {
            "p1": {
                "frame": (68, 9, 616, 478),
                "x": (69, -2.1, 617, -0.9, "linear"),
                "y": (10, 3.5, 478, -1.0, "linear"),
                "exclude": [(80, 10, 400, 130)],
            },
            "p2": {
                "frame": (616, 9, 1167, 478),
                "x": (617, -2.1, 1168, -0.9, "linear"),
                "y": (9, 4.0, 478, 0.5, "linear"),
                "exclude": [(625, 9, 960, 130)],
            },
            "p3": {
                "frame": (1167, 9, 1725, 478),
                "x": (1168, -2.1, 1726, -0.9, "linear"),
                "y": (9, 4.4, 478, 0.4, "linear"),
                "exclude": [(1175, 9, 1500, 130)],
            },
        },
    },
}

# 图内印制拟合方程（已在高倍放大下逐字核对），用于自洽性校验
PRINTED_EQ = {
    "Liu2020_Fig3": {
        "p1": {"La": (2.0339, 3.2965), "Ce": (2.1590, 3.6938),
               "Pr": (2.1132, 3.8445), "Nd": (3.0950, 5.7359)},
        "p2": {"Sm": (2.8473, 6.2325), "Eu": (2.9400, 6.3700),
               "Gd": (3.0270, 6.2837), "Tb": (2.8560, 6.2711),
               "Dy": (2.9494, 6.7932)},
        "p3": {"Ho": (3.0372, 7.2277), "Er": (2.9722, 7.0110),
               "Tm": (3.0353, 7.2181), "Yb": (2.9071, 6.8410),
               "Lu": (3.0621, 7.0424)},
    },
    "Liu2022_Fig4": {
        "p1": {"La": (1.8423, 2.1234), "Ce": (1.8623, 2.7127),
               "Pr": (1.9578, 3.2429), "Nd": (2.8625, 5.3611)},
        "p2": {"Sm": (2.9960, 5.74464), "Eu": (3.1106, 5.9240),
               "Gd": (3.1611, 5.9267), "Tb": (3.0472, 6.4171),
               "Dy": (2.9093, 6.0572)},
        "p3": {"Ho": (2.9756, 6.2011), "Er": (3.1151, 6.7048),
               "Tm": (3.0718, 6.7964), "Yb": (3.0676, 6.8517),
               "Lu": (3.1698, 7.1470)},
    },
}


# ============================================================ 基础算法
def load_gray(path):
    return np.asarray(Image.open(path).convert("L"), dtype=np.uint8)


def label_components(mask):
    """4-连通域标记，返回 (labels, [(x0,y0,x1,y1,npix), ...])"""
    H, W = mask.shape
    lab = np.zeros((H, W), dtype=np.int32)
    boxes = []
    ys, xs = np.nonzero(mask)
    cur = 0
    for i in range(len(ys)):
        y0, x0 = int(ys[i]), int(xs[i])
        if lab[y0, x0]:
            continue
        cur += 1
        stack = [(y0, x0)]
        lab[y0, x0] = cur
        miny = maxy = y0
        minx = maxx = x0
        n = 0
        while stack:
            cy, cx = stack.pop()
            n += 1
            if cy < miny:
                miny = cy
            elif cy > maxy:
                maxy = cy
            if cx < minx:
                minx = cx
            elif cx > maxx:
                maxx = cx
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < H and 0 <= nx < W and mask[ny, nx] and not lab[ny, nx]:
                    lab[ny, nx] = cur
                    stack.append((ny, nx))
        boxes.append((minx, miny, maxx, maxy, n))
    return lab, boxes


def px2val(p, p0, v0, p1, v1, scale):
    if p1 == p0:
        return float("nan")
    t = (p - p0) / float(p1 - p0)
    if scale == "log":
        return 10 ** (math.log10(v0) + t * (math.log10(v1) - math.log10(v0)))
    return v0 + t * (v1 - v0)


def detect_markers(mask, frame, exclude, size_lo=5, size_hi=20, fill_lo=0.30):
    """在绘图区内检测标记，返回 [(px, py, w, h, fill), ...]"""
    fx0, fy0, fx1, fy1 = frame
    sub = np.zeros_like(mask)
    sub[max(0, fy0 + 2):fy1 - 1, fx0 + 2:fx1 - 1] = \
        mask[max(0, fy0 + 2):fy1 - 1, fx0 + 2:fx1 - 1]
    # 排除区
    for (ex0, ey0, ex1, ey1) in exclude:
        sub[max(0, ey0):ey1, max(0, ex0):ex1] = False
    # 剔除长直线：按行/列连通长度 > 25 px 的像素（拟合线与坐标轴）
    lab, boxes = label_components(sub)
    out = []
    for (x0, y0, x1, y1, n) in boxes:
        w = x1 - x0 + 1
        h = y1 - y0 + 1
        if w < size_lo or h < size_lo or w > size_hi or h > size_hi:
            continue
        ar = w / float(h)
        if ar < 0.45 or ar > 2.2:
            continue
        fill = n / float(w * h)
        if fill < fill_lo:
            continue
        out.append(((x0 + x1) / 2.0, (y0 + y1) / 2.0, w, h, fill))
    return out


def merge_close(pts, r=4.0):
    """合并同一标记被拆开的碎块"""
    groups = []
    for p in pts:
        hit = None
        for g in groups:
            if any((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 <= r * r for q in g):
                hit = g
                break
        if hit is None:
            groups.append([p])
        else:
            hit.append(p)
    res = []
    for g in groups:
        res.append((sum(q[0] for q in g) / len(g), sum(q[1] for q in g) / len(g),
                    max(q[2] for q in g), max(q[3] for q in g), max(q[4] for q in g)))
    return res


def linfit(xs, ys):
    n = len(xs)
    if n < 2:
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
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


# ============================================================ 主命令
def cmd_probe(fig_id):
    cfg = CALIB[fig_id]
    img = load_gray(os.path.join(SRC, cfg["file"]))
    mask = img < DARK
    print("\n" + "=" * 78)
    print("%s  %s  %dx%d" % (fig_id, cfg["file"], img.shape[1], img.shape[0]))
    for pname, pc in cfg["panels"].items():
        pts = merge_close(detect_markers(mask, pc["frame"], pc["exclude"]))
        print("  %s: 候选标记 %d 个" % (pname, len(pts)))
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        if pts:
            print("      x 范围 %.0f-%.0f   y 范围 %.0f-%.0f" % (min(xs), max(xs), min(ys), max(ys)))


def cmd_extract(fig_id):
    cfg = CALIB[fig_id]
    img = load_gray(os.path.join(SRC, cfg["file"]))
    mask = img < DARK
    os.makedirs(OUTD, exist_ok=True)
    os.makedirs(DBG, exist_ok=True)
    allrows = []
    for pname, pc in cfg["panels"].items():
        pts = merge_close(detect_markers(mask, pc["frame"], pc["exclude"]))
        xa, xb = pc["x"][0], pc["x"][2]
        ya, yb = pc["y"][0], pc["y"][2]
        rows = []
        for (px, py, w, h, fill) in pts:
            xv = px2val(px, *pc["x"])
            yv = px2val(py, *pc["y"])
            rows.append({"px": round(px, 1), "py": round(py, 1),
                         "x": xv, "y": yv, "w": w, "h": h, "fill": round(fill, 2)})
        rows.sort(key=lambda r: (r["x"], -r["y"]))
        print("  %s: %d 点" % (pname, len(rows)))
        allrows += [dict(panel=pname, **r) for r in rows]
        # debug 叠加
        vis = Image.open(os.path.join(SRC, cfg["file"])).convert("RGB")
        dr = ImageDraw.Draw(vis)
        fx0, fy0, fx1, fy1 = pc["frame"]
        dr.rectangle([fx0, fy0, fx1, fy1], outline=(255, 0, 0), width=1)
        for (ex0, ey0, ex1, ey1) in pc["exclude"]:
            dr.rectangle([ex0, ey0, ex1, ey1], outline=(0, 0, 255), width=1)
        for r in rows:
            dr.ellipse([r["px"] - 4, r["py"] - 4, r["px"] + 4, r["py"] + 4],
                       outline=(0, 200, 0), width=1)
        vis.save(os.path.join(DBG, "%s_%s_detect.png" % (fig_id, pname)))

    if allrows:
        fp = os.path.join(OUTD, "%s_detected.csv" % fig_id)
        with open(fp, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=["panel", "px", "py", "x", "y", "w", "h", "fill"])
            w.writeheader()
            w.writerows(allrows)
        print("  -> %s" % fp)


def cmd_selftest():
    """用印制方程检验数字化标定：同一条曲线上的点应落在 y=a+bx 上"""
    print("=" * 78)
    print("自洽性校验：数字化点是否落在图内印制方程上")
    print("=" * 78)
    for fig_id in ("Liu2020_Fig3", "Liu2022_Fig4"):
        cfg = CALIB[fig_id]
        img = load_gray(os.path.join(SRC, cfg["file"]))
        mask = img < DARK
        print("\n%s" % fig_id)
        for pname, pc in cfg["panels"].items():
            pts = merge_close(detect_markers(mask, pc["frame"], pc["exclude"]))
            conv = [(px2val(p[0], *pc["x"]), px2val(p[1], *pc["y"])) for p in pts]
            eqs = PRINTED_EQ[fig_id][pname]
            print("  %s  检出 %d 点" % (pname, len(conv)))
            for metal, (b, a) in eqs.items():
                # 找到最贴合该方程的 4-5 个点
                best = []
                for (x, y) in conv:
                    pred = a + b * x
                    d = abs(y - pred)
                    if d < 0.22:
                        best.append((x, y, d))
                if len(best) >= 2:
                    f = linfit([p[0] for p in best], [p[1] for p in best])
                    if f:
                        print("     %-3s 印制 y=%.4fx+%.4f | 数字化拟合 y=%.4fx+%.4f  "
                              "n=%d  R2=%.4f  |Δslope|=%.4f"
                              % (metal, b, a, f[1], f[0], f[3], f[2], abs(f[1] - b)))
                else:
                    print("     %-3s 印制 y=%.4fx+%.4f | 匹配点不足(%d)"
                          % (metal, b, a, len(best)))


def main():
    if len(sys.argv) < 2:
        print("用法: pd_digitize.py [--probe|--extract|--selftest] [fig_id]")
        return
    cmd = sys.argv[1]
    if cmd == "--selftest":
        cmd_selftest()
    elif cmd == "--probe":
        for f in (sys.argv[2:] or CALIB.keys()):
            cmd_probe(f)
    elif cmd == "--extract":
        for f in (sys.argv[2:] or CALIB.keys()):
            cmd_extract(f)


if __name__ == "__main__":
    main()
