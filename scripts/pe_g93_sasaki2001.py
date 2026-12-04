#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g93_sasaki2001.py — Sasaki 2001 的链长序列提取（H04 的 C14 缺口闭合）
=====================================================================================
CALIBER_CARD
  C  Context      : H04 的缺口是「正构 C10/C14/C16 的 D 值」。
                    **★ 文献检索命中**：Sasaki 2001（`10.1081/SEI-100001376`，DGA 开山之作）
                    研究**六种 DGA** 的链长依赖（D_Eu 与 D_Am），
                    **含 tetradecyl（C14，TDOPDA/TDDGA）**。
                    **本脚本提取其链长序列**。
  A  Assumption   : ①先读全文结构（表格/图注），确定链长序列的载体（表或图）；
                    ②**审计同步进行**（限定语筛查，PE-G83 纪律）；
                    ③提取值须标注证据等级。
  L  Limitation   : ①该文为 2001 年扫描版 ⇒ 可能是位图 ⇒ 提取方式待定；
                    ②条件与本项目不同（1 M HNO₃? n-dodecane）⇒ 口径按 DEC-921。
  I  Input        : scihub 缓存的 Sasaki 2001 PDF
  B  Bounds       : 只读；输出
  E  Expectation  : 六种 DGA 的链长-萃取序列（D_Eu/D_Am）
  R  Reproduce    : python scripts/pe_g93_sasaki2001.py
"""
import glob
import io
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g93_sasaki2001'

LIMIT = [
    r'assum(?:e|es|ed|ing|ption)', r'\bonly\b', r'\bexcept\b',
    r'\bnot\s+(?:observed|detected|reported|shown|determined|possible)\b',
    r'\bhowever\b', r'\bwhereas\b', r'\bcould not\b', r'\bunable to\b',
    r'\bneglect(?:ed|ing)?\b', r'\bapproximately\b', r'\broughly\b',
    r'detection limit', r'\bthird phase\b', r'solubility',
]

RELEVANT = [
    r'TDOPDA', r'TOOPDA', r'TODGA', r'TMDOPDA', r'TEDOPDA', r'TPrDOPDA',
    r'tetradecyl', r'tetraoctyl', r'tetrahexyl', r'chain length',
    r'Eu', r'Am', r'distribution', r'\bD\b', r'n-dodecane', r'HNO3',
]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/THE NOVEL EXTRACTANTS*.pdf')[0]
    doc = pymupdf.open(pdf)
    print("=" * 98)
    print("★ Sasaki 2001（DGA 开山之作）审计与提取：%d 页" % doc.page_count)
    print("=" * 98)

    full = " ".join(" ".join(p.get_text() for p in doc).split())
    print("\n【0】文本层长度：%d 字符" % len(full))
    print("\n【摘要】%s" % full[:1100])

    # ---------- 1) 全文找链长序列 ----------
    print("\n" + "=" * 98)
    print("【1】链长相关的正文段落")
    print("=" * 98)
    for key in ['tetradecyl', 'TDOPDA', 'TOOPDA', 'chain length',
                'carbon number', 'C6', 'C8', 'C10', 'C12', 'C14']:
        idxs = [m.start() for m in re.finditer(re.escape(key), full, re.I)]
        for i in idxs[:2]:
            seg = ' '.join(full[max(0, i - 240):i + 320].split())
            print("\n  【%s】…%s…" % (key, seg[:520]))

    # ---------- 2) 表格定位 ----------
    print("\n" + "=" * 98)
    print("【2】表格定位")
    print("=" * 98)
    for pi in range(doc.page_count):
        t = doc[pi].get_text()
        if re.search(r'Table\s*\d', t, re.I):
            tables = re.findall(r'Table\s*\d[^\n]{0,180}', t)
            print("  p%d: %s" % (pi + 1, tables[:4]))

    # ---------- 3) 图注 ----------
    print("\n" + "=" * 98)
    print("【3】图注（含限定语筛查）")
    print("=" * 98)
    for pi in range(doc.page_count):
        t = doc[pi].get_text()
        lines = t.split('\n')
        for j, ln in enumerate(lines):
            if re.match(r'^(Fig(?:ure)?\.?\s*\d|Table\s*\d)', ln.strip(), re.I):
                buf = [ln.strip()]
                k = j + 1
                while k < len(lines) and len(buf) < 10:
                    nxt = lines[k].strip()
                    if not nxt or re.match(r'^(Fig(?:ure)?\.?\s*\d|Table\s*\d)',
                                           nxt, re.I):
                        break
                    buf.append(nxt)
                    k += 1
                c = ' '.join(buf)
                hq = [q for q in LIMIT if re.search(q, c, re.I)]
                rq = [q for q in RELEVANT if re.search(q, c, re.I)]
                flag = "★" if (hq and rq) else " "
                print("\n  %s p%-3d %s" % (flag, pi + 1, c[:400]))
                if hq and rq:
                    print("       限定：%s" % ', '.join(hq[:4]))

    # ---------- 4) 图片盘点 ----------
    print("\n" + "=" * 98)
    print("【4】图片盘点（判断是否位图）")
    print("=" * 98)
    for pi in range(doc.page_count):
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
            if d['width'] < 250 or d['height'] < 160:
                continue
            f = os.path.join(OUT_DIR, 'p%d_xref%d.%s' % (pi + 1, xref, d['ext']))
            with open(f, 'wb') as fh:
                fh.write(d['image'])
            print("  p%-3d xref%-4d %dx%d @(%.0f,%.0f,%.0f,%.0f) -> %s"
                  % (pi + 1, xref, d['width'], d['height'], r.x0, r.y0,
                     r.x1, r.y1, os.path.basename(f)))
    print("\n  矢量 drawing 总数/页：",
          [len(doc[pi].get_drawings()) for pi in range(doc.page_count)])


if __name__ == "__main__":
    raise SystemExit(main())
