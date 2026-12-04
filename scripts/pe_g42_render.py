import glob
import os

import pymupdf

OUT_DIR = 'PLAN_E/g42_ravi2016_figs'
os.makedirs(os.path.join(OUT_DIR, 'figs'), exist_ok=True)
cands = glob.glob('F:/偷偷做点东西/scihub/Solvent extraction behavior*.pdf')
doc = pymupdf.open(cands[0])
page = doc[3]                      # 第 4 页
print('页面 %.1f x %.1f pt' % (page.rect.width, page.rect.height))

# 渲染整页 300dpi
pix = page.get_pixmap(matrix=pymupdf.Matrix(300 / 72.0, 300 / 72.0))
f_full = os.path.join(OUT_DIR, 'figs', 'page4_300.png')
pix.save(f_full)
print('整页 -> %s (%dx%d)' % (f_full, pix.width, pix.height))

# 列出矢量文本块（坐标轴标签可能在矢量里）
d = page.get_text('dict')
for blk in d['blocks']:
    if blk.get('type') != 0:
        continue
    for line in blk['lines']:
        for sp in line['spans']:
            tx = sp['text'].strip()
            if tx:
                b = sp['bbox']
                print('  文本 %-14s @(%.0f,%.0f)-(%.0f,%.0f)'
                      % (tx[:14], b[0], b[1], b[2], b[3]))
