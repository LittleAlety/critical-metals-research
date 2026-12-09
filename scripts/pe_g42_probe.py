import glob
import os

import pymupdf

OUT_DIR = 'PLAN_E/g42_ravi2016_figs'
os.makedirs(os.path.join(OUT_DIR, 'figs'), exist_ok=True)
cands = glob.glob('F:/偷偷做点东西/scihub/Solvent extraction behavior*.pdf')
pdf = cands[0]
doc = pymupdf.open(pdf)

for pi in range(doc.page_count):
    t = doc[pi].get_text()
    marks = [kw for kw in ('Fig. 1', 'Fig. 2', 'Fig. 3', 'Fig. 4') if kw in t]
    nd = len(doc[pi].get_drawings())
    print('p%d: %-22s drawings=%d' % (pi + 1, ','.join(marks) or '-', nd))
