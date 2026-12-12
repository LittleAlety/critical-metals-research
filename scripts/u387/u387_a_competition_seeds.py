# -*- coding: utf-8 -*-
"""
u387_a_competition_seeds.py — U387-A (A4) 多种子稳健性检验
=====================================================================================
CALIBER_CARD
  C  Context      : U387 PREREGISTRATION.md §七 规定「主结论的独立种子数 ≥30」。
                    A4 的主结论是**配体稀释定律**：多金属共存时每个金属的 D_M
                    必须低于它单独存在时。单一 seed 不足以支撑该结论，
                    本脚本用 30 个独立种子重复该检验。
  A  Assumption   : 同 competition.py。
  L. Limitation   : 仍是模型内验证，不是实验证据。
  I  Input        : src/u387/competition.py
  B  Bounds       : 只写 outputs/u387/tables/U387_A_DILUTION_SEEDS.csv
  E  Expectation  : 30/30 种子均 0 违反；最大残差 ≤ 1e-10。
  R  Reproduce    : python scripts/u387/u387_a_competition_seeds.py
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

OUT = os.path.join(ROOT, 'outputs', 'u387', 'tables', 'U387_A_DILUTION_SEEDS.csv')
N_SEEDS = 30
CASES_PER_SEED = 40


def run_seed(seed):
    RNG = np.random.RandomState(seed)
    worst_res = 0.0
    viol = 0
    cmp_n = 0
    min_ratio = 1.0
    for _ in range(CASES_PER_SEED):
        m = RNG.randint(2, cp.MAX_METALS + 1)      # 至少 2 个金属才有竞争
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
        for f in cp.ligand_dilution_factors(Ks, ns, C0s, LT, phi=phi):
            if f['D_alone'] <= 0:
                continue
            cmp_n += 1
            min_ratio = min(min_ratio, f['ratio'])
            if f['D_multi'] > f['D_alone'] * (1.0 + 1e-12):
                viol += 1
    return dict(seed=seed, cases=CASES_PER_SEED, comparisons=cmp_n,
                violations=viol, worst_residual=worst_res,
                min_dilution_ratio=min_ratio,
                verdict='PASS' if viol == 0 and worst_res <= cp.RESIDUAL_ACCEPT else 'FAIL')


def main():
    seeds = [20261209 + i for i in range(N_SEEDS)]
    rows = [run_seed(s) for s in seeds]

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow(dict(r, worst_residual='%.6e' % r['worst_residual'],
                            min_dilution_ratio='%.17g' % r['min_dilution_ratio']))

    n_fail = sum(1 for r in rows if r['verdict'] == 'FAIL')
    tot_cmp = sum(r['comparisons'] for r in rows)
    tot_viol = sum(r['violations'] for r in rows)
    worst = max(r['worst_residual'] for r in rows)
    print('wrote %s (%d seeds)' % (OUT, len(rows)))
    print('  seeds: %d..%d' % (seeds[0], seeds[-1]))
    print('  total dilution comparisons = %d, violations = %d'
          % (tot_cmp, tot_viol))
    print('  worst residual over all seeds = %.3e' % worst)
    print('  FAIL seeds = %d' % n_fail)
    print('  ⇒ %s' % ('PASS：30/30 种子均满足稀释定律' if n_fail == 0 else '**FAIL**'))
    return 0 if n_fail == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
