import glob
import os
import re

import pymupdf

OUT = 'PLAN_E/g50_ravi2016_figs'
os.makedirs(os.path.join(OUT, 'figs'), exist_ok=True)
pdf = glob.glob('F:/偷偷做点东西/scihub/Solvent extraction behavior*.pdf')[0]
doc = pymupdf.open(pdf)

for pi in (4, 5):
    page = doc[pi]
    t = page.get_text()
    print('=' * 88)
    print('p%d' % (pi + 1))
    for m in re.finditer(r'(Fig\.\s*\d[^\n]{0,260})', t):
        s = ' '.join(m.group(1).split())
        print('  图注: %s' % s[:250])
    for im in page.get_images(full=True):
        xref = im[0]
        try:
            d = doc.extract_image(xref)
        except ValueError:
            continue
        rects = page.get_image_rects(xref)
        if not rects:
            continue
        r = rects[0]
        if d['width'] < 200 or d['height'] < 150:
            continue
        f = os.path.join(OUT, 'figs', 'p%d_xref%d.%s' % (pi + 1, xref, d['ext']))
        with open(f, 'wb') as fh:
            fh.write(d['image'])
        print('  xref%-4d %dx%d @(%.0f,%.0f,%.0f,%.0f) -> %s'
              % (xref, d['width'], d['height'], r.x0, r.y0, r.x1, r.y1,
                 os.path.basename(f)))
