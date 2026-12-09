#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g100_osti_fig2.py — OSTI Fig.2（3 M HCl 液-液，DMDODGA/TODGA/DEHPDGA 全镧系）的
                        提取与 H16 交叉判据检验
=====================================================================================
CALIBER_CARD
  C  Context      : **★ OSTI 1831687 的 Figure 2 是液-液萃取实验，条件与 Stamberga 2020
                    逐项相同**（3 M HCl / 0.1 M DGA / Isopar-L + 30 vol% Exxal-13 /
                    25 °C / O:A=1:1 / 1 h / 0.5 mM each Ln）。
                    **★ 它含 DMDODGA（= 本项目 Lᴵ）与 TODGA 的全镧系序列**
                    ⇒ **可用来独立检验两件事**：
                    **① 本项目「Ce–Pr 交叉」的机理（DMDODGA 与另一配体的交叉位置）；**
                    **② H16 的「交叉位置由具体配体对决定」。**
  A  Assumption   : ①先定位 Figure 2 是矢量图还是位图；
                    ②**若为矢量 ⇒ 用 PE-G94 的确定性方法**（坐标框/刻度/标记）；
                    ③**若为位图 ⇒ 只做目视读数（L1），不做像素提取**（PE-G98 之前的教训：
                    Stamberga/Ravi 的位图提取多次失败，除非有印刷锚点）；
                    ④**判据**：两条曲线的**排序是否在某个元素处反转**（crossover）。
  L  Limitation   : ①若为位图且无印刷表格 ⇒ 只能定性；②该文未给逐元素表格（待核）。
  I  Input        : PLAN_E/g99_osti_dga/ 与 PDF 第 10 页
  B  Bounds       : 只读；输出
  E  Expectation  : Figure 2 的数据获取方式 + 交叉位置
  R  Reproduce    : python scripts/pe_g100_osti_fig2.py
"""
import glob
import io
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g99_osti_dga'


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/osti1831687*.pdf')[0]
    doc = pymupdf.open(pdf)

    print("=" * 98)
    print("★ OSTI 1831687 Figure 2 的结构判定")
    print("=" * 98)

    # Figure 2 在第 10 页（索引 9）
    for pi in range(8, 12):
        page = doc[pi]
        t = page.get_text()
        print("\n--- p%d：drawings=%d images=%d ---"
              % (pi + 1, len(page.get_drawings()), len(page.get_images(full=True))))
        if 'Figure 2' in t:
            i = t.find('Figure 2')
            print("  图注：%s" % ' '.join(t[i:i + 700].split())[:680])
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
            f = os.path.join(OUT_DIR, 'p%d_xref%d.%s' % (pi + 1, xref, d['ext']))
            with open(f, 'wb') as fh:
                fh.write(d['image'])
            print("  ★ 位图 xref%-4d %dx%d @(%.0f,%.0f,%.0f,%.0f) -> %s"
                  % (xref, d['width'], d['height'], r.x0, r.y0, r.x1, r.y1,
                     os.path.basename(f)))

    # 渲染第 10 页供目视
    pix = doc[9].get_pixmap(matrix=pymupdf.Matrix(300 / 72.0, 300 / 72.0))
    f = os.path.join(OUT_DIR, 'page10_300.png')
    pix.save(f)
    print("\n-> 整页渲染 %s (%dx%d)" % (f, pix.width, pix.height))

    # 全文找逐元素表格
    print("\n" + "=" * 98)
    print("★ 全文检索「逐元素 D 值」表格")
    print("=" * 98)
    full = " ".join(" ".join(p.get_text() for p in doc).split())
    for key in ['Table 1', 'Table 2', 'Table 3', 'Distribution', 'D values',
                'Kd', 'weight distribution']:
        for m in re.finditer(re.escape(key), full, re.I):
            seg = ' '.join(full[m.start():m.start() + 320].split())
            print("\n  【%s】%s" % (key, seg[:310]))
            break

    # 正文里对 intra-Ln selectivity 的表述
    print("\n" + "=" * 98)
    print("★ 「镧系内部选择性」的原文表述（H16 相关）")
    print("=" * 98)
    for key in ['intra-Ln selectivity', 'intra-lanthanide', 'steep upward slope',
                'trend across the Ln series', 'highest affinity for high atomic',
                'comparable or slightly reversed']:
        i = full.find(key)
        if i >= 0:
            print("\n  【%s】…%s…" % (key, ' '.join(full[max(0, i - 300):i + 420].split())[:680]))


if __name__ == "__main__":
    raise SystemExit(main())