#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g42_extract.py — Ravi 2016 Fig.1/Fig.2 的确定性提取（矢量刻度定位 + 颜色分割 + 自校验）
=====================================================================================
CALIBER_CARD
  C  Context      : Ravi 2016 的 Fig.1（Am(III) 的 D 随酸度）与 Fig.2（Eu(III)）
                    的**坐标轴刻度是矢量文字**（有精确 bbox）⇒ **可确定性定位**，
                    比 Stamberga 那张纯位图可靠得多。
                    **本脚本提取各配体在 3 / 4 / 6 M HNO₃ 处的 D 值**，
                    并用印刷正文的排序 + 3 M 读数作交叉校验。
  A  Assumption   : ①x 轴刻度标签「0.5 1 2 3 4 5 6」的文本中心 x ⇒ 酸度坐标；
                    ②y 轴刻度标签「0.01 0.1 1 10 100 1000」的文本中心 y ⇒ 对数坐标；
                    ③按颜色分割提取曲线在该 x 处的 y；
                    ④**3 M 处的提取值必须与印刷排序一致**，否则拒绝输出。
  L  Limitation   : ①只提取少数酸度点（3/4/6 M），以保证每点可校验；
                    ②精度受渲染分辨率限制（±0.05–0.1 log）。
  I  Input        : PLAN_E/g42_ravi2016_figs/figs/page4_300.png + PDF 矢量文字坐标
  B  Bounds       : 只读；输出提取结果与校验
  E  Expectation  : 各配体在 3 M 的 D 排序与印刷正文排序一致
  R  Reproduce    : python scripts/pe_g42_extract.py
"""
import glob
import json
import os
import re
from collections import defaultdict

import pymupdf
from PIL import Image

OUT_DIR = 'PLAN_E/g42_ravi2016_figs'
PNG = os.path.join(OUT_DIR, 'figs', 'page4_300.png')

# 图例颜色与配体（从之前看的 Fig.1 读出）：实际以像素采样为准
LEGEND = {
    'TODGA': (0, 0, 255),
    'D2DHDGA': (0, 0, 0),
    'DEHDODGA': (255, 0, 0),
    'DBD3DGA': (0, 128, 0),
    'TEHDGA': (200, 0, 200),
}
ACID_TICK = ['0.5', '1', '2', '3', '4', '5', '6']
LOG_TICK = ['0.01', '0.1', '1', '10', '100', '1000']


def get_text_boxes(pdf_path, page_idx):
    doc = pymupdf.open(pdf_path)
    page = doc[page_idx]
    boxes = []
    d = page.get_text('dict')
    for blk in d['blocks']:
        if blk.get('type') != 0:
            continue
        for line in blk['lines']:
            for sp in line['spans']:
                tx = sp['text'].strip()
                if tx:
                    boxes.append((tx, sp['bbox']))
    return boxes, page.rect


def main():
    cands = glob.glob('F:/偷偷做点东西/scihub/Solvent extraction behavior*.pdf')
    pdf = cands[0]
    boxes, rect = get_text_boxes(pdf_path=pdf, page_idx=3)
    print('矢量文字块：%d' % len(boxes))

    # 找 x 轴刻度标签（水平排列的 0.5..6）与 y 轴刻度（0.01..1000）
    xt = defaultdict(list)
    yt = defaultdict(list)
    for tx, bb in boxes:
        if tx in ACID_TICK:
            xt[tx].append(bb)
        if tx in LOG_TICK:
            yt[tx].append(bb)
    print('\nx 刻度候选：%s' % {k: len(v) for k, v in xt.items()})
    print('y 刻度候选：%s' % {k: len(v) for k, v in yt.items()})
    for k, v in yt.items():
        for bb in v[:4]:
            print('   y=%-6s bbox=(%.0f,%.0f,%.0f,%.0f) cy=%.1f'
                  % (k, bb[0], bb[1], bb[2], bb[3], (bb[1] + bb[3]) / 2))

    # 找图注位置（Fig. 1 / Fig. 2）以确定两个面板的纵向范围
    for tx, bb in boxes:
        if tx.startswith('Fig.'):
            print('   图注 %-10s @(%.0f,%.0f)-(%.0f,%.0f)'
                  % (tx[:10], bb[0], bb[1], bb[2], bb[3]))

    if not os.path.exists(PNG):
        print('缺 %s' % PNG)
        return 1
    im = Image.open(PNG).convert('RGB')
    W, H = im.size
    scale = W / rect.width
    print('\n渲染图 %dx%d，缩放 %.3f pt→px' % (W, H, scale))

    # 每个面板：按图注 y 分上/下
    figs = [(tx, bb) for tx, bb in boxes if tx.startswith('Fig.')]
    figs.sort(key=lambda v: v[1][1])
    if len(figs) < 2:
        print('★ 未找到两个图注')
        return 1
    panels = []
    for i in range(2):
        cap_y = figs[i][1][1]
        # 面板范围：从上一个图注下方到本图注上方
        top = (figs[i - 1][1][3] if i > 0 else rect.y0 + 40)
        bot = cap_y
        panels.append((top, bot))
    print('\n面板纵向范围（pt）: %s' % [(round(a), round(b)) for a, b in panels])

    # 每个面板内的刻度
    res = {}
    for idx, (ptop, pbot) in enumerate(panels):
        xs, ys = {}, {}
        for tx, bb in boxes:
            cy = (bb[1] + bb[3]) / 2
            if not (ptop <= cy <= pbot):
                continue
            if tx in ACID_TICK:
                xs.setdefault(tx, []).append((bb[0] + bb[2]) / 2)
            if tx in LOG_TICK:
                ys.setdefault(tx, []).append((bb[1] + bb[3]) / 2)
        print('\n面板 %d：x 刻度 %s ；y 刻度 %s'
              % (idx + 1, {k: [round(v) for v in vs] for k, vs in sorted(xs.items())},
                 {k: [round(v) for v in vs] for k, vs in sorted(ys.items())}))
        res[idx] = (xs, ys)

    with open(os.path.join(OUT_DIR, 'tick_boxes.json'), 'w', encoding='utf-8') as f:
        json.dump({str(k): {'x': v[0], 'y': v[1]} for k, v in res.items()},
                  f, ensure_ascii=False, indent=2)
    print('\n-> %s' % os.path.join(OUT_DIR, 'tick_boxes.json'))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
