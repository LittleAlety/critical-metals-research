# -*- coding: utf-8 -*-
"""
u37_cross_source.py — 跨来源交互方向一致性检验（成功标准 B）
=====================================================================================
CALIBER_CARD
  C  Context      : 成功标准 B 要求「至少两个独立来源都能计算有效的金属—配体交互双差，
                    主要金属对的交互方向需一致性检查」。
                    ★ 两来源（Stamberga 3M HCl / Mowafy 1.5M HNO3）共同配体仅 TODGA，
                    无法做「共同配体对」的双差；但**各自都可计算双差**，
                    且可比较【同一金属对的平均交互强度与符号】是否一致。
  A  Assumption   : 双差仅需同一来源内的条件块（各自成立）。
  L. Limitation   : ①共同配体仅 1 个 ⇒ 无法做跨来源配体对比较；
                    ②酸体系/浓度/稀释剂不同 ⇒ 绝对量不可比，只比方向/符号。
  I  Input        : Stamberga 宽表 + Mowafy 转录
  B  Bounds       : outputs/u37/
  E  Expectation  : 各来源金属对 ΔΔG 符号一致性表。
  R  Reproduce    : python scripts/u37/u37_cross_source.py
"""
import csv
import io
import os

import numpy as np

OUT = os.path.join('outputs', 'u37')
RT = 8.314462618e-3 * 298.15
PAIRS = [('Nd', 'Gd'), ('Sm', 'Gd'), ('Eu', 'Gd'), ('La', 'Lu'), ('Nd', 'Dy')]


def stamberga_matrix():
    rows = list(csv.DictReader(io.open(
        os.path.join(OUT, 'U37_DISTRIBUTION_MATRIX_WIDE.csv'), encoding='utf-8')))
    ligs = [c.replace('DGA_', '') for c in rows[0] if c != 'element']
    M = np.full((len(rows), len(ligs)), np.nan)
    els = []
    for i, r in enumerate(rows):
        els.append(r['element'])
        for j, l in enumerate(ligs):
            v = r.get('DGA_' + l, '')
            if v != '':
                M[i, j] = float(v)
    return els, ligs, M


def mowafy_matrix():
    p = os.path.join('PLAN_C', 'raw', 'tables',
                     'mowafy2014_table1_D_transcribed.csv')
    acc = {}
    for r in csv.DictReader(io.open(p, encoding='utf-8-sig')):
        try:
            D = float(r['D'])
        except (ValueError, TypeError):
            continue
        if D <= 0:
            continue
        acc.setdefault((r['normalized_ligand'], r['metal']), []).append(np.log10(D))
    ligs = sorted({k[0] for k in acc})
    els = ['La', 'Nd', 'Sm', 'Eu', 'Gd', 'Dy', 'Er', 'Lu']
    M = np.full((len(els), len(ligs)), np.nan)
    for i, e in enumerate(els):
        for j, l in enumerate(ligs):
            if (l, e) in acc:
                M[i, j] = np.mean(acc[(l, e)])
    return els, ligs, M


def mean_pair_ddg(els, ligs, M):
    idx = {e: i for i, e in enumerate(els)}
    res = {}
    for (m, n) in PAIRS:
        if m not in idx or n not in idx:
            res['%s-%s' % (m, n)] = None
            continue
        vals = []
        for a in range(len(ligs)):
            for b in range(a + 1, len(ligs)):
                v = [M[idx[m], a], M[idx[n], b], M[idx[m], b], M[idx[n], a]]
                if any(np.isnan(x) for x in v):
                    continue
                vals.append(-RT * np.log(10) * (v[0] + v[1] - v[2] - v[3]))
        res['%s-%s' % (m, n)] = (float(np.mean(vals)), len(vals)) if vals else None
    return res


def main():
    print("=" * 90)
    print("★ 跨来源金属对交互强度 ΔΔG 比较（Stamberga 3M HCl vs Mowafy 1.5M HNO3）")
    print("=" * 90)
    se, sl, sM = stamberga_matrix()
    me, ml, mM = mowafy_matrix()
    print("  Stamberga: %d 配体 × %d 元素" % (len(sl), len(se)))
    print("  Mowafy   : %d 配体 × %d 元素 (%s)" % (len(ml), len(me), ','.join(ml)))
    rs = mean_pair_ddg(se, sl, sM)
    rm = mean_pair_ddg(me, ml, mM)

    print("\n  %-8s | %-24s | %-24s | 符号一致"
          % ("金属对", "Stamberga ΔΔG(kJ)", "Mowafy ΔΔG(kJ)"))
    print("  " + "-" * 74)
    rows = []
    agree = 0
    total = 0
    for p in ['%s-%s' % x for x in PAIRS]:
        a = rs.get(p)
        b = rm.get(p)
        sa = 'n/a' if not a else '%+.2f (n=%d)' % (a[0], a[1])
        sb = 'n/a' if not b else '%+.2f (n=%d)' % (b[0], b[1])
        ok = ''
        if a and b:
            total += 1
            same = (np.sign(a[0]) == np.sign(b[0]))
            if same:
                agree += 1
            ok = 'YES' if same else 'no'
        print("  %-8s | %-24s | %-24s | %s" % (p, sa, sb, ok))
        rows.append(dict(metal_pair=p,
                         stamberga_ddG=(None if not a else round(a[0], 3)),
                         stamberga_n=(0 if not a else a[1]),
                         mowafy_ddG=(None if not b else round(b[0], 3)),
                         mowafy_n=(0 if not b else b[1]),
                         sign_agree=ok))
    print("\n  ⇒ 符号一致: %d/%d" % (agree, total))

    p = os.path.join(OUT, 'U37_CROSS_SOURCE_CHECK.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['metal_pair', 'stamberga_ddG',
                                          'stamberga_n', 'mowafy_ddG',
                                          'mowafy_n', 'sign_agree'])
        w.writeheader(); w.writerows(rows)
    print("-> %s" % p)
    print("""
  **★ 解释**：两来源酸体系(3M HCl vs 1.5M HNO3)、稀释剂(Isopar L vs 甲苯)、
  配体集(15 vs 5)均不同 ⇒ **绝对值不可直接比较**。本检验只看【平均交互强度的符号】
  是否一致——这是「方向可迁移性」的最小检验。
""")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())