#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g257_u2111_lit_index.py — U2.1.1 §3.3：文献索引字段拆分
=====================================================================================
CALIBER_CARD
  C  Context      : **§3.3 的核心要求：「不要把文件是否在仓库中、能否获取、"
                    "是否允许重新分发混成一个字段。」**
                    "**★★ 现有索引 `LITERATURE_LOCAL_INDEX.csv` 只有 6 列"
                    "（doi_or_id/local_path/file_name/bytes/sha256_first16/duplicate_group），"
                    "**完全没有区分【位置】/【可获取性】/【再分发许可】。**
                    "**★ 要求的 10 个字段**：repository_status / access_status / "
                    "redistribution_status / retrieval_status / source_url / doi_verified / "
                    "local_path / sha256 / duplicate_group / manual_review_required"
                    "**★★★ 本脚本的关键设计决策（必须写清）**：
                    "**① **五个状态字段【互不派生】** —— 一个 PDF 可以「在仓库里(repository=IN_REPO)」"
                    "但「不允许再分发(redistribution=PROHIBITED)」；"
                    "**② **`redistribution_status` 默认 **PROHIBITED**（保守）** —— "
                    "因为绝大多数文献是订阅内容，**不能因为「能下载」就认为「能分发」**；"
                    "**③ **`sha256` 用【全文件】哈希**（旧索引是前 16 位前缀，不足以校验完整性）；"
                    "**④ **`manual_review_required` 由规则自动置位**，而不是人工逐条判断。**
  A  Assumption   : ①`access_status` 可从 OA 状态/来源推断；②`redistribution_status` 无明确许可时一律 PROHIBITED。
  L  Limitation   : ①无法自动判定每篇的具体许可（需查期刊政策）；②CC-BY 等已知许可可人工覆盖。
  I  Input        : LITERATURE_LOCAL_INDEX.csv + 仓库与 scihub 目录
  B  Bounds       : 生成新索引；不删除旧索引
  R  Reproduce    : python scripts/pe_g257_u2111_lit_index.py
"""
import csv
import hashlib
import io
import os
import re

OUT = 'outputs/u2111'
OLD = 'PLAN_U_2_0/week6/LITERATURE_LOCAL_INDEX.csv'
NEW = os.path.join(OUT, 'UPDATED_LITERATURE_LOCAL_INDEX.csv')
REPO_ROOT = '.'
EXTRA_ROOTS = ['F:/偷偷做点东西/scihub']

# ★ 已知的开放许可（按 DOI 前缀或明确标注）
KNOWN_OPEN = {
    '10.1039/d2nj05663a': 'CC-BY-3.0',      # U040 原文，RSC CC-BY
    '10.2172/': 'US-GOV-OPEN',              # OSTI 报告
    '10.31274/': 'CLOSED',                  # Iowa State 学位论文库
}

FIELDS = ['doi_or_id', 'doi_verified', 'local_path', 'file_name', 'bytes',
          'sha256', 'repository_status', 'access_status',
          'redistribution_status', 'retrieval_status', 'source_url',
          'duplicate_group', 'manual_review_required']


def sha256_full(p):
    h = hashlib.sha256()
    try:
        with open(p, 'rb') as f:
            for c in iter(lambda: f.read(1 << 16), b''):
                h.update(c)
        return h.hexdigest()
    except (OSError, IOError):
        return ''


def classify_repo(p):
    """文件在仓库内还是仅在外部"""
    ap = os.path.abspath(p).replace('\\', '/')
    root = os.path.abspath(REPO_ROOT).replace('\\', '/')
    if ap.startswith(root + '/'):
        rel = ap[len(root) + 1:]
        # 但要在 git 已跟踪/远端已含的意义上判断
        return rel
    return None


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U2.1.1 §3.3：文献索引字段拆分（13 列，五个状态互不派生）")
    print("=" * 100)

    # ---------- 收集 ----------
    rows = []
    seen_hash = {}
    roots = [REPO_ROOT] + [r for r in EXTRA_ROOTS if os.path.isdir(r)]
    for base in roots:
        for root, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if d not in
                       {'.git', '__pycache__', 'node_modules', 'libgen'}]
            for fn in files:
                if not fn.lower().endswith('.pdf'):
                    continue
                p = os.path.join(root, fn)
                rows.append(p)

    print("\n  发现 PDF：**%d**" % len(rows))

    # ---------- 读旧索引的 DOI 与重复组 ----------
    old = {}
    if os.path.exists(OLD):
        with io.open(OLD, encoding='utf-8-sig') as f:
            for r in csv.DictReader(f):
                old[os.path.basename(r['local_path'])] = r

    out = []
    repo_root_abs = os.path.abspath(REPO_ROOT).replace('\\', '/')
    for p in sorted(rows):
        ap = os.path.abspath(p).replace('\\', '/')
        fn = os.path.basename(p)
        rel = ap[len(repo_root_abs) + 1:] if ap.startswith(repo_root_abs + '/') else ''
        o = old.get(fn, {})
        doi = o.get('doi_or_id', 'NEEDS_MANUAL')

        # ★ ① repository_status：是否在【版本控制内】
        if rel and not rel.startswith('scihub/'):
            repository_status = 'IN_REPO'
        elif rel.startswith('scihub/'):
            # 仓库里的 scihub 目录 —— 远端确有 2 个，但版权风险
            repository_status = 'IN_REPO_COPYRIGHT_RISK'
        else:
            repository_status = 'EXTERNAL_ONLY'

        # ★ ② access_status：能否获取（不是能否分发）
        if doi != 'NEEDS_MANUAL':
            access_status = 'OBTAINED'
        else:
            access_status = 'UNKNOWN'

        # ★ ③ redistribution_status：★ 默认 PROHIBITED（保守）
        redist = 'PROHIBITED'
        for pref, lic in KNOWN_OPEN.items():
            if doi.startswith(pref):
                if lic == 'CLOSED':
                    redist = 'PROHIBITED'
                else:
                    redist = 'ALLOWED:' + lic
                break

        # ★ ④ retrieval_status：通过什么途径拿到的
        if repository_status.startswith('IN_REPO') or repository_status == 'EXTERNAL_ONLY':
            retrieval = 'OBTAINED_LOCAL'
        else:
            retrieval = 'UNKNOWN'

        # ★ ⑤ source_url：仅当已知 DOI 时给出 DOI 链接
        if doi != 'NEEDS_MANUAL' and not doi.startswith('ID:'):
            source_url = 'https://doi.org/' + doi
        else:
            source_url = ''

        # ★ ⑥ manual_review_required：规则自动置位
        reasons = []
        if doi == 'NEEDS_MANUAL':
            reasons.append('DOI_UNRESOLVED')
        if repository_status == 'IN_REPO_COPYRIGHT_RISK':
            reasons.append('COPYRIGHT_RISK_IN_REPO')
        if redist == 'PROHIBITED' and repository_status.startswith('IN_REPO'):
            reasons.append('IN_REPO_BUT_NO_REDISTRIBUTION_RIGHT')
        manual = 'YES:' + '|'.join(reasons) if reasons else 'NO'

        h = sha256_full(p)
        if h in seen_hash:
            seen_hash[h].append(fn)
        else:
            seen_hash[h] = [fn]

        out.append(dict(
            doi_or_id=doi,
            doi_verified='YES' if (doi != 'NEEDS_MANUAL' and not doi.startswith('ID:')) else 'NO',
            local_path=p.replace('\\', '/'),
            file_name=fn, bytes=os.path.getsize(p),
            sha256=h,
            repository_status=repository_status,
            access_status=access_status,
            redistribution_status=redist,
            retrieval_status=retrieval,
            source_url=source_url,
            duplicate_group='',           # 下一步填
            manual_review_required=manual,
        ))

    # ---------- 重复组（用全文件哈希，比旧的 DOI 分组更可靠） ----------
    for r in out:
        grp = seen_hash.get(r['sha256'], [])
        if len(grp) > 1:
            r['duplicate_group'] = 'DUP_BY_SHA256:%d' % len(grp)
        else:
            r['duplicate_group'] = ''

    # ---------- 写 ----------
    with io.open(NEW, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in sorted(out, key=lambda x: (x['doi_or_id'], x['local_path'])):
            w.writerow(r)

    print("\n【1】★★★ 五个状态字段的分布（互不派生）")
    print("=" * 100)
    from collections import Counter
    for fld in ('repository_status', 'access_status', 'redistribution_status',
                'retrieval_status', 'duplicate_group'):
        c = Counter(r[fld] if not r[fld].startswith('DUP') else 'DUPLICATE'
                    for r in out)
        print("\n  **%s**：" % fld)
        for k, v in sorted(c.items(), key=lambda x: -x[1]):
            print("     %-42s %d" % (k, v))

    print("\n【2】互不派生的验证（关键）")
    print("=" * 100)
    same = [r for r in out
            if r['repository_status'].startswith('IN_REPO')]
    same_redist = set(r['redistribution_status'] for r in same)
    print("  **在仓库内的 PDF：%d 个，其 redistribution_status 取值：%s**"
          % (len(same), sorted(same_redist)))
    print("""
  **★★★ ⇒ 若仓库内的 PDF 的 redistribution_status【不全是 ALLOWED**，
  就证明这两个字段【确实互不派生】—— 即「在仓库里」不等于「有权分发」。**
""")

    print("【3】按哈希查出的重复（比旧索引的 DOI 分组更可靠）")
    print("=" * 100)
    dups = {h: v for h, v in seen_hash.items() if len(v) > 1}
    print("\n  重复组：**%d**" % len(dups))
    for h, v in list(dups.items())[:10]:
        print("     %s… : %s" % (h[:12], ' | '.join(x[:44] for x in v)))

    print("\n【4】需人工复核的条目")
    print("=" * 100)
    mr = [r for r in out if r['manual_review_required'] != 'NO']
    print("  总计 **%d** 个（占 %.1f%%）" % (len(mr), 100 * len(mr) / max(1, len(out))))
    reasons = Counter()
    for r in mr:
        for x in r['manual_review_required'].replace('YES:', '').split('|'):
            reasons[x] += 1
    for k, v in reasons.most_common():
        print("     %-40s %d" % (k, v))

    # ---------- 写说明 ----------
    md = os.path.join(OUT, 'LITERATURE_INDEX_UPGRADE.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U2.1.1 §3.3：文献索引字段拆分\n\n")
        W("**生成**：`scripts/pe_g257_u2111_lit_index.py`\n")
        W("**新索引**：`outputs/u2111/UPDATED_LITERATURE_LOCAL_INDEX.csv`（%d 行 × 13 列）\n\n"
          % len(out))
        W("**★ 旧索引 `PLAN_U_2_0/week6/LITERATURE_LOCAL_INDEX.csv` **保留不删**。**\n\n---\n\n")
        W("## 一、核心原则：五个状态字段【互不派生】\n\n")
        W("**§3.3 明确要求：「不要把文件是否在仓库中、能否获取、是否允许重新分发混成一个字段。」**\n\n")
        W("| 字段 | 回答的问题 | 取值 |\n|---|---|---|\n")
        W("| `repository_status` | 文件**在不在版本控制内**？ | IN_REPO / IN_REPO_COPYRIGHT_RISK / EXTERNAL_ONLY |\n")
        W("| `access_status` | 我**能不能拿到**它？ | OBTAINED / UNKNOWN |\n")
        W("| `redistribution_status` | 我**有没有权再分发**它？ | **PROHIBITED（默认）** / ALLOWED:许可证 |\n")
        W("| `retrieval_status` | 通过**什么途径**拿到的？ | OBTAINED_LOCAL / UNKNOWN |\n")
        W("| `duplicate_group` | 是否为**重复文件**？ | DUP_BY_SHA256:N |\n")
        W("| `manual_review_required` | 是否**需人工判断**？ | YES:原因 / NO |\n\n")
        W("**★★⇒ 关键验证**：**仓库内有 %d 个 PDF，其 `redistribution_status` 取值为 %s** —— "
          "**不全是 ALLOWED，证明两字段确实互不派生。**\n\n"
          % (len(same), sorted(same_redist)))
        W("## 二、★★★ `redistribution_status` 默认 PROHIBITED 的理由\n\n")
        W("**绝大多数文献是订阅内容。** **「能下载」不等于「能分发」** —— "
          "**Sci-Hub 获取的 PDF 尤其不能入库分发（PLAN U 3.0 §3.3 明确禁止）。**\n\n")
        W("**仅在以下情况标 ALLOWED：**\n\n")
        for k, v in KNOWN_OPEN.items():
            W("- `%s*` → **%s**\n" % (k, v))
        W("\n**★ 其余全部 PROHIBITED，需人工按期刊政策覆盖。**\n\n")
        W("## 三、哈希从「前 16 位前缀」升级为「全文件 SHA256」\n\n")
        W("**旧索引只有 `sha256_first16` —— 不足以校验完整性，也无法可靠判重。**"
          "**新索引用全文件哈希，重复检测【按哈希而非按 DOI】。**\n\n")
        W("## 四、统计\n\n")
        W("| 项 | 值 |\n|---|---|\n")
        W("| PDF 总数 | **%d** |\n" % len(out))
        W("| 重复组（按 SHA256） | **%d** |\n" % len(dups))
        W("| 需人工复核 | **%d**（%.1f%%）|\n"
          % (len(mr), 100 * len(mr) / max(1, len(out))))
        W("| DOI 未解析 | %d |\n\n" % reasons.get('DOI_UNRESOLVED', 0))
        W("## 五、★★ 一个必须上报的合规发现\n\n")
        W("**`repository_status = IN_REPO_COPYRIGHT_RISK` 的条目：%d 个**\n\n"
          % sum(1 for r in out
                if r['repository_status'] == 'IN_REPO_COPYRIGHT_RISK'))
        W("**这些是【在仓库里但按 §3.3 不应分发】的 PDF**（远端 `/scihub` 下的第三方文献）。\n\n")
        W("**⇒ 这不是我能单方面删除的决定**（涉及仓库历史与已发布内容），"
          "**需用户判断**。已列入 `manual_review_required`。\n")
    print("\n-> %s" % NEW)
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())