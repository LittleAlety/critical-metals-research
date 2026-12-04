import glob
import os

import pymupdf

OUT = 'PLAN_E/g67_zhao2025_figs'
os.makedirs(os.path.join(OUT, 'figs'), exist_ok=True)
pdf = glob.glob('F:/偷偷做点东西/scihub/zhao2025_net_branched.pdf')[0]
doc = pymupdf.open(pdf)

for pi in (2, 3):
    page = doc[pi]
    print('p%d  %.0fx%.0f pt  drawings=%d'
          % (pi + 1, page.rect.width, page.rect.height,
             len(page.get_drawings())))
    pix = page.get_pixmap(matrix=pymupdf.Matrix(400 / 72.0, 400 / 72.0))
    f = os.path.join(OUT, 'figs', 'page%d_400.png' % (pi + 1))
    pix.save(f)
    print('   -> %s (%dx%d)' % (f, pix.width, pix.height))
