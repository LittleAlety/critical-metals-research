import glob
import os

import pymupdf

OUT_DIR = 'PLAN_E/g42_liu2022_figs'
os.makedirs(os.path.join(OUT_DIR, 'figs'), exist_ok=True)
cands = glob.glob('PLAN_D/raw/source_pdf/d1ra07020g.pdf')
doc = pymupdf.open(cands[0])
print('Liu 2022：%d 页' % doc.page_count)

for pi in range(doc.page_count):
    page = doc[pi]
    t = page.get_text()
    marks = [kw for kw in ('Fig. 1', 'Fig. 2', 'Fig. 3', 'Fig. 4') if kw in t]
    ims = page.get_images(full=True)
    info = []
    for im in ims:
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
        if w < 300 or h < 200:
            continue
        f = os.path.join(OUT_DIR, 'figs', 'p%d_xref%d.%s' % (pi + 1, xref, d['ext']))
        with open(f, 'wb') as fh:
            fh.write(d['image'])
        info.append('xref%d %dx%d @(%.0f,%.0f,%.0f,%.0f) -> %s'
                    % (xref, w, h, r.x0, r.y0, r.x1, r.y1, os.path.basename(f)))
    if info or marks:
        print('p%d: %s' % (pi + 1, ','.join(marks) or '-'))
        for i in info:
            print('   ', i)
