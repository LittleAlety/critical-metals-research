import glob
import os

import pymupdf

OUT = 'PLAN_E/g50_ravi2016_figs'
os.makedirs(os.path.join(OUT, 'figs'), exist_ok=True)
pdf = glob.glob('F:/偷偷做点东西/scihub/Solvent extraction behavior*.pdf')[0]
doc = pymupdf.open(pdf)
page = doc[3]                      # 第 4 页（Fig.1 / Fig.2）
print('页面 %.0f x %.0f pt' % (page.rect.width, page.rect.height))

t = page.get_text()
for kw in ('Fig. 1', 'Fig. 2'):
    i = t.find(kw)
    if i >= 0:
        print('\n[%s 图注] %s' % (kw, ' '.join(t[i:i + 340].split())[:330]))

print('\n--- 图块 ---')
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
    f = os.path.join(OUT, 'figs', 'p4_xref%d.%s' % (xref, d['ext']))
    with open(f, 'wb') as fh:
        fh.write(d['image'])
    print('  xref%-4d %dx%d @(%.0f,%.0f,%.0f,%.0f) -> %s'
          % (xref, d['width'], d['height'], r.x0, r.y0, r.x1, r.y1,
             os.path.basename(f)))
