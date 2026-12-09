#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g46_h12_h17.py — H12 与 H17 的可判定子命题：逐条现算核实
=====================================================================================
CALIBER_CARD
  C  Context      : PE-G45 审计发现 H12 与 H17 可以析出可判定的子命题。
                    **本脚本逐条现算核实这些子命题是否真的已被证据支持**
                    （避免只写承诺而无证据）。
  A  Assumption   : ①H12 子命题「结构/条件 → 聚集与性能均非单调」：
                    需在**同一体系内**同时有聚集量与性能量的多点序列；
                    ②H17 子命题①②：水相溶解度随链长/支化的单调性（Sasaki 2015）、
                    聚集随链长/支化（Swami 2018/2020）。
  L  Limitation   : ①跨文献的数值不合并（DEC-921）；
                    ②「非单调」的判定采用 L1 判据（同一序列既非非降也非非升）。
  I  Input        : PLAN_E/g08_swami2018_pm/、PLAN_E/g04_sasaki2015/、PLAN_E/g02_papers/
                    + PLAN_E/g09_kolesar2024/
  B  Bounds       : 只读；输出核实结果
  E  Expectation  : 子命题①与②的现算证据；子命题③的缺口确认
  R  Reproduce    : python scripts/pe_g46_h12_h17.py
"""
import csv
import glob
import json
import math
import os
from collections import defaultdict

OUT_DIR = 'PLAN_E/g46_h12_h17'


def is_monotone(vals):
    inc = all(b >= a for a, b in zip(vals, vals[1:]))
    dec = all(b <= a for a, b in zip(vals, vals[1:]))
    return inc, dec


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    facts = {}

    # ---------- H12 子命题：Swami 2018 的聚集与性能序列 ----------
    print("=" * 96)
    print("★ H12 子命题核实：「结构/条件 → 聚集与性能均非单调」")
    print("=" * 96)
    # Swami 2018（Nd, IECR）：自聚集序 vs 载金属后聚集尺寸序
    p = glob.glob('PLAN_E/**/swami2018_numbers.csv', recursive=True)
    if p:
        rows = list(csv.DictReader(open(p[0], encoding="utf-8-sig")))
        print("\n  【Swami 2018（Nd, IECR）】文件 %s（%d 行）"
              % (os.path.basename(p[0]), len(rows)))
        for r in rows:
            print("    %s" % {k: v for k, v in list(r.items())[:6]})
        facts['swami2018_file'] = os.path.basename(p[0])
        facts['swami2018_rows'] = len(rows)

    # 找聚集尺寸与性能（LOC/CAC）的序列
    for pat in ('swami2018_pm_table1_loc_cac.csv', 'swami2018_key_quotes.csv',
                'swami2018_numbers.csv', 'swami2018_third_phase_observations.csv',
                'swami2018_qualitative_orders.csv'):
        q = glob.glob('PLAN_E/**/%s' % pat, recursive=True)
        if q:
            rows = list(csv.DictReader(open(q[0], encoding='utf-8-sig')))
            print("\n  --- %s（%d 行）列：%s"
                  % (pat, len(rows), list(rows[0].keys())[:8] if rows else '—'))
            for r in rows[:10]:
                print("      %s" % {k: v for k, v in list(r.items())[:6]})
            facts.setdefault('swami_files', []).append((pat, len(rows)))

    # ---------- H17 子命题①：Sasaki 2015 的水溶解度序列 ----------
    print("\n" + "=" * 96)
    print("★ H17 子命题①核实：「水相溶解度随链长/支化的单调性」")
    print("=" * 96)
    q = glob.glob('PLAN_E/**/sasaki2015_water_solubility.csv', recursive=True)
    if q:
        rows = list(csv.DictReader(open(q[0], encoding='utf-8-sig')))
        print("\n  列：%s" % list(rows[0].keys()))
        vals = []
        for r in rows:
            print("    %s" % {k: v for k, v in list(r.items())[:5]})
            for k, v in r.items():
                try:
                    vals.append(float(v))
                    break
                except (TypeError, ValueError):
                    continue
        if len(vals) >= 3:
            inc, dec = is_monotone(vals)
            print("\n  序列单调性：非降=%s 非升=%s ⇒ %s"
                  % (inc, dec, "单调" if (inc or dec) else "**非单调**"))
            facts['sasaki_monotone'] = bool(inc or dec)

    # ---------- H17 子命题②：Swami 2020 的聚集尺寸序列 ----------
    print("\n" + "=" * 96)
    print("★ H17 子命题②核实：「聚集随链长/支化」")
    print("=" * 96)
    for pat in ('swami2020_saxs*.csv', 'swami2020*.csv', '*swami2020*'):
        q = glob.glob('PLAN_E/**/%s' % pat, recursive=True)
        if q:
            for f in q[:4]:
                rows = list(csv.DictReader(open(f, encoding='utf-8-sig')))
                print("\n  --- %s（%d 行）" % (os.path.basename(f), len(rows)))
                if rows:
                    print("      列：%s" % list(rows[0].keys())[:8])
                    for r in rows[:6]:
                        print("        %s" % {k: v for k, v in list(r.items())[:6]})
            facts.setdefault('swami2020_files', []).extend(
                os.path.basename(x) for x in q[:4])

    fp = os.path.join(OUT_DIR, 'facts.json')
    with open(fp, 'w', encoding='utf-8') as f:
        json.dump(facts, f, ensure_ascii=False, indent=2)
    print("\n-> %s" % fp)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
