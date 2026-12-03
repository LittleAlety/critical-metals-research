# -*- coding: utf-8 -*-
"""PC04：链长与支化效应的分离评估。

CALIBER_CARD（zip 7 字段）
1. 量: 链长（C4/C6/C8/C12）与支化（0/2/4 支化链）对选择性指标的影响
2. 比较方向: 均相对组内「正构、无支化」参照
3. 符号约定: SF(重/轻)；logD 取 log10
4. 统计:
   - **关键：检验两个变量是否可分离**（是否有「同链长不同支化」或「同支化不同链长」的对照）
   - 若不可分离，明确记录为混淆
   - 逐金属 ΔlogD、SF、斜率
   - 不做显著性检验（无误差）
5. 来源: PLAN_C/normalized/extraction_measurements.csv
6. 独立 n: 1 篇文献、1 次实验
7. 阈值: |ΔlogD| > 0.1 描述性差异

可复现: python scripts/pc04_chain_vs_branch.py
"""
import csv
import io
import math
import os
import itertools

import numpy as np

REPO = r'F:/偷偷做点东西/Critical-Metals-Research-v0.2'
NORM = os.path.join(REPO, 'PLAN_C', 'normalized')
OUT = os.path.join(REPO, 'PLAN_C', 'analysis', 'PC04')

Z = {'La': 57, 'Nd': 60, 'Sm': 62, 'Eu': 63, 'Gd': 64, 'Dy': 66, 'Er': 68, 'Lu': 71}
ORDER = ['La', 'Nd', 'Sm', 'Eu', 'Gd', 'Dy', 'Er', 'Lu']

# 结构标注：链长（正构碳数）与支化链数
# 对「混合」配体，链长记为 None（因为不是单一链长）
STRUCT = {
    'TBDGA':     dict(chain=4,  n_branch=0, kind='linear',    desc='4× n-C4'),
    'THDGA':     dict(chain=6,  n_branch=0, kind='linear',    desc='4× n-C6'),
    'TODGA':     dict(chain=8,  n_branch=0, kind='linear',    desc='4× n-C8'),
    'TDDGA':     dict(chain=12, n_branch=0, kind='linear',    desc='4× n-C12'),
    'TIBDGA':    dict(chain=4,  n_branch=4, kind='branched',  desc='4× i-C4 (isobutyl)'),
    'T2EHDGA':   dict(chain=8,  n_branch=4, kind='branched',  desc='4× 2-ethylhexyl'),
    'DMDPhDGA':  dict(chain=None, n_branch=0, kind='aryl',    desc='2× Me + 2× Ph'),
    'DMDODGA':   dict(chain=None, n_branch=0, kind='mixed',   desc='2× Me + 2× n-C8'),
    'DIBDODGA':  dict(chain=None, n_branch=2, kind='mixed',   desc='2× n-C8 + 2× i-C4'),
    'D2EHDODGA': dict(chain=None, n_branch=2, kind='mixed',   desc='2× n-C8 + 2× 2EH'),
}


def linefit(d):
    pts = [(Z[m], d[m]) for m in ORDER if m in d]
    xs = np.array([p[0] for p in pts], float)
    ys = np.array([p[1] for p in pts], float)
    A = np.vstack([np.ones_like(xs), xs]).T
    coef, *_ = np.linalg.lstsq(A, ys, rcond=None)
    return coef[1]


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = list(csv.DictReader(io.open(f'{NORM}/extraction_measurements.csv', encoding='utf-8-sig')))
    D = {}
    for r in rows:
        if r['source'] == 'Mowafy2014_SPT_128_18':
            D.setdefault(r['ligand_key'], {})[r['metal']] = float(r['D_linear'])

    # ---- 1. 可分离性检验
    print('=== PC04 第 1 步：链长与支化是否可分离？===')
    print()
    print('需要两类对照：')
    print('  (a) 同链长、不同支化  → 隔离支化效应')
    print('  (b) 同支化、不同链长  → 隔离链长效应')
    print()

    # (a) 同链长不同支化
    print('(a) 同链长、不同支化：')
    pairs_a = []
    for l1, l2 in itertools.combinations(STRUCT, 2):
        s1, s2 = STRUCT[l1], STRUCT[l2]
        if s1['chain'] is None or s2['chain'] is None:
            continue
        if s1['chain'] == s2['chain'] and s1['n_branch'] != s2['n_branch']:
            if l1 in D and l2 in D:
                pairs_a.append((l1, l2, s1['chain']))
                print(f'  ✅ {l1} vs {l2}  链长 C{s1["chain"]}  支化 {s1["n_branch"]} vs {s2["n_branch"]}')
    if not pairs_a:
        print('  ❌ 无')

    # (b) 同支化不同链长
    print('\n(b) 同支化、不同链长（正构系列内部）：')
    linear = [l for l in STRUCT if STRUCT[l]['kind'] == 'linear' and l in D]
    linear.sort(key=lambda l: STRUCT[l]['chain'])
    print(f'  正构系列: ' + ' → '.join(f'{l}(C{STRUCT[l]["chain"]})' for l in linear))
    print(f'  ⇒ 该系列支化数全为 0 ⇒ 只能隔离「链长」，不能同时看「支化」')

    print('\n=== 结论 ===')
    print(f'  可分离的支化对照: {len(pairs_a)} 对（全部在固定链长下）')
    print(f'  可分离的链长对照: 1 个系列（{len(linear)} 个正构配体，支化数恒为 0）')
    print('  ⇒ **链长与支化在本数据集中是可分离的**（前者用正构系列，后者用同链长对照）')
    print('  ⚠ 但「混合型」配体（DMDODGA/DIBDODGA/D2EHDODGA）同时改变链长组成与支化，不可分离')

    # ---- 2. 链长效应（正构系列）
    print('\n=== PC04 第 2 步：链长效应（正构系列 C4/C6/C8/C12，支化恒为 0）===')
    print(f'{"ligand":10s} {"C":>3s} {"Lu/La":>9s} {"Nd/Dy":>8s} {"斜率":>9s} {"D(La)":>8s} {"D(Lu)":>8s}')
    chain_rows = []
    for l in linear:
        d = D[l]
        lu_la = d['Lu'] / d['La']
        nd_dy = d['Nd'] / d['Dy']
        sl = linefit(d)
        chain_rows.append((l, STRUCT[l]['chain'], lu_la, nd_dy, sl))
        print(f'{l:10s} {STRUCT[l]["chain"]:3d} {lu_la:9.2f} {nd_dy:8.3f} {sl:+9.4f} '
              f'{d["La"]:8.2f} {d["Lu"]:8.2f}')

    print('\n  链长 vs 指标（看是否单调）：')
    for idx, name in [(2, 'Lu/La'), (3, 'Nd/Dy'), (4, '斜率')]:
        vals = [r[idx] for r in chain_rows]
        mono = all(vals[i] < vals[i + 1] for i in range(len(vals) - 1)) or \
               all(vals[i] > vals[i + 1] for i in range(len(vals) - 1))
        print(f'    {name:8s}: {[round(v,3) for v in vals]}  单调? {"是" if mono else "**否**"}')

    # ---- 3. 支化效应（同链长）
    print('\n=== PC04 第 3 步：支化效应（同链长对照）===')
    for l1, l2, ch in pairs_a:
        s1, s2 = STRUCT[l1], STRUCT[l2]
        lin, br = (l1, l2) if s1['n_branch'] < s2['n_branch'] else (l2, l1)
        d_lin, d_br = D[lin], D[br]
        print(f'\n  C{ch}: {lin}（支化{STRUCT[lin]["n_branch"]}）→ {br}（支化{STRUCT[br]["n_branch"]}）')
        print(f'  {"metal":6s} {"ΔlogD":>9s}')
        dl = []
        for m in ORDER:
            if m in d_lin and m in d_br:
                v = math.log10(d_br[m]) - math.log10(d_lin[m])
                dl.append(v)
                print(f'  {m:6s} {v:+9.3f}')
        print(f'  均值 {np.mean(dl):+.3f}  范围 [{min(dl):+.3f}, {max(dl):+.3f}]  '
              f'负值数 {sum(1 for x in dl if x<0)}/{len(dl)}')
        print(f'  Lu/La: {d_lin["Lu"]/d_lin["La"]:.2f} → {d_br["Lu"]/d_br["La"]:.2f} '
              f'（{(d_br["Lu"]/d_br["La"])/(d_lin["Lu"]/d_lin["La"]):.2f}×）')
        print(f'  Nd/Dy: {d_lin["Nd"]/d_lin["Dy"]:.3f} → {d_br["Nd"]/d_br["Dy"]:.3f} '
              f'（{(d_br["Nd"]/d_br["Dy"])/(d_lin["Nd"]/d_lin["Dy"]):.2f}×）')

    # ---- 4. 写 CSV
    p = os.path.join(OUT, 'PC04_CHAIN_SERIES.csv')
    with io.open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['ligand', 'chain_carbon', 'n_branch', 'Lu_La', 'Nd_Dy',
                    'slope_logD_per_Z', 'D_La', 'D_Lu'])
        for l, ch, lu, nd, sl in chain_rows:
            w.writerow([l, ch, 0, round(lu, 4), round(nd, 6), round(sl, 6),
                        D[l]['La'], D[l]['Lu']])

    p2 = os.path.join(OUT, 'PC04_BRANCH_PAIRS.csv')
    with io.open(p2, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['chain_carbon', 'ligand_linear', 'ligand_branched',
                    'n_branch_linear', 'n_branch_branched', 'metal', 'delta_logD'])
        for l1, l2, ch in pairs_a:
            s1, s2 = STRUCT[l1], STRUCT[l2]
            lin, br = (l1, l2) if s1['n_branch'] < s2['n_branch'] else (l2, l1)
            for m in ORDER:
                if m in D[lin] and m in D[br]:
                    w.writerow([ch, lin, br, STRUCT[lin]['n_branch'], STRUCT[br]['n_branch'],
                                m, round(math.log10(D[br][m]) - math.log10(D[lin][m]), 6)])

    print(f'\n已写:\n  {p}\n  {p2}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
