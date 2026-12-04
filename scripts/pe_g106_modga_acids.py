#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g106_modga_acids.py — J-STAGE 2013（MODGA × 三种酸）的审计与提取
=====================================================================================
CALIBER_CARD
  C  Context      : **★ 文献检索命中「维度隔离」的完美案例**：
                    Kubota et al.（Solv. Extr. Res. Dev., Japan, 2013, 20, 115–121）：
                    **0.1 M N,N′-dimethyl-N,N′-di-n-octyl-diglycolamide（MODGA = DMDODGA
                    = 本项目 Lᴵ）** in **80 vol% n-dodecane + 20 vol% 2-ethylhexanol**，
                    考察 **HNO₃ / HCl / H₂SO₄（0.1–7 M）** 对 **Nd(III) 与 Dy(III)**
                    的萃取 ⇒ **同一配体、同一稀释剂、同一 [L]、同一酸度范围，只变酸根**。
                    **★ 这正是 DEC-1003/1010 要求的「维度隔离」**，且金属对
                    **Nd/Dy 恰是本项目 SF(Nd/Dy) 链长序列所用的那一对**。
  A  Assumption   : ①**先审计**（图注/表注的限定语，DEC-1079/1084 纪律）；
                    ②**口径核对（DEC-921）**：配体（MODGA=DMDODGA ✓）、酸度（0.1–7 M ✓）、
                    [L]（0.1 M ✓）、稀释剂（80% n-DD + 20% 2-EH）——
                    **与本项目（3 M HNO₃ / 40-60 辛醇-煤油 / 0.024 M）不同的是
                    稀释剂比例与 [L]** ⇒ **仍不可比绝对 D，但「同文内三酸对比」是干净的**；
                    ③**判据**：在同文内比较三酸的 E% 或 D，**只变酸根** ⇒ 可归因。
  L  Limitation   : ①该文用 E%（萃取率）还是 D，需确认；②若只给 E%，
                    E% 由 D 与相比决定 ⇒ 仍是相对量。
  I  Input        : scihub 缓存的 jstage_serdj_2013 PDF
  B  Bounds       : 只读；输出
  E  Expectation  : 三酸的逐酸度数据 + 酸根效应的方向与幅度
  R  Reproduce    : python scripts/pe_g106_modga_acids.py
"""
import glob
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g106_modga_acids'

LIMIT = [
    r'assum(?:e|es|ed|ing|ption)', r'\bonly\b', r'\bexcept\b',
    r'\bnot\s+(?:observed|detected|reported|shown|determined)\b',
    r'\bhowever\b', r'\bwhereas\b', r'could not', r'approximately',
    r'detection limit', r'third phase', r'\bin all (?:the )?systems\b',
    r'\bwhereas\b', r'\bthe same\b', r'\bdiffers?\b',
]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/jstage_serdj_2013*.pdf')[0]
    doc = pymupdf.open(pdf)
    print("=" * 98)
    print("★ J-STAGE 2013（MODGA × HNO₃/HCl/H₂SO₄）审计：%d 页" % doc.page_count)
    print("=" * 98)

    full = " ".join(" ".join(p.get_text() for p in doc).split())
    print("\n【标题/摘要】%s" % full[:1500])

    # ---------- 1) 条件核对 ----------
    print("\n" + "=" * 98)
    print("【1】条件核对（配体/稀释剂/[L]/酸度/金属）")
    print("=" * 98)
    for key in ['MODGA', 'dimethyl-N,N', 'n-dodecane', '2-ethylhexanol',
                '0.1 M', '0.1 – 7', '0.1-7', 'HNO3', 'HCl', 'H2SO4',
                'Nd(III)', 'Dy(III)', 'extraction percentage']:
        idxs = [m.start() for m in re.finditer(re.escape(key), full, re.I)]
        if not idxs:
            continue
        i = idxs[0]
        seg = ' '.join(full[max(0, i - 220):i + 320].split())
        print("\n  【%s】…%s…" % (key, seg[:480]))

    # ---------- 2) 图注/表注审计 ----------
    print("\n" + "=" * 98)
    print("【2】图注/表注（含限定语筛查）")
    print("=" * 98)
    for pi in range(doc.page_count):
        lines = doc[pi].get_text().split('\n')
        for j, ln in enumerate(lines):
            s = ln.strip()
            if re.match(r'^(Fig(?:ure)?\.?\s*\d|Table\s*\d)', s, re.I):
                buf = [s]
                k = j + 1
                while k < len(lines) and len(buf) < 12:
                    nxt = lines[k].strip()
                    if not nxt or re.match(r'^(Fig(?:ure)?\.?\s*\d|Table\s*\d)',
                                           nxt, re.I):
                        break
                    buf.append(nxt)
                    k += 1
                c = ' '.join(buf)
                hq = [x for x in LIMIT if re.search(x, c, re.I)]
                print("\n  p%-3d %s%s" % (pi + 1, c[:400],
                                          ("   ← 限定：" + ', '.join(hq[:3])) if hq else ""))

    # ---------- 3) 数据结构 ----------
    print("\n" + "=" * 98)
    print("【3】图表结构（矢量 or 位图）")
    print("=" * 98)
    for pi in range(doc.page_count):
        page = doc[pi]
        nd, ni = len(page.get_drawings()), len(page.get_images(full=True))
        if nd or ni:
            print("  p%-3d drawings=%-4d images=%d" % (pi + 1, nd, ni))

    # ---------- 4) 关键结论表述 ----------
    print("\n" + "=" * 98)
    print("【4】关于酸根效应的原文表述")
    print("=" * 98)
    for key in ['HNO3 > HCl', 'in the order', 'acid concentration',
                'E% value', 'higher than', 'increase with an increase']:
        for m in re.finditer(re.escape(key), full, re.I):
            seg = ' '.join(full[max(0, m.start() - 260):m.start() + 340].split())
            print("\n  【%s】…%s…" % (key, seg[:560]))
            break


if __name__ == "__main__":
    raise SystemExit(main())