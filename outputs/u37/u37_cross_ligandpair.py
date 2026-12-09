# -*- coding: utf-8 -*-
"""
u37_cross_ligandpair.py — 用【共同配体对】做真正可比的跨来源双差
=====================================================================================
CALIBER_CARD
  C  Context      : 先前「平均所有配体对」的符号一致仅 2/5，但那把「强弱悬殊的配体对」
                    混在一起，不是可比量。
                    ★ 关键改进：两来源共同配体有 **TODGA** 与 **DMDODGA**，
                    因此可计算【同一配体对 (TODGA→DMDODGA) 的同一金属对双差】：
                    ΔΔG_{M,N}^{TODGA,DMDODGA} 在两来源各自计算，直接比较符号与量级。
                    这是跨来源可迁移性的**严格检验**（唯一差异是酸体系/稀释剂）。
  A  Assumption   : 两来源的 TODGA、DMDODGA 为同一化合物（名称/结构一致）。
  L. Limitation   : ①仅 2 共同配体 ⇒ 1 个配体对；②酸体系不同 ⇒ 绝对值仍不可比，比符号。
  I  Input        : Stamberga 宽表 + Mowafy 转录
  B  Bounds       : outputs/u37/
  E  Expectation  : 同一配体对的 5 个主要金属对双差，两来源符号一致性。
  R  Reproduce    : python scripts/u37/u37_cross_ligandpair.py
"""
import csv
import io
import os

import numpy as np

OUT = os.path.join('outputs', 'u37')
RT = 8.314462618e-3 * 298.15
PAIRS = [('Nd', 'Gd'), ('Sm', 'Gd'), ('Eu', 'Gd'), ('La', 'Lu'), ('Nd', 'Dy')]


def load_stamberga():
    rows = list(csv.DictReader(io.open(
        os.path.join(OUT, 'U37_DISTRIBUTION_MATRIX_WIDE.csv'), encoding='utf-8')))
    ligs = [c.replace('DGA_', '') for c in rows[0] if c != 'element']
    M = {}
    for r in rows:
        for l in ligs:
            v = r.get('DGA_' + l, '')
            if v != '':
                M[(l, r['element'])] = float(v)
    return M


def load_mowafy():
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
    return {k: float(np.mean(v)) for k, v in acc.items()}


def ddg(M, L1, L2, m, n):
    need = [(L1, m), (L2, n), (L1, n), (L2, m)]
    if not all(k in M for k in need):
        return None, None
    logdd = M[(L1, m)] + M[(L2, n)] - M[(L1, n)] - M[(L2, m)]
    return logdd, -RT * np.log(10) * logdd


def main():
    S = load_stamberga()      # 配体 '1'=TODGA, '3'=DMDODGA
    W = load_mowafy()         # 'TODGA','DMDODGA'
    print("=" * 92)
    print("★ 同一配体对 (TODGA → DMDODGA) 的跨来源双差")
    print("=" * 92)
    print("  ΔΔG_{M,N}^{TODGA,DMDODGA} = -RT ln[(D_M,TODGA · D_N,DMDODGA)/(D_M,DMDODGA · D_N,TODGA)]")
    print()
    print("  %-8s | %-26s | %-26s | 符号"
          % ("金属对", "Stamberga(3M HCl)", "Mowafy(1.5M HNO3)"))
    print("  " + "-" * 74)
    rows = []
    agree = 0
    tot = 0
    for (m, n) in PAIRS:
        lS, gS = ddg(S, '1', '3', m, n)
        lW, gW = ddg(W, 'TODGA', 'DMDODGA', m, n)
        s1 = 'n/a' if gS is None else '%+.3f' % gS
        s2 = 'n/a' if gW is None else '%+.3f' % gW
        sg = ''
        if gS is not None and gW is not None:
            tot += 1
            same = np.sign(gS) == np.sign(gW)
            agree += same
            sg = 'same' if same else 'FLIP'
        print("  %-8s | %-26s | %-26s | %s" % ('%s-%s' % (m, n), s1, s2, sg))
        rows.append(dict(metal_pair='%s-%s' % (m, n),
                         stamberga_ddG=(None if gS is None else round(gS, 3)),
                         mowafy_ddG=(None if gW is None else round(gW, 3)),
                         sign_agree=(None if gS is None or gW is None
                                     else bool(np.sign(gS) == np.sign(gW)))))
    print("\n  ⇒ 同一配体对下符号一致: %d/%d" % (agree, tot))

    p = os.path.join(OUT, 'U37_CROSS_LIGANDPAIR_CHECK.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['metal_pair', 'stamberga_ddG',
                                          'mowafy_ddG', 'sign_agree'])
        w.writeheader(); w.writerows(rows)
    print("-> %s" % p)
    print("""
  ★ 这是【最严格的跨来源检验】：同一配体对(TODGA→DMDODGA)、同一金属对、
  唯一差异是酸体系(3M HCl vs 1.5M HNO3)与稀释剂(Isopar L vs 甲苯)。
  若符号一致 ⇒ 交互效应方向可迁移；若翻转 ⇒ 酸体系/稀释剂改变了交互方向。
""")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())