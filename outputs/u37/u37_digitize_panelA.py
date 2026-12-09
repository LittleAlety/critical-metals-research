# -*- coding: utf-8 -*-
"""
u37_digitize_panelA.py — 精做 panel a（配体 1-4 × 14 镧系）
=====================================================================================
CALIBER_CARD
  C  Context      : 自动全图数字化反复不稳（列定位+配色）。**P0 只需 ≥4 配体 × ≥8 镧系**，
                    panel a 单独即满足（配体 1,2,3,4 × 14 镧系 = 56 观测，同一条件块）。
                    ★ 本轮只精做 panel a：
                      ① x 列由【底部元素标签】检测（已验证 La≈374 … Lu≈812）；
                      ② y 由左轴刻度拟合；
                      ③ 配体颜色用【目视 + v1 连通域】确认的固定值；
                      ④ 像素级颜色匹配（非连通域平均），以分离重叠。
                    ★ 必须用 Table 1 印刷值校验（配体1-4 × La/Sm/Pr/Nd）。
  A  Assumption   : panel a 四配体颜色稳定；元素列等距。
  L. Limitation   : 单一子图；数字化误差 ~±0.05–0.1 log 单位；重叠处可能偏差。
  I  Input        : research/validation/u37/stamberga_fig4.png
  B  Bounds       : research/experimental_tables/u37/
  E  Expectation  : 校验 RMS ≤ 0.12、最大 ≤ 0.25。
  R  Reproduce    : python scripts/u37/u37_digitize_panelA.py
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

X0, X1, Y0, Y1 = 340, 829, 231, 608
LIGS = ['1', '2', '3', '4']
COLORS = {'1': (46, 102, 159), '2': (235, 145, 83),
          '3': (143, 143, 143), '4': (250, 200, 55)}
ELEMENTS = ['La', 'Ce', 'Pr', 'Nd', 'Pm', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy',
            'Ho', 'Er', 'Tm', 'Yb', 'Lu']


def y_calib(a):
    sub = a[Y0:Y1 + 1, X0 - 14:X0 - 1] < 200
    ys = np.where(sub.sum(axis=1) >= 3)[0] + Y0
    g = [[ys[0]]]
    for v in ys[1:]:
        if v - g[-1][-1] <= 6:
            g[-1].append(v)
        else:
            g.append([v])
    cand = np.array([np.mean(x) for x in g])
    cand = cand[(cand >= Y0 - 2) & (cand <= Y1 + 2)]
    if len(cand) > 8:
        t = np.linspace(cand[0], cand[-1], 8)
        cand = np.array(sorted({round(float(cand[np.argmin(abs(cand - q))]), 1)
                                for q in t}))
    return np.polyfit(cand, np.linspace(4, -3, len(cand)), 1)


def x_columns(a):
    """底部元素标签检测列中心"""
    band = a[Y1 + 6:Y1 + 40, X0:X1] < 150
    cf = band.sum(axis=0)
    xs = np.where(cf >= 2)[0] + X0
    g = [[xs[0]]]
    for v in xs[1:]:
        if v - g[-1][-1] <= 4:
            g[-1].append(v)
        else:
            g.append([v])
    centers = [float((x[0] + x[-1]) / 2) for x in g]
    # 剔除轴脊/子图字母(a) 等伪列：保留 360..820 且间距合理
    centers = [c for c in centers if 355 < c < 822]
    # 合并相邻（如 La 的 369/378 分裂）
    merged = []
    for c in centers:
        if merged and c - merged[-1] < 13:
            merged[-1] = (merged[-1] + c) / 2
        else:
            merged.append(c)
    return merged


def main():
    os.makedirs(OUTD, exist_ok=True)
    os.makedirs(OUTV, exist_ok=True)
    img = Image.open(IMG).convert('RGB')
    rgb = np.array(img).astype(np.int16)
    a = np.array(img.convert('L'))
    A = y_calib(a)
    cols = x_columns(a)
    print("y-fit: logD = %.6f*y + %.4f" % (A[0], A[1]))
    print("列(%d): %s" % (len(cols), [round(c, 1) for c in cols]))

    # 期望 15 个元素位；若检测到 14（缺 Pm），按间距补
    if len(cols) == 14:
        dif = np.diff(cols)
        sp = float(np.median(dif))
        # 找最大间隙插入 Pm
        gi = int(np.argmax(dif))
        cols = cols[:gi + 1] + [cols[gi] + sp] + cols[gi + 1:]
        print("补入 Pm 后列(%d): %s" % (len(cols), [round(c, 1) for c in cols]))

    ys, ye = Y0 + 3, Y1 - 2
    leg_y2, leg_x2 = Y0 + 16 + 20 * len(LIGS) + 6, X0 + 125

    rows = []
    for lig in LIGS:
        proto = np.array(COLORS[lig])
        dd = np.sqrt(((rgb - proto) ** 2).sum(axis=2))
        # 灰色配体(3)与浅灰误差棒易混：用更紧容差；其余 55，黄(4) 46
        tol = {'1': 55, '2': 55, '3': 26, '4': 46}[lig]
        cm = dd < tol
        cm[:ys, :] = False; cm[ye:, :] = False
        cm[:, :X0 + 3] = False; cm[:, X1 - 2:] = False
        cm[ys:leg_y2, X0 + 3:leg_x2] = False
        for i, xc in enumerate(cols):
            if i >= len(ELEMENTS):
                break
            lo, hi = int(xc - 10), int(xc + 10)
            band = cm[:, max(lo, 0):hi]
            yy, _ = np.where(band)
            if len(yy) < 8:
                continue
            rows.append(dict(
                panel='a', ligand=lig, element_idx=i, element=ELEMENTS[i],
                logD_digitized=round(float(np.polyval(A, float(np.median(yy)))), 3),
                logD_lo=round(float(np.polyval(A, float(np.percentile(yy, 25)))), 3),
                logD_hi=round(float(np.polyval(A, float(np.percentile(yy, 75)))), 3),
                npix=int(len(yy))))

    p = os.path.join(OUTD, 'U37_PANEL_A_DIGITIZED.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    print("\n-> %s (%d 点)" % (p, len(rows)))
    # 覆盖摘要
    per = {}
    for r in rows:
        per[r['ligand']] = per.get(r['ligand'], 0) + 1
    print("覆盖: %s" % {k: per[k] for k in sorted(per)})
    print("\n前 12 行:")
    for r in rows[:12]:
        print("  %-5s %-3s %+.2f" % (r['ligand'], r['element'], r['logD_digitized']))
    json.dump(dict(yfit=[float(A[0]), float(A[1])], cols=[round(c, 1) for c in cols]),
              open(os.path.join(OUTV, 'panelA_diag.json'), 'w'), indent=1)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())