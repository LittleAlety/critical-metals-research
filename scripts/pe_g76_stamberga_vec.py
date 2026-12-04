import glob
import os
import re

import pymupdf

OUT = 'PLAN_E/g76_stamberga_vector'
os.makedirs(os.path.join(OUT, 'figs'), exist_ok=True)
pdf = glob.glob('F:/偷偷做点东西/scihub/stamberga2020_sar.pdf')[0]
doc = pymupdf.open(pdf)
print('Stamberga 2020：%d 页  %s' % (doc.page_count, os.path.basename(pdf)))

for pi in range(doc.page_count):
    page = doc[pi]
    t = page.get_text()
    marks = [kw for kw in ('Fig. 1', 'Fig. 2', 'Fig. 3', 'Fig. 4', 'Fig. 5',
                            'Figure 4') if kw in t]
    nd = len(page.get_drawings())
    nimg = len(page.get_images(full=True))
    if marks or (nd > 20 and nimg < 3):
        print('  p%-3d %-22s drawings=%-5d images=%d'
              % (pi + 1, ','.join(marks) or '-', nd, nimg))

# 图注全文
print('\n===== 图注 =====')
for pi in range(doc.page_count):
    t = " ".join(doc[pi].get_text().split())
    for m in re.finditer(r'(Fig(?:ure)?\.?\s*\d[^\n]{0,200}?\.)', t):
        s = ' '.join(m.group(1).split())
        print('  p%d: %s' % (pi + 1, s[:210]))
