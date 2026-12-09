# -*- coding: utf-8 -*-
"""u32_preflight.py — 推送前预演：确认 U3.2 关键文件不会遗漏"""
import os

EXCLUDE_TOP = {".git", "datasets/raw", "datasets/processed",
               "outputs/p04/fulltext", "outputs/c213/fulltext",
               "outputs/p04/tables"}
SKIP = {'.git', '__pycache__'}

CRIT = [
    'outputs/u32/PLAN_U32_FINAL_REPORT.md',
    'outputs/u32/PLAN_U32_FINAL_VERDICT.json',
    'outputs/u32/PLAN_U32_LIMITATIONS.md',
    'outputs/u32/PLAN_U32_REPRODUCIBILITY_REPORT.md',
    'outputs/u32/PLAN_U32_DELIVERABLE_INDEX.md',
    'outputs/u32/PLAN_U32_SHA256SUMS',
    'outputs/u32/CLAIM_EVIDENCE_MATRIX.csv',
    'outputs/u32/GATE_STATUS.csv',
    'outputs/u32/TASK_BOARD.csv',
    'outputs/u32/REVIEW_INDEX.json',
    'outputs/u32/baseline/BASELINE.json',
    'outputs/u32/MAJOR_FINDING_D01_RANK_TEST.md',
    'outputs/u32/CONSISTENCY_AUDIT.md',
    'outputs/u059/U059_VERDICT.json',
    'outputs/u059/CORRECTION_MATRIX.csv',
    'outputs/u060/U060_VERDICT.json',
    'outputs/u061/U061_VERDICT.json',
    'outputs/u062/U062_VERDICT.json',
    'outputs/u063/REACTION_REGISTRY_STRUCTURED.json',
    'outputs/u064/U064_VERDICT.json',
    'PLAN_U_3_2/MASTER_PROMPT.md',
    'scripts/cpfe_multimetal.py',
]


def main():
    out = []
    for dp, dn, fns in os.walk('.'):
        dn[:] = [d for d in dn if d not in SKIP]
        rd = os.path.relpath(dp, '.').replace(os.sep, '/')
        if rd == '.':
            rd = ''
        if any(rd == x or rd.startswith(x + '/') for x in EXCLUDE_TOP):
            continue
        for fn in fns:
            rel = (rd + '/' + fn) if rd else fn
            if any(rel == x or rel.startswith(x + '/') for x in EXCLUDE_TOP):
                continue
            out.append(rel)

    print('总文件: %d' % len(out))
    print()
    print('关键文件检查:')
    miss = 0
    for c in CRIT:
        ok = c in out
        if not ok:
            miss += 1
        print('  %s %s' % ('OK  ' if ok else 'MISS', c))
    print()
    print('缺失: %d' % miss)

    # Reviewer 目录
    rd = 'outputs/u32/reviews'
    rev = [x for x in out if x.startswith(rd)]
    print('Reviewer 文件: %d' % len(rev))
    for x in rev:
        print('  ', x)
    return 0 if miss == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
