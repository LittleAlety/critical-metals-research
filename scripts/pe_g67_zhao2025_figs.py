import glob
import os
import re

import pymupdf

OUT = 'PLAN_E/g67_zhao2025_figs'
os.makedirs(os.path.join(OUT, 'figs'), exist_ok=True)
pdf = glob.glob('F:/偷偷做点东西/scihub/zhao2025_net_branched.pdf')[0]
doc = pymupdf.open(pdf)
print('Zhao 2025：%d 页' % doc.page_count)

for pi in range(doc.page_count):
    page = doc[pi]
    t = page.get_text()
    marks = [kw for kw in ('Fig. 1', 'Fig. 2', 'Fig. 3', 'Fig. 4', 'Fig. 5',
                            'Fig. 6', 'Table 1', 'Table 2') if kw in t]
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
        if d['width'] < 250 or d['height'] < 160:
            continue
        f = os.path.join(OUT, 'figs', 'p%d_xref%d.%s' % (pi + 1, xref, d['ext']))
        with open(f, 'wb') as fh:
            fh.write(d['image'])
        info.append('xref%-4d %dx%d @(%.0f,%.0f,%.0f,%.0f)'
                    % (xref, d['width'], d['height'], r.x0, r.y0, r.x1, r.y1))
    if info or marks:
        print('p%d: %s' % (pi + 1, ','.join(marks) or '-'))
        for i in info:
            print('   ', i)

# 找图注全文
print('\n===== 图注 =====')
for pi in range(doc.page_count):
    t = " ".join(doc[pi].get_text().split())
    for m in re.finditer(r'(Fig\.\s*\d+\.[^.]{0,220}\.)', t):
        print('  p%d: %s' % (pi + 1, m.group(1)[:230]))
