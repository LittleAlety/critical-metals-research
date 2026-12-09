# -*- coding: utf-8 -*-
"""
u37_digitize_v4.py — Figure 4 数字化 v4：修正图例取样与网格起点
=====================================================================================
CALIBER_CARD
  C  Context      : v3 RMS=0.964。两个明确 bug：
                    ① 图例取样只抓到灰色（彩/空心标记像素少，被阈值滤掉）；
                    ② 网格起点把 y 轴当成第一列，导致整体左移一格。
                    ★ v4：图例按等距行（y0+16+20k）逐行取非白像素均值作原型；
                    网格剔除贴近轴脊（|x-x0|<12）的伪列。
  A  Assumption   : ①图例行等距 ~20px；②标记 glyph 在 x0+30..x0+55。
  L. Limitation   : 仍需 Table 1 独立校验；不达标即判不合格。
  I  Input        : research/validation/u37/stamberga_fig4.png
  B  Bounds       : research/experimental_tables/u37/
  E  Expectation  : 校验 RMS ≤ 0.12、最大 ≤ 0.25。
  R  Reproduce    : python scripts/u37/u37_digitize_v4.py
"""
import csv
import io
import json
import os

import numpy as np
from PIL import Image

IMG = os.path.join('research', 'validation', 'u37', 'stamberga_fig4.png')
OUTD = os.path.join('research', 'experimental_tables', 'u37')
OUTV = os.path.join('research', 'validation', 'u37')

PANELS = {
    'a': (340, 829, 231, 608, ['1', '2', '3', '4']),
    'b': (960, 1450, 231, 608, ['1', '3', '4', '5', '6']),
    'c': (340, 829, 663, 1040, ['1', '3', '7', '8']),
    'd': (960, 1450, 663, 1040, ['1', '3', '9', '10']),
    'e': (340, 829, 1097, 1473, ['1', '3', '11']),
    'f': (960, 1450, 1097, 1473, ['1', '3', '12']),
    'g': (340, 829, 1530, 1907, ['1', '2', '13', '14', '15']),
    'h': (960, 1450, 1530, 1907, ['1', '5', '6', '14', '15']),
}
ELEMENTS = ['La', 'Ce', 'Pr', 'Nd', 'Pm', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy',
            'Ho', 'Er', 'Tm', 'Yb', 'Lu']


def y_calib(a, x0, y0, y1):
    sub = a[y0:y1 + 1, x0 - 14:x0 - 1] < 200
    ys = np.where(sub.sum(axis=1) >= 3)[0] + y0
    if len(ys) == 0:
        return None
    g = [[ys[0]]]
    for v in ys[1:]:
        if v - g[-1][-1] <= 6:
            g[-1].append(v)
        else:
            g.append([v])
    cand = np.array([np.mean(x) for x in g])
    cand = cand[(cand >= y0 - 2) & (cand <= y1 + 2)]
    if len(cand) < 6:
        return None
    if len(cand) > 8:
        t = np.linspace(cand[0], cand[-1], 8)
        cand = np.array(sorted({round(float(cand[np.argmin(abs(cand - q))]), 1)
                                for q in t}))
    return np.polyfit(cand, np.linspace(4, -3, len(cand)), 1)


def legend_protos(rgb, x0, y0, n):
    protos = []
    for k in range(n):
        yc = y0 + 16 + 20 * k
        strip = rgb[yc - 7:yc + 7, x0 + 28:x0 + 56].astype(float)
        mx = strip.max(axis=2); mn = strip.min(axis=2)
        sat = (mx - mn) / (mx + 1e-6); val = mx / 255.0
        m = (val < 0.95) & ((sat > 0.20) | ((sat < 0.16) & (val > 0.3) & (val < 0.8)))
        if m.sum() < 4:
            protos.append(None)
            continue
        protos.append(strip[m].mean(axis=0))
    return protos


def main():
    os.makedirs(OUTD, exist_ok=True)
    os.makedirs(OUTV, exist_ok=True)
    img = Image.open(IMG).convert('RGB')
    rgb = np.array(img).astype(np.int16)
    a = np.array(img.convert('L'))

    rows = []
    diag = {}
    for name, (x0, x1, y0, y1, ligs) in PANELS.items():
        A = y_calib(a, x0, y0, y1)
        if A is None:
            print("[%s] y 标定失败" % name)
            continue
        ys, ye = y0 + 3, y1 - 2
        xs_, xe = x0 + 3, x1 - 2
        protos = legend_protos(rgb, x0, y0, len(ligs))
        leg_y2 = y0 + 16 + 20 * len(ligs)
        leg_x2 = x0 + 125

        # 列定位：所有强色/灰像素
        mx = rgb.max(axis=2); mn = rgb.min(axis=2)
        sat = (mx - mn) / (mx + 1e-6); val = mx / 255.0
        anym = (((sat > 0.30) & (val > 0.25)) |
                ((sat < 0.13) & (val > 0.35) & (val < 0.75)))
        anym[:ys, :] = False; anym[ye:, :] = False
        anym[:, :xs_] = False; anym[:, xe:] = False
        anym[ys:leg_y2, xs_:leg_x2] = False
        colhist = anym.sum(axis=0)
        xs_pk = np.where(colhist >= 4)[0]
        cols = []
        if len(xs_pk):
            g = [[xs_pk[0]]]
            for v in xs_pk[1:]:
                if v - g[-1][-1] <= 7:
                    g[-1].append(v)
                else:
                    g.append([v])
            cols = [float(np.mean(x)) for x in g if len(x) <= 25]
        # 剔除贴近轴脊的伪列
        cols = [c for c in cols if (c - x0) > 14 and (x1 - c) > 14]
        if len(cols) >= 8:
            cl = np.array(sorted(cols))
            dif = np.diff(cl)
            good = dif[(dif > 15) & (dif < 60)]
            med = float(np.median(good)) if len(good) else 31.4
            # 用第一个真实列作 La
            grid = [cl[0] + i * med for i in range(15)]
            if abs(cl[-1] - grid[14]) > abs(cl[-1] - grid[13]) and \
               abs(cl[-1] - grid[14]) > 8:
                grid = [cl[-1] - (14 - i) * med for i in range(15)]
        else:
            med = (xe - xs_) / 15.0
            grid = [xs_ + (i + 0.5) * med for i in range(15)]

        diag[name] = dict(yfit=[float(A[0]), float(A[1])],
                          protos=[None if p is None else
                                  [round(float(v), 1) for v in p] for p in protos],
                          grid=[round(g, 1) for g in grid],
                          col0=cols[0] if cols else None,
                          spacing=round(med, 2))

        for k, lig in enumerate(ligs):
            if k >= len(protos) or protos[k] is None:
                continue
            proto = protos[k]
            dd = np.sqrt(((rgb - proto) ** 2).sum(axis=2))
            cm = dd < 55
            cm[:ys, :] = False; cm[ye:, :] = False
            cm[:, :xs_] = False; cm[:, xe:] = False
            cm[ys:leg_y2, xs_:leg_x2] = False
            for i, xc in enumerate(grid):
                lo, hi = int(xc - 9), int(xc + 9)
                band = cm[:, max(lo, 0):hi]
                yy, _ = np.where(band)
                if len(yy) < 8:
                    continue
                rows.append(dict(panel=name, ligand=lig, element_idx=i,
                                 element=ELEMENTS[i] if i < len(ELEMENTS)
                                 else 'X%d' % i,
                                 logD_digitized=round(float(np.polyval(
                                     A, float(np.median(yy)))), 3),
                                 npix=int(len(yy)),
                                 y_px=round(float(np.median(yy)), 1),
                                 x_px=round(xc, 1)))

    p = os.path.join(OUTD, 'U37_FIG4_DIGITIZED.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    print("-> %s (%d 点)" % (p, len(rows)))
    json.dump(diag, open(os.path.join(OUTV, 'fig4_v4_diag.json'), 'w'), indent=1)
    for name in PANELS:
        rr = [r for r in rows if r['panel'] == name]
        per = {}
        for r in rr:
            per[r['ligand']] = per.get(r['ligand'], 0) + 1
        d = diag.get(name, {})
        print("[%s] %d %s  col0=%s sp=%.1f proto0=%s"
              % (name, len(rr), {k: per[k] for k in sorted(per)},
                 d.get('col0'), d.get('spacing', 0),
                 d.get('protos', [None])[0]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())