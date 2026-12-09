#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g107_modga_extract.py — Narita 2013 三酸 E%(酸度) 的确定性提取（修正面板几何）
=====================================================================================
CALIBER_CARD
  C  Context      : 修正后的版面几何（由文本层刻度标签实测）：
                    **每页两个面板左右并排**：(A) 前向萃取（左，x≈110–240）、
                    (B) 反萃（右，x≈300–430）；y 刻度均为 546（100%）→ 648（0%）。
                    **x 为对数轴**：0.1 / 1 / 10 的标签中心。
                    **标记按形状区分**（同色黑）：**实心 4 段（菱形）** vs **空心 0 段（圆）**。
  A  Assumption   : ①标定用文本层标签最小二乘；②**面板 A 限定** x∈[105,245] 且 y∈[535,665]；
                    ③两类标记分别对应 Nd/Dy（归属由「Dy 的 E% 更高」这一原文断言检验）；
                    ④**自校验**：①y 残差 ≈0；②x 三点共线性；③归属检验：
                    原文「E% for Dy(III) is higher than that for Nd(III) in all systems」
                    ⇒ 取平均 E% 更高的那组为 Dy。
  L  Limitation   : ①E% ≠ D；②只有 Nd/Dy 两个金属；③若两类标记在某酸中混淆则标注。
  I  Input        : jstage_serdj_2013 PDF p3/p4/p5
  B  Bounds       : 只读；输出
  E  Expectation  : 三酸 × 两金属的 E%(酸度)
  R  Reproduce    : python scripts/pe_g107_modga_extract.py
"""
import glob
import json
import math
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g106_modga_acids'
PAGES = {3: 'HNO3', 4: 'HCl', 5: 'H2SO4'}
YTICK = ('0', '20', '40', '60', '80', '100')
XTICK = ('0.1', '1', '10')


def fit(pts):
    n = len(pts)
    sx = sum(p[0] for p in pts); sy = sum(p[1] for p in pts)
    sxx = sum(p[0] ** 2 for p in pts); sxy = sum(p[0] * p[1] for p in pts)
    den = n * sxx - sx ** 2
    a = (n * sxy - sx * sy) / den
    b = (sy - a * sx) / n
    return a, b, max(abs(a * p[0] + b - p[1]) for p in pts)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/jstage_serdj_2013*.pdf')[0]
    doc = pymupdf.open(pdf)
    out = {}

    for pno, acid in PAGES.items():
        page = doc[pno - 1]
        print("=" * 96)
        print("★ p%d —— %s" % (pno, acid))
        print("=" * 96)

        # ---- 文本层刻度（限制在 (A) 面板区域）----
        spans = []
        d = page.get_text('dict')
        for blk in d['blocks']:
            if blk.get('type') != 0:
                continue
            for line in blk['lines']:
                for sp in line['spans']:
                    t = sp['text'].strip()
                    if t:
                        spans.append((t, sp['bbox']))

        ypts, xpts = [], []
        for t, bb in spans:
            cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
            # y 刻度：在 (A) 面板左侧（x<130）且 y 在 535..665
            if t in YTICK and bb[0] < 130 and 530 <= cy <= 670:
                ypts.append((cy, float(t)))
            # x 刻度：y≈657..660 且 x<250（(A) 面板下方）
            if t in XTICK and 650 <= cy <= 665 and bb[0] < 250:
                xpts.append((cx, math.log10(float(t))))

        if len(ypts) < 4 or len(xpts) < 3:
            print("  ★ 刻度不足 y=%d x=%d" % (len(ypts), len(xpts)))
            continue
        ya, yb, yres = fit(ypts)
        xa, xb, xres = fit(xpts)
        print("  y 标定：E%% = %.5f·y + %.3f（%d 点，残差 %.5f）"
              % (ya, yb, yres, len(ypts)))
        print("  x 标定：log10[C] = %.6f·x + %.4f（%d 点，残差 %.5f）"
              % (xa, xb, xres, len(xpts)))

        # ---- 标记（(A) 面板，按形状分两类）----
        groups = {'filled_diamond': [], 'open_circle': [], 'other': []}
        for dr in page.get_drawings():
            r = dr['rect']
            w, h = r.width, r.height
            if not (5.0 <= w <= 7.0 and 5.0 <= h <= 7.0):
                continue
            cx, cy = r.x0 + w / 2, r.y0 + h / 2
            if not (105 <= cx <= 245 and 535 <= cy <= 665):
                continue
            segs = sum(1 for it in dr['items'] if it[0] == 'l')
            if dr.get('fill') and segs >= 3:
                groups['filled_diamond'].append((cx, cy))
            elif (not dr.get('fill')) and segs == 0:
                groups['open_circle'].append((cx, cy))
            else:
                groups['other'].append((cx, cy))

        for k, v in groups.items():
            print("  标记 %-16s %d 个" % (k, len(v)))

        # ---- 转换 ----
        series = {}
        for k in ('filled_diamond', 'open_circle'):
            pts = []
            for cx, cy in sorted(groups[k], key=lambda p: p[0]):
                E = ya * cy + yb
                C = 10 ** (xa * cx + xb)
                if -5 <= E <= 110 and 0.05 <= C <= 20:
                    pts.append((round(C, 2), round(E, 1)))
            series[k] = pts
            print("\n  %s（%d 点）：" % (k, len(pts)))
            for C, E in pts:
                print("     [酸]=%-6.2f M  E%%=%.1f" % (C, E))

        # ---- 归属检验（原文：Dy 的 E% 更高）----
        means = {}
        for k, pts in series.items():
            if pts:
                means[k] = sum(e for _, e in pts) / len(pts)
        print("\n  平均 E%%：%s" % {k: round(v, 1) for k, v in means.items()})
        if len(means) == 2:
            hi = max(means, key=means.get)
            lo = min(means, key=means.get)
            assign = {hi: 'Dy(III)', lo: 'Nd(III)'}
            print("  ★ 归属（按原文「Dy 的 E% 高于 Nd」）：%s → Dy；%s → Nd"
                  % (hi, lo))
        else:
            assign = {}

        out[acid] = {'calib': {'y': [ya, yb, yres], 'x': [xa, xb, xres]},
                     'series': {assign.get(k, k): v for k, v in series.items()},
                     'means': means}

    fp = os.path.join(OUT_DIR, 'modga_three_acids.json')
    with open(fp, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("\n-> %s" % fp)


if __name__ == "__main__":
    raise SystemExit(main())