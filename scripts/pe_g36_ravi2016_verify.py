#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g36_ravi2016_verify.py — 核实 Ravi 2016 五个配体的**完整命名与臂分配**（DEC-1029 纪律）
=====================================================================================
CALIBER_CARD
  C  Context      : DEC-1029 确立「表格/摘要中的结构写法必须回原始出处核验」。
                    本轮要把 Ravi 2016 的 4 个同组成配体并入统一的 δ–SF 图，
                    **必须先确认它们的臂分配**。
                    Ravi 2016 的**摘要原文**给出了完整 IUPAC 式命名
                    （「N,N-di-decyl-N′,N′-di-hexyl diglycolamide (D²DHDGA)」等），
                    这比表格写法更可靠；但仍需**从正文/结构信息交叉核对**。
  A  Assumption   : ①Ravi 2016 的命名规则「N,N-di-X-N′,N′-di-Y」⇒ 臂1={X×2}、臂2={Y×2}；
                    ②「N,N,N′,N′-tetra-Z」⇒ 两臂各 {Z×2}；
                    ③用摘要原文逐字核对，不用记忆。
  L  Limitation   : ①D²DHDGA 的「di-decyl-N′,N′-di-hexyl」是否确为「一端 2×癸基、
                    另一端 2×己基」需从正文或结构信息确认；
                    ②该文给的是 **Am(III) 的 D**（非 SF、非全镧系）。
  I  Input        : Ravi 2016 PDF（scihub 缓存）+ 摘要原文
  B  Bounds       : 只读；输出核实结果
  E  Expectation  : 五个配体的臂分配得到原文级确认
  R  Reproduce    : python scripts/pe_g36_ravi2016_verify.py
"""
import glob
import os
import re

import pymupdf

OUT_DIR = "PLAN_E/g36_ravi2016_verify"


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    cands = glob.glob('F:/偷偷做点东西/scihub/Solvent extraction behavior*.pdf')
    assert cands, 'PDF not found'
    pdf = cands[0]
    print("PDF:", os.path.basename(pdf))
    doc = pymupdf.open(pdf)
    t = "\n".join(p.get_text() for p in doc)

    # ---- 摘要中的完整命名 ----
    print("=" * 96)
    print("★ Ravi 2016 摘要原文中的完整命名（逐字提取）")
    print("=" * 96)
    i = t.find("ABSTRACT")
    seg = " ".join(t[i:i + 1400].split()) if i >= 0 else " ".join(t[:1400].split())
    print(seg[:1300])

    print("\n" + "=" * 96)
    print("★ 提取「N,N-di-…-N′,N′-di-…」式命名")
    print("=" * 96)
    names = []
    for m in re.finditer(r'N,N[^\n]{0,90}diglycolamide\s*\(([^)]+)\)', t):
        s = " ".join(m.group(0).split())
        nm = m.group(1).strip()
        names.append((nm, s))
        print("  %-12s ← %s" % (nm, s[:110]))
    # tetra 式
    for m in re.finditer(r'N,N,N[^\n]{0,80}diglycolamide\s*\(([^)]+)\)', t):
        s = " ".join(m.group(0).split())
        nm = m.group(1).strip()
        if not any(nm == n[0] for n in names):
            names.append((nm, s))
            print("  %-12s ← %s" % (nm, s[:110]))

    # ---- 正文中的结构/命名讨论 ----
    print("\n" + "=" * 96)
    print("★ 正文中关于这些配体结构的段落")
    print("=" * 96)
    for kw in ("D²DHDGA", "D2DHDGA", "DBD3DGA", "DEHDODGA", "isomer", "structural isomer"):
        for m in re.finditer(r'[^.]{0,260}' + re.escape(kw) + r'[^.]{0,260}\.', t):
            s = " ".join(m.group(0).split())
            if 60 < len(s) < 420 and "ABSTRACT" not in s:
                print("  •", s[:380])
                break

    # ---- 合成路线（图 1/2 或文字）----
    print("\n" + "=" * 96)
    print("★ 合成原料线索（能反推臂分配）")
    print("=" * 96)
    for pat in (r'[^.]{0,220}(?:diacid|dichloride|anhydride)[^.]{0,220}\.',
                r'[^.]{0,200}(?:decyl|hexyl|butyl|dodecyl)[^.]{0,200}\.'):
        got = 0
        for m in re.finditer(pat, t, re.I):
            s = " ".join(m.group(0).split())
            if 50 < len(s) < 400:
                print("  •", s[:340])
                got += 1
                if got >= 4:
                    break
        print()

    with open(os.path.join(OUT_DIR, "ravi2016_naming_evidence.txt"), "w",
              encoding="utf-8") as f:
        f.write("Ravi 2016 命名核实证据\n\n")
        f.write("=== 摘要 ===\n%s\n\n" % seg)
        f.write("=== 提取到的命名 ===\n")
        for nm, s in names:
            f.write("  %-12s ← %s\n" % (nm, s))
    print("-> %s" % os.path.join(OUT_DIR, "ravi2016_naming_evidence.txt"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
