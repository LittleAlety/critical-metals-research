#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g86_body_audit.py — ★ 正文限定句审计（把图注审计扩展到正文）
=====================================================================================
CALIBER_CARD
  C  Context      : PE-G83~G85 建立了「图注审计」路径（独立于新数据）。
                    **本轮把它扩展到正文**：本项目引用的文献里，
                    **正文常含「assuming…」「only if…」「under these conditions…」**
                    这类**限定句** ⇒ 它们同样决定「一条证据能支持多强的结论」。
                    **本脚本用同一套限定语关键词扫描正文**，并**只保留
                    「与本项目某个假说/数字相关」的句子**（否则噪声淹没信号）。
  A  Assumption   : ①扫描范围：11 篇关键文献的正文（排除图注段与参考文献）；
                    ②**两级筛选**：
                    **第一级** —— 限定语关键词命中；
                    **第二级** —— 句子同时含**本项目的关键词**
                    （配体名 / 金属名 / 关键量 D、SF、slope、detection limit、
                    third phase、isomer、branch…）⇒ 只有同时命中才保留；
                    ③输出按文献分组的「限定句 + 相关性说明」。
  L  Limitation   : ①筛选是启发式的 ⇒ 会有假阳性与假阴性；
                    ②只做筛查，不做判定（判定由逐条人工核对得出）。
  I  Input        : scihub 缓存 + PLAN_D/raw/source_pdf 下的关键 PDF
  B  Bounds       : 只读；输出筛查报告
  E  Expectation  : 与本项目结论直接相关的限定句清单
  R  Reproduce    : python scripts/pe_g86_body_audit.py
"""
import glob
import json
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g86_body_audit'

PDFS = [
    ('Stamberga2020', 'F:/偷偷做点东西/scihub/stamberga2020_sar.pdf'),
    ('Ellis2020', 'F:/偷偷做点东西/scihub/strain2020_lanthanide_contraction.pdf'),
    ('Ravi2016', 'F:/偷偷做点东西/scihub/Solvent extraction behavior*.pdf'),
    ('Zhao2025', 'F:/偷偷做点东西/scihub/zhao2025_net_branched.pdf'),
    ('Zhao2026', 'F:/偷偷做点东西/scihub/zhao2026_net_dmdodga.pdf'),
    ('Liu2022', 'PLAN_D/raw/source_pdf/d1ra07020g.pdf'),
    ('Liu2020', 'PLAN_D/raw/source_pdf/s10967-020-07242-1.pdf'),
    ('Swami2018', 'F:/偷偷做点东西/scihub/swami2018_nd.pdf'),
    ('Sasaki2015', 'F:/偷偷做点东西/scihub/sasaki2015_alkyl.pdf'),
    ('Ravi2012', 'F:/偷偷做点东西/scihub/ravi2012_tuning.pdf'),
]

# 限定语（更严格的集合，专挑「会限制结论强度」的）
LIMIT = [
    r'assum(?:e|es|ed|ing|ption)',
    r'\bonly\b', r'\bexcept\b', r'\bnot\s+(?:observed|detected|reported|shown)\b',
    r'\bhowever\b', r'\bwhereas\b', r'\bcontrast\b',
    r'\bcould not\b', r'\bunable to\b', r'\bfail(?:ed|s)?\b',
    r'\bnot\s+(?:taken into account|considered|accounted for|addressed)\b',
    r'\bneglect(?:ed|ing)?\b', r'\bignore[ds]?\b',
    r'\bprecaution', r'\bcaution', r'\bqualif', r'\bcaveat',
    r'\bwe\s+(?:assume|used\s+the\s+following)\b',
    r'\bfor\s+the\s+purpose',
    r'\bwithin\s+the\s+range', r'\boutside\s+the\s+range',
    r'\bunder\s+these\s+conditions', r'\bin\s+this\s+study',
    r'\bfor\s+(?:all|the)\s+(?:of\s+)?(?:the\s+)?(?:investigated|studied|tested)',
    r'\bis\s+not\s+(?:applicable|valid|appropriate)',
    r'\bdoes\s+not\s+apply\b',
    r'\bwe\s+do\s+not\b', r'\bno\s+attempt\b',
    r'\bbeyond\s+the\s+scope',
    r'\bwithout\s+(?:further|additional)',
    r'\bpotential(?:ly)?\s+(?:biased|confounded)',
]

# 本项目相关性关键词
RELEVANT = [
    r'DMDODGA', r'DMDEHDGA', r'DMD2EHDGA', r'TODGA', r'TEHDGA', r'THDGA',
    r'TDDGA', r'TDdDGA', r'DMDODGA', r'isomer', r'branch',
    r'detection limit', r'third phase', r'below the detection',
    r'coordination number', r'log\s*D', r'\bSF\b', r'selectivity',
    r'slope', r'stoichiometr', r'aggregat', r'solubility',
    r'Am\(III\)', r'Eu\(III\)', r'Nd\(III\)', r'La\(III\)', r'Yb\(III\)',
    r'Th\(III\)', r'U\(VI\)', r'An\(III\)', r'Cm\(III\)',
    r'\bAm\b', r'\bEu\b', r'\bGd\b', r'\bTb\b', r'\bEr\b', r'\bYb\b',
]


def sentences(text):
    t = " ".join(text.split())
    # 以句号/分号切分（保留缩写的基本完整性）
    parts = re.split(r'(?<=[.;:])\s+(?=[A-Z(])', t)
    return [p.strip() for p in parts if 40 < len(p.strip()) < 700]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print("=" * 100)
    print("★ 正文限定句审计（两级筛选：限定语 ∧ 与本项目相关）")
    print("=" * 100)

    results = {}
    total = 0
    for label, pattern in PDFS:
        hits = glob.glob(pattern)
        if not hits:
            print("\n  【%s】未找到 PDF" % label)
            continue
        pdf = hits[0]
        doc = pymupdf.open(pdf)
        # 拼接正文（跳过参考文献页）
        body = []
        for pi in range(doc.page_count):
            body.append(doc[pi].get_text())
        text = "\n".join(body)
        sents = sentences(text)
        flagged = []
        for s in sents:
            lq = [q for q in LIMIT if re.search(q, s, re.I)]
            if not lq:
                continue
            rq = [q for q in RELEVANT if re.search(q, s, re.I)]
            if not rq:
                continue
            flagged.append({'sentence': s, 'limit_kw': lq[:4],
                            'relevant_kw': rq[:4]})
        results[label] = {'pdf': os.path.basename(pdf),
                          'n_sentences': len(sents),
                          'n_flagged': len(flagged),
                          'flagged': flagged}
        total += len(flagged)
        print("\n" + "-" * 100)
        print("  【%s】%s —— 句 %d，命中 %d"
              % (label, os.path.basename(pdf), len(sents), len(flagged)))
        for f in flagged[:14]:
            print("\n    • %s" % f['sentence'][:430])
            print("      限定：%s ／ 相关：%s"
                  % (', '.join(f['limit_kw']), ', '.join(f['relevant_kw'])))

    fp = os.path.join(OUT_DIR, 'body_audit.json')
    with open(fp, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("\n\n-> %s" % fp)
    print("★ 合计命中 %d 句（待人工核对）" % total)


if __name__ == "__main__":
    raise SystemExit(main())
