import glob
import os

import pymupdf

OUT = 'PLAN_E/g76_stamberga_vector/figs'
os.makedirs(OUT, exist_ok=True)
pdf = glob.glob('F:/偷偷做点东西/scihub/stamberga2020_sar.pdf')[0]
doc = pymupdf.open(pdf)
page = doc[3]          # p4
print('p4 %.0fx%.0f pt  drawings=%d  images=%d'
      % (page.rect.width, page.rect.height,
         len(page.get_drawings()), len(page.get_images(full=True))))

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
    f = os.path.join(OUT, 'p4_xref%d.%s' % (xref, d['ext']))
    with open(f, 'wb') as fh:
        fh.write(d['image'])
    print('  xref%-4d %dx%d @(%.0f,%.0f,%.0f,%.0f) -> %s'
          % (xref, d['width'], d['height'], r.x0, r.y0, r.x1, r.y1,
             os.path.basename(f)))

pix = page.get_pixmap(matrix=pymupdf.Matrix(300 / 72.0, 300 / 72.0))
f = os.path.join(OUT, 'page4_300.png')
pix.save(f)
print('-> %s (%dx%d)' % (f, pix.width, pix.height))

# Figure 4 的图注全文
t = " ".join(page.get_text().split())
i = t.find('Figure 4.')
print('\n图注：%s' % t[i:i + 900] if i >= 0 else '(未找到)')
