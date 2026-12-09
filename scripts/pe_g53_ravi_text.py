#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g53_ravi_text.py — Ravi 2016 印刷正文的关键判据提取（H04 / 统一结论的检验）
=====================================================================================
CALIBER_CARD
  C  Context      : **决断**：放弃 Ravi 2016 的像素级提取（边框检测在 JPEG 位图上不可靠，
                    且已多轮迭代无果），改用**印刷正文的判据**做检验 ——
                    这与 PE-G44 对 H07 的处理一致（DEC-1043 已记录该方法学决策）。
                    **Ravi 2016 的正文对以下问题给出了明确的印刷判据**：
                    ① 链长与 D 的关系（正构系列）；
                    ② 支化与链长的分离；
                    ③ 三相倾向与链长的关系；
                    ④ Am 与 Eu 两个金属的行为是否一致。
  A  Assumption   : 逐条提取印刷正文原句，不做解读先行的匹配。
  L  Limitation   : ①原文是定性表述（排序），无数值表 ⇒ 证据等级 L2（印刷结论段）；
                    ②Am/Eu 的逐点比较因此只能做**排序一致性**检验。
  I  Input        : Ravi 2016 PDF（scihub 缓存）
  B  Bounds       : 只读；输出
  E  Expectation  : 4 类印刷判据 + Am/Eu 排序一致性检验
  R  Reproduce    : python scripts/pe_g53_ravi_text.py
"""
import glob
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g53_ravi_text'


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/Solvent extraction behavior*.pdf')[0]
    doc = pymupdf.open(pdf)
    t = "\n".join(p.get_text() for p in doc)
    flat = " ".join(t.split())

    PATS = [
        ("chain_length_D",
         r"[^.]{0,340}distribution ratio of (?:trivalent metal ions|metal ions|Am\(III\)) "
         r"(?:increased|decreased)[^.]{0,340}\."),
        ("chain_length_rule",
         r"[^.]{0,340}chain length[^.]{0,340}\."),
        ("branching_vs_length",
         r"[^.]{0,340}(?:branching|branched)[^.]{0,340}\."),
        ("third_phase_chain",
         r"[^.]{0,340}third phase[^.]{0,340}\."),
        ("Am_Eu_compare",
         r"[^.]{0,340}(?:Am\(III\)|Eu\(III\))[^.]{0,340}"),
        ("isomer_statement",
         r"[^.]{0,300}structural isomers[^.]{0,300}\."),
        ("same_CO_statement",
         r"[^.]{0,300}same carbon to oxygen ratio[^.]{0,300}\."),
    ]

    print("=" * 92)
    print("★ Ravi 2016 印刷正文的关键判据")
    print("=" * 92)
    found = {}
    for topic, pat in PATS:
        hits = []
        for m in re.finditer(pat, flat, re.I):
            s = " ".join(m.group(0).split())
            if 80 < len(s) < 700:
                hits.append(s)
        print("\n【%s】%d 条" % (topic, len(hits)))
        seen = set()
        shown = 0
        for s in hits:
            k = s[:55]
            if k in seen:
                continue
            seen.add(k)
            print("   • %s" % s[:400])
            shown += 1
            if shown >= 5:
                break
        found[topic] = hits[:8]

    # ---- Am/Eu 的排序一致性 ----
    print("\n" + "=" * 92)
    print("★ Am 与 Eu 的一致性（原文表述）")
    print("=" * 92)
    # 找出同时提到 Am 与 Eu 的比较句
    cmp_hits = []
    for m in re.finditer(r'[^.]{0,400}(?:Am\(III\)[^.]{0,400}Eu\(III\)|'
                         r'Eu\(III\)[^.]{0,400}Am\(III\))[^.]{0,200}\.', flat):
        s = " ".join(m.group(0).split())
        if 100 < len(s) < 700:
            cmp_hits.append(s)
    for s in cmp_hits[:8]:
        print("  • %s" % s[:420])
    if not cmp_hits:
        print("  （未找到直接比较句）")

    import json
    fp = os.path.join(OUT_DIR, 'quotes.json')
    with open(fp, 'w', encoding='utf-8') as f:
        json.dump(found, f, ensure_ascii=False, indent=2)
    print("\n-> %s" % fp)

    md = os.path.join(OUT_DIR, 'RAVI2016_PRINTED_CRITERIA.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# Ravi 2016 印刷正文的关键判据（L2）\n\n")
        f.write("**生成**：`scripts/pe_g53_ravi_text.py`\n\n")
        for topic, hits in found.items():
            f.write("## %s\n\n" % topic)
            for s in hits[:5]:
                f.write("- %s\n" % s)
            f.write("\n")
        f.write("## Am / Eu 的一致性\n\n")
        for s in cmp_hits[:8]:
            f.write("- %s\n" % s)
        f.write("\n")
    print("-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
