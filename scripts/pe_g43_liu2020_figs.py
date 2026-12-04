import glob
import os

import pymupdf

OUT_DIR = 'PLAN_E/g43_liu2020_figs'
os.makedirs(os.path.join(OUT_DIR, 'figs'), exist_ok=True)
doc = pymupdf.open('PLAN_D/raw/source_pdf/s10967-020-07242-1.pdf')
print('Liu 2020：%d 页' % doc.page_count)

for pi in range(doc.page_count):
    page = doc[pi]
    t = page.get_text()
    marks = [kw for kw in ('Fig. 1', 'Fig. 2', 'Fig. 3', 'Fig. 4') if kw in t]
    info = []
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
        w, h = d['width'], d['height']
        if w < 300 or h < 150:
            continue
        f = os.path.join(OUT_DIR, 'figs', 'p%d_xref%d.%s' % (pi + 1, xref, d['ext']))
        with open(f, 'wb') as fh:
            fh.write(d['image'])
        info.append('xref%d %dx%d @(%.0f,%.0f,%.0f,%.0f)'
                    % (xref, w, h, r.x0, r.y0, r.x1, r.y1))
    if info or marks:
        print('p%d: %s' % (pi + 1, ','.join(marks) or '-'))
        for i in info:
            print('   ', i)
