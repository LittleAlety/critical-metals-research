#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g88_mowafy_audit.py — ★ Mowafy 2014（图注 + 正文限定）的完整审计（H04 的数据来源）
=====================================================================================
CALIBER_CARD
  C  Context      : **★ 本项目 H04 的全部正构链长序列（SF(Nd/Dy) = 0.5098 / 0.4110 / 0.3611 / 0.2950）
                    来自 Mowafy 2014 的 Table 1**，而本项目此前**只有转录表、没有原文**
                    ⇒ 从未审过它的图注与限定。
                    **本轮已用 scihub 取得原文**（`10.1016/j.seppur.2014.03.005`，
                    503 KB），现做完整审计。
  A  Assumption   : ①逐条提取 Table 1 的**完整表注**（这是数据的关键限定）；
                    ②提取全部图注并筛查限定语；
                    ③提取正文中的限定句（限定语 ∧ 与链长/选择性相关）；
                    ④**核实本项目转录表的关键字段**（酸度、配体浓度、稀释剂、温度、相体积比、
                    进料浓度、接触时间、重复性）是否与原文一致。
  L  Limitation   : ①原文为 Elsevier 印刷版，图注与表注的排版位置需逐页定位。
  I  Input        : scihub 缓存的 Mowafy 2014 PDF
  B  Bounds       : 只读；输出
  E  Expectation  : H04 的数据来源是否完整可靠；有无影响链长序列的限定
  R  Reproduce    : python scripts/pe_g88_mowafy_audit.py
"""
import glob
import io
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g88_mowafy_audit'

LIMIT = [
    r'assum(?:e|es|ed|ing|ption)', r'\bonly\b', r'\bexcept\b',
    r'\bnot\s+(?:observed|detected|reported|shown|determined)\b',
    r'\bhowever\b', r'\bwhereas\b', r'\bcontrast\b',
    r'\bcould not\b', r'\bunable to\b', r'\bfail(?:ed|s)?\b',
    r'\bneglect(?:ed|ing)?\b', r'\bprecaution', r'\bcaution', r'\bqualif',
    r'\bfor\s+the\s+purpose', r'\bwithin\s+the\s+range',
    r'\bunder\s+these\s+conditions', r'\bin\s+this\s+study',
    r'\bfor\s+(?:all|the)\s+(?:of\s+)?(?:the\s+)?(?:investigated|studied|tested)',
    r'\bwe\s+(?:assume|used\s+the\s+following)\b',
    r'\bapproximately\b', r'\broughl', r'\bmean\b',
]

RELEVANT = [
    r'TBDGA', r'THDGA', r'TODGA', r'TDDGA', r'TDMDGA', r'TODGA', r'T2EHDGA',
    r'TIBDGA', r'DMDODGA', r'TIBDGA', r'D2EHDODGA', r'DIBDODGA', r'DMDPhDGA',
    r'chain length', r'\bn-alkyl\b', r'branch',
    r'selectivit', r'D\s*=', r'distribution ratio',
    r'\bSF\b', r'slope', r'stoichiometr', r'third phase',
    r'Nd', r'Dy', r'La', r'Pr', r'Gd', r'Tb', r'Eu', r'Ho', r'Er', r'Tm',
    r'Yb', r'Lu',
]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/Extraction behavior of trivalent*.pdf')[0]
    doc = pymupdf.open(pdf)
    print("=" * 100)
    print("★ Mowafy 2014 审计：%s（%d 页）" % (os.path.basename(pdf), doc.page_count))
    print("=" * 100)

    full = " ".join(" ".join(p.get_text() for p in doc).split())

    # ---------- 1) Table 1 的完整表注 ----------
    print("\n" + "=" * 100)
    print("【1】Table 1 的表注与条件说明")
    print("=" * 100)
    for key in ['Table 1', 'Table 1.', 'Table 1 ']:
        i = full.find(key)
        if i >= 0:
            print("\n  「%s」" % full[i:i + 1100])
            break

    # ---------- 2) 全部图注 ----------
    print("\n" + "=" * 100)
    print("【2】全部图注（含限定语筛查）")
    print("=" * 100)
    caps = []
    for pi in range(doc.page_count):
        t = doc[pi].get_text()
        lines = [l.strip() for l in t.split('\n')]
        for j, ln in enumerate(lines):
            if re.match(r'^Fig(?:ure)?\.?\s*\d', ln, re.I):
                buf = [ln]
                k = j + 1
                while k < len(lines) and len(buf) < 12:
                    nxt = lines[k]
                    if not nxt:
                        break
                    if re.match(r'^(Fig(?:ure)?\.?\s*\d|Table\s*\d|[A-Z][a-z]+\s+[A-Z])',
                                nxt) and len(buf) > 2:
                        break
                    buf.append(nxt)
                    k += 1
                caps.append((pi + 1, ' '.join(buf)))
    for page, c in caps:
        hq = [q for q in LIMIT if re.search(q, c, re.I)]
        rq = [q for q in RELEVANT if re.search(q, c, re.I)]
        flag = "★" if hq and rq else (" " if hq else " ")
        print("\n  %s p%-3d %s" % (flag, page, ' '.join(c.split())[:420]))
        if hq and rq:
            print("       限定：%s" % ', '.join(hq[:4]))

    # ---------- 3) 正文限定句 ----------
    print("\n" + "=" * 100)
    print("【3】正文限定句（限定语 ∧ 与链长/选择性相关）")
    print("=" * 100)
    sents = re.split(r'(?<=[.;:])\s+(?=[A-Z(])', full)
    n = 0
    for s in sents:
        s = ' '.join(s.split())
        if not (50 < len(s) < 700):
            continue
        hq = [q for q in LIMIT if re.search(q, s, re.I)]
        rq = [q for q in RELEVANT if re.search(q, s, re.I)]
        if not (hq and rq):
            continue
        n += 1
        print("\n  • %s" % s[:430])
        print("    限定：%s ／ 相关：%s" % (', '.join(hq[:3]), ', '.join(rq[:3])))
        if n >= 16:
            break

    # ---------- 4) 核实本项目转录表的关键字段 ----------
    print("\n" + "=" * 100)
    print("【4】本项目转录表的关键字段（应与原文条件一致）")
    print("=" * 100)
    import csv
    src = 'PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv'
    rows = list(csv.DictReader(open(src, encoding='utf-8-sig')))
    conds = set()
    for r in rows:
        conds.add((r['acid'], r['acid_M'], r['ligand_M'], r['diluent'],
                   r['temperature_C'], r['O_A'], r['contact_min'],
                   r['feed_mM']))
    for c in sorted(conds):
        print("  酸=%s(%s M) 配体=%s M 稀释剂=%s 温度=%s O:A=%s 接触=%s min 进料=%s mM"
              % c)
    print("\n  ★ 配体清单：%s" % sorted(set(r['normalized_ligand'] for r in rows)))
    print("  ★ 金属清单：%s" % sorted(set(r['metal'] for r in rows)))
    print("  ★ 行数：%d ；evidence_level：%s"
          % (len(rows), sorted(set(r['evidence_level'] for r in rows))))

    # 核对原文中的条件句
    print("\n  ★ 原文中与条件有关的句子：")
    for key in ['1.5 M', '0.1 M', 'toluene', 'O/A', '15 min', '25 °C']:
        i = full.find(key)
        if i >= 0:
            seg = ' '.join(full[max(0, i - 220):i + 240].split())
            print("\n    …%s…" % seg[:440])

    md = os.path.join(OUT_DIR, 'MOWAFY_AUDIT.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# Mowafy 2014 审计（H04 的数据来源）\n\n")
        f.write("**生成**：`scripts/pe_g88_mowafy_audit.py`\n\n")
        f.write("**原文**：`10.1016/j.seppur.2014.03.005`（scihub 取得，%d 页）\n\n"
                % doc.page_count)
        f.write("## 一、Table 1 的表注与条件\n\n")
        i = full.find('Table 1')
        f.write("> %s\n\n" % full[i:i + 1100])
        f.write("## 二、全部图注\n\n")
        for page, c in caps:
            hq = [q for q in LIMIT if re.search(q, c, re.I)]
            rq = [q for q in RELEVANT if re.search(q, c, re.I)]
            f.write("- **p%d** %s%s\n"
                    % (page, ' '.join(c.split())[:420],
                       ("  ← **限定：** %s" % ', '.join(hq[:4])) if (hq and rq) else ""))
        f.write("\n## 三、本项目转录表的条件字段\n\n")
        for c in sorted(conds):
            f.write("- 酸=%s(%s M)，配体=%s M，稀释剂=%s，温度=%s，O:A=%s，接触=%s min，"
                    "进料=%s mM\n" % c)
        f.write("\n配体清单：%s\n\n" % sorted(set(r['normalized_ligand'] for r in rows)))
        f.write("金属清单：%s\n\n" % sorted(set(r['metal'] for r in rows)))
    print("\n-> %s" % md)


if __name__ == "__main__":
    raise SystemExit(main())
