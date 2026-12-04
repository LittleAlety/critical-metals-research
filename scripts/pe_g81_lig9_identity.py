#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g81_lig9_identity.py — 配体 9 的结构身份核实（两处记录冲突）
=====================================================================================
CALIBER_CARD
  C  Context      : **★ 发现一处记录冲突，必须查清**：
                    **① `PLAN_E/g32_cross_check/cross_check.csv`** 记：
                    「Stamberga2020, 配体9, arms=**octyl+methyl, octyl+methyl**,
                    **δ=0.0000, γ=0**」（⇒ 与配体 3 完全相同）；
                    **② DEC-1029（Figure 2 结构图核验）** 记：
                    「lig 9 = **Octyl,Octyl | Methyl,Methyl**（δ=**0.7778**, γ=1）」。
                    **★ 两者冲突** ⇒ 必有一错。
                    **★ 而 H16 的判据②依赖配体 9 的身份** ⇒ 必须查清。
  A  Assumption   : ①**回到 Figure 2 的结构图**（DEC-1029 已确立「结构图优先」），
                       用本项目的**矢量/位图提取**读出配体 9 的臂；
                    ②**回到 Table 1 的印刷文字**；
                    ③**回到原文正文**中关于配体 9 的描述。
  L  Limitation   : ①若三者不一致 ⇒ 以结构图为准并记录冲突。
  I  Input        : stamberga2020_sar.pdf（Fig.2 与 Table 1）+ 本项目既有转录
  B  Bounds       : 只读；输出
  E  Expectation  : 配体 9 的确定性身份
  R  Reproduce    : python scripts/pe_g81_lig9_identity.py
"""
import glob
import io
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g81_lig9_identity'


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/stamberga2020_sar.pdf')[0]
    doc = pymupdf.open(pdf)

    # ---- 1) 全文搜「9」的描述 ----
    print("=" * 96)
    print("★ ① 原文中关于配体 9 / 10 的描述")
    print("=" * 96)
    full = " ".join(" ".join(p.get_text() for p in doc).split())
    for pat in [r'[^.]{0,260}\b9\b[^.]{0,260}(?:DGA|diglycolamide|ligand)[^.]{0,260}\.',
                r'[^.]{0,260}(?:ligand|compound)\s*9[^.]{0,300}\.',
                r'[^.]{0,260}(?:4|5|6|7|8|9|10|11)[^.]{0,80}(?:are|were)\s*[^.]{0,300}\.']:
        hits = []
        for m in re.finditer(pat, full, re.I):
            s = ' '.join(m.group(0).split())
            if 60 < len(s) < 700 and s not in hits:
                hits.append(s)
        for s in hits[:8]:
            print("  • %s" % s[:420])
        if hits:
            break

    # ---- 2) Table 1 ----
    print("\n" + "=" * 96)
    print("★ ② Table 1 的印刷文字")
    print("=" * 96)
    for pi in range(doc.page_count):
        t = doc[pi].get_text()
        if 'Table 1' in t and 'ligand' in t.lower():
            print("\n  --- p%d ---" % (pi + 1))
            lines = [l for l in t.split('\n') if l.strip()]
            # 打印包含编号与取代基的行
            for l in lines[:120]:
                print("    %s" % l[:150])
            break

    # ---- 3) Figure 2 的结构图 ----
    print("\n" + "=" * 96)
    print("★ ③ Figure 2（结构图，DEC-1029 确立「结构图优先」）")
    print("=" * 96)
    for pi in range(doc.page_count):
        t = doc[pi].get_text()
        if 'Figure 2' in t:
            print("  Figure 2 在 p%d" % (pi + 1))
            for im in doc[pi].get_images(full=True):
                xref = im[0]
                try:
                    d = doc.extract_image(xref)
                except ValueError:
                    continue
                rects = doc[pi].get_image_rects(xref)
                if not rects:
                    continue
                r = rects[0]
                if d['width'] < 300:
                    continue
                f = os.path.join(OUT_DIR, 'fig2_p%d_xref%d.%s'
                                 % (pi + 1, xref, d['ext']))
                with open(f, 'wb') as fh:
                    fh.write(d['image'])
                print("     xref%-4d %dx%d @(%.0f,%.0f,%.0f,%.0f) -> %s"
                      % (xref, d['width'], d['height'], r.x0, r.y0, r.x1, r.y1,
                         os.path.basename(f)))
            # 渲染整页
            pix = doc[pi].get_pixmap(matrix=pymupdf.Matrix(300 / 72.0, 300 / 72.0))
            f2 = os.path.join(OUT_DIR, 'fig2_page%d.png' % (pi + 1))
            pix.save(f2)
            print("     整页渲染 -> %s (%dx%d)" % (f2, pix.width, pix.height))

    # ---- 4) 本项目既有转录 ----
    print("\n" + "=" * 96)
    print("★ ④ 本项目既有的配体身份记录（冲突点）")
    print("=" * 96)
    for p in glob.glob('PLAN_E/**/stamberga2020*table1*.csv', recursive=True):
        print("\n  --- %s ---" % p)
        import csv
        rows = list(csv.DictReader(open(p, encoding='utf-8-sig')))
        print("      列：%s" % (list(rows[0].keys()) if rows else '—'))
        for r in rows:
            line = "      no=%-3s %-10s" % (r.get('no', '?'), r.get('abbrev', '')[:10])
            for k in ('N_N_substituent', 'Nprime_Nprime_substituent', 'arms',
                      'total_multiset', 'delta', 'gamma', 'note'):
                if k in r and r[k]:
                    line += "  %s=%s" % (k, r[k][:44])
            print(line)


if __name__ == "__main__":
    raise SystemExit(main())
