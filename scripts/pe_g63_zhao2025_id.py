#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g63_zhao2025_id.py — Zhao 2025 的配体身份核查（能否与本项目 Lᴵ/Lᴵᴵ 对接）
=====================================================================================
CALIBER_CARD
  C  Context      : Zhao 2025（`10.1016/j.net.2025.103927`）研究「支链位置的斜率」。
                    **★ 关键问题**：它用的配体是不是本项目 Lᴵ（DMDODGA = Me+n-C8）或
                    Lᴵᴵ（N,N-dimethyl-N′,N′-dioctyl）的支化变体？
                    **若是 ⇒ 可做「同配体族、不同支化 ⇒ DFT + 实验双侧对照」**
                    —— 那将是 H01/H15 的机制级证据。
                    **★ 本脚本只做身份核实，不预设结论。**
  A  Assumption   : ①逐字提取 Zhao 2025 的配体全名与缩写；
                    ②按 DEC-1016 的**总组成多重集**判据判定其与 Lᴵ/Lᴵᴵ 的关系；
                    ③核对其萃取实验的金属与条件（本项目 Lᴵ/Lᴵᴵ 是 14 镧系 / 3 M HNO₃）。
  L  Limitation   : ①**身份核实必须以原文全名为准**，不得凭缩写推测；
                    ②若为不同配体，则该文只能作机制侧对照。
  I  Input        : zhao2025_net_branched.pdf
  B  Bounds       : 只读；输出
  E  Expectation  : 明确的身份判定
  R  Reproduce    : python scripts/pe_g63_zhao2025_id.py
"""
import glob
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g63_zhao2025_id'


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/zhao2025_net_branched.pdf')[0]
    doc = pymupdf.open(pdf)
    t = "\n".join(p.get_text() for p in doc)
    flat = " ".join(t.split())
    print("=" * 94)
    print("★ Zhao 2025 的配体身份核查")
    print("=" * 94)
    print("  PDF: %s（%d 页）" % (os.path.basename(pdf), doc.page_count))

    PATS = [
        ("配体全名", r"[^.]{0,260}(?:diglycolamide|DGA)[^.]{0,260}"),
        ("缩写定义", r"[^.]{0,260}(?:THDGA|TODGA|DMDODGA|MDODGA|TDODGA|TEHDGA|"
                     r"[A-Z]{1,4}ODGA)[^.]{0,260}"),
        ("支化", r"[^.]{0,260}branch(?:ed|ing)?[^.]{0,260}"),
        ("同分异构", r"[^.]{0,260}isomer[^.]{0,260}"),
        ("金属", r"[^.]{0,260}(?:Nd\(III\)|Eu\(III\)|La\(III\)|Yb\(III\)|"
                r"lanthanide)[^.]{0,260}"),
        ("条件", r"[^.]{0,260}(?:HNO3|nitric acid|octanol|kerosene)[^.]{0,260}"),
    ]
    out = {}
    for topic, pat in PATS:
        hits = []
        for m in re.finditer(pat, flat, re.I):
            s = " ".join(m.group(0).split())
            if 50 < len(s) < 800:
                hits.append(s)
        print("\n" + "-" * 94)
        print("【%s】%d 条" % (topic, len(hits)))
        seen = set()
        shown = 0
        for s in hits:
            k = s[:50]
            if k in seen:
                continue
            seen.add(k)
            print("   • %s" % s[:420])
            shown += 1
            if shown >= 8:
                break
        out[topic] = hits[:10]

    # 打印摘要段（通常含配体全名）
    print("\n" + "=" * 94)
    print("★ 摘要/引言中的配体与体系描述")
    print("=" * 94)
    i = flat.lower().find('abstract')
    print(flat[i:i + 1800] if i >= 0 else flat[:1800])

    import json
    fp = os.path.join(OUT_DIR, 'quotes.json')
    with open(fp, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("\n-> %s" % fp)


if __name__ == "__main__":
    raise SystemExit(main())
