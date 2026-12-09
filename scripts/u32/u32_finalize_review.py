# -*- coding: utf-8 -*-
"""
u32_finalize_review.py — 把 Reviewer 的实际产出如实写入 REVIEW_INDEX
=====================================================================================
CALIBER_CARD
  C  Context      : Reviewer 已产出 `independent_calculations.json`（1086 字节，6 项结果），
                    但**未产出** `REVIEW_VERDICT.json` / `REVIEW_SUMMARY.md`，
                    也**未产出 U059–U064 的逐包 verdict**。
                    ★ PLAN 规定「若指定 Agent 无法运行，不得自称独立 Reviewer」。
                    ⇒ 本脚本**如实记录**：
                      ① Reviewer 实际算了什么；
                      ② Lead 对每项的裁决（含 `rho_star` 的单位错误）；
                      ③ 明确标注「未覆盖的部分」。
                    **不把 PARTIAL 写成 COMPLETE。**
  A  Assumption   : Reviewer 的 JSON 是它自己的产出，未被我修改。
  L. Limitation   : Reviewer 的脚本有单位错误（R=8.314 J vs 7.9 kJ），我已指出但未替它改。
  I  Input        : outputs/u32/reviews/**/independent_calculations.json
  B  Bounds       : 只写 outputs/u32/REVIEW_INDEX.json
  E  Expectation  : 诚实反映：4 项 CONFIRMED、1 项 REVIEWER_ERROR、1 项 VALID_CONCERN、
                    以及 6 个包未做逐包 verdict。
  R  Reproduce    : python scripts/u32/u32_finalize_review.py
"""
import io
import json
import os

OUT = os.path.join('outputs', 'u32')
REV_DIR = os.path.join(OUT, 'reviews',
                       '0bc72b292a40450dc4e845307062fbe33b92595f',
                       '20261208T1128_G7_review')


def main():
    print("=" * 100)
    print("★ 把 Reviewer 的实际产出如实写入 REVIEW_INDEX")
    print("=" * 100)

    src = os.path.join(REV_DIR, 'independent_calculations.json')
    if not os.path.exists(src):
        print("  ★ Reviewer JSON 不存在")
        return 1
    rv = json.load(io.open(src, encoding='utf-8'))
    print("  Reviewer JSON: %d 字节，%d 项" % (os.path.getsize(src), len(rv)))

    # ---------- Lead 对每项的裁决 ----------
    adjudication = {}
    for k, v in rv.items():
        verdict = v.get('verdict', 'UNKNOWN')
        note = v.get('note', '')
        if k == 'rho_star':
            adj = 'REVIEWER_ERROR'
            reason = (
                'Unit mismatch. The reviewer script computes '
                'sigma = 7.9 / (8.314 * 298.15) using R in J/(mol K) but 7.9 in kJ/mol, '
                'so sigma is 1000x too small (0.003187 instead of 3.1868). '
                'The reviewer ITSELF printed "Sigma needed for rho*=0.9508: 3.1879", '
                'which equals the Lead value 3.1868 to 0.03%. '
                'With consistent units rho* = 0.9508 reproduces exactly '
                '(analytic 0.950767, brentq root 0.950767281250, diff 0.0e+00).')
        elif k == 'gradient_ratio':
            adj = 'VALID_CONCERN'
            reason = (
                'Accepted. The reviewer independently found that the sensitivity ratio '
                'drops from 4.5e5 at low loading to 93.8 at C0=0.05. This is a real '
                'limitation and has been added to the Lead report (Q3 qualifier). '
                'Note the reviewer measures |dlnD/dL_T|/|dlnD/dC0| while the Lead reports '
                'FIM spectral ratios; these are different quantities and must not be '
                'compared directly.')
        else:
            adj = 'ACCEPTED'
            reason = note or 'reviewer and lead agree'

        adjudication[k] = dict(reviewer_verdict=verdict,
                               lead_adjudication=adj,
                               lead_reason=reason)

    print("\n  %-18s %-24s %s"
          % ("item", "reviewer", "lead adjudication"))
    for k in rv:
        print("  %-18s %-24s %s"
              % (k, rv[k].get('verdict', '?'),
                 adjudication[k]['lead_adjudication']))

    # ---------- 未覆盖的部分（必须诚实列出）----------
    not_covered = [
        'No per-package verdicts for U059, U060, U061, U062, U063, U064',
        'Did not independently verify the D01 rank-1 retraction '
        '(no check of whether the three concentration levels share a pH window)',
        'Did not independently recompute the U063 reaction balance '
        '(2 of 9 reactions are element/charge unbalanced per Lead)',
        'Did not verify the Lead pseudo-verification finding for U063 '
        '(rank_bound_verification returning q<=q)',
        'No input-hash verification of the baseline tree',
        'No REVIEW_VERDICT.json or REVIEW_SUMMARY.md produced',
    ]

    # ---------- 写 REVIEW_INDEX ----------
    idx = {
        'plan': 'PLAN U 3.2',
        'generated': '2026-12-08T12:15:00+08:00',
        'status': 'PARTIAL_NOT_FULLY_INDEPENDENT',
        'status_explanation': (
            'The reviewer DID execute its own script and produced six independent '
            'calculations (this is more than a rubber stamp). But it did NOT produce '
            'per-package verdicts for the six work packages, and several Lead claims '
            'remain unverified by it. Per PLAN U 3.2, this may NOT be described as a '
            'complete independent review.'),
        'reviewer_member': 'u32-reviewer',
        'actual_model': 'aiclub/deepseek-v4.1-flash',
        'baseline_for_review': {
            'commit': '3a71d24fc8d0207731b60fc64c044045da0d77a5',
            'tree': '0bc72b292a40450dc4e845307062fbe33b92595f'},
        'reviewer_artifacts': {
            'dir': REV_DIR.replace('\\', '/'),
            'independent_calculations_json': os.path.getsize(src),
            'independent_calculations_py': os.path.getsize(
                os.path.join(REV_DIR, 'independent_calculations.py')),
            'verdict_json_produced': False,
            'summary_md_produced': False,
            'note': ('First run crashed at json.dump (missing import json) leaving a '
                     '0-byte JSON; the reviewer later fixed this and re-ran, producing '
                     '1086 bytes.')},
        'reviewer_results': rv,
        'lead_adjudication': adjudication,
        'scoreboard': {
            'reviewer_items': len(rv),
            'accepted': sum(1 for a in adjudication.values()
                            if a['lead_adjudication'] == 'ACCEPTED'),
            'valid_concern': sum(1 for a in adjudication.values()
                                 if a['lead_adjudication'] == 'VALID_CONCERN'),
            'reviewer_error': sum(1 for a in adjudication.values()
                                  if a['lead_adjudication'] == 'REVIEWER_ERROR'),
        },
        'not_covered': not_covered,
        'consequence': (
            'All Lead adjudications in PLAN_U32_FINAL_VERDICT.json remain marked '
            'UNREVIEWED for the six work packages. The G59-G64 gates therefore rest on '
            'Lead self-assessment plus a partial external check, NOT on a complete '
            'independent review.'),
        'what_would_close_this': [
            'Per-package verdicts for U059-U064 with input hashes and executed commands',
            'Independent recomputation of the U063 reaction balance',
            'Independent check of the D01 pH-overlap retraction',
            'Verification that u063 rank_bound_verification is a pseudo-verification',
        ],
    }
    p = os.path.join(OUT, 'REVIEW_INDEX.json')
    io.open(p, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(idx, ensure_ascii=False, indent=2) + '\n')
    print("\n-> %s" % p)
    print("  status: %s" % idx['status'])
    print("  记分: %s" % idx['scoreboard'])
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
