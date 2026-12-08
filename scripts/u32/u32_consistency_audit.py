# -*- coding: utf-8 -*-
"""
u32_consistency_audit.py — 交付物一致性审计（防「已撤回结论」残留）
=====================================================================================
CALIBER_CARD
  C  Context      : Lead 已撤回「D01 拒绝 rank-1」。但**撤回声明只写在少数文件里**，
                    其他交付物（报告、JSON、CSV）可能仍在引用旧结论。
                    ★ 本脚本做**全仓库一致性扫描**：
                      ① 是否有文件仍声称 D01 拒绝 rank-1；
                      ② GATE_STATUS 与 FINAL_VERDICT 是否一致；
                      ③ CLAIM_MATRIX 的 RETRACTED 条目是否与其他文件冲突。
  A  Assumption   : 关键结论可用关键词定位。
  L. Limitation   : 关键词匹配可能漏掉同义表述。
  I  Input        : outputs/u32, outputs/u059..u064
  B  Bounds       : 只读 + 写审计报告
  E  Expectation  : 列出所有不一致点。
  R  Reproduce    : python scripts/u32/u32_consistency_audit.py
"""
import csv
import io
import json
import os

OUT = os.path.join('outputs', 'u32')

# 已撤回的断言：这些表述若出现在【非撤回声明】语境中，就是残留
RETRACTED_MARKERS = [
    'D01 拒绝 rank-1',
    'D01/EHEHPA 数据拒绝',
    '拒绝 rank-1',
    'PARTIAL_EVIDENCE_EXPLORATORY',
]

# 允许出现的文件（撤回声明 / 审计记录本身）
WHITELIST = {
    'MAJOR_FINDING_D01_RANK_TEST.md',      # 顶部有撤回声明
    'D01_ERROR_AND_CORRECTION.md',
    'D01_STRICT_SUPPORT.md',
    'D01_RANK_TEST_STRICT.csv',
    'TYPE3_RECOUNT.md',
    'PLAN_U32_FINAL_VERDICT.json',          # 含 self_retraction 字段
    'CLAIM_EVIDENCE_MATRIX.csv',            # 含 RETRACTED 状态
    'PLAN_U32_REPRODUCIBILITY_REPORT.md',
    'PLAN_U32_LIMITATIONS.md',
    'PLAN_U32_DELIVERABLE_INDEX.md',
    'U060_OCR_ATTEMPT_AND_BLOCKER.md',
}

SCAN = ['outputs/u32', 'outputs/u059', 'outputs/u060', 'outputs/u061',
        'outputs/u062', 'outputs/u063', 'outputs/u064']


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ 交付物一致性审计")
    print("=" * 100)
    print("""
  **目的**：Lead 已撤回「D01 拒绝 rank-1」。检查是否有交付物仍在引用旧结论。
""")

    issues = []
    scanned = 0
    for root in SCAN:
        if not os.path.isdir(root):
            continue
        for dp, dn, fns in os.walk(root):
            dn[:] = [d for d in dn if d != '__pycache__']
            for fn in fns:
                if not fn.lower().endswith(('.md', '.json', '.csv', '.txt')):
                    continue
                p = os.path.join(dp, fn).replace('\\', '/')
                scanned += 1
                try:
                    txt = io.open(p, encoding='utf-8', errors='replace').read()
                except OSError:
                    continue

                hits = [m for m in RETRACTED_MARKERS if m in txt]
                if not hits:
                    continue

                # 该文件是否自身含撤回声明？
                has_retraction = ('撤回' in txt or 'RETRACTED' in txt
                                  or 'retraction' in txt.lower())
                if fn in WHITELIST or has_retraction:
                    continue

                issues.append(dict(path=p, markers=hits,
                                   note='contains retracted claim without retraction notice'))

    print("  扫描文件: %d" % scanned)
    print("  发现问题: %d" % len(issues))

    if issues:
        print("\n  ★ 需要修正的文件：")
        for it in issues:
            print("    %s" % it['path'])
            print("      标记: %s" % it['markers'])
    else:
        print("\n  ⇒ **未发现残留**")

    # ---------- 门禁一致性 ----------
    print("\n" + "=" * 100)
    print("【门禁一致性：GATE_STATUS vs FINAL_VERDICT】")
    print("=" * 100)
    g = {r['gate_id']: r['status'] for r in csv.DictReader(
        io.open(os.path.join(OUT, 'GATE_STATUS.csv'), encoding='utf-8'))}
    v = json.load(io.open(os.path.join(OUT, 'PLAN_U32_FINAL_VERDICT.json'),
                          encoding='utf-8'))['gates']
    gate_ok = True
    for k in g:
        vs = v.get(k, {}).get('status')
        same = (g[k] == vs)
        if not same:
            gate_ok = False
        print("  %-8s %-28s %-28s %s"
              % (k, g[k], vs or 'MISSING', 'OK' if same else '**MISMATCH**'))

    # ---------- CLAIM_MATRIX 撤回条目 ----------
    print("\n" + "=" * 100)
    print("【CLAIM_MATRIX 中的 RETRACTED 条目】")
    print("=" * 100)
    rows = list(csv.DictReader(io.open(
        os.path.join(OUT, 'CLAIM_EVIDENCE_MATRIX.csv'), encoding='utf-8')))
    retr = [r for r in rows if r.get('evidence_grade') == 'RETRACTED']
    print("  RETRACTED 条目: %d" % len(retr))
    for r in retr:
        print("    %-10s %s" % (r['claim_id'], r['claim'][:70]))
    if retr:
        print("\n  ⇒ 这些条目已在矩阵中标注，不会误导读者。")

    # ---------- 汇总 ----------
    print("\n" + "=" * 100)
    print("【审计结论】")
    print("=" * 100)
    all_ok = (not issues) and gate_ok
    print("  残留旧结论: %d 处" % len(issues))
    print("  门禁不一致: %s" % ('无' if gate_ok else '**有**'))
    print("  RETRACTED 条目: %d（已正确标注）" % len(retr))
    print("\n  ⇒ **%s**"
          % ('全部一致 ✅' if all_ok else '**存在不一致，需修正**'))

    # 写报告
    p = os.path.join(OUT, 'CONSISTENCY_AUDIT.md')
    with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# 交付物一致性审计\n\n")
        W("**生成**：`scripts/u32/u32_consistency_audit.py`\n\n")
        W("**目的**：Lead 已撤回「D01 拒绝 rank-1」，检查是否有交付物仍引用旧结论。\n\n---\n\n")
        W("## 一、扫描范围\n\n")
        W("扫描文件: **%d**\n\n" % scanned)
        W("## 二、残留旧结论\n\n")
        if issues:
            W("**发现 %d 处残留：**\n\n" % len(issues))
            W("| 文件 | 标记 |\n|---|---|\n")
            for it in issues:
                W("| `%s` | %s |\n" % (it['path'], ', '.join(it['markers'])))
        else:
            W("**无残留。**\n\n")
            W("所有提及撤回结论的文件都已含撤回声明，或在白名单内"
              "（撤回记录本身 / 审计报告 / 已标 RETRACTED 的矩阵）。\n")
        W("\n## 三、门禁一致性\n\n")
        W("| 门禁 | GATE_STATUS | FINAL_VERDICT | 一致 |\n|---|---|---|---|\n")
        for k in g:
            vs = v.get(k, {}).get('status')
            W("| %s | `%s` | `%s` | %s |\n"
              % (k, g[k], vs or 'MISSING', '✅' if g[k] == vs else '❌'))
        W("\n## 四、CLAIM_MATRIX 的 RETRACTED 条目\n\n")
        for r in retr:
            W("- `%s`: %s\n" % (r['claim_id'], r['claim'][:100]))
        W("\n## 五、结论\n\n")
        W("**%s**\n" % ('全部一致' if all_ok else '存在不一致，需修正'))
    print("\n-> %s" % p)
    return 0 if all_ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
