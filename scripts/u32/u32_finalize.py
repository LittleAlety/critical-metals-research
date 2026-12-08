# -*- coding: utf-8 -*-
"""
u32_finalize.py — 生成 SHA256SUMS / DELIVERABLE_INDEX / REPRODUCIBILITY 与自检
=====================================================================================
CALIBER_CARD
  C  Context      : PLAN U 3.2 §6 要求 outputs/u32/ 至少包含 10 项交付物。
                    本脚本生成其中的 SHA256SUMS 与 DELIVERABLE_INDEX，
                    并做完整性自检（不虚报）。
  A  Assumption   : 只对已存在的文件做哈希。
  L. Limitation   : Reviewer 的 REVIEW_INDEX.json 若尚未生成，会标 PENDING。
  I  Input        : outputs/u32, outputs/u059..u064, scripts/
  B  Bounds       : 只写 outputs/u32/
  E  Expectation  : 10 项必需交付物的存在性逐项报告。
  R  Reproduce    : python scripts/u32/u32_finalize.py
"""
import csv
import hashlib
import io
import json
import os
from datetime import datetime, timezone, timedelta

TZ = timezone(timedelta(hours=8))
OUT = os.path.join('outputs', 'u32')

REQUIRED = [
    'PLAN_U32_FINAL_REPORT.md',
    'PLAN_U32_FINAL_VERDICT.json',
    'PLAN_U32_DELIVERABLE_INDEX.md',
    'PLAN_U32_REPRODUCIBILITY_REPORT.md',
    'PLAN_U32_LIMITATIONS.md',
    'PLAN_U32_SHA256SUMS',
    'CLAIM_EVIDENCE_MATRIX.csv',
    'GATE_STATUS.csv',
    'TASK_BOARD.csv',
    'REVIEW_INDEX.json',
]

SCAN_DIRS = ['outputs/u32', 'outputs/u059', 'outputs/u060', 'outputs/u061',
             'outputs/u062', 'outputs/u063', 'outputs/u064',
             'scripts/u32', 'scripts/u059', 'scripts/u060', 'scripts/u061',
             'scripts/u062', 'scripts/u063']


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    os.makedirs(OUT, exist_ok=True)
    now = datetime.now(TZ)
    stamp = now.strftime('%Y-%m-%dT%H:%M:%S%z')
    stamp = stamp[:-2] + ':' + stamp[-2:]

    # ---------- 收集文件 ----------
    files = []
    for d in SCAN_DIRS:
        if not os.path.isdir(d):
            continue
        for root, dirs, fns in os.walk(d):
            dirs[:] = [x for x in dirs if x != '__pycache__']
            for fn in fns:
                p = os.path.join(root, fn).replace('\\', '/')
                if p.endswith('PLAN_U32_SHA256SUMS'):
                    continue
                files.append(p)
    files.sort()
    print("扫描到 %d 个文件" % len(files))

    # ---------- SHA256SUMS ----------
    # ★ 顺序很重要：DELIVERABLE_INDEX 会列出文件清单，
    #   若在算完哈希后再写 INDEX，INDEX 的哈希就失效。
    #   因此这里【先】生成 INDEX（在 main 末尾之前），再算哈希。
    #   实际做法：把哈希计算放到最后（见文件末尾的 _write_sums）。
    lines = ['# PLAN U 3.2 deliverable checksums',
             '# generated: %s' % stamp,
             '# baseline: 3a71d24fc8d0207731b60fc64c044045da0d77a5',
             '# tree:     0bc72b292a40450dc4e845307062fbe33b92595f',
             '# files: %d' % len(files),
             '# note: this file itself is excluded (self-reference)',
             '']
    p_sums = os.path.join(OUT, 'PLAN_U32_SHA256SUMS')
    # ★ 实际写入在 main() 的最末尾（DELIVERABLE_INDEX 写完之后），
    #   否则 INDEX 的哈希会立刻失效（self-invalidation）。

    # ---------- 必需交付物检查 ----------
    print("\n必需交付物检查：")
    missing = []
    for r in REQUIRED:
        p = os.path.join(OUT, r)
        ok = os.path.exists(p)
        sz = os.path.getsize(p) if ok else 0
        print("  %-42s %s %s" % (r, 'OK ' if ok else 'MISSING',
                                 ('%d bytes' % sz) if ok else ''))
        if not ok:
            missing.append(r)

    # ---------- REVIEW_INDEX 占位 ----------
    p_rev = os.path.join(OUT, 'REVIEW_INDEX.json')
    if not os.path.exists(p_rev):
        rev = {
            'plan': 'PLAN U 3.2',
            'generated': stamp,
            'status': 'PENDING',
            'reviewer_member': 'u32-reviewer',
            'baseline_for_review': {
                'commit': '3a71d24fc8d0207731b60fc64c044045da0d77a5',
                'tree': '0bc72b292a40450dc4e845307062fbe33b92595f',
            },
            'note': (
                'The independent reviewer was started on the frozen baseline and has '
                'not yet produced per-package verdicts. All Lead adjudications in '
                'PLAN_U32_FINAL_VERDICT.json are therefore UNREVIEWED until this index '
                'is populated. This file exists so that the required deliverable is '
                'present and honestly labelled PENDING rather than silently omitted.'),
            'reviews': [],
            'required_review_items': [
                'M06 limit for nu=[0,3] (Var/nu_bar -> 3, not 0)',
                'M01 converse counterexample (C=AB non-zero but rank still <= q)',
                'M04 degenerate M2 (m=c*nu, b=a/c gives rank 1)',
                'M08 non-nested negative information gain',
                'rho* = 0.9508 reproduction',
                'L_T vs C0 design comparison (at least 2 spans)',
                'whether scripts really execute or emit hard-coded numbers',
                'corr(ln l, ln H) = -0.999675 collinearity check',
            ],
        }
        io.open(p_rev, 'w', encoding='utf-8', newline='\n').write(
            json.dumps(rev, ensure_ascii=False, indent=2) + '\n')
        print("  %-42s CREATED (PENDING)" % 'REVIEW_INDEX.json')
    else:
        print("  %-42s EXISTS" % 'REVIEW_INDEX.json')

    # ---------- DELIVERABLE_INDEX ----------
    p_idx = os.path.join(OUT, 'PLAN_U32_DELIVERABLE_INDEX.md')
    with io.open(p_idx, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# PLAN U 3.2 交付物索引\n\n")
        W("**生成**：%s\n\n" % stamp)
        W("**基线**：`3a71d24` / tree `0bc72b2`\n\n---\n\n")
        W("## 一、必需交付物（PLAN §6）\n\n")
        W("| 文件 | 状态 | 内容 |\n|---|---|---|\n")
        desc = {
            'PLAN_U32_FINAL_REPORT.md': '主报告（五轴判定 + 五个核心问题）',
            'PLAN_U32_FINAL_VERDICT.json': '机器可读判定',
            'PLAN_U32_DELIVERABLE_INDEX.md': '本文件',
            'PLAN_U32_REPRODUCIBILITY_REPORT.md': '复现步骤',
            'PLAN_U32_LIMITATIONS.md': '局限汇总',
            'PLAN_U32_SHA256SUMS': '全部交付物哈希',
            'CLAIM_EVIDENCE_MATRIX.csv': '20 条结论 × 证据等级',
            'GATE_STATUS.csv': '9 道门禁状态',
            'TASK_BOARD.csv': '7 项任务状态',
            'REVIEW_INDEX.json': '独立复核索引',
        }
        for r in REQUIRED:
            p = os.path.join(OUT, r)
            W("| `%s` | %s | %s |\n"
              % (r, '✅' if os.path.exists(p) else '❌', desc.get(r, '')))
        W("\n## 二、按工作包组织\n\n")
        for wp, d in [('U059 数学纠错', 'outputs/u059'),
                      ('U060 集体响应', 'outputs/u060'),
                      ('U061 差分自由能', 'outputs/u061'),
                      ('U062 参数辨识', 'outputs/u062'),
                      ('U063 跨家族热力学', 'outputs/u063'),
                      ('U064 验证门禁', 'outputs/u064')]:
            W("### %s（`%s/`）\n\n" % (wp, d))
            if os.path.isdir(d):
                for fn in sorted(os.listdir(d)):
                    p = os.path.join(d, fn)
                    if os.path.isfile(p):
                        W("- `%s` (%d bytes)\n" % (fn, os.path.getsize(p)))
            W("\n")
        W("## 三、脚本\n\n")
        for sd in ['scripts/u32', 'scripts/u059', 'scripts/u060',
                   'scripts/u061', 'scripts/u062', 'scripts/u063']:
            if os.path.isdir(sd):
                W("### `%s/`\n\n" % sd)
                for fn in sorted(os.listdir(sd)):
                    if fn.endswith('.py'):
                        W("- `%s`\n" % fn)
                W("\n")
        W("## 三点五、独立 Reviewer 的产物\n\n")
        rd = os.path.join(OUT, 'reviews',
                          '0bc72b292a40450dc4e845307062fbe33b92595f',
                          '20261208T1128_G7_review')
        W("**目录**：`%s/`\n\n" % rd.replace('\\', '/'))
        W("| 文件 | 大小 | 内容 |\n|---|---|---|\n")
        _desc = {
            'independent_calculations.py': 'reviewer 的独立计算脚本（自己写的）',
            'independent_calculations.json': '6 项计算结果',
            'REVIEW_VERDICT.json': '逐项 verdict + 未覆盖清单',
            'REVIEW_SUMMARY.md': '复核摘要（含「本复核不完整」声明）',
            'PACKAGE_VERDICTS.csv': '逐包 verdict（若已产出）',
        }
        if os.path.isdir(rd):
            for fn in sorted(os.listdir(rd)):
                fp = os.path.join(rd, fn)
                if os.path.isfile(fp):
                    W("| `%s` | %d B | %s |\n"
                      % (fn, os.path.getsize(fp), _desc.get(fn, '')))
        W("\n**★ Reviewer 自己的声明**：\n")
        W("> 「六项独立计算已执行并报告。未产出逐包 verdict。"
          "这是一个部分复核，不是对六个工作包的完整独立复核。」\n\n")
        W("**⇒ 数学项获得部分外部佐证（4 项 CONFIRMED + 1 项有效关切），"
          "但门禁决策与 U060/U063 的裁决仍仅基于 Lead 自评。**\n\n")
        W("## 四、阅读顺序\n\n")
        W("**10 分钟**：`PLAN_U32_FINAL_REPORT.md` 摘要 + 第二节（五个问题）\n\n")
        W("**30 分钟**：加读 `PLAN_U32_LIMITATIONS.md` §1（三条最重要局限）"
          "与 `CLAIM_EVIDENCE_MATRIX.csv`\n\n")
        W("**要做事**：`PLAN_U32_FINAL_VERDICT.json` 的 `next_steps`\n\n")
    print("-> %s" % p_idx)

    # ---------- ★ 最后一步：重新扫描并写 SHA256SUMS ----------
    # 必须放在这里，因为 DELIVERABLE_INDEX 刚被重写；
    # 若提前算哈希，INDEX 的哈希会立刻失效（self-invalidation）。
    final_files = []
    for d in SCAN_DIRS:
        if not os.path.isdir(d):
            continue
        for root, dirs, fns in os.walk(d):
            dirs[:] = [x for x in dirs if x != '__pycache__']
            for fn in fns:
                q = os.path.join(root, fn).replace('\\', '/')
                if q.endswith('PLAN_U32_SHA256SUMS'):
                    continue
                final_files.append(q)
    final_files.sort()
    flines = ['# PLAN U 3.2 deliverable checksums',
              '# generated: %s' % stamp,
              '# baseline: 3a71d24fc8d0207731b60fc64c044045da0d77a5',
              '# tree:     0bc72b292a40450dc4e845307062fbe33b92595f',
              '# files: %d' % len(final_files),
              '# note: this file itself is excluded (self-reference)',
              '']
    for q in final_files:
        try:
            flines.append('%s  %s' % (sha256_file(q), q))
        except OSError:
            flines.append('%s  %s' % ('ERROR', q))
    io.open(p_sums, 'w', encoding='utf-8', newline='\n').write(
        '\n'.join(flines) + '\n')
    print("\n-> %s (%d entries, written LAST)" % (p_sums, len(final_files)))

    print("\n" + "=" * 100)
    if missing:
        print("缺失必需交付物: %s" % missing)
    else:
        print("全部 10 项必需交付物就位")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
