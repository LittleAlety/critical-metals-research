#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""pe_g185_plan_inventory.py — 盘点各 PLAN 阶段的完成状态，找出收尾缺口"""
import io
import os
import re

BS = chr(92)


def main():
    print("=" * 100)
    print("★ 各 PLAN 阶段完成状态盘点")
    print("=" * 100)

    # 找所有 PLAN_* 目录
    plans = sorted(d for d in os.listdir('.')
                   if d.startswith('PLAN_') and os.path.isdir(d))
    print("\n  发现的阶段目录：%d 个" % len(plans))

    dec = io.open('DECISIONS.md', encoding='utf-8').read()
    led = io.open('EVIDENCE_LEDGER.md', encoding='utf-8').read()

    print("\n  %-10s %8s %10s %10s %10s %s"
          % ("阶段", "文件数", "DEC提及", "有报告?", "报告行数", "状态"))
    rows = []
    for p in plans:
        nfiles = 0
        for root, dirs, files in os.walk(p):
            dirs[:] = [d for d in dirs if d not in ('__pycache__',)]
            nfiles += len(files)
        nde = len(re.findall(re.escape(p), dec))
        # 找最终报告
        cands = []
        for root, dirs, files in os.walk(p):
            dirs[:] = [d for d in dirs if d not in ('__pycache__',)]
            for f in files:
                if f.endswith('.md') and ('FINAL' in f.upper()
                                          or 'COMPLETION' in f.upper()
                                          or 'REPORT' in f.upper()
                                          or 'SUMMARY' in f.upper()):
                    cands.append(os.path.join(root, f).replace(BS, '/'))
        if cands:
            # 取最大的
            cands.sort(key=lambda x: -os.path.getsize(x))
            rp = cands[0]
            nlines = len(io.open(rp, encoding='utf-8', errors='ignore').read().splitlines())
            status = "✓ 有报告"
        else:
            rp, nlines = '', 0
            status = "**✗ 无最终报告**"
        rows.append((p, nfiles, nde, bool(cands), nlines, status, rp))
        print("  %-10s %8d %10d %10s %10d %s"
              % (p, nfiles, nde, "是" if cands else "否", nlines, status))

    # 找缺报告的
    print("\n" + "=" * 100)
    print("★ 缺最终报告的阶段")
    print("=" * 100)
    missing = [r for r in rows if not r[3]]
    if missing:
        for (p, nf, nde, _, _, _, _) in missing:
            print("\n  **%s**：%d 个文件，DEC 提及 %d 次" % (p, nf, nde))
            # 看它有哪些 md
            mds = []
            for root, dirs, files in os.walk(p):
                dirs[:] = [d for d in dirs if d not in ('__pycache__',)]
                for f in files:
                    if f.endswith('.md'):
                        mds.append(os.path.join(root, f).replace(BS, '/'))
            print("     md 文件 %d 个" % len(mds))
            for m in sorted(mds)[:6]:
                print("       %s" % m)
    else:
        print("  全部阶段都有报告 ✓")

    # 抽查已有报告的质量
    print("\n" + "=" * 100)
    print("★ 已有报告的质量抽查（是否含结论/边界/撤回）")
    print("=" * 100)
    print("\n  %-46s %6s %8s %8s %8s %8s"
          % ("报告", "行数", "结论", "边界", "撤回", "数字"))
    for (p, nf, nde, has, nl, st, rp) in rows:
        if not has:
            continue
        txt = io.open(rp, encoding='utf-8', errors='ignore').read()
        has_conc = ('结论' in txt or 'CONCLUSION' in txt.upper())
        has_bound = ('边界' in txt or 'LIMITATION' in txt.upper()
                     or '不可达' in txt or '限制' in txt)
        has_retract = ('撤回' in txt or 'RETRACT' in txt.upper()
                       or '纠正' in txt or '修正' in txt)
        nnum = len(re.findall(r'\d+\.\d+', txt))
        print("  %-46s %6d %8s %8s %8s %8d"
              % (rp.split('/')[-1][:44], nl,
                 "✓" if has_conc else "✗",
                 "✓" if has_bound else "**✗**",
                 "✓" if has_retract else "**✗**",
                 nnum))

    return 0


if __name__ == '__main__':
    raise SystemExit(main())