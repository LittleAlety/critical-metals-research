# -*- coding: utf-8 -*-
"""
u37_digitize_v2.py — Figure 4 像素级数字化（v2，修正重叠问题）
=====================================================================================
CALIBER_CARD
  C  Context      : v1 用「连通域平均色」导致重叠标记（如配体3灰三角与配体4黄三角）
                    合并成混合色块，颜色误判，校验 RMS=0.668 不合格。
                    ★ v2 改为**像素级颜色原型分类**：每个像素按 RGB 最近原型归类，
                    再按 (元素列, 配体) 取 y 中位数 ⇒ 重叠处两色像素仍可分别归属。
                    ★ 元素列由「所有强色像素的 x 直方图峰」自动定位并拟合等距网格。
  A  Assumption   : ①各配体在原图中颜色稳定；②元素列等距；③y 轴线性。
  L. Limitation   : ①像素级分类对浅色/抗锯齿敏感；②重叠严重处仍可能偏差；
                    ③必须用 Table 1 印刷值独立校验（见 u37_validate_digitization.py）。
  I  Input        : research/validation/u37/stamberga_fig4.png
  B  Bounds       : 写 research/experimental_tables/u37/
  E  Expectation  : 每个 (panel, ligand, element) 至多一个 logD；覆盖率与校验 RMS 达标。
  R  Reproduce    : python scripts/u37/u37_digitize_v2.py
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

# 配体颜色原型（RGB，来自 v1 诊断 + 目视）
PROTOS = {
    '1': (46, 102, 159),    # 深蓝实心圆
    '2': (235, 145, 83),    # 橙空心圆
    '3': (143, 143, 143),   # 灰实心三角
    '4': (250, 200, 55),    # 黄空心三角
}


def y_calib(a, x0, y0, y1):
    sub = a[y0:y1 + 1, x0 - 14:x0 - 1] < 200
    rf = sub.sum(axis=1)
    ys = np.where(rf >= 3)[0] + y0
    if len(ys) == 0:
        return None
    # 聚类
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
    logds = np.linspace(4, -3, len(cand))
    return np.polyfit(cand, logds, 1)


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
        # 绘图区掩膜（排除图例）
        ys, ye = y0 + 3, y1 - 2
        xs_, xe = x0 + 3, x1 - 2

        # ---- 1. 用配体1(蓝)像素定位元素列 ----
        p1 = np.array(PROTOS['1'])
        d1 = np.sqrt(((rgb - p1) ** 2).sum(axis=2))
        blue = (d1 < 55)
        blue[:ys, :] = False; blue[ye:, :] = False
        blue[:, :xs_] = False; blue[:, xe:] = False
        # 排除图例
        blue[ys:ys + 20 * len(ligs) + 14, xs_:xs_ + 115] = False
        colhist = blue.sum(axis=0)
        xs_pk = np.where(colhist >= 4)[0]
        cols = []
        if len(xs_pk):
            g = [[xs_pk[0]]]
            for v in xs_pk[1:]:
                if v - g[-1][-1] <= 6:
                    g[-1].append(v)
                else:
                    g.append([v])
            cols = [float(np.mean([p for p in grp_])) for grp_ in g]
        # 拟合等距网格：取最左与最右作为 La,Lu
        if len(cols) >= 8:
            cl = np.array(sorted(cols))
            # 去除异常首尾（可能是 y 轴残留），用中位间距
            dif = np.diff(cl)
            med = np.median(dif[dif > 10]) if (dif > 10).any() else 31.4
            grid = [cl[0] + i * med for i in range(15)]
            # 校正：若 cl[-1] 更接近第15格
            if abs(cl[-1] - grid[14]) > abs(cl[-1] - grid[13]):
                grid = [cl[-1] - (14 - i) * med for i in range(15)]
        else:
            med = (xe - xs_) / 15.0
            grid = [xs_ + (i + 0.5) * med for i in range(15)]

        diag[name] = dict(yfit=[float(A[0]), float(A[1])],
                          n_cols_raw=len(cols),
                          grid=[round(g, 1) for g in grid])

        # ---- 2. 每个配体 × 元素：像素级颜色匹配 ----
        for lig in ligs:
            if lig not in PROTOS:
                continue
            proto = np.array(PROTOS[lig])
            dd = np.sqrt(((rgb - proto) ** 2).sum(axis=2))
            tol = 60 if lig != '4' else 48   # 黄色与橙色接近，收紧
            cm = dd < tol
            cm[:ys, :] = False; cm[ye:, :] = False
            cm[:, :xs_] = False; cm[:, xe:] = False
            cm[ys:ys + 20 * len(ligs) + 14, xs_:xs_ + 115] = False
            for i, xc in enumerate(grid):
                lo, hi = int(xc - 9), int(xc + 9)
                band = cm[:, max(lo, 0):hi]
                yy, _ = np.where(band)
                if len(yy) < 8:
                    continue
                ymed = float(np.median(yy))
                logd = float(np.polyval(A, ymed))
                rows.append(dict(panel=name, ligand=lig,
                                 element_idx=i,
                                 element=ELEMENTS[i] if i < len(ELEMENTS)
                                 else 'X%d' % i,
                                 logD_digitized=round(logd, 3),
                                 npix=int(len(yy)),
                                 y_px=round(ymed, 1),
                                 x_px=round(xc, 1)))

    p = os.path.join(OUTD, 'U37_FIG4_DIGITIZED.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("-> %s (%d 点)" % (p, len(rows)))

    json.dump(diag, open(os.path.join(OUTV, 'fig4_v2_diag.json'), 'w'), indent=1)

    print()
    for name in PANELS:
        rr = [r for r in rows if r['panel'] == name]
        per = {}
        for r in rr:
            per.setdefault(r['ligand'], 0)
            per[r['ligand']] += 1
        print("[%s] total=%d  %s" % (name, len(rr),
                                     {k: v for k, v in sorted(per.items())}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())