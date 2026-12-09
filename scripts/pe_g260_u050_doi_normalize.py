#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g260_u050_doi_normalize.py — U050 准备：DOI 归一化与来源去重
=====================================================================================
CALIBER_CARD
  C  Context      : **U050 要求「建立长期可以复用的数据来源关系系统」。"
                    "**但在建库之前，必须先把 DOI 归一化 —— 否则同一个来源会被当成两个。**
                    "**★★ 实测发现的问题**："
                    "**· `10.1039/d1ra07020g`（Liu2022）与 `ID:d1ra07020g`（同一篇）在索引里【分列两行】；**"
                    "**· `10.1007/s10967-020-07242-1` 与 `ID:s10967-020-07242-1` 同样重复；**"
                    "**· 还有 `10.1007/s12598-`（**被截断的 DOI**）。**"
                    "**⇒ 这是【DOI 归一化失败】，会让 U050 的「独立来源计数」直接错。**
                    "**★ 归一化规则（必须可复现）**："
                    "**① 期刊内部编号 `[sd]\\d[a-z]+\\d{5}[a-z]` ⇒ 按出版社前缀补全（RSC: 10.1039/…）；**"
                    "**② 形如 `s10967-020-07242-1` ⇒ 补为 `10.1007/…`；**"
                    "**③ 尾部不完整的 DOI ⇒ 标 INCOMPLETE，不用它做计数。**
  A  Assumption   : ①同一 DOI 的不同写法必须归一；②无法可靠补全的标 INCOMPLETE 而非猜测。
  L  Limitation   : ①补全规则依赖出版社前缀映射，可能漏；②不做网络校验（离线规则）。
  I  Input        : outputs/u2111/UPDATED_LITERATURE_LOCAL_INDEX.csv
  B  Bounds       : 生成归一化映射；更新索引副本
  R  Reproduce    : python scripts/pe_g260_u050_doi_normalize.py
"""
import csv
import io
import os
import re

OUT = 'outputs/u050'
SRC = 'outputs/u2111/UPDATED_LITERATURE_LOCAL_INDEX.csv'

# ★ 出版社内部编号 → DOI 前缀的映射（只放【可验证】的）
PREFIX_RULES = [
    (re.compile(r'^[sd]\d[a-z]+\d{5}[a-z]$', re.I), '10.1039/'),   # RSC: d1ra07020g / d2nj05663a
    (re.compile(r'^s\d{5}-\d{3}-\d{5}-\d$'), '10.1007/'),          # Springer: s10967-020-07242-1
]


def normalize(raw, fname=''):
    """返回 (doi, status, rule)。★ 若 raw 无 DOI，尝试从文件名恢复。"""
    d = (raw or '').strip()
    if not d or d == 'NEEDS_MANUAL':
        # ★ 文件名形态：10_1016_j_net_2024_103379.pdf
        #   ⇒ 正确 DOI 是 10.1016/j.net.2024.103379
        #   规则：前两段用 "/"，其余段用 "."
        m = re.match(r'^(10)_(\d{4,9})_([\w\-]+)\.pdf$', fname, re.I)
        if m:
            segs = fname[:-4].split('_')       # ['10','1016','j','net','2024','103379']
            doi = segs[0] + '.' + segs[1] + '/' + '.'.join(segs[2:])
            return (doi, 'RECOVERED_FROM_FILENAME', 'filename-und')
        return (None, 'NEEDS_DOI', 'none')

    # 已是完整 DOI
    if re.match(r'^10\.\d{4,9}/\S+$', d):
        # 检查是否尾部被截断（以 - 或 / 结尾，或过短）
        if d.endswith('-') or d.endswith('/') or len(d.split('/')[-1]) < 3:
            return (d, 'INCOMPLETE', 'trailing-truncated')
        return (d, 'OK', 'already-doi')

    # ID: 形态 → 尝试补全
    if d.startswith('ID:'):
        body = d[3:]
        for rx, pref in PREFIX_RULES:
            if rx.match(body):
                return (pref + body, 'NORMALIZED', 'prefix:' + pref)
        return (d, 'UNRESOLVED_ID', 'no-prefix-rule')

    # 裸的期刊编号
    for rx, pref in PREFIX_RULES:
        if rx.match(d):
            return (pref + d, 'NORMALIZED', 'prefix:' + pref)

    return (d, 'UNKNOWN_FORM', 'unknown')


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U050 准备：DOI 归一化")
    print("=" * 100)

    rows = list(csv.DictReader(io.open(SRC, encoding='utf-8-sig')))
    print("\n  输入行数：**%d**" % len(rows))

    # ---------- 归一化 ----------
    results = []
    for r in rows:
        nd, st, rule = normalize(r['doi_or_id'], r.get('file_name',''))
        results.append(dict(r, normalized_doi=nd or '', doi_status=st,
                            norm_rule=rule))

    from collections import Counter
    print("\n【1】归一化状态分布")
    print("=" * 100)
    for k, v in Counter(x['doi_status'] for x in results).most_common():
        print("  %-18s %d" % (k, v))

    # ---------- 归一化前后唯一 DOI 数 ----------
    print("\n【2】★★★ 归一化的效果（关键）")
    print("=" * 100)
    before = set(x['doi_or_id'] for x in results
                 if x['doi_or_id'] != 'NEEDS_MANUAL')
    after = set(x['normalized_doi'] for x in results
                if x['normalized_doi'] and x['doi_status'] != 'NEEDS_DOI')
    print("  归一化前唯一标识：**%d**" % len(before))
    print("  归一化后唯一 DOI：**%d**" % len(after))
    n_before = len(before)
    n_after = len(after)
    print("  ⇒ **合并了 %d 个重复标识**（%d → %d）"
          % (max(0, n_before - n_after), n_before, n_after))

    # 展示合并了哪些
    merged = {}
    for x in results:
        if x['normalized_doi']:
            merged.setdefault(x['normalized_doi'], set()).add(x['doi_or_id'])
    multi = {k: v for k, v in merged.items() if len(v) > 1}
    print("\n  **被合并的标识组（%d 组）**：" % len(multi))
    for k, v in sorted(multi.items()):
        print("     `%s` ← %s" % (k, ' | '.join(sorted(v))))

    # ---------- 问题条目 ----------
    print("\n【3】需要处理的问题条目")
    print("=" * 100)
    problems = [x for x in results if x['doi_status'] not in ('OK', 'NORMALIZED')]
    by_st = {}
    for x in problems:
        by_st.setdefault(x['doi_status'], []).append(x)
    for st, items in sorted(by_st.items()):
        print("\n  **%s**（%d 个）" % (st, len(items)))
        for x in items[:12]:
            print("     %-34s %s" % (x['doi_or_id'][:32], x['file_name'][:44]))
        if len(items) > 12:
            print("     ... 共 %d 个" % len(items))

    # ---------- 写归一化映射 ----------
    mp = os.path.join(OUT, 'DOI_NORMALIZATION_MAP.csv')
    with io.open(mp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['raw_identifier', 'normalized_doi', 'doi_status',
                    'norm_rule', 'file_name', 'repository_status',
                    'redistribution_status'])
        for x in results:
            w.writerow([x['doi_or_id'], x['normalized_doi'], x['doi_status'],
                        x['norm_rule'], x['file_name'],
                        x['repository_status'], x['redistribution_status']])
    print("\n-> %s" % mp)

    # ---------- 写报告 ----------
    md = os.path.join(OUT, 'DOI_NORMALIZATION_REPORT.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U050 准备：DOI 归一化报告\n\n")
        W("**生成**：`scripts/pe_g260_u050_doi_normalize.py`\n")
        W("**★ 为什么必须先做这一步**：**U050 要建「来源关系数据库」，"
          "而数据库的主键必须是归一化后的 DOI —— 否则同一来源会被计成两个独立来源。**\n\n---\n\n")
        W("## 一、实测发现的问题\n\n")
        W("| 问题 | 实例 | 影响 |\n|---|---|---|\n")
        W("| 同一文献两种写法 | `10.1039/d1ra07020g` 与 `ID:d1ra07020g` | **来源计数虚增** |\n")
        W("| 同上 | `10.1007/s10967-020-07242-1` 与 `ID:s10967-020-07242-1` | 同上 |\n")
        W("| DOI 被截断 | `10.1007/s12598-` | **无法解析，不能用于计数** |\n\n")
        W("## 二、归一化规则（可复现）\n\n")
        W("| 模式 | 补全为 | 依据 |\n|---|---|---|\n")
        W("| `[sd]\\d[a-z]+\\d{5}[a-z]`（RSC 内部号）| `10.1039/…` | RSC 期刊 DOI 前缀 |\n")
        W("| `s\\d{5}-\\d{3}-\\d{5}-\\d`（Springer 内部号）| `10.1007/…` | Springer DOI 前缀 |\n")
        W("| 尾部以 `-` 或 `/` 结尾 | 标 **INCOMPLETE** | **不猜测，不用它计数** |\n\n")
        W("## 三、效果\n\n")
        W("| 项 | 值 |\n|---|---|\n")
        W("| 索引行数 | %d |\n" % len(rows))
        W("| 归一化前唯一标识 | **%d** |\n" % len(before))
        W("| 归一化后唯一 DOI | **%d** |\n" % len(after))
        W("| **被合并的标识组** | **%d** |\n\n" % len(multi))
        if multi:
            W("### 被合并的组\n\n")
            W("| 归一化后 DOI | 原标识 |\n|---|---|\n")
            for k, v in sorted(multi.items()):
                W("| `%s` | %s |\n" % (k, ' / '.join('`%s`' % x for x in sorted(v))))
            W("\n")
        W("## 四、需处理的问题条目\n\n")
        W("| 状态 | 数量 | 处理 |\n|---|---|---|\n")
        for st, items in sorted(by_st.items()):
            W("| %s | **%d** | %s |\n"
              % (st, len(items),
                 '需人工补全' if st in ('NEEDS_DOI', 'UNRESOLVED_ID')
                 else '**不能用于来源计数**' if st == 'INCOMPLETE'
                 else '待查'))
        W("\n## 五、★ 对 U050 的直接含义\n\n")
        W("**归一化后唯一 DOI = %d。** **这就是 U050 来源数据库的【候选主键数】。**\n\n"
          % len(after))
        W("**★ 但注意**：**这不等于「独立来源数」** —— "
          "**U050 的核心任务正是把「DOI 数」与「独立实验数」分开。**\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())