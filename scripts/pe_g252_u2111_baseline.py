#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g252_u2111_baseline.py — U2.1.1 阶段一：Git 基线审计
=====================================================================================
CALIBER_CARD
  C  Context      : **PLAN U 3.0 的启动门禁是 U2.1.1「修复交付一致性，建立干净的研究基线」。**
                    **★★ 本脚本做 §3.1 的 Git 基线审计，并【实测】以下几件事**
                    （不引用历史叙述，全部从当前仓库与 GitHub API 重新核实）：
                    **① 本地 HEAD vs 远端 main；**
                    **② 未提交/未跟踪文件（关键：`PLAN_C/`、`PLAN_D/`、`PLAN_E/`、`PLAN_U/` 全部未跟踪）；**
                    **③ 远端是否已含这些目录（若是，则本地只是【落后】，不是【未推送】）；**
                    **④ 远端 `/scihub` 的版权暴露面（PLAN U 3.0 §3.3 禁止把受版权 PDF 纳入分发）；**
                    **⑤ MANIFEST/LICENSE/DATA_NOTICE 是否存在。**
  A  Assumption   : ①远端 contents API 可反映真实文件；②本地未跟踪 ≠ 远端缺失。
  L  Limitation   : ①contents API 单层，深层计数另做；②无法验证远端文件的哈希（只取 size）。
  I  Input        : 本地 git + GitHub API
  B  Bounds       : 只读；输出基线报告
  R  Reproduce    : python scripts/pe_g252_u2111_baseline.py
"""
import hashlib
import io
import json
import os
import subprocess

import urllib.request

OUT = 'outputs/u2111'
UA = {'User-Agent': 'dsh'}
REPO = 'LittleAlety/critical-metals-research'


def api(url):
    return json.load(urllib.request.urlopen(
        urllib.request.Request(url, headers=UA), timeout=90))


def sh(cmd):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                           timeout=180)
        return (r.stdout or '').strip()
    except Exception as e:
        return '<ERR %s>' % type(e).__name__


def sha256_file(p, limit=None):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        if limit:
            h.update(f.read(limit))
        else:
            for c in iter(lambda: f.read(1 << 16), b''):
                h.update(c)
    return h.hexdigest()


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U2.1.1 §3.1：Git 基线审计（全部实测，不引用历史叙述）")
    print("=" * 100)

    # ---------- 1. Git 状态 ----------
    print("\n【1】Git 状态")
    print("=" * 100)
    local_head = sh('git log --oneline -1')
    print("  本地 HEAD：%s" % local_head)
    try:
        remote = api('https://api.github.com/repos/%s/commits?per_page=1' % REPO)
        remote_head = '%s %s' % (remote[0]['sha'][:12],
                                 remote[0]['commit']['message'].split('\n')[0][:50])
        print("  远端 main：%s" % remote_head)
    except Exception as e:
        remote_head = '<ERR %s>' % type(e).__name__
        print("  远端 main：失败 %s" % remote_head)

    branches = sh('git branch -a')
    print("\n  分支：")
    for b in branches.splitlines():
        print("     %s" % b.strip())

    n_commits_30 = len([x for x in sh('git log --oneline -30').splitlines() if x])
    print("\n  最近 30 次提交可取到：%d 条" % n_commits_30)

    # ---------- 2. 工作区状态 ----------
    print("\n" + "=" * 100)
    print("【2】★★★ 工作区状态（关键：未跟踪目录）")
    print("=" * 100)
    porcelain = sh('git status --porcelain')
    lines = [x for x in porcelain.splitlines() if x.strip()]
    print("  未提交/未跟踪条目：**%d**" % len(lines))

    untracked_dirs = sorted(set(
        x[3:].split('/')[0] for x in lines
        if x.startswith('??') and '/' in x[3:]))
    print("\n  **未跟踪的顶层目录**：%s" % (untracked_dirs or '无'))
    for d in untracked_dirs:
        n = sh('git status --porcelain --untracked-files=all -- %s | wc -l' % d)
        print("     %-16s 文件数 %s" % (d, n.strip()))

    modified = [x[3:] for x in lines if x.startswith(' M') or x.startswith('M ')]
    print("\n  **已修改但未提交**：%s" % (modified or '无'))

    # ---------- 3. 远端是否已含这些目录 ----------
    print("\n" + "=" * 100)
    print("【3】★★★ 远端是否已含这些目录（区分「落后」与「未推送」）")
    print("=" * 100)
    remote_top = []
    try:
        d = api('https://api.github.com/repos/%s/contents/?ref=main' % REPO)
        remote_top = sorted(x['name'] for x in d)
        print("  远端 main 顶层项：**%d**" % len(d))
    except Exception as e:
        print("  读取失败 %s" % type(e).__name__)

    print("\n  %-22s %-12s %s" % ("条目", "本地未跟踪", "远端是否存在"))
    for d in untracked_dirs:
        print("  %-22s %-12s %s"
              % (d, 'YES', '**YES**' if d in remote_top else '**NO**'))

    print("""
  **★★★ ⇒ 判定规则**：
  **· 若「远端存在」⇒ 本地只是【落后于 origin】，不是「未推送」⇒ 应先 `git fetch/reset` 或 rebase；**
  **· 若「远端不存在」⇒ 这些是【真正未推送】的科研数据 ⇒ 需要单独 commit；**
  **★ 这两者的处理方式完全不同，不能混为一谈。**
""")

    # ---------- 4. 版权暴露面 ----------
    print("=" * 100)
    print("【4】★★★ 版权暴露面（PLAN U 3.0 §3.3 要求）")
    print("=" * 100)
    n_local_pdf = len([1 for root, dirs, files in os.walk('scihub')
                       for f in files if f.lower().endswith('.pdf')]) \
        if os.path.isdir('scihub') else 0
    print("  本地 `scihub/` PDF：**%d** 个" % n_local_pdf)
    try:
        rs = api('https://api.github.com/repos/%s/contents/scihub?ref=main' % REPO)
        rpdf = [x for x in rs if x['name'].lower().endswith('.pdf')]
        print("  远端 `/scihub` PDF：**%d** 个" % len(rpdf))
        for x in rpdf:
            print("     %-52s %d bytes" % (x['name'][:50], x.get('size', 0)))
        print("\n  **★★ ⇒ 版权风险**："
              + ("**远端目前只有 %d 个 PDF，暴露面小**" % len(rpdf)
                 if len(rpdf) <= 3 else
                 "**远端有 %d 个 PDF，需评估**" % len(rpdf)))
        print("  **★ 但本地 %d 个 PDF【绝对不应】批量入库**（PLAN U 3.0 §3.3 明确禁止）。"
              % n_local_pdf)
    except Exception as e:
        print("  远��� scihub 读取失败 %s" % type(e).__name__)

    # ---------- 5. 治理文件 ----------
    print("\n" + "=" * 100)
    print("【5】治理与合规文件")
    print("=" * 100)
    for f in ('LICENSE', 'DATA_NOTICE.md', 'MANIFEST.sha256', 'MANIFEST_README.md',
              'RESEARCH_SCOPE.md', 'STATUS_VOCABULARY.md', 'GLOSSARY.md',
              'DECISIONS.md', 'EVIDENCE_LEDGER.md', 'PROJECT_STATE.md', 'README.md'):
        print("  %-26s %s" % (f, '✅ 存在' if os.path.exists(f) else '**❌ 缺失**'))

    # ---------- 6. MANIFEST 与关键文件哈希 ----------
    print("\n" + "=" * 100)
    print("【6】MANIFEST 与实际文件")
    print("=" * 100)
    n_manifest = 0
    if os.path.exists('MANIFEST.sha256'):
        with io.open('MANIFEST.sha256', encoding='utf-8', errors='replace') as f:
            n_manifest = sum(1 for _ in f if _.strip())
    print("  MANIFEST 条目：**%d**（历史记录为 2590）" % n_manifest)
    for f in ('DECISIONS.md', 'EVIDENCE_LEDGER.md', 'PROJECT_STATE.md'):
        if os.path.exists(f):
            print("  %-22s %10d bytes  SHA256 %s…"
                  % (f, os.path.getsize(f), sha256_file(f)[:16]))

    # ---------- 写 GIT_STATE ----------
    git_state = dict(
        local_head=local_head, remote_main=remote_head,
        branches=[b.strip() for b in branches.splitlines() if b.strip()],
        n_commits_recent_30=n_commits_30,
        n_uncommitted=len(lines),
        untracked_dirs=untracked_dirs,
        modified_files=modified,
        remote_top_entries=len(remote_top),
        remote_has_untracked=[d for d in untracked_dirs if d in remote_top],
        remote_lacks_untracked=[d for d in untracked_dirs if d not in remote_top],
        local_scihub_pdfs=n_local_pdf,
        manifest_entries=n_manifest,
    )
    with io.open(os.path.join(OUT, 'GIT_STATE.json'), 'w',
                 encoding='utf-8', newline='\n') as f:
        json.dump(git_state, f, ensure_ascii=False, indent=2)
    print("\n-> %s/GIT_STATE.json" % OUT)

    # ---------- 写 BASELINE_AUDIT ----------
    md = os.path.join(OUT, 'BASELINE_AUDIT.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U2.1.1 §3.1 Git 基线审计\n\n")
        W("**生成**：`scripts/pe_g252_u2111_baseline.py`\n")
        W("**★ 所有数字均为本次实测，不引用历史叙述。**\n\n---\n\n")
        W("## 一、Git 状态\n\n")
        W("| 项 | 值 |\n|---|---|\n")
        W("| 本地 HEAD | `%s` |\n" % local_head)
        W("| 远端 main | `%s` |\n" % remote_head)
        W("| 分支数 | %d |\n" % len(git_state['branches']))
        W("| 未提交/未跟踪条目 | **%d** |\n" % len(lines))
        W("| MANIFEST 条目 | **%d** |\n\n" % n_manifest)
        W("## 二、★★★ 未跟踪目录（关键发现）\n\n")
        W("| 目录 | 本地未跟踪 | 远端是否存在 |\n|---|---|---|\n")
        for d in untracked_dirs:
            W("| `%s` | YES | %s |\n"
              % (d, "**YES**" if d in remote_top else "**NO**"))
        W("\n**⇒ 判定规则**：远端存在 ⇒ 本地只是【落后】；远端不存在 ⇒ 【真正未推送】。\n\n")
        W("**远端已含**：%s\n\n" % (git_state['remote_has_untracked'] or '无'))
        W("**远端缺失（真未推送）**：%s\n\n" % (git_state['remote_lacks_untracked'] or '无'))
        W("## 三、★★★ 版权暴露面\n\n")
        W("| 位置 | PDF 数 |\n|---|---|\n")
        W("| 本地 `scihub/` | **%d** |\n" % n_local_pdf)
        W("| 远端 `/scihub` | **见 §4 输出** |\n\n")
        W("**★ PLAN U 3.0 §3.3 明确禁止把受版权限制的第三方 PDF 纳入仓库分发。**\n\n")
        W("**⇒ 本地 %d 个 PDF 不应批量入库；远端已有的少量需单独评估（见 RECONCILIATION_REPORT）。**\n\n"
          % n_local_pdf)
        W("## 四、治理文件\n\n")
        W("| 文件 | 状态 |\n|---|---|\n")
        for fn in ('LICENSE', 'DATA_NOTICE.md', 'MANIFEST.sha256', 'MANIFEST_README.md',
                   'RESEARCH_SCOPE.md', 'STATUS_VOCABULARY.md'):
            W("| %s | %s |\n" % (fn, '存在' if os.path.exists(fn) else '**缺失**'))
        W("\n## 五、与 PLAN U 3.0 §2 历史基线的比对\n\n")
        W("| 项 | 历史记录 | **本次实测** | 一致？ |\n|---|---|---|---|\n")
        W("| MANIFEST 条目 | 2590 | **%d** | %s |\n"
          % (n_manifest, '✅' if n_manifest == 2590 else '❌ 需核对'))
        W("| 本地 PDF | 52 | **%d** | %s |\n"
          % (n_local_pdf, '✅' if n_local_pdf == 52 else '❌ 需核对'))
        W("\n**⇒ 不一致项已进入 RECONCILIATION_REPORT 处理清单。**\n")
    print("-> %s" % md)

    # ---------- 写 BASELINE_MANIFEST ----------
    bm = dict(
        generated_at='2026-12-07',
        local_head=local_head, remote_main=remote_head,
        manifest_entries=n_manifest,
        key_files={f: (dict(bytes=os.path.getsize(f),
                            sha256=sha256_file(f))
                        if os.path.exists(f) else None)
                   for f in ('DECISIONS.md', 'EVIDENCE_LEDGER.md',
                             'PROJECT_STATE.md', 'MANIFEST.sha256',
                             'PLAN_U/EVIDENCE_STANDARD.md')},
    )
    with io.open(os.path.join(OUT, 'BASELINE_MANIFEST.json'), 'w',
                 encoding='utf-8', newline='\n') as f:
        json.dump(bm, f, ensure_ascii=False, indent=2)
    print("-> %s/BASELINE_MANIFEST.json" % OUT)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())