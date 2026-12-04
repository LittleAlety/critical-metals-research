#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g83_caption_audit.py — ★ 系统化「图注/脚注审计」：批量提取关键文献的图注并筛查限定语
=====================================================================================
CALIBER_CARD
  C  Context      : PE-G76~G82 证明「读图注」是一条高产且**独立于新数据**的审计路径：
                    Stamberga 2020 的 Figure 4 图注里藏着**决定 H16 证据强度**的信息，
                    而本项目此前从未读过它。
                    **本轮把它系统化**：对本项目引用的每一篇关键文献，
                    **完整提取所有图注（caption）与表注**，并**用关键词筛查「限定语」**。
  A  Assumption   : ①「限定语」关键词集：
                    **missing / absent / below the detection limit / analytically complete /
                    not observed / excluded / due to / unable / failed / only / except /
                    beyond / outside the range / represent / estimated / extrapolat /
                    assumption / neglect / error**；
                    ②输出每篇文献的「含限定语的图注」清单；
                    ③**不做结论**，只做筛查 —— 结论由逐条人工核对得出。
  L  Limitation   : ①关键词命中 ≠ 存在实质限定（会有假阳性）⇒ **只做筛查，不做判定**；
                    ②PDF 中图注可能与图分离排版 ⇒ 用「Fig./Figure + 编号」的文本块抓取。
  I  Input        : scihub 缓存与 PLAN_D/raw/source_pdf 下的全部 PDF
  B  Bounds       : 只读；输出筛查报告
  E  Expectation  : 全部关键文献的「含限定语图注」清单
  R  Reproduce    : python scripts/pe_g83_caption_audit.py
"""
import glob
import json
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g83_caption_audit'

# 本项目的关键文献（按在本项目论证中的权重排序）
KEY_PDFS = [
    ('Stamberga2020', 'F:/偷偷做点东西/scihub/stamberga2020_sar.pdf'),
    ('Ellis2020', 'F:/偷偷做点东西/scihub/strain2020_lanthanide_contraction.pdf'),
    ('Ravi2016', 'F:/偷偷做点东西/scihub/Solvent extraction behavior*.pdf'),
    ('Zhao2025', 'F:/偷偷做点东西/scihub/zhao2025_net_branched.pdf'),
    ('Zhao2026', 'F:/偷偷做点东西/scihub/zhao2026_net_dmdodga.pdf'),
    ('Liu2022', 'PLAN_D/raw/source_pdf/d1ra07020g.pdf'),
    ('Liu2020', 'PLAN_D/raw/source_pdf/s10967-020-07242-1.pdf'),
    ('Swami2018', 'F:/偷偷做点东西/scihub/swami2018_nd.pdf'),
    ('Sasaki2015', 'F:/偷偷做点东西/scihub/sasaki2015_alkyl.pdf'),
    ('Kolesar2024', 'F:/偷偷做点东西/scihub/A comparative study on the coordination*.pdf'),
    ('Mowafy2014', None),
    ('Ravi2012', 'F:/偷偷做点东西/scihub/ravi2012_tuning.pdf'),
]

QUAL = [
    r'missing', r'\babsent\b', r'below the detection limit',
    r'detection limit', r'analytically complete', r'not observed',
    r'could not be', r'unable to', r'we failed', r'\bexcluded\b',
    r'\bonly\b.{0,40}(?:formed|showed|gave)', r'\bexcept\b',
    r'beyond the range', r'outside (?:the )?range',
    r'\bestimat', r'\bextrapolat', r'\bassum', r'\bneglect',
    r'\bapproximat', r'\brepresent', r'\buncertain', r'\bcaution',
    r'\bprecaution', r'\bqualif', r'\bcaveat', r'\bhowever\b',
    r'\bnot included\b', r'\bfailed\b', r'\bcontaminat', r'\bdrift\b',
    r'\breplicate', r'\bprecision\b', r'\baccuracy\b',
]


def captions(doc):
    """抓取以 'Fig./Figure/Table N' 开头的图注块"""
    out = []
    for pi in range(doc.page_count):
        t = doc[pi].get_text()
        # 按行扫描，遇到图注起点就开始收集，直到遇到明显空行后的正文
        lines = t.split('\n')
        i = 0
        while i < len(lines):
            ln = lines[i].strip()
            if re.match(r'^(Fig(?:ure)?\.?\s*\d|Table\s*\d|SI\s*\d|Scheme\s*\d)',
                        ln, re.I):
                buf = [ln]
                j = i + 1
                # 收集后续行，直到遇到新段落标识或超长
                while j < len(lines) and len(buf) < 14:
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
    print("★ 图注/表注限定语筛查（只筛查，不判定）")
    print("=" * 100)

    results = {}
    for label, pattern in KEY_PDFS:
        if pattern is None:
            continue
        hits = glob.glob(pattern)
        if not hits:
            print("\n  【%s】★ 未找到 PDF：%s" % (label, pattern))
            continue
        pdf = hits[0]
        try:
            doc = pymupdf.open(pdf)
        except Exception as e:
            print("\n  【%s】打开失败：%s" % (label, e))
            continue
        caps = captions(doc)
        flagged = []
        for page, c in caps:
            hits_q = [q for q in QUAL if re.search(q, c, re.I)]
            if hits_q:
                flagged.append((page, c, hits_q))
        results[label] = dict(pdf=os.path.basename(pdf),
                              n_captions=len(caps),
                              n_flagged=len(flagged),
                              flagged=[{'page': p, 'caption': c, 'keywords': q}
                                       for p, c, q in flagged])
        print("\n" + "-" * 100)
        print("  【%s】%s —— 图注 %d 条，含限定语 %d 条"
              % (label, os.path.basename(pdf), len(caps), len(flagged)))
        for page, c, q in flagged:
            print("\n    p%-3d %s" % (page, ' '.join(c.split())[:430]))
            print("         关键词：%s" % ', '.join(q[:6]))

    fp = os.path.join(OUT_DIR, 'caption_audit.json')
    with open(fp, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("\n\n-> %s" % fp)

    total = sum(v['n_flagged'] for v in results.values())
    print("\n★ 合计：%d 篇文献，%d 条含限定语的图注待人工核对"
          % (len(results), total))


if __name__ == "__main__":
    raise SystemExit(main())
