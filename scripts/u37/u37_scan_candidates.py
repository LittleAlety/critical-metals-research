# -*- coding: utf-8 -*-
"""
u37_scan_candidates.py — 扫描全部本地 PDF，找出「多配体 × 多镧系」表格候选
=====================================================================================
CALIBER_CARD
  C  Context      : **Mowafy2014 已确认不能用作独立矩阵**（其 Table 1 已在仓库转录）。
                    ★ 本脚本对全部本地 PDF 做结构化初筛：
                      统计每篇中【8 种以上镧系元素符号】同现的「表格样」区块，
                      以及配体缩写（*DGA）出现数，给出 P0 候选排序。
                    ★ 初筛只产生【候选】，最终判定必须人工读原表。
  A  Assumption   : 文本层可靠（已确认 38/40 有文本层）。
  L. Limitation   : ①无法判断是否为独立来源；②表格列错位需人工核对。
  I  Input        : research/processed_literature/u37/*.fulltext.txt（若缺则现场抽取）
  B  Bounds       : 只写 outputs/u37/
  E  Expectation  : 候选排序表 + 每篇的镧系覆盖与配体数量。
  R  Reproduce    : python scripts/u37/u37_scan_candidates.py
"""
import csv
import io
import os
import re
import sys

OUT = os.path.join('outputs', 'u37')
PROC = os.path.join('research', 'processed_literature', 'u37')

LN = ['La', 'Ce', 'Pr', 'Nd', 'Pm', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy',
      'Ho', 'Er', 'Tm', 'Yb', 'Lu']


def get_text(pdf_name):
    base = os.path.splitext(pdf_name)[0][:60].replace(' ', '_')
    p = os.path.join(PROC, base + '.fulltext.txt')
    if os.path.exists(p):
        return io.open(p, encoding='utf-8', errors='replace').read()
    # 现场抽取
    src = None
    for d in ('../scihub', 'scihub'):
        c = os.path.join(d, pdf_name)
        if os.path.exists(c):
            src = c
            break
    if not src:
        return None
    try:
        import pymupdf
        doc = pymupdf.open(src)
        t = '\n'.join(doc[i].get_text() for i in range(doc.page_count))
        doc.close()
        os.makedirs(PROC, exist_ok=True)
        io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
        return t
    except Exception:
        return None


def count_distinct_ln(text):
    """统计出现过的不同镧系元素符号（用 \b 边界，排除 La 在 'Last' 等词中的误判）"""
    found = set()
    for e in LN:
        # 元素符号后不能紧跟小写字母（避免 La 匹配 Large）
        if re.search(r'(?<![A-Za-z])' + e + r'(?![a-z])', text):
            found.add(e)
    return found


def count_ligands(text):
    """配体缩写：以 DGA 结尾的大写词（TODGA/TEHDGA/TBDGA...）"""
    pats = set(re.findall(r'\b([A-Z]{2,8}DGA)\b', text))
    return pats


def main():
    os.makedirs(OUT, exist_ok=True)
    # 收集所有本地 PDF 名
    names = []
    for d in ('../scihub', 'scihub'):
        if os.path.isdir(d):
            for fn in os.listdir(d):
                if fn.lower().endswith('.pdf'):
                    names.append(fn)
    names = sorted(set(names))

    rows = []
    for fn in names:
        t = get_text(fn)
        if not t:
            rows.append(dict(filename=fn, lanthanides=0, ln_list='',
                             ligands=0, ligand_list='', mentions_table=0,
                             pages_chars=0, note='NO_TEXT'))
            continue
        lns = count_distinct_ln(t)
        ligs = count_ligands(t)
        n_tab = len(re.findall(r'\bTable\s+\d', t))
        rows.append(dict(
            filename=fn, lanthanides=len(lns),
            ln_list=','.join(sorted(lns, key=lambda x: LN.index(x))),
            ligands=len(ligs), ligand_list=','.join(sorted(ligs)),
            mentions_table=n_tab, pages_chars=len(t), note=''))

    # 排序：镧系覆盖优先，其次配体数
    rows.sort(key=lambda r: (-r['lanthanides'], -r['ligands'], r['filename']))

    p = os.path.join(OUT, 'U37_CANDIDATE_SCAN.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['filename', 'lanthanides', 'ln_list',
                                          'ligands', 'ligand_list',
                                          'mentions_table', 'pages_chars',
                                          'note'])
        w.writeheader()
        w.writerows(rows)

    print("=" * 100)
    print("★ U3.7 候选扫描（按镧系覆盖排序）")
    print("=" * 100)
    print("  %-56s %-5s %-6s %s" % ("文件", "镧系", "配体", "配体列表"))
    for r in rows:
        flag = ''
        if r['lanthanides'] >= 8 and r['ligands'] >= 4:
            flag = '  ★★ P0候选'
        elif r['lanthanides'] >= 8:
            flag = '  ★ 镧系足够'
        print("  %-56s %-5d %-6d %s%s"
              % (r['filename'][:54], r['lanthanides'], r['ligands'],
                 r['ligand_list'][:40], flag))
    print()
    print("-> %s" % p)

    # 重点：满足 P0 数量门槛的
    print()
    print("=" * 100)
    print("【满足 P0 数量门槛（≥8 镧系 且 ≥4 配体）的候选】")
    print("=" * 100)
    p0 = [r for r in rows if r['lanthanides'] >= 8 and r['ligands'] >= 4]
    if p0:
        for r in p0:
            print("  ★ %s" % r['filename'])
            print("     镧系(%d): %s" % (r['lanthanides'], r['ln_list']))
            print("     配体(%d): %s" % (r['ligands'], r['ligand_list']))
    else:
        print("  无")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())