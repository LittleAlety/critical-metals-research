# -*- coding: utf-8 -*-
"""
u37_build_matrix.py — U371 标准化分配比矩阵
=====================================================================================
CALIBER_CARD
  C  Context      : 把 Stamberga2020 Figure 4 的数字化 logD 整理为标准矩阵：
                    行=镧系，列=配体，值=log10 D。**所有点来自同一条件块**
                    (0.1 M DGA / 3 M HCl / Isopar L+30% Exxal 13 / 25 °C / 1 h)，
                    因此可合法构成一个矩阵；不得与 Mowafy(1.5 M HNO3/甲苯) 混合。
                    ★ 证据等级标 `IMAGE_DIGITIZED`（非直接测量）。
  A  Assumption   : 同图同条件块（论文正文与图注明确）。
  L. Limitation   : 数字化误差 ~±0.05–0.1 log；ligand 9/11/12 覆盖不全。
  I  Input        : U37_FIG4_DIGITIZED_ALL.csv
  B  Bounds       : outputs/u37/
  E  Expectation  : 矩阵 CSV + 缺失模式统计 + 共同金属/配体计数。
  R  Reproduce    : python scripts/u37/u37_build_matrix.py
"""
import csv
import io
import os

import numpy as np

SRC = os.path.join('research', 'experimental_tables', 'u37',
                   'U37_FIG4_DIGITIZED_ALL.csv')
OUT = os.path.join('outputs', 'u37')
ELEMENTS = ['La', 'Ce', 'Pr', 'Nd', 'Pm', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy',
            'Ho', 'Er', 'Tm', 'Yb', 'Lu']


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = list(csv.DictReader(io.open(SRC, encoding='utf-8')))
    # 同 (ligand, element) 可能多面板（ligand1/2/3 重复）→ 取均值，并记面板
    acc = {}
    for r in rows:
        k = (r['ligand'], r['element'])
        acc.setdefault(k, []).append(float(r['logD_digitized']))
    ligands = sorted({k[0] for k in acc}, key=lambda x: int(x))
    elems = [e for e in ELEMENTS if any((l, e) in acc for l in ligands)]

    M = np.full((len(elems), len(ligands)), np.nan)
    for i, e in enumerate(elems):
        for j, l in enumerate(ligands):
            if (l, e) in acc:
                M[i, j] = np.mean(acc[(l, e)])

    # 写长表
    p = os.path.join(OUT, 'U37_DISTRIBUTION_MATRIX.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['element', 'Z', 'ligand', 'logD', 'n_panels', 'evidence'])
        Zmap = {e: 57 + i for i, e in enumerate(
            ['La', 'Ce', 'Pr', 'Nd', 'Pm', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy',
             'Ho', 'Er', 'Tm', 'Yb', 'Lu'])}
        for i, e in enumerate(elems):
            for j, l in enumerate(ligands):
                if not np.isnan(M[i, j]):
                    w.writerow([e, Zmap[e], l, round(M[i, j], 3),
                                len(acc[(l, e)]), 'IMAGE_DIGITIZED'])
    print("-> %s" % p)

    # 宽表（元素×配体）
    p2 = os.path.join(OUT, 'U37_DISTRIBUTION_MATRIX_WIDE.csv')
    with io.open(p2, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['element'] + ['DGA_' + l for l in ligands])
        for i, e in enumerate(elems):
            w.writerow([e] + [('' if np.isnan(M[i, j]) else '%.3f' % M[i, j])
                              for j in range(len(ligands))])
    print("-> %s" % p2)

    # 统计
    n_obs = int(np.sum(~np.isnan(M)))
    print("\n" + "=" * 80)
    print("★ U371 标准化分配比矩阵")
    print("=" * 80)
    print("  镧系: %d  %s" % (len(elems), elems))
    print("  配体: %d  %s" % (len(ligands), ligands))
    print("  有效观测: %d" % n_obs)
    # 每个配体的覆盖
    print("\n  每配体覆盖元素数:")
    for j, l in enumerate(ligands):
        n = int(np.sum(~np.isnan(M[:, j])))
        print("    DGA_%-2s : %2d" % (l, n))
    # 共同元素（所有配体都有）
    full = [elems[i] for i in range(len(elems))
            if np.all(~np.isnan(M[i, :]))]
    print("\n  所有配体都覆盖的元素: %d %s" % (len(full), full))
    # 每配体共同元素（用前 4 配体，P0 最小要求）
    sub = M[:, :4]
    full4 = [elems[i] for i in range(len(elems))
             if np.all(~np.isnan(sub[i, :]))]
    print("  前4配体(DGA_%s)共同覆盖元素: %d"
          % (','.join(ligands[:4]), len(full4)))

    # P0 判定
    print("\n" + "=" * 80)
    print("【P0 门槛核对】")
    print("=" * 80)
    ok1 = len(ligands) >= 4
    ok2 = len(elems) >= 8
    ok3 = n_obs >= 32
    print("  4+ 配体:      %d → %s" % (len(ligands), 'PASS' if ok1 else 'FAIL'))
    print("  8+ 镧系:      %d → %s" % (len(elems), 'PASS' if ok2 else 'FAIL'))
    print("  32+ 观测:     %d → %s" % (n_obs, 'PASS' if ok3 else 'FAIL'))
    print("  共同条件块:   是（0.1 M DGA / 3 M HCl / Isopar L+30% Exxal13 / 25°C / 1h）")
    print("  ⇒ **P0 %s**" % ('满足' if (ok1 and ok2 and ok3) else '未满足'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())