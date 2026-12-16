# -*- coding: utf-8 -*-
"""
u387_a_competition_validate.py — U387-A (A4) 竞争求解器验证产物生成
=====================================================================================
CALIBER_CARD
  C  Context      : U387-A A4 要求把多金属竞争求解器的守恒与稀释定律验证**落盘**为
                    `outputs/u387/U387_A_COMPETITION_VALIDATION.csv`，
                    并逐案记录参数（预注册纪律：seed 与每组参数必须可复现）。
  A  Assumption   : 条件常数 K′ 已并入活度；等温 298.15 K；相比 φ 恒定。
  L. Limitation   : 仅计算验证，无实验数据；K′ 非标准态 K°（C-06）。
  I  Input        : src/u387/competition.py
  B  Bounds       : 只写 outputs/u387/U387_A_COMPETITION_VALIDATION.csv
  E  Expectation  : 600 组全部 residual ≤ 1e-10；稀释违反数 = 0。
  R  Reproduce    : python scripts/u387/u387_a_competition_validate.py
=====================================================================================
"""
import csv
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'src'))

from u387 import competition as cp      # noqa: E402

SEED = 20261209
N_CASES = 600
OUT = os.path.join(ROOT, 'outputs', 'u387', 'U387_A_COMPETITION_VALIDATION.csv')

COLUMNS = [
    'case_id', 'seed', 'n_metals', 'n_species_per_metal',
    'K_spec', 'n_spec', 'C0_M', 'LT', 'phi',
    'Lf', 'Lf_over_LT', 'iterations',
    'residual_normalized', 'residual_accept', 'residual_ok',
    'ligand_total_check', 'worst_mass_balance_rel',
    'dilution_comparisons', 'dilution_violations',
    'dilution_min_ratio', 'dilution_max_ratio',
    'verdict',
]


def _fmt_vec(v):
    return ';'.join('%.17g' % float(x) for x in v)


def _fmt_nested(v):
    return '|'.join(_fmt_vec(x) for x in v)


def main():
    RNG = np.random.RandomState(SEED)
    rows = []
    worst_res = 0.0
    total_viol = 0
    total_cmp = 0

    for i in range(N_CASES):
        m = RNG.randint(1, cp.MAX_METALS + 1)
        Ks, ns = [], []
        for _ in range(m):
            k = RNG.randint(1, cp.MAX_SPECIES + 1)
            nvals = np.sort(RNG.choice([1.0, 2.0, 3.0, 4.0], k, replace=False))
            Ks.append(10.0 ** RNG.uniform(-6, 6, k))
            ns.append(nvals)
        C0s = 10.0 ** RNG.uniform(-6, -1, m)
        LT = 10.0 ** RNG.uniform(-3, np.log10(2.0))
        phi = 10.0 ** RNG.uniform(-1, 1)

        s = cp.solve_competition(Ks, ns, C0s, LT, phi=phi)
        worst_res = max(worst_res, s['residual_normalized'])

        lig = sum(mt['ligand_consumed'] for mt in s['metals'])
        lig_check = abs(s['Lf'] + lig - LT) / LT
        worst_bal = max(b['rel_error'] for b in cp.per_metal_balance(s))

        # 稀释检验（仅多金属有意义）
        viol = 0
        cmp_n = 0
        ratios = []
        if m >= 2:
            for f in cp.ligand_dilution_factors(Ks, ns, C0s, LT, phi=phi):
                cmp_n += 1
                if f['D_alone'] > 0:
                    ratios.append(f['ratio'])
                    if f['D_multi'] > f['D_alone'] * (1.0 + 1e-12):
                        viol += 1
        total_viol += viol
        total_cmp += cmp_n

        ok_all = (s['residual_normalized'] <= cp.RESIDUAL_ACCEPT
                  and lig_check <= cp.RESIDUAL_ACCEPT
                  and viol == 0)
        rows.append(dict(
            case_id=i, seed=SEED, n_metals=m,
            n_species_per_metal=';'.join(str(len(x)) for x in Ks),
            K_spec=_fmt_nested(Ks), n_spec=_fmt_nested(ns),
            C0_M=_fmt_vec(C0s), LT='%.17g' % LT, phi='%.17g' % phi,
            Lf='%.17g' % s['Lf'], Lf_over_LT='%.17g' % s['Lf_over_LT'],
            iterations=s['iterations'],
            residual_normalized='%.6e' % s['residual_normalized'],
            residual_accept='%.1e' % cp.RESIDUAL_ACCEPT,
            residual_ok='PASS' if s['residual_normalized'] <= cp.RESIDUAL_ACCEPT else 'FAIL',
            ligand_total_check='%.6e' % lig_check,
            worst_mass_balance_rel='%.6e' % worst_bal,
            dilution_comparisons=cmp_n, dilution_violations=viol,
            dilution_min_ratio=('%.17g' % min(ratios)) if ratios else '',
            dilution_max_ratio=('%.17g' % max(ratios)) if ratios else '',
            verdict='PASS' if ok_all else 'FAIL',
        ))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow(r)

    n_fail = sum(1 for r in rows if r['verdict'] == 'FAIL')
    print('wrote %s (%d rows)' % (OUT, len(rows)))
    print('  worst normalized residual = %.3e (accept %.1e)'
          % (worst_res, cp.RESIDUAL_ACCEPT))
    print('  dilution comparisons = %d, violations = %d' % (total_cmp, total_viol))
    print('  verdict FAIL rows = %d' % n_fail)
    return 0 if (n_fail == 0 and worst_res <= cp.RESIDUAL_ACCEPT
                 and total_viol == 0) else 1


if __name__ == '__main__':
    raise SystemExit(main())
