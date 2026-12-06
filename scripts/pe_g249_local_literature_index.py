#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g249_local_literature_index.py — 建立本地文献索引（解决 DEC-1383 的重复下载问题）
=====================================================================================
CALIBER_CARD
  C  Context      : **DEC-1383 暴露：`PLAN_D/raw/source_pdf/s10967-020-07242-1.pdf` 早已存在，"
                    "而我用 Sci-Hub 重复下载了同一篇。**
                    **★★ 根因：本项目【没有一份「已下载文献清单」】。**
                    **⇒ 本脚本扫描全仓库的 PDF，提取 DOI（从文件名/正文首 2 页），"
                    "建立 `LITERATURE_LOCAL_INDEX.csv`。**
                    **★ 用途**：**下载任何文献前，先查这个索引**（纪律第二十九条 ③）。
  A  Assumption   : ①DOI 可从文件名（含 doi 形态）或正文首 2 页提取；
                    ②同一 DOI 多个副本时全部列出（不删除，只标记）。
  L  Limitation   : ①部分 PDF 无文本层（扫描件）⇒ 提不到 DOI，标 `NEEDS_MANUAL`；
                    ②文件名不规范时可能漏。
  I  Input        : 全仓库 *.pdf
  B  Bounds       : 只读；输出索引
  R  Reproduce    : python scripts/pe_g249_local_literature_index.py
"""
import csv
import hashlib
import io
import os
import re

OUT = 'PLAN_U_2_0/week6'
INDEX = os.path.join(OUT, 'LITERATURE_LOCAL_INDEX.csv')

DOI_RE = re.compile(r'10\.\d{4,9}/[-._;()/:a-zA-Z0-9]+')
SKIP_DIRS = {'.git', '__pycache__', 'node_modules', 'libgen'}
# ★ 额外扫描的根目录（仓库外的文献库）
EXTRA_ROOTS = ['F:/偷偷做点东西/scihub']


def doi_in_filename(fn):
    """从文件名提取 DOI（含 10.xxxx/yyy 与 s10967-020-07242-1 这类形态）"""
    m = DOI_RE.search(fn)
    if m:
        return m.group(0).rstrip('.').lower()
    # 期刊内部编号形态（如 s10967-020-07242-1、d2nj05663a、d1ra07020g）
    m = re.search(r'\b([sd]\d[a-z0-9]{4,}-\d{3}-\d{3,}-[\dx]|[sd]\d[a-z]{2}\d{5}[a-z])\b', fn, re.I)
    if m:
        return 'ID:' + m.group(1).lower()
    return None


def doi_in_pdf(path):
    """从 PDF 首 2 页文本层提 DOI"""
    try:
        import pymupdf
        d = pymupdf.open(path)
        txt = ' '.join(d[i].get_text() for i in range(min(2, d.page_count)))
        m = DOI_RE.search(txt)
        if m:
            return m.group(0).rstrip('.').lower()
    except Exception:
        pass
    return None


def sha256(path, limit=1 << 20):
    """只哈希前 1MB（足够区分，且快）"""
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        h.update(f.read(limit))
    return h.hexdigest()


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ 建立本地文献索引")
    print("=" * 100)

    rows = []
    n_pdf = 0
    ROOTS = ['.'] + [r for r in EXTRA_ROOTS if os.path.isdir(r)]
    for base in ROOTS:
      for root, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fn in files:
            if not fn.lower().endswith('.pdf'):
                continue
            n_pdf += 1
            p = os.path.join(root, fn).replace('\\', '/')
            doi = doi_in_filename(fn) or doi_in_pdf(p)
            try:
                size = os.path.getsize(p)
                h = sha256(p)
            except OSError:
                size, h = 0, ''
            rows.append(dict(path=p, file=fn, doi=doi or 'NEEDS_MANUAL',
                             bytes=size, sha256_prefix=h[:16]))

    print("\n  扫描到 **%d** 个 PDF" % n_pdf)
    n_doi = sum(1 for r in rows if r['doi'] != 'NEEDS_MANUAL')
    print("  其中 **%d** 个提到 DOI/编号，**%d** 个需人工补"
          % (n_doi, n_pdf - n_doi))

    # ---------- 重复检测 ----------
    print("\n【1】★★★ 重复检测（按 DOI 分组）")
    print("=" * 100)
    from collections import defaultdict
    bydoi = defaultdict(list)
    for r in rows:
        if r['doi'] != 'NEEDS_MANUAL':
            bydoi[r['doi']].append(r['path'])
    dups = {k: v for k, v in bydoi.items() if len(v) > 1}
    if dups:
        print("\n  **发现 %d 组重复**：" % len(dups))
        for k, v in sorted(dups.items()):
            print("\n    `%s`（%d 个副本）：" % (k, len(v)))
            for x in v:
                print("       %s" % x)
    else:
        print("\n  ⇒ 未发现同 DOI 多副本")

    # ---------- 写索引 ----------
    with io.open(INDEX, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['doi_or_id', 'local_path', 'file_name', 'bytes',
                    'sha256_first16', 'duplicate_group'])
        for r in sorted(rows, key=lambda x: (x['doi'], x['path'])):
            grp = 'YES' if r['doi'] in dups else ''
            w.writerow([r['doi'], r['path'], r['file'], r['bytes'],
                        r['sha256_prefix'], grp])
    print("\n-> %s（%d 行）" % (INDEX, len(rows)))

    # ---------- 写说明 ----------
    md = os.path.join(OUT, 'LITERATURE_INDEX_README.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# 本地文献索引说明\n\n")
        W("**生成**：`scripts/pe_g249_local_literature_index.py`\n\n---\n\n")
        W("## 为什么需要它\n\n")
        W("**DEC-1383 的教训**：`PLAN_D/raw/source_pdf/s10967-020-07242-1.pdf` 早已存在，"
          "而我用 Sci-Hub 重复下载了同一篇。\n\n")
        W("**根因：本项目从来没有一份「已下载文献清单」。**\n\n")
        W("## 怎么用（纪律第二十九条 ③）\n\n")
        W("**下载任何文献之前，先查这个索引**：\n\n")
        W("```bash\n")
        W("# 按 DOI 查\n")
        W("grep -i \"10.1007/s10967-020-07242\" PLAN_U_2_0/week6/LITERATURE_LOCAL_INDEX.csv\n\n")
        W("# 按关键词查\n")
        W("grep -i \"lanthanide\" PLAN_U_2_0/week6/LITERATURE_LOCAL_INDEX.csv\n")
        W("```\n\n")
        W("**或在仓库里直接按文件名搜**：\n\n")
        W("```bash\n")
        W("find . -name \"*<DOI 后缀>*\" -o -name \"*<关键词>*\"\n")
        W("```\n\n")
        W("## 当前状态\n\n")
        W("| 项 | 值 |\n|---|---|\n")
        W("| 扫描到的 PDF | **%d** |\n" % n_pdf)
        W("| 提到 DOI/编号 | **%d** |\n" % n_doi)
        W("| 需人工补 | **%d** |\n" % (n_pdf - n_doi))
        W("| **重复组** | **%d** |\n\n" % len(dups))
        if dups:
            W("### 重复的 DOI\n\n")
            W("| DOI | 副本数 |\n|---|---|\n")
            for k, v in sorted(dups.items()):
                W("| `%s` | %d |\n" % (k, len(v)))
        W("\n## 已知限制\n\n")
        W("1. **无文本层的扫描件提不到 DOI** ⇒ 标 `NEEDS_MANUAL`；\n")
        W("2. **文件名不规范时可能漏**；\n")
        W("3. **SHA256 只算前 1 MB**（足够区分，不用于完整性校验）。\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())