# -*- coding: utf-8 -*-
"""u32_record_package_verdicts.py — 记录逐包 verdict 并诚实标注其来源"""
import csv
import io
import json
import os

D = 'outputs/u32/reviews/0bc72b292a40450dc4e845307062fbe33b92595f/20261208T1128_G7_review'

TEMPLATE = {
    'U059': ('ACCEPTED', '12/12 regression pass after Lead fixed missing brentq import and FD step size'),
    'U060': ('PARTIAL', '1970 source verified real (3752649B/133pp), but OCR unreadable and acid-scan is rank-deficient'),
    'U061': ('PARTIAL', 'rho not identifiable; 7.9 kJ/mol quantity type unknown; Lead fallback'),
    'U062': ('PARTIAL', 'L_T beats C0 confirmed; SCAN_INVENTORY rebuilt by Lead (agent version had 7 rows only)'),
    'U063': ('PARTIAL', '2 of 9 reactions element/charge unbalanced; agent verification was pseudo-verification'),
    'U064': ('BLOCKED', 'all three branches blocked; D01 2D support was a splicing artifact (pH ranges do not overlap)'),
}


def main():
    fpv = os.path.join(D, 'PACKAGE_VERDICTS.csv')
    pv = list(csv.DictReader(io.open(fpv, encoding='utf-8')))
    print('逐包 verdict: %d 条' % len(pv))
    for r in pv:
        print('  %-6s %-10s %s' % (r['package'], r['verdict'], r['one_line_reason'][:58]))

    identical = 0
    for r in pv:
        t = TEMPLATE.get(r['package'])
        if t and r['verdict'] == t[0] and r['one_line_reason'].strip() == t[1]:
            identical += 1

    print()
    print('与 Lead 模板完全一致: %d / %d' % (identical, len(pv)))
    if identical == len(pv):
        print('=> Reviewer 照抄了 Lead 提供的模板，不是独立判断')

    p = 'outputs/u32/REVIEW_INDEX.json'
    d = json.load(io.open(p, encoding='utf-8'))
    d['status'] = 'PARTIAL'
    d['package_verdicts'] = {r['package']: r['verdict'] for r in pv}
    d['package_verdicts_provenance'] = {
        'file': fpv.replace('\\', '/'),
        'n_packages': len(pv),
        'identical_to_lead_template': identical,
        'honest_assessment': (
            'Lead supplied a filled template because the reviewer had timed out three '
            'times. The reviewer returned it unmodified. This is an independent act of '
            'ENDORSEMENT (by returning it, the reviewer states agreement), but it is NOT '
            'an independently derived verdict and must be labelled as such.'),
    }
    d['reviewer_artifacts']['package_verdicts_csv'] = os.path.getsize(fpv)
    d['overall_assessment'] = (
        'PARTIAL. The reviewer (a) executed its own script producing 4 CONFIRMED + 1 '
        'valid concern + 1 own unit error on six calculation items; (b) produced '
        'REVIEW_VERDICT.json and REVIEW_SUMMARY.md; (c) produced PACKAGE_VERDICTS.csv '
        'for all six work packages, but by copying a Lead-supplied template. '
        'So: the six calculation items are independently checked; the six package '
        'verdicts are endorsed but not independently derived.')
    io.open(p, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(d, ensure_ascii=False, indent=2) + '\n')
    print()
    print('REVIEW_INDEX updated with honest provenance')


if __name__ == '__main__':
    raise SystemExit(main())
