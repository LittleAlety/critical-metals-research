import glob
import os

import pymupdf

OUT = 'PLAN_E/g67_zhao2025_figs/figs'
os.makedirs(OUT, exist_ok=True)
pdf = glob.glob('F:/偷偷做点东西/scihub/zhao2025_net_branched.pdf')[0]
doc = pymupdf.open(pdf)
page = doc[2]
# Figure 5 的坐标框 x[323..513] y[550..688]（pt，向下为 y 增）
# 裁剪时留出左侧刻度标签与底部元素标签
clip = pymupdf.Rect(300, 535, 530, 715)
pix = page.get_pixmap(matrix=pymupdf.Matrix(500 / 72.0, 500 / 72.0), clip=clip)
f = os.path.join(OUT, 'fig5_crop500.png')
pix.save(f)
print('-> %s (%dx%d)' % (f, pix.width, pix.height))

# 同时裁剪左栏 Figure 4（对照用）
clip2 = pymupdf.Rect(85, 535, 315, 715)
pix2 = page.get_pixmap(matrix=pymupdf.Matrix(500 / 72.0, 500 / 72.0), clip=clip2)
f2 = os.path.join(OUT, 'fig4_crop500.png')
pix2.save(f2)
print('-> %s (%dx%d)' % (f2, pix2.width, pix2.height))
