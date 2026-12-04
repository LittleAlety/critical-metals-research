#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g90_remaining_audit.py — ★ 限定语审计收尾：剩余 3 篇关键文献的图注 + 正文审计
=====================================================================================
CALIBER_CARD
  C  Context      : PE-G83~G89 已审计 8 篇（Stamberga/Ellis/Ravi2016/Zhao2025/Zhao2026/
                    Liu2022/Liu2020/Swami2018/Sasaki2015/Mowafy2014）。
                    **本轮收尾**：审计剩余的 Ravi2012 与 Kolesar2024（含 Mowafy 已在上轮完成），
                    使 11 篇关键文献的「图注 + 正文限定句」实现全覆盖。
  A  Assumption   : ①沿用 PE-G83/G86 的两级筛选（限定语 ∧ 与本项目相关）；
                    ②输出按文献分组的命中句，供人工核对。
  L  Limitation   : ①Kolesar2024 的 PDF 文件名含空格与特殊字符（scp iii scp）⇒ 用 glob 通配；
                    ②只做筛查，不做判定。
  I  Input        : scihub 缓存 PDF
  B  Bounds       : 只读；输出筛查报告
  E  Expectation  : 11 篇全覆盖完成
  R  Reproduce    : python scripts/pe_g90_remaining_audit.py
"""
import glob
import json
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g90_remaining_audit'

PDFS = [
    ('Ravi2012', 'F:/偷偷做点东西/scihub/ravi2012_tuning.pdf'),
    ('Kolesar2024',
     'F:/偷偷做点东西/scihub/A comparative study on the coordination*.pdf'),
]

LIMIT = [
    r'assum(?:e|es|ed|ing|ption)', r'\bonly\b', r'\bexcept\b',
    r'\bnot\s+(?:observed|detected|reported|shown|determined|possible)\b',
    r'\bhowever\b', r'\bwhereas\b', r'\bin contrast\b',
    r'\bcould not\b', r'\bunable to\b', r'\bfail(?:ed|s|ure)?\b',
    r'\bneglect(?:ed|ing)?\b', r'\bprecaution', r'\bcaution', r'\bqualif',
    r'\bfor\s+the\s+purpose', r'\bwithin\s+the\s+range',
    r'\bunder\s+these\s+conditions', r'\bin\s+this\s+study',
    r'\bfor\s+(?:all|the)\s+(?:of\s+)?(?:the\s+)?(?:investigated|studied|tested)',
    r'\bwe\s+(?:assume|used\s+the\s+following)\b',
    r'\bapproximately\b', r'\broughly\b',
    r'\bmissing\b', r'below the detection limit', r'detection limit',
    r'analytically complete', r'\bnot\s+included\b',
]

RELEVANT = [
    r'TODGA', r'TEHDGA', r'THDGA', r'TDDGA', r'TDdDGA', r'DMDODGA',
    r'DMDODGA', r'isomer', r'branch', r'\bpyrODGA\b', r'\bmorODGA\b',
    r'HODGA', r'EDdDGA', r'BDdDGA', r'EHDdDGA', r'ODdDGA', r'HDdDGA',
    r'detection limit', r'third phase', r'below the detection',
    r'coordination number', r'log\s*D', r'\bSF\b', r'selectivity',
    r'slope', r'stoichiometr', r'aggregat', r'solubility', r'LOC', r'CAC',
    r'\bNd\b', r'\bLa\b', r'\bEu\b', r'\bAm\b', r'\bCm\b',
    r'chain length', r'atomic number', r'lanthanide',
]


def sentences(text):
    t = " ".join(text.split())
    parts = re.split(r'(?<=[.;:])\s+(?=[A-Z(])', t)
    return [p.strip() for p in parts if 40 < len(p.strip()) < 700]


def captions(doc):
    out = []
    for pi in range(doc.page_count):
        lines = doc[pi].get_text().split('\n')
        i = 0
        while i < len(lines):
            ln = lines[i].strip()
            if re.match(r'^(Fig(?:ure)?\.?\s*\d|Table\s*\d|Scheme\s*\d)', ln, re.I):
                buf = [ln]
                j = i + 1
                while j < len(lines) and len(buf) < 12:
                    nxt = lines[j].strip()
                    if not nxt:
                        break
                    if re.match(r'^(Fig(?:ure)?\.?\s*\d|Table\s*\d|[A-Z][a-z]+\s+[A-Z])',
                                nxt) and len(buf) > 2:
                        break
                    buf.append(nxt)
                    j += 1
                out.append((pi + 1, ' '.join(buf)))
                i = j
            else:
                i += 1
    return out


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print("=" * 100)
    print("★ 限定语审计收尾：Ravi2012 + Kolesar2024")
    print("=" * 100)

    results = {}
    for label, pattern in PDFS:
        hits = glob.glob(pattern)
        if not hits:
            print("\n  【%s】★ 未找到 PDF：%s" % (label, pattern))
            continue
        pdf = hits[0]
        doc = pymupdf.open(pdf)
        print("\n" + "=" * 100)
        print("【%s】%s（%d 页）" % (label, os.path.basename(pdf), doc.page_count))
        print("=" * 100)

        # 图注
        caps = captions(doc)
        print("\n  【图注】共 %d 条" % len(caps))
        for page, c in caps:
            hq = [q for q in LIMIT if re.search(q, c, re.I)]
            rq = [q for q in RELEVANT if re.search(q, c, re.I)]
            flag = "★" if (hq and rq) else " "
            print("  %s p%-3d %s" % (flag, page, ' '.join(c.split())[:400]))
            if hq and rq:
                print("       限定：%s" % ', '.join(hq[:5]))

        # 正文
        text = "\n".join(doc[pi].get_text() for pi in range(doc.page_count))
        sents = sentences(text)
        flagged = []
        for s in sents:
            lq = [q for q in LIMIT if re.search(q, s, re.I)]
            if not lq:
                continue
            rq = [q for q in RELEVANT if re.search(q, s, re.I)]
            if not rq:
                continue
            flagged.append({'sentence': s, 'limit_kw': lq[:4], 'relevant_kw': rq[:4]})
        print("\n  【正文】句 %d，命中 %d" % (len(sents), len(flagged)))
        for f in flagged[:18]:
            print("\n    • %s" % f['sentence'][:430])
            print("      限定：%s ／ 相关：%s"
                  % (', '.join(f['limit_kw']), ', '.join(f['relevant_kw'])))

        results[label] = {
            'pdf': os.path.basename(pdf), 'n_captions': len(caps),
            'n_sentences': len(sents), 'n_body_flagged': len(flagged),
            'flagged': flagged,
        }

    fp = os.path.join(OUT_DIR, 'remaining_audit.json')
    with open(fp, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("\n\n-> %s" % fp)


if __name__ == "__main__":
    raise SystemExit(main())
