import glob
import os

import pymupdf

cands = glob.glob('F:/偷偷做点东西/scihub/Structure Activity*.pdf')
assert cands, 'not found'
pdf = cands[0]
print('PDF:', pdf)
doc = pymupdf.open(pdf)
out = 'PLAN_E/g33_fig2_structures/figs'
os.makedirs(out, exist_ok=True)
for pi in range(min(4, doc.page_count)):
    p = doc[pi]
    for im in p.get_images(full=True):
        xref = im[0]
        try:
            d = doc.extract_image(xref)
        except ValueError:
            continue
        rects = p.get_image_rects(xref)
        if not rects:
            continue
        r = rects[0]
        f = os.path.join(out, 'p%d_xref%d.%s' % (pi + 1, xref, d['ext']))
        with open(f, 'wb') as fh:
            fh.write(d['image'])
        print('  p%d xref%d %dx%d @(%.0f,%.0f,%.0f,%.0f) -> %s'
              % (pi + 1, xref, d['width'], d['height'],
                 r.x0, r.y0, r.x1, r.y1, f))
