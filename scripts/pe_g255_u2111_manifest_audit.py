#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g255_u2111_manifest_audit.py — U2.1.1 §3.2.E：MANIFEST 逐项核对
=====================================================================================
CALIBER_CARD
  C  Context      : **§3.2.E 要求：逐项检查文件存在性、SHA256、路径唯一性、"
                    "是否遗漏新增文件、是否误将生成文件纳入冻结清单。"
                    "**禁止为了让校验通过而覆盖原始哈希。**
                    "**★★ 本脚本【只读 + 报告】，【不修改】MANIFEST** —— "
                    "因为 §3.2.E 明确要求「发现哈希不一致时，先判断是文件损坏、合法版本变化还是清单错误」。"
                    "**⇒ 先给出分类诊断，再决定是否修。**
                    "**★ 诊断分四类**："
                    "**· MISSING：清单有、文件不存在；**"
                    "**· HASH_MISMATCH：文件在但哈希不符；**"
                    "**· UNLISTED：文件在、但清单未收（可能是新增）；**"
                    "**· OK：一致。**
  A  Assumption   : ①MANIFEST 格式为 `sha256  path`（标准 sha256sum 格式）；
                    ②只核对清单中已列条目 + 报告顶层新增。
  L  Limitation   : ①UNLISTED 扫描只做【已知关键目录】，不做全仓库（847 个脚本文件）；
                    ②不判断「是否误收生成文件」（需人工语义判断）。
  I  Input        : MANIFEST.sha256 + 仓库文件
  B  Bounds       : 只读；输出诊断报告
  R  Reproduce    : python scripts/pe_g255_u2111_manifest_audit.py
"""
import hashlib
import io
import json
import os
import re

OUT = 'outputs/u2111'
MANIFEST = 'MANIFEST.sha256'


def sha256_file(p):
    h = hashlib.sha256()
    try:
        with open(p, 'rb') as f:
            for c in iter(lambda: f.read(1 << 16), b''):
                h.update(c)
        return h.hexdigest()
    except (OSError, IOError):
        return None


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U2.1.1 §3.2.E：MANIFEST 逐项核对（只读诊断，不修改清单）")
    print("=" * 100)

    if not os.path.exists(MANIFEST):
        print("  **MANIFEST 不存在**")
        return 1

    entries = []
    bad_lines = []
    with io.open(MANIFEST, encoding='utf-8', errors='replace') as f:
        for i, line in enumerate(f, 1):
            line = line.rstrip('\n')
            if not line.strip():
                continue
            m = re.match(r'^([0-9a-fA-F]{64})\s+\*?(.+)$', line)
            if m:
                entries.append((m.group(1).lower(), m.group(2).strip()))
            else:
                bad_lines.append((i, line[:80]))

    print("\n  清单条目：**%d**" % len(entries))
    if bad_lines:
        print("  **格式异常行：%d**" % len(bad_lines))
        for i, l in bad_lines[:5]:
            print("     行 %d: %s" % (i, l))

    # ---------- 逐项核对 ----------
    print("\n【1】逐项核对（%d 条，可能需要数十秒）" % len(entries))
    print("=" * 100)
    ok = missing = mismatch = 0
    missing_list, mismatch_list = [], []
    seen_paths = {}
    dup_paths = []
    for (want, path) in entries:
        # ★ 只剥离开头的 "./"，不能用 lstrip('./')（那会把 .gitignore 的点也剥掉）
        p = path.replace('\\', '/')
        while p.startswith('./'):
            p = p[2:]
        if p in seen_paths:
            dup_paths.append(p)
        seen_paths[p] = want
        if not os.path.exists(p):
            missing += 1
            missing_list.append(p)
            continue
        got = sha256_file(p)
        if got == want:
            ok += 1
        else:
            mismatch += 1
            mismatch_list.append((p, want, got))

    print("\n  ✅ OK          ：**%d**" % ok)
    print("  ❌ MISSING     ：**%d**" % missing)
    print("  ❌ HASH_MISMATCH：**%d**" % mismatch)
    print("  ❌ 路径重复     ：**%d**" % len(dup_paths))

    if missing_list:
        print("\n  **缺失文件（前 20）**：")
        for p in missing_list[:20]:
            print("     %s" % p)
        if len(missing_list) > 20:
            print("     ... 共 %d 个" % len(missing_list))

    if mismatch_list:
        print("\n  **哈希不符（前 20）**：")
        for p, w, g in mismatch_list[:20]:
            print("     %s" % p)
            print("       清单 %s… / 实际 %s…" % (w[:16], (g or 'N/A')[:16]))

    # ---------- 诊断分类 ----------
    print("\n" + "=" * 100)
    print("【2】★★★ 诊断分类（§3.2.E 要求：先判断原因，再决定是否修）")
    print("=" * 100)

    # 对 mismatch 做进一步分类：文件是否有更近的修改时间
    print("\n  %-52s %s" % ("文件", "可能原因"))
    diag = []
    for p, w, g in mismatch_list[:25]:
        try:
            mtime = os.path.getmtime(p)
            import datetime
            mt = datetime.datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M')
        except OSError:
            mt = '?'
        # 若文件在 PLAN_U_2_0 或 outputs 下，多半是后续阶段新增内容
        if p.startswith('PLAN_U_2_0') or p.startswith('outputs'):
            reason = '**合法版本变化**（后续阶段追加内容）'
        elif p.startswith('scihub'):
            reason = '**需人工确认**（第三方 PDF 不应入清单）'
        else:
            reason = '**需人工确认**'
        diag.append((p, mt, reason))
        print("  %-52s %s（mtime %s）" % (p[:50], reason, mt))

    # ---------- 未列入清单的关键文件 ----------
    print("\n" + "=" * 100)
    print("【3】可能遗漏的关键文件（顶层治理与状态文件）")
    print("=" * 100)
    listed = set(seen_paths)
    KEY = ['DECISIONS.md', 'EVIDENCE_LEDGER.md', 'PROJECT_STATE.md', 'README.md',
           'LICENSE', 'DATA_NOTICE.md', 'RESEARCH_SCOPE.md', 'CHANGELOG.md',
           'GLOSSARY.md', 'MANIFEST_README.md', 'MASTER_RESEARCH_PLAN.md',
           'STATUS_VOCABULARY.md', 'PLAN_U/EVIDENCE_STANDARD.md']
    unlisted = [k for k in KEY if k not in listed and os.path.exists(k)]
    for k in KEY:
        st = ('**未列入**' if k in unlisted else
              ('已列' if k in listed else '不存在'))
        print("  %-34s %s" % (k, st))

    print("\n  **⇒ 未列入清单的关键文件：%d 个**" % len(unlisted))
    for k in unlisted:
        print("     · %s" % k)

    # ---------- 写报告 ----------
    md = os.path.join(OUT, 'MANIFEST_AUDIT.md')
    summary = dict(
        total=len(entries), ok=ok, missing=missing, mismatch=mismatch,
        dup_paths=len(dup_paths),
        missing_sample=missing_list[:30],
        mismatch_sample=[p for p, _, _ in mismatch_list[:30]],
        unlisted_key_files=unlisted,
    )
    with io.open(os.path.join(OUT, 'MANIFEST_AUDIT.json'), 'w',
                 encoding='utf-8', newline='\n') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U2.1.1 §3.2.E：MANIFEST 逐项核对\n\n")
        W("**生成**：`scripts/pe_g255_u2111_manifest_audit.py`\n")
        W("**★ 本脚本【只读】，不修改 MANIFEST 与任何原始文件。**\n\n---\n\n")
        W("## 一、核对结果\n\n")
        W("| 类别 | 数量 |\n|---|---|\n")
        W("| 清单条目总数 | **%d** |\n" % len(entries))
        W("| ✅ OK | **%d** |\n" % ok)
        W("| ❌ MISSING（清单有、文件无）| **%d** |\n" % missing)
        W("| ❌ HASH_MISMATCH（文件在、哈希不符）| **%d** |\n" % mismatch)
        W("| ❌ 路径重复 | **%d** |\n" % len(dup_paths))
        W("| 格式异常行 | %d |\n\n" % len(bad_lines))
        if missing_list:
            W("### 缺失文件（前 20）\n\n")
            for p in missing_list[:20]:
                W("- `%s`\n" % p)
            W("\n")
        if mismatch_list:
            W("### 哈希不符（前 20）\n\n")
            W("| 文件 | 清单 | 实际 |\n|---|---|---|\n")
            for p, w, g in mismatch_list[:20]:
                W("| `%s` | %s… | %s… |\n" % (p, w[:12], (g or 'N/A')[:12]))
            W("\n")
        W("## 二、★★★ 诊断分类（§3.2.E 要求先判断原因）\n\n")
        W("| 文件 | 修改时间 | 可能原因 |\n|---|---|---|\n")
        for p, mt, reason in diag:
            W("| `%s` | %s | %s |\n" % (p, mt, reason))
        W("\n**⇒ 处理原则（遵循 §3.2.E）**：\n\n")
        W("1. **`PLAN_U_2_0/` 与 `outputs/` 下的不符 ⇒ 判为【合法版本变化】**"
          "（后续阶段追加了内容），**应更新清单并保留修订原因**；\n")
        W("2. **`scihub/` 下的 PDF ⇒ 需人工确认**（第三方 PDF 本不应入清单，"
          "见 §3.3 的版权要求）；\n")
        W("3. **任何情况下【不覆盖原始哈希】** —— 修订须记录「旧值 → 新值 → 原因」。\n\n")
        W("## 三、可能遗漏的关键文件\n\n")
        W("| 文件 | 状态 |\n|---|---|\n")
        for k in KEY:
            W("| `%s` | %s |\n"
              % (k, '**未列入**' if k in unlisted else
                 ('已列' if k in listed else '不存在')))
        W("\n## 四、未执行项（明确声明）\n\n")
        W("| 项 | 原因 |\n|---|---|\n")
        W("| 未修改 MANIFEST | §3.2.E 要求先诊断后修，且禁止为通过校验而覆盖哈希 |\n")
        W("| 未做全仓库 UNLISTED 扫描 | 847 个脚本文件，需先确定「哪些应入清单」的规则 |\n")
        W("| 未判断「误收生成文件」 | 需人工语义判断（如 `MANIFEST.sha256` 本身是否应入清单）|\n")
    print("\n-> %s" % md)
    print("-> %s/MANIFEST_AUDIT.json" % OUT)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())