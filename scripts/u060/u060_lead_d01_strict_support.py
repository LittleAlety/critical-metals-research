# -*- coding: utf-8 -*-
"""
u060_lead_d01_strict_support.py — 严格筛选：pH 区间必须重叠的多浓度多金属组
=====================================================================================
CALIBER_CARD
  C  Context      : **我先前犯了一个错误**：在 `u060_lead_d01_rank_test.py` 里，
                    我用 EHEHPA 的 Er/Ho/Y × 3 浓度做秩检验，得到条件数 6.16、
                    二阶子式非零、p≤0.001。**但我没有检查【各浓度的 pH 区间是否重叠】。**
                    ★ 复查发现：0.0236 M 的 pH ∈ [0.45, 0.91]，
                    0.5 M 与 1 M 的 pH ∈ [−0.6, 0.0] ⇒ **完全不重叠**。
                    ⇒ 「二维支持」是拼接假象，`∂lnD/∂lnL_T` 混杂了 pH 效应。
                    ★ 本脚本做**严格筛选**：
                      要求 (a) ≥2 个浓度；(b) ≥2 个金属；
                      (c) **各浓度的 pH 区间必须有实际重叠**；
                      (d) 同一 source_ref 前缀（尽量同批次）。
  A  Assumption   : pH 区间重叠是「二维支持」的必要条件。
  L. Limitation   : ①仍无法确认温度/稀释剂；②区间重叠不保证同批次。
  I  Input        : datasets/raw/D01/ree_lgD_pH_data_clean.csv
  B  Bounds       : 只写 outputs/u060/
  E  Expectation  : 给出【严格满足】的组；若没有，明确说没有。
  R  Reproduce    : python scripts/u060/u060_lead_d01_strict_support.py
"""
import csv
import io
import os
from collections import defaultdict
from itertools import combinations

import numpy as np

OUT = os.path.join('outputs', 'u060')
SRC = 'datasets/raw/D01/ree_lgD_pH_data_clean.csv'


def fnum(s):
    try:
        return float(str(s).strip())
    except (ValueError, TypeError):
        return None


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ D01 严格筛选：pH 区间必须重叠的多浓度多金属组")
    print("=" * 100)
    print("""
  **★ 这是对我先前错误的补救。**

  我先前用 EHEHPA/Er,Ho,Y × 3 浓度做秩检验，得到「条件数 6.16、拒绝 rank-1」。
  **但复查发现三个浓度的 pH 区间完全不重叠：**
  · 0.0236 M : pH ∈ [0.45, 0.91]
  · 0.5 M    : pH ∈ [−0.48, 0.00]
  · 1 M      : pH ∈ [−0.60, 0.00]

  **⇒ 「二维支持」是拼接假象。**
  ⇒ `∂lnD/∂lnL_T` 的估计混杂了 pH 效应。
  ⇒ **G64-R 必须回退。**

  **本脚本按【严格条件】重新筛选。**
""")

    rows = list(csv.DictReader(io.open(SRC, encoding='utf-8-sig')))
    data = []
    for r in rows:
        c = fnum(r.get('concentration_M'))
        lgD = fnum(r.get('lg_D'))
        pH = fnum(r.get('pH'))
        if c is None or lgD is None or pH is None:
            continue
        data.append(dict(ext=str(r['extractant']).strip(),
                         ree=str(r['ree']).strip(),
                         conc=c, pH=pH, lgD=lgD,
                         ref=str(r.get('source_ref', '')).strip()))

    print("  有效行（有浓度+lgD+pH）: %d" % len(data))

    # 按 (extractant, conc) 聚合 pH 区间
    by_ec = defaultdict(list)
    for d in data:
        by_ec[(d['ext'], d['conc'])].append(d)

    # 每个 (ext, conc) 的 pH 区间与金属集合
    info = {}
    for (ext, c), rs in by_ec.items():
        phs = [r['pH'] for r in rs]
        metals = set(r['ree'] for r in rs)
        n_by_metal = defaultdict(int)
        for r in rs:
            n_by_metal[r['ree']] += 1
        # 只保留有 >=3 个 pH 点的金属
        good_metals = {m for m, n in n_by_metal.items() if n >= 3}
        info[(ext, c)] = dict(ph_min=min(phs), ph_max=max(phs),
                              n=len(rs), metals=good_metals,
                              refs=set(r['ref'] for r in rs))

    # 按 extractant 分组
    by_ext = defaultdict(list)
    for (ext, c), v in info.items():
        if v['metals']:
            by_ext[ext].append((c, v))

    print("\n" + "=" * 100)
    print("【一、逐配体检查：各浓度是否有 pH 重叠 + 共同金属】")
    print("=" * 100)

    passed = []
    for ext, items in sorted(by_ext.items()):
        if len(items) < 2:
            continue
        items.sort(key=lambda x: x[0])
        print("\n  【%s】%d 个浓度水平：" % (ext, len(items)))
        print("    %-10s %-8s %-18s %-22s %s"
              % ("conc", "n", "pH 区间", "共同金属（vs 首个浓度）", "来源"))
        base_c, base_v = items[0]
        for c, v in items:
            common_m = v['metals'] & base_v['metals']
            print("    %-10.4g %-8d [%.2f, %.2f]%-8s %-22s %s"
                  % (c, v['n'], v['ph_min'], v['ph_max'], '',
                     ','.join(sorted(common_m)) or '(无)',
                     ','.join(sorted(v['refs']))[:26]))

        # 找 pH 区间两两重叠 AND 共同金属 >=2 的浓度组合
        best = None
        for r in range(len(items), 1, -1):
            for combo in combinations(items, r):
                # pH 区间交集
                lo = max(v['ph_min'] for _, v in combo)
                hi = min(v['ph_max'] for _, v in combo)
                if hi <= lo:
                    continue      # 无重叠
                # 共同金属
                ms = set.intersection(*[v['metals'] for _, v in combo]) \
                    if combo else set()
                if len(ms) < 2:
                    continue
                score = (len(ms), r, hi - lo)
                if best is None or score > best[0]:
                    best = (score, combo, (lo, hi), ms)
            if best:
                break

        if best:
            score, combo, (lo, hi), ms = best
            print("    ★ **满足严格条件**：浓度 %s，pH 交集 [%.2f, %.2f]，共同金属 %s"
                  % ([round(c, 4) for c, _ in combo], lo, hi, sorted(ms)))
            passed.append(dict(ext=ext,
                               concs=[c for c, _ in combo],
                               ph_lo=lo, ph_hi=hi,
                               metals=sorted(ms)))
        else:
            # 诊断为什么不行
            reasons = []
            if len(items) < 2:
                reasons.append('只有 1 个浓度')
            else:
                lo = max(v['ph_min'] for _, v in items)
                hi = min(v['ph_max'] for _, v in items)
                if hi <= lo:
                    reasons.append('pH 区间无交集（最大下界 %.2f > 最小上界 %.2f）'
                                   % (lo, hi))
                ms = set.intersection(*[v['metals'] for _, v in items])
                if len(ms) < 2:
                    reasons.append('共同金属不足 2 个（%d 个）' % len(ms))
            print("    ✗ 不满足：%s" % '；'.join(reasons))

    # ---------- 汇总 ----------
    print("\n" + "=" * 100)
    print("【二、严格满足的组】")
    print("=" * 100)
    if passed:
        print("  %-14s %-24s %-22s %s"
              % ("extractant", "concentrations", "pH overlap", "common metals"))
        for p in passed:
            print("  %-14s %-24s [%.2f,%.2f]%-10s %s"
                  % (p['ext'], str([round(c, 4) for c in p['concs']]),
                     p['ph_lo'], p['ph_hi'], '', ','.join(p['metals'])))
        print("\n  **⇒ 有 %d 个组满足【严格条件】。**" % len(passed))
        print("  **⇒ 这些可用于秩检验（前提：仍需确认温度/稀释剂）。**")
    else:
        print("""
  **⇒ 【没有任何组满足严格条件】。**

  **这意味着：**
  **· D01 里虽然有多个浓度、多个金属，但【各浓度的 pH 区间不重叠】；**
  **· 因此不能声称「二维支持」；**
  **· 先前的 EHEHPA 秩检验结论是【拼接假象】。**

  **⇒ G64-R 必须回退为 `BLOCKED_BY_DESIGN`。**
""")

    # ---------- 写 CSV ----------
    p = os.path.join(OUT, 'D01_STRICT_SUPPORT.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['extractant', 'concentrations', 'ph_overlap_lo',
                    'ph_overlap_hi', 'common_metals', 'verdict'])
        for pp in passed:
            w.writerow([pp['ext'],
                        ';'.join('%.6g' % c for c in pp['concs']),
                        '%.4f' % pp['ph_lo'], '%.4f' % pp['ph_hi'],
                        ';'.join(pp['metals']), 'STRICT_PASS'])
        if not passed:
            w.writerow(['(none)', '', '', '', '', 'NO_GROUP_MEETS_STRICT_CRITERIA'])
    print("\n-> %s" % p)

    # Markdown
    md = os.path.join(OUT, 'D01_STRICT_SUPPORT.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# D01 严格支持域筛选（补救先前的错误）\n\n")
        W("**生成**：`scripts/u060/u060_lead_d01_strict_support.py`\n\n")
        W("**原因**：我先前声称 EHEHPA 提供「二维支持」并据此拒绝 rank-1。\n")
        W("**复查发现三个浓度的 pH 区间完全不重叠 ⇒ 那是拼接假象。**\n\n---\n\n")
        W("## 一、严格判据\n\n")
        W("| # | 条件 |\n|---|---|\n")
        W("| a | ≥2 个浓度水平 |\n")
        W("| b | ≥2 个金属（每个金属 ≥3 个 pH 点）|\n")
        W("| c | **各浓度的 pH 区间必须有实际重叠** |\n")
        W("| d | 尽量同一 `source_ref` 前缀 |\n\n")
        W("## 二、结果\n\n")
        if passed:
            W("| 配体 | 浓度 | pH 交集 | 共同金属 |\n|---|---|---|---|\n")
            for pp in passed:
                W("| %s | %s | [%.2f, %.2f] | %s |\n"
                  % (pp['ext'],
                     ', '.join('%.4g' % c for c in pp['concs']),
                     pp['ph_lo'], pp['ph_hi'], ', '.join(pp['metals'])))
            W("\n**⇒ %d 个组满足严格条件。**\n" % len(passed))
        else:
            W("**没有任何组满足严格条件。**\n\n")
            W("**⇒ G64-R 必须回退为 `BLOCKED_BY_DESIGN`。**\n\n")
            W("**⇒ 先前的 EHEHPA 秩检验结论是拼接假象。**\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
