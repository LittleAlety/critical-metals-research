"""PLAN D 步骤 A：裁剪四张图的图区，保存为 figure_crops。

只做几何裁剪与记录，不做任何数值读取。
输出：PLAN_D/raw/figure_crops/<fig_id>.png + 裁剪元数据。
"""
import csv
import io
import os
import subprocess
import sys

REPO = r'F:/偷偷做点东西/Critical-Metals-Research-v0.2'
RAW = os.path.join(REPO, 'PLAN_D', 'raw')
PY = r'C:/Users/Little Alety/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe'

# 每张图在 PDF 页面中的近似裁剪框（PDF 坐标，单位 pt，原点左下）
# 这些值由目视渲染结果估算，仅用于「隔离图区」，不用于数值读取。
# 格式: (fig_id, pdf_path, page, x0_pt, y0_pt, x1_pt, y1_pt, note)
CROPS = [
    ('Liu2020_Fig2',
     r'F:/偷偷做点东西/稀土萃取数据集（by lunwen）/s10967-020-07242-1.pdf', 3,
     290, 400, 560, 660,
     'p.411 右上图区；含 14 条曲线 + 内嵌小图'),
    ('Liu2020_Fig3',
     r'F:/偷偷做点东西/稀土萃取数据集（by lunwen）/s10967-020-07242-1.pdf', 5,
     70, 570, 540, 730,
     'p.413 顶部三 panel'),
    ('Liu2022_Fig3',
     r'F:/偷偷做点东西/稀土萃取数据集（by lunwen）/d1ra07020g.pdf', 2,
     290, 60, 570, 300,
     'p.791 右下双 panel + 双 y 轴'),
    ('Liu2022_Fig4',
     r'F:/偷偷做点东西/稀土萃取数据集（by lunwen）/d1ra07020g.pdf', 3,
     60, 60, 560, 260,
     'p.792 底部三 panel'),
]


def main():
    outdir = os.path.join(RAW, 'figure_crops')
    os.makedirs(outdir, exist_ok=True)

    rows = []
    for fig_id, pdf, page, x0, y0, x1, y1, note in CROPS:
        # 用 PyMuPDF（fitz）裁剪；若无则退回整页渲染 + 记录框
        script = f'''
import sys
try:
    import fitz
except ImportError:
    print("NO_FITZ"); sys.exit(0)
doc = fitz.open(r"{pdf}")
p = doc[{page-1}]
clip = fitz.Rect({x0}, {y0}, {x1}, {y1})
pix = p.get_pixmap(matrix=fitz.Matrix(6, 6), clip=clip)
pix.save(r"{os.path.join(outdir, fig_id + '.png')}")
print("OK", pix.width, pix.height)
'''
        r = subprocess.run([PY, '-c', script], capture_output=True, text=True, timeout=120)
        out = (r.stdout or '').strip()
        rows.append(dict(fig_id=fig_id, pdf=os.path.basename(pdf), page=page,
                         x0_pt=x0, y0_pt=y0, x1_pt=x1, y1_pt=y1,
                         result=out, note=note))
        print(f'{fig_id:16s} {out}')

    mp = os.path.join(outdir, '_CROP_MANIFEST.csv')
    with io.open(mp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f'\n已写: {mp}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
