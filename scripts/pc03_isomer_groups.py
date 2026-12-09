# -*- coding: utf-8 -*-
"""PC03：三组同分异构体的结构效应（不新增分子，只用已有数据）。

CALIBER_CARD（zip 7 字段）
1. 量: 三组同分异构体（C36/C20/C28）在 8 金属上的 D、SF、曲线形状
2. 比较方向: 组内以「线性/无支化」为参照，报告 ΔlogD 与 SF 比
3. 符号约定: SF(重/轻)；ΔlogD = logD_支化 − logD_线性
4. 统计:
   - **同组内条件完全相同**（同一张 Mowafy Table 1）⇒ 可直接配对
   - 报告逐金属 ΔlogD、SF、以及曲线形状指标（斜率、残差）
   - 不做显著性检验（无重复测量、无误差）
   - 组内 n = 2 或 3，金属点不是独立单位
5. 来源: PLAN_C/normalized/extraction_measurements.csv
6. 独立 n: 1 篇文献、1 次实验；3 组异构体是同一次实验内的处理
7. 阈值: |ΔlogD| > 0.1 视为「超出读数精度」的描述性差异

可复现: python scripts/pc03_isomer_groups.py
"""
import csv
import io
import math
import os

import numpy as np

REPO = r'F:/偷偷做点东西/Critical-Metals-Research-v0.2'
NORM = os.path.join(REPO, 'PLAN_C', 'normalized')
OUT = os.path.join(REPO, 'PLAN_C', 'analysis', 'PC03')

Z = {'La': 57, 'Nd': 60, 'Sm': 62, 'Eu': 63, 'Gd': 64, 'Dy': 66, 'Er': 68, 'Lu': 71}
ORDER = ['La', 'Nd', 'Sm', 'Eu', 'Gd', 'Dy', 'Er', 'Lu']

GROUPS = [
    ('C36H72N2O3', 'TODGA', 'T2EHDGA', 'D2EHDODGA'),
    ('C20H40N2O3', 'TBDGA', 'TIBDGA'),
    ('C28H56N2O3', 'THDGA', 'DIBDODGA'),
]

# 每个配体的结构特征（来自 ligand_identity.csv 的 note + 原文 R/R'）
FEATURES = {
    'TODGA': dict(n_branch=0, desc='4× n-octyl'),
    'T2EHDGA': dict(n_branch=4, desc='4× 2-ethylhexyl'),
    'D2EHDODGA': dict(n_branch=2, desc='2× n-octyl + 2× 2-ethylhexyl'),
    'TBDGA': dict(n_branch=0, desc='4× n-butyl'),
    'TIBDGA': dict(n_branch=4, desc='4× isobutyl'),
    'THDGA': dict(n_branch=0, desc='4× n-hexyl'),
    'DIBDODGA': dict(n_branch=2, desc='2× n-octyl + 2× isobutyl'),
}


def linefit(d):
    pts = [(Z[m], d[m]) for m in ORDER if m in d]
    if len(pts) < 4:
        return None
    xs = np.array([p[0] for p in pts], float)
    ys = np.array([p[1] for p in pts], float)
    A = np.vstack([np.ones_like(xs), xs]).T
    coef, *_ = np.linalg.lstsq(A, ys, rcond=None)
    pred = A @ coef
    ss_res = float(((ys - pred) ** 2).sum())
    ss_tot = float(((ys - ys.mean()) ** 2).sum())
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else float('nan')
    return dict(slope=coef[1], intercept=coef[0], r2=r2,
                resid={m: d[m] - (coef[0] + coef[1] * Z[m]) for m in ORDER if m in d})


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = list(csv.DictReader(io.open(f'{NORM}/extraction_measurements.csv', encoding='utf-8-sig')))
    D = {}
    for r in rows:
        if r['source'] == 'Mowafy2014_SPT_128_18':
            D.setdefault(r['ligand_key'], {})[r['metal']] = float(r['D_linear'])

    print('=== PC03 三组同分异构体（Mowafy 2014，同条件 1.5 M/toluene/25C）===')
    print('  ⚠ 独立实验批次 = 1；3 组是同一次实验内的处理')
    print()

    all_rows = []
    for formula, *ligs in GROUPS:
        print(f'--- {formula} ---')
        print(f'{"ligand":12s} {"结构":32s} {"Lu/La":>9s} {"Nd/Dy":>8s} {"斜率":>9s} {"R²":>6s}')
        stats = {}
        for lig in ligs:
            d = D.get(lig, {})
            if not d:
                print(f'  {lig}: 无数据')
                continue
            lf = linefit(d)
            lu_la = d['Lu'] / d['La'] if 'Lu' in d and 'La' in d else float('nan')
            nd_dy = d['Nd'] / d['Dy'] if 'Nd' in d and 'Dy' in d else float('nan')
            stats[lig] = dict(lu_la=lu_la, nd_dy=nd_dy, lf=lf, d=d)
            print(f'{lig:12s} {FEATURES[lig]["desc"]:32s} {lu_la:9.2f} {nd_dy:8.3f} '
                  f'{lf["slope"]:+9.4f} {lf["r2"]:6.3f}')

        # 组内配对
        print(f'  组内 Lu/La 范围: '
              f'{min(s["lu_la"] for s in stats.values()):.2f} ~ '
              f'{max(s["lu_la"] for s in stats.values()):.2f}  '
              f'（{max(s["lu_la"] for s in stats.values())/min(s["lu_la"] for s in stats.values()):.2f}×）')
        print(f'  组内 Nd/Dy 范围: '
              f'{min(s["nd_dy"] for s in stats.values()):.3f} ~ '
              f'{max(s["nd_dy"] for s in stats.values()):.3f}  '
              f'（{max(s["nd_dy"] for s in stats.values())/min(s["nd_dy"] for s in stats.values()):.2f}×）')

        # 逐金属 ΔlogD（以第一个为参照）
        ref = ligs[0]
        if ref in stats:
            print(f'  逐金属 ΔlogD（相对 {ref}）:')
            hdr = '    ' + f'{"ligand":12s}' + ''.join(f'{m:>8s}' for m in ORDER)
            print(hdr)
            for lig in ligs:
                if lig not in stats:
                    continue
                line = f'    {lig:12s}'
                for m in ORDER:
                    if m in stats[lig]['d'] and m in stats[ref]['d']:
                        dl = math.log10(stats[lig]['d'][m]) - math.log10(stats[ref]['d'][m])
                        line += f'{dl:+8.3f}'
                    else:
                        line += f'{"—":>8s}'
                print(line)
                for m in ORDER:
                    if m in stats[lig]['d'] and m in stats[ref]['d']:
                        all_rows.append({
                            'formula': formula, 'ligand': lig, 'reference': ref,
                            'metal': m,
                            'D_ligand': stats[lig]['d'][m],
                            'D_reference': stats[ref]['d'][m],
                            'delta_logD': round(math.log10(stats[lig]['d'][m]) - math.log10(stats[ref]['d'][m]), 6),
                            'n_branch': FEATURES[lig]['n_branch'],
                            'n_branch_ref': FEATURES[ref]['n_branch'],
                        })
        print()

    # ---- 跨组汇总：支化数 vs 选择性
    print('=== 跨组汇总：支化链数 vs 选择性 ===')
    print(f'{"ligand":12s} {"支化数":>6s} {"Lu/La":>9s} {"Nd/Dy":>8s} {"斜率":>9s}')
    trend = []
    for lig in ['TODGA', 'D2EHDODGA', 'T2EHDGA', 'TBDGA', 'TIBDGA', 'THDGA', 'DIBDODGA']:
        d = D.get(lig, {})
        if not d:
            continue
        lf = linefit(d)
        lu_la = d['Lu'] / d['La']
        nd_dy = d['Nd'] / d['Dy']
        trend.append((lig, FEATURES[lig]['n_branch'], lu_la, nd_dy, lf['slope']))
        print(f'{lig:12s} {FEATURES[lig]["n_branch"]:6d} {lu_la:9.2f} {nd_dy:8.3f} {lf["slope"]:+9.4f}')

    # 同分子式内的单调性检验
    print('\n=== 同分子式内：支化数 vs 选择性是否单调 ===')
    for formula, *ligs in GROUPS:
        sub = [(l, FEATURES[l]['n_branch'], D[l]['Nd'] / D[l]['Dy'], D[l]['Lu'] / D[l]['La'])
               for l in ligs if l in D]
        sub.sort(key=lambda x: x[1])
        nd = [x[2] for x in sub]
        lu = [x[3] for x in sub]
        mono_nd = all(nd[i] < nd[i + 1] for i in range(len(nd) - 1)) or \
                  all(nd[i] > nd[i + 1] for i in range(len(nd) - 1))
        mono_lu = all(lu[i] < lu[i + 1] for i in range(len(lu) - 1)) or \
                  all(lu[i] > lu[i + 1] for i in range(len(lu) - 1))
        print(f'  {formula}: ' + ', '.join(f'{l}(支化{nb}) Nd/Dy={v:.3f} Lu/La={w:.2f}'
                                          for l, nb, v, w in sub))
        print(f'    Nd/Dy 单调? {"是" if mono_nd else "**否**"}   Lu/La 单调? {"是" if mono_lu else "**否**"}')

    # ---- 写 CSV
    p = os.path.join(OUT, 'PC03_ISOMER_PAIRS.csv')
    with io.open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['formula', 'ligand', 'reference', 'metal',
                                          'D_ligand', 'D_reference', 'delta_logD',
                                          'n_branch', 'n_branch_ref'])
        w.writeheader()
        w.writerows(all_rows)

    p2 = os.path.join(OUT, 'PC03_ISOMER_SELECTIVITY.csv')
    with io.open(p2, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['ligand', 'n_branch', 'structure', 'Lu_La', 'Nd_Dy', 'slope_logD_per_Z', 'R2'])
        for lig, nb, lu, nd, sl in trend:
            lf = linefit(D[lig])
            w.writerow([lig, nb, FEATURES[lig]['desc'], round(lu, 4), round(nd, 6),
                        round(sl, 6), round(lf['r2'], 4)])

    print(f'\n已写:\n  {p}\n  {p2}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
