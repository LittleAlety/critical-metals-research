# -*- coding: utf-8 -*-
"""
u37_extract_text.py — 抽取指定 PDF 的全文到 processed_literature
=====================================================================================
CALIBER_CARD
  C  Context      : PLAN U3.7 要求区分「直接测量 / 图像数字化 / 二次文献转录」，
                    且不得仅依赖 OCR 判断结构、上下标、检测限。先把文本层导出，
                    人工复核后再转录。
  A  Assumption   : PDF 有文本层（已在 inventory 中确认）。
  L. Limitation   : ①文本层可能丢失上下标；②表格列对齐可能错乱，必须人工核对。
  I  Input        : ../scihub/<pdf>
  B  Bounds       : 只写 research/processed_literature/u37/
  E  Expectation  : 每页文本文件 + 全文文件，便于 grep 检索。
  R  Reproduce    : python scripts/u37/u37_extract_text.py <pdf_filename>
"""
import io
import os
import sys

OUT = os.path.join('research', 'processed_literature', 'u37')


def main():
    if len(sys.argv) < 2:
        print("usage: u37_extract_text.py <pdf_filename>")
        return 1
    fn = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    cand = [os.path.join('../scihub', fn), os.path.join('scihub', fn)]
    src = next((c for c in cand if os.path.exists(c)), None)
    if not src:
        print("NOT FOUND: %s" % fn)
        return 1
    import pymupdf
    doc = pymupdf.open(src)
    base = os.path.splitext(fn)[0][:60].replace(' ', '_')
    pages_dir = os.path.join(OUT, base)
    os.makedirs(pages_dir, exist_ok=True)
    full = []
    for i in range(doc.page_count):
        t = doc[i].get_text()
        io.open(os.path.join(pages_dir, 'p%03d.txt' % (i + 1)), 'w',
                encoding='utf-8', newline='\n').write(t)
        full.append('===== PAGE %d =====\n%s' % (i + 1, t))
    doc.close()
    p = os.path.join(OUT, base + '.fulltext.txt')
    io.open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(full))
    print("pages: %d" % len(full))
    print("-> %s" % p)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())