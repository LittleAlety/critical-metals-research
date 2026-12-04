#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g60_ellis_sign.py — Ellis 2020 的 ΔΔE_strain 符号约定与数值核实（解决与 Zhao 2026 的方向冲突）
=====================================================================================
CALIBER_CARD
  C  Context      : PE-G59 发现一个**方向冲突**：
                    **Zhao 2026（DMDODGA，本项目条件）**：预组织能随原子序数**下降**
                    （La 381.784 → Yb 364.189 kJ/mol）；
                    **Ellis 2020（TMDGA，HCl）**：应变能 ΔΔE_strain 对 1/r **二次依赖**，
                    且「**a steeper increase in ΔΔEstrain for smaller Ln(III)**」
                    ⇒ 若以 La 为 0 基准，则小离子（Yb/Lu）处 ΔΔE_strain 应为**更大**。
                    **⇒ 两者方向相反，必须查清是「定义/符号差异」还是「实质差异」。**
  A  Assumption   : ①从 Ellis 原文提取所有关于 ΔΔE_strain **符号与数值**的表述；
                    ②提取 Figure 5b 的图面读数（若可得）；
                    ③**判据**：若 Ellis 的 ΔΔE_strain 是「**配合 Ln 的应变能 − 配合 La 的应变能**」，
                    则「小离子处升得更快」⇒ ΔΔE(Yb) > 0；
                    **而 Zhao 的差值是「预组织能(Yb) − 预组织能(La) < 0」**
                    ⇒ 若二者真是同一物理量，**符号应当一致** ⇒ 冲突必须解释。
  L  Limitation   : ①Ellis 的 ΔΔE 是**每配体**；Zhao 的差值需除以 n=3 才可比；
                    ②配体与体系不同（DEC-921）⇒ 差异未必是定义问题。
  I  Input        : strain2020 PDF
  B  Bounds       : 只读；输出
  E  Expectation  : 冲突的解释
  R  Reproduce    : python scripts/pe_g60_ellis_sign.py
"""
import glob
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g60_ellis_sign'


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/*Straining*.pdf')[0]
    doc = pymupdf.open(pdf)
    t = "\n".join(p.get_text() for p in doc)
    flat = " ".join(t.split())

    PATS = [
        ("strain_definition", r"[^.]{0,360}ΔΔE\s*strain[^.]{0,360}\."),
        ("strain_numeric", r"[^.]{0,360}(?:kcal/mol)[^.]{0,360}strain[^.]{0,360}\."),
        ("strain_quadratic", r"[^.]{0,360}quadratic[^.]{0,360}\."),
        ("strain_increase", r"[^.]{0,360}(?:steeper|increase)[^.]{0,360}strain[^.]{0,360}\."),
        ("figure5b", r"[^.]{0,360}Figure 5b[^.]{0,360}\."),
        ("figure7_doo", r"[^.]{0,360}Figure 7[^.]{0,360}\."),
        ("binding_affinity", r"[^.]{0,360}binding affinity[^.]{0,360}\."),
    ]
    out = {}
    for topic, pat in PATS:
        hits = []
        for m in re.finditer(pat, flat, re.I):
            s = " ".join(m.group(0).split())
            if 60 < len(s) < 900:
                hits.append(s)
        print("\n" + "=" * 92)
        print("【%s】%d 条" % (topic, len(hits)))
        seen = set()
        shown = 0
        for s in hits:
            k = s[:55]
            if k in seen:
                continue
            seen.add(k)
            print("   • %s" % s[:480])
            shown += 1
            if shown >= 5:
                break
        out[topic] = hits[:6]

    # Figure 5/7 的图
    print("\n" + "=" * 92)
    print("★ 定位 Figure 5 与 Figure 7")
    print("=" * 92)
    for pi in range(doc.page_count):
        pt = doc[pi].get_text()
        if 'Figure 5' in pt or 'Figure 7' in pt:
            print("  p%d 含 Figure 引用" % (pi + 1))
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
                if d['width'] < 250 or d['height'] < 180:
                    continue
                f = os.path.join(OUT_DIR, 'p%d_xref%d.%s' % (pi + 1, xref, d['ext']))
                with open(f, 'wb') as fh:
                    fh.write(d['image'])
                print("     xref%-4d %dx%d @(%.0f,%.0f,%.0f,%.0f) -> %s"
                      % (xref, d['width'], d['height'], r.x0, r.y0, r.x1, r.y1,
                         os.path.basename(f)))

    import json
    fp = os.path.join(OUT_DIR, 'quotes.json')
    with open(fp, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("\n-> %s" % fp)


if __name__ == "__main__":
    raise SystemExit(main())
