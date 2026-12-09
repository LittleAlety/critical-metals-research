# -*- coding: utf-8 -*-
"""
u37_digitize_fig4.py — 数字化 Stamberga2020 Figure 4（14 镧系 × 多配体 log D）
=====================================================================================
CALIBER_CARD
  C  Context      : Stamberga2020 (DOI 10.1021/acs.inorgchem.0c02861) Figure 4 是 P0 的独立矩阵：
                    14 个镧系 (La–Lu)、多配体 (1–15)、共同条件 (0.1 M DGA / 3 M HCl /
                    Isopar L + 30 vol% Exxal 13 / 25 °C / 1 h)。
                    ★ 该图为【图像】，必须数字化，且必须标注 `IMAGE_DIGITIZED`。
                    ★ 明确含**右删失**点（配体 3 的 Eu；配体 9 的 Dy、Er–Lu，因完全萃取低于检出限）。
  A  Assumption   : ①y 轴刻度等距线性；②x 轴元素列等距；③图例颜色对应配体顺序。
  L. Limitation   : ①数字化误差 ~±0.05–0.1 log 单位；②重叠标记可能漏检/误检；
                    ③灰色标记（配体 3）与误差棒需按大小区分。
  I  Input        : research/validation/u37/stamberga_fig4.png (200 dpi)
  B  Bounds       : 写 research/experimental_tables/u37/
  E  Expectation  : 长表 CSV（panel, ligand, element, logD_digitized, color, npix）。
  R  Reproduce    : python scripts/u37/u37_digitize_fig4.py
"""
import csv
import io
import json
import os

import numpy as np
from PIL import Image
from scipy import ndimage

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


def grp(idx, gap=3):
    if len(idx) == 0:
        return []
    g = [[idx[0]]]
    for v in idx[1:]:
        if v - g[-1][-1] <= gap:
            g[-1].append(v)
        else:
            g.append([v])
    return [float(np.mean(x)) for x in g]


def y_calib(a, x0, y0, y1):
    """用左轴外侧短刻度拟合 logD = A + B*y"""
    sub = a[y0:y1 + 1, x0 - 14:x0 - 1] < 200
    rf = sub.sum(axis=1)
    ys = np.where(rf >= 3)[0] + y0
    cand = grp(ys, gap=6)
    # 过滤：保留在 y0..y1 内、间距近似均匀的 8 个
    cand = [c for c in cand if y0 - 2 <= c <= y1 + 2]
    if len(cand) < 6:
        return None, cand
    cand = np.array(cand)
    # 期望 8 个刻度(logD=4..-3)，按等距挑选
    if len(cand) > 8:
        # 贪心：取首尾并插值最近的
        y_a, y_b = cand[0], cand[-1]
        target = np.linspace(y_a, y_b, 8)
        sel = [cand[np.argmin(np.abs(cand - t))] for t in target]
        cand = np.array(sorted(set(np.round(sel, 1))))
    logds = np.linspace(4, -3, len(cand))
    # 若首尾不是 4..-3，按均匀间隔推算
    A = np.polyfit(cand, logds, 1)
    resid = np.max(np.abs(np.polyval(A, cand) - logds))
    return A, (cand.tolist(), resid)


def legend_colors(rgb, x0, x1, y0, y1, n_expected):
    """采样图例区（左上）每行有色/灰色 glyph 的颜色，按 y 排序"""
    sub = rgb[y0 + 8:y0 + 8 + 22 * n_expected, x0 + 8:x0 + 110]
    hsv = rgb_to_hsv(sub)
    rows = []
    for r in range(sub.shape[0]):
        line = sub[r]
        sat = hsv[r, :, 1]
        val = hsv[r, :, 2]
        mask = (sat > 0.28) | ((sat < 0.18) & (val > 0.35) & (val < 0.75))
        if mask.sum() >= 6:
            px = line[mask]
            rows.append((r, px.mean(axis=0)))
    # 合并相邻行
    groups = []
    for r, c in rows:
        if groups and r - groups[-1][-1][0] <= 2:
            groups[-1].append((r, c))
        else:
            groups.append([(r, c)])
    cols = []
    for g in groups:
        c = np.mean([x[1] for x in g], axis=0)
        cols.append(c)
    return cols


def rgb_to_hsv(rgb):
    rgb = rgb.astype(np.float64) / 255.0
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx = rgb.max(axis=-1)
    mn = rgb.min(axis=-1)
    df = mx - mn + 1e-12
    h = np.zeros_like(mx)
    m = mx == r
    h[m] = ((g[m] - b[m]) / df[m]) % 6
    m = mx == g
    h[m] = (b[m] - r[m]) / df[m] + 2
    m = mx == b
    h[m] = (r[m] - g[m]) / df[m] + 4
    h = h / 6.0
    s = df / (mx + 1e-12)
    v = mx
    return np.stack([h, s, v], axis=-1)


def nearest_color(c, palette):
    best, bi = 1e9, -1
    for i, p in enumerate(palette):
        d = np.sum((np.array(c) - np.array(p)) ** 2)
        if d < best:
            best, bi = d, i
    return bi, best


def main():
    os.makedirs(OUTD, exist_ok=True)
    os.makedirs(OUTV, exist_ok=True)
    img = Image.open(IMG).convert('RGB')
    rgb = np.array(img)
    a = np.array(img.convert('L'))
    hsv = rgb_to_hsv(rgb)

    rows = []
    diag = {}
    for name, (x0, x1, y0, y1, ligs) in PANELS.items():
        A, info = y_calib(a, x0, y0, y1)
        if A is None:
            print("[%s] Y 标定失败: %s" % (name, info))
            continue
        # 图例颜色
        pal = legend_colors(rgb, x0, x1, y0, y1, len(ligs))
        # 彩色 + 灰色 像素掩膜（绘图区内，排除图例区与边框）
        sat = hsv[..., 1]
        val = hsv[..., 2]
        colored = (sat > 0.30) & (val > 0.25)
        grayish = (sat < 0.16) & (val > 0.35) & (val < 0.72)
        mask = np.zeros(a.shape, bool)
        mask[y0 + 3:y1 - 2, x0 + 3:x1 - 2] = True
        # 挖掉图例区
        mask[y0 + 5:y0 + 20 * len(ligs) + 12, x0 + 5:x0 + 120] = False
        m = (colored | grayish) & mask
        lab, n = ndimage.label(m)
        objs = ndimage.find_objects(lab)
        comps = []
        for i, sl in enumerate(objs, start=1):
            if sl is None:
                continue
            ys, xs = sl
            hgt = ys.stop - ys.start
            wid = xs.stop - xs.start
            area = int((lab[sl] == i).sum())
            if area < 18:          # 太小 → 误差棒/噪声
                continue
            if hgt > 30 or wid > 30:   # 太大 → 合并块，跳过
                continue
            cy = (ys.start + ys.stop) / 2.0
            cx = (xs.start + xs.stop) / 2.0
            reg = rgb[sl][lab[sl] == i]
            mc = reg.mean(axis=0)
            comps.append((cx, cy, mc, area, hgt, wid))
        # 元素列：按 cx 聚类
        if not comps:
            print("[%s] 无标记" % name)
            continue
        cxs = sorted(c[0] for c in comps)
        cols = grp(np.array(cxs), gap=8)
        # 期望 15 个元素位（La..Lu，Pm 可能空）
        diag[name] = dict(yfit=[float(A[0]), float(A[1])], n_comps=len(comps),
                          n_cols=len(cols), cols=[round(c, 1) for c in cols],
                          legend_palette=[[round(float(v), 1) for v in p] for p in pal])
        # 分配
        for (cx, cy, mc, area, hgt, wid) in comps:
            # 元素索引：最近列
            ci = int(np.argmin([abs(cx - c) for c in cols]))
            # 颜色→配体
            if pal:
                li, _ = nearest_color(mc, pal)
                lig = ligs[li] if li < len(ligs) else '?'
            else:
                lig = '?'
            logd = float(np.polyval(A, cy))
            rows.append(dict(panel=name, element_idx=ci,
                             element=ELEMENTS[ci] if ci < len(ELEMENTS) else 'X%d' % ci,
                             ligand=lig, cx=round(cx, 1), cy=round(cy, 1),
                             logD_digitized=round(logd, 3),
                             rgb='%d,%d,%d' % (mc[0], mc[1], mc[2]),
                             npix=area))

    p = os.path.join(OUTD, 'U37_FIG4_DIGITIZED_RAW.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("-> %s (%d 标记)" % (p, len(rows)))

    pj = os.path.join(OUTV, 'fig4_digitize_diag.json')
    json.dump(diag, open(pj, 'w'), indent=1)
    print("-> %s" % pj)

    # 每面板摘要
    print()
    for name in PANELS:
        rr = [r for r in rows if r['panel'] == name]
        print("[%s] n=%d  cols=%s  配体=%s"
              % (name, len(rr), diag.get(name, {}).get('n_cols'),
                 sorted(set(r['ligand'] for r in rr))))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())