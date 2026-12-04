#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""pe_g182_consistency_audit.py — PLAN U 收尾前的全面一致性审计"""
import io
import os
import re
from collections import Counter

BACKSLASH = chr(92)


def main():
    dec = io.open('DECISIONS.md', encoding='utf-8').read()
    led = io.open('EVIDENCE_LEDGER.md', encoding='utf-8').read()
    st = io.open('PROJECT_STATE.md', encoding='utf-8').read()

    print("=" * 100)
    print("★ PLAN U 收尾前的一致性审计")
    print("=" * 100)

    ids = sorted(set(int(i) for i in re.findall(r'DEC-(\d+)', dec)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    print("\n【1】DECISIONS.md")
    print("  条目 %d 条，DEC-%03d .. DEC-%03d" % (len(ids), ids[0], ids[-1]))
    print("  编号缺口：%s" % (gaps if gaps else "无 ✓"))

    cid = sorted(set(int(m) for m in re.findall(r'^\| C(\d{3})', led, re.M)))
    cg = [n for n in range(cid[0], cid[-1] + 1) if n not in cid]
    print("\n【2】EVIDENCE_LEDGER.md")
    print("  条目 %d 条，C%03d .. C%03d" % (len(cid), cid[0], cid[-1]))
    print("  编号缺口：%s" % (cg if cg else "无 ✓"))

    print("\n【3】PROJECT_STATE.md 版本号一致性")
    found = re.findall(r'已到 \*\*DEC-(\d+)\*\*', st)
    if not found:
        print("  **未找到版本声明**")
    for v in set(found):
        ok = int(v) == ids[-1]
        print("  声明 DEC-%s ；实际 DEC-%d ⇒ %s"
              % (v, ids[-1], "✓ 一致" if ok else "**不一致**"))

    # 路径核验
    print("\n【4】DEC 引用的路径是否存在")
    refs = re.findall(r'`([^`\n]{3,180}\.(?:csv|md|py|json|xml|pdf|txt))`', dec)
    uniq = sorted(set(refs))
    missing = []
    for p in uniq:
        cands = [p, p.replace(BACKSLASH, '/')]
        if not any(os.path.exists(c) for c in cands):
            missing.append(p)
    print("  唯一引用路径 %d 个；缺失 %d 个" % (len(uniq), len(missing)))
    for p in missing[:15]:
        print("     ✗ %s" % p)
    if len(missing) > 15:
        print("     ... 另有 %d 个" % (len(missing) - 15))

    # 关键交付物
    print("\n【5】PLAN U 关键交付物")
    key = [
        'PLAN_U/EVIDENCE_STANDARD.md',
        'PLAN_U/december_sprint/outputs_auditor/gregoric_absolute_d_B.csv',
        'PLAN_U/december_sprint/outputs_auditor/gregoric_absolute_d_LABELED.csv',
        'PLAN_U/december_sprint/outputs_auditor/fig3_authoritative_calibration.csv',
        'PLAN_U/december_sprint/outputs_auditor/LEGEND_VERDICT.md',
        'PLAN_U/december_sprint/outputs_auditor/U030_FINAL_REBUILD.md',
        'PLAN_U/december_sprint/outputs_auditor/U030_BIAS_DIAGNOSIS.md',
        'PLAN_U/december_sprint/outputs_auditor/UT03_ABSOLUTE_D_TEST.md',
        'PLAN_U/december_sprint/outputs_auditor/ut06_per_diluent.csv',
        'PLAN_U/december_sprint/outputs_auditor/ut06_saturation_points.csv',
        'PLAN_U/december_sprint/outputs_auditor/p0_p3_competing.csv',
        'PLAN_U/december_sprint/outputs_auditor/p2_free_dmax_test.csv',
        'PLAN_U/december_sprint/outputs_auditor/cross_metal_fixed.csv',
        'PLAN_U/december_sprint/outputs_auditor/n3_vs_kajan.csv',
        'PLAN_U/december_sprint/outputs_auditor/PLATEAU_DISAMBIGUATION.md',
        'PLAN_U/december_sprint/outputs_auditor/UT06_DEGENERACY.md',
        'PLAN_U/december_sprint/outputs/U033/ut03_peak_audit.csv',
        'PLAN_U/december_sprint/outputs/U034/UT02_SHAPE_VS_LEVEL.md',
        'PLAN_U/december_sprint/outputs/U031/U031_AUDIT_BY_LEAD.md',
        'PLAN_U/december_sprint/outputs/U032/U032_R3_REVIEW_BY_LEAD.md',
        'PLAN_E/g147_h02_pairs/H02_DELTA_EPSILON.md',
    ]
    ok = 0
    for p in key:
        e = os.path.exists(p)
        ok += 1 if e else 0
        print("  %s %s" % ("✓" if e else "**✗**", p))
    print("\n  ⇒ 关键交付物 %d / %d 存在" % (ok, len(key)))

    # 纪律清单
    print("\n【6】本项目已建立的纪律（从 DEC 中提取）")
    for n in range(1, 20):
        pat = r'(纪律第[一二三四五六七八九十]+条)'
    disc = re.findall(r'纪律第([一二三四五六七八九十]+)条', dec)
    print("  出现次数：%d ；唯一编号：%s"
          % (len(disc), sorted(set(disc), key=lambda x: len(x))))

    return 0


if __name__ == '__main__':
    raise SystemExit(main())