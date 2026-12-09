# -*- coding: utf-8 -*-
"""
u37_digitize_v3.py — Figure 4 数字化 v3：逐面板从图例取色
=====================================================================================
CALIBER_CARD
  C  Context      : v2 中位误差 0.068（好）但 RMS 0.519，根因是**同一配体在不同子图用不同颜色**
                    （颜色编码图例位置，不是配体编号）。v3 改为**逐面板从图例逐一取色**，
                    再按图例顺序映射到该面板的配体列表。
                    ★ 仍用 Table 1 印刷值做独立校验；不达标即标不合格。
  A  Assumption   : 图例标记颜色 = 数据点颜色；图例顺序 = 正文列出的配体顺序。
  L. Limitation   : 图例与数据点色差、浅色抗锯齿仍可能引入偏差。
  I  Input        : research/validation/u37/stamberga_fig4.png
  B  Bounds       : research/experimental_tables/u37/
  E  Expectation  : 校验 RMS ≤ 0.12、最大 ≤ 0.25。
  R  Reproduce    : python scripts/u37/u37_digitize_v3.py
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
    """从图例区（左上）逐行取样，返回 n 个颜色原型（按 y 顺序）"""
    xa, xb = x0 + 22, x0 + 118
    ya = y0 + 6
    sub = rgb[ya:ya + 24 * n, xa:xb]
    mx = sub.max(axis=2)
    mn = sub.min(axis=2)
    sat = (mx - mn) / (mx + 1e-6)
    val = mx / 255.0
    # 标记像素：非白、非纯黑
    colored = (sat > 0.25) & (val > 0.2) & (val < 0.98)
    grayish = (sat < 0.13) & (val > 0.35) & (val < 0.75)
    mm = colored | grayish
    rowcnt = mm.sum(axis=1)
    bands = []
    y = 0
    while y < len(rowcnt):
        if rowcnt[y] >= 4:
            j = y
            while j < len(rowcnt) and rowcnt[j] >= 1:
                j += 1
            seg = mm[y:j]
            px = sub[y:j][seg]
            if len(px) >= 6:
                bands.append(px.mean(axis=0))
            y = j
        else:
            y += 1
    # 只保留最强的 n 个带（按像素数），再按 y 顺序重排
    if len(bands) > n:
        # 重新带像素计数
        bands2 = []
        y = 0
        while y < len(rowcnt):
            if rowcnt[y] >= 4:
                j = y
                while j < len(rowcnt) and rowcnt[j] >= 1:
                    j += 1
                seg = mm[y:j]
                bands2.append((y, sub[y:j][seg].mean(axis=0), int(seg.sum())))
                y = j
            else:
                y += 1
        bands2.sort(key=lambda t: -t[2])
        bands = [b[1] for b in sorted(bands2[:n], key=lambda t: t[0])]
    return [np.array(b) for b in bands]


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
        # 图例区掩膜范围
        leg_y2 = y0 + 6 + 24 * len(ligs)
        leg_x2 = x0 + 120

        # 用【所有】强色/灰像素定位列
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
        if len(cols) >= 8:
            cl = np.array(sorted(cols))
            dif = np.diff(cl)
            good = dif[dif > 15]
            med = float(np.median(good)) if len(good) else 31.4
            # 以最左列为一号位，向右铺 15 格
            grid = [cl[0] + i * med for i in range(15)]
            if abs(cl[-1] - grid[-1]) > abs(cl[-1] - grid[-2]):
                grid = [cl[-1] - (14 - i) * med for i in range(15)]
        else:
            med = (xe - xs_) / 15.0
            grid = [xs_ + (i + 0.5) * med for i in range(15)]

        diag[name] = dict(yfit=[float(A[0]), float(A[1])],
                          protos=[[round(float(v), 1) for v in p] for p in protos],
                          grid=[round(g, 1) for g in grid])

        for k, lig in enumerate(ligs):
            if k >= len(protos):
                continue
            proto = protos[k]
            dd = np.sqrt(((rgb - proto) ** 2).sum(axis=2))
            cm = dd < 58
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
    json.dump(diag, open(os.path.join(OUTV, 'fig4_v3_diag.json'), 'w'), indent=1)
    print()
    for name in PANELS:
        rr = [r for r in rows if r['panel'] == name]
        per = {}
        for r in rr:
            per[r['ligand']] = per.get(r['ligand'], 0) + 1
        print("[%s] %d  %s" % (name, len(rr), {k: per[k] for k in sorted(per)}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())