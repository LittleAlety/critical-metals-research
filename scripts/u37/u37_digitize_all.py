# -*- coding: utf-8 -*-
"""
u37_digitize_all.py — Figure 4 全 8 子图数字化（15 配体 × 14 镧系）
=====================================================================================
CALIBER_CARD
  C  Context      : panel a 单图管线已用 Table 1 校验通过（14/15 |Δ|≤0.044，唯一残差
                    ligand3-Nd 系原文 D_Nd 印刷错误，Figure 4 与 SF 均支持数字化值）。
                    ★ 扩展到全部 8 子图：逐子图由【底部元素标签】定列、由【目视确认的
                    图例配色】做像素级匹配。颜色按子图给出（同色不同配体不在同图共现）。
  A  Assumption   : 配色稳定；元素列等距；同一配体在多子图重复出现（1,3）应一致（可自校验）。
  L. Limitation   : 数字化误差 ~±0.05–0.1 log；重叠/浅色仍可能偏差；需 Table 1 外部校验。
  I  Input        : research/validation/u37/stamberga_fig4.png
  B  Bounds       : research/experimental_tables/u37/
  E  Expectation  : 覆盖 15 配体；ligand1 跨子图一致；panel a 对 Table1 校验通过。
  R  Reproduce    : python scripts/u37/u37_digitize_all.py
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

# 颜色（目视确认）
COL = {
    '1': (46, 102, 159),    '2': (235, 145, 83),  '3': (143, 143, 143),
    '4': (250, 200, 55),    '5': (35, 110, 65),   '6': (150, 200, 235),
    '7': (100, 170, 90),    '8': (140, 60, 160),  '9': (232, 197, 165),
    '10': (30, 150, 80),    '11': (45, 45, 45),   '12': (40, 190, 200),
    '13': (80, 140, 200),   '14': (130, 130, 130), '15': (240, 140, 200),
}
# 灰色/黑色收紧容差，避免误差棒(浅灰)与轴(黑)
TOL = {'1': 55, '2': 55, '3': 26, '4': 46, '5': 48, '6': 42, '7': 48,
       '8': 55, '9': 28, '10': 48, '11': 34, '12': 50, '13': 46,
       '14': 26, '15': 46}

PANELS = {
    'a': (340, 829, 231, 608, ['1', '2', '3', '4']),
    'b': (960, 1450, 231, 608, ['1', '3', '4', '5', '6']),
    'c': (340, 829, 663, 1040, ['1', '3', '7', '8']),
    'd': (960, 1450, 663, 1040, ['1', '3', '9', '10']),
    'e': (340, 829, 1097, 1473, ['1', '3', '11']),
    'f': (960, 1450, 1097, 1473, ['1', '3', '12']),
    'g': (340, 829, 1530, 1907, ['1', '2', '13', '14', '15']),
    'h': (960, 1450, 1530, 1907, ['5', '6', '14', '15']),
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


def x_columns(a, x0, x1, y1):
    band = a[y1 + 6:y1 + 40, x0:x1] < 150
    cf = band.sum(axis=0)
    xs = np.where(cf >= 2)[0] + x0
    if len(xs) == 0:
        return []
    g = [[xs[0]]]
    for v in xs[1:]:
        if v - g[-1][-1] <= 4:
            g[-1].append(v)
        else:
            g.append([v])
    centers = [float((x[0] + x[-1]) / 2) for x in g]
    centers = [c for c in centers if x0 + 12 < c < x1 - 8]
    merged = []
    for c in centers:
        if merged and c - merged[-1] < 13:
            merged[-1] = (merged[-1] + c) / 2
        else:
            merged.append(c)
    # 若 14 个，补 Pm
    if len(merged) == 14:
        dif = np.diff(merged)
        sp = float(np.median(dif))
        gi = int(np.argmax(dif))
        merged = merged[:gi + 1] + [merged[gi] + sp] + merged[gi + 1:]
    return merged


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
        cols = x_columns(a, x0, x1, y1)
        if A is None or len(cols) < 10:
            print("[%s] 标定失败 y=%s cols=%d" % (name, A is not None, len(cols)))
            continue
        ys, ye = y0 + 3, y1 - 2
        leg_y2 = y0 + 16 + 20 * len(ligs) + 6
        leg_x2 = x0 + 125
        diag[name] = dict(yfit=[float(A[0]), float(A[1])],
                          ncols=len(cols),
                          cols=[round(c, 1) for c in cols])
        for lig in ligs:
            proto = np.array(COL[lig])
            dd = np.sqrt(((rgb - proto) ** 2).sum(axis=2))
            cm = dd < TOL[lig]
            cm[:ys, :] = False; cm[ye:, :] = False
            cm[:, :x0 + 3] = False; cm[:, x1 - 2:] = False
            cm[ys:leg_y2, x0 + 3:leg_x2] = False
            for i, xc in enumerate(cols):
                if i >= len(ELEMENTS):
                    break
                lo, hi = int(xc - 10), int(xc + 10)
                band = cm[:, max(lo, 0):hi]
                yy, _ = np.where(band)
                if len(yy) < 8:
                    continue
                rows.append(dict(panel=name, ligand=lig, element_idx=i,
                                 element=ELEMENTS[i],
                                 logD_digitized=round(float(np.polyval(
                                     A, float(np.median(yy)))), 3),
                                 npix=int(len(yy)),
                                 y_px=round(float(np.median(yy)), 1)))
    p = os.path.join(OUTD, 'U37_FIG4_DIGITIZED_ALL.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    print("-> %s (%d 点)" % (p, len(rows)))
    json.dump(diag, open(os.path.join(OUTV, 'fig4_all_diag.json'), 'w'), indent=1)

    # 每配体覆盖
    from collections import defaultdict
    byl = defaultdict(set)
    for r in rows:
        byl[r['ligand']].add(r['element'])
    print("\n配体覆盖（元素数）:")
    for lig in sorted(byl, key=lambda x: int(x)):
        print("  ligand %-2s : %2d 元素" % (lig, len(byl[lig])))

    # 跨子图一致性：ligand 1 在 a,b,c,d,e,f,g 都出现
    print("\n跨子图一致性（ligand 1，同一元素不同 panel 的 logD 差异）:")
    l1 = defaultdict(dict)
    for r in rows:
        if r['ligand'] == '1':
            l1[r['element']][r['panel']] = r['logD_digitized']
    devs = []
    for el, pd in l1.items():
        if len(pd) >= 2:
            v = list(pd.values())
            devs.append(max(v) - min(v))
    if devs:
        print("  可比较元素 %d 个；跨 panel 极差 中位=%.3f 最大=%.3f"
              % (len(devs), float(np.median(devs)), float(np.max(devs))))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())