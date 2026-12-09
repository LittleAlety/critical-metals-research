# -*- coding: utf-8 -*-
"""PC01：同一化合物（DMDODGA）跨实验室条件审计。

CALIBER_CARD（zip 7 字段）
1. 量: 同一化合物在 2 个独立实验室的 D、logD、分离因子，及其绝对/相对分解
2. 比较方向: 比值一律 = Liu2020 / Mowafy2014（>1 表示 Liu2020 更大）
3. 符号约定: D = [M]_org/[M]_aq；SF(A/B) = D_A / D_B；ΔlogD = logD_Liu − logD_Mow
4. 统计:
   - 不做显著性检验（两源各为单批实验，无重复测量可比）
   - 分离绝对效应（D 比值）与相对效应（SF 比值）
   - 逐金属配对，n = 共有金属数
5. 来源: PLAN_C/normalized/extraction_measurements.csv
6. 独立 n: **独立实验批次 = 2**（Liu2020 与 Mowafy2014）；金属点不是独立单位
7. 阈值: 无

可复现: python scripts/pc01_dmdodga_crosslab.py
"""
import csv
import io
import math
import os
import statistics

REPO = r'F:/偷偷做点东西/Critical-Metals-Research-v0.2'
NORM = os.path.join(REPO, 'PLAN_C', 'normalized')
OUT = os.path.join(REPO, 'PLAN_C', 'analysis', 'PC01')

PAIRS = [('Lu', 'La'), ('Nd', 'Dy'), ('Lu', 'Nd'), ('Sm', 'Nd'),
         ('Gd', 'Eu'), ('Dy', 'Nd'), ('Er', 'Dy')]


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = list(csv.DictReader(io.open(f'{NORM}/extraction_measurements.csv', encoding='utf-8-sig')))

    by = {}
    for r in rows:
        if r['ligand_key'] != 'DMDODGA':
            continue
        by.setdefault(r['source'], {})[r['metal']] = float(r['D_linear'])

    A = by.get('Liu2020_JRNC_325_409', {})
    B = by.get('Mowafy2014_SPT_128_18', {})
    common = [m for m in ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb',
                          'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu'] if m in A and m in B]

    print('=== PC01 同一化合物 DMDODGA（C22H44N2O3）跨实验室 ===')
    print('  A: Liu2020（= Liu2022 的 LI 列，ref.16）')
    print('     3 M HNO3 / 40:60 1-octanol:kerosene / 0.024 M / O:A=1:1 / 3 mM / 2 h / 298 K')
    print('  B: Mowafy2014')
    print('     1.5 M HNO3 / toluene / 0.1 M / O:A=1:1 / 5 mM / 15 min / 298 K')
    print(f'\n  共有金属 {len(common)} 个: {common}')
    print(f'  独立实验批次 n = 2\n')

    # ---- 表 1：逐金属 D 与 logD
    print('=== 表 1：逐金属 D 与 logD ===')
    print(f'{"metal":5s} {"A_D":>10s} {"B_D":>9s} {"A/B":>9s} {"A_logD":>9s} {"B_logD":>9s} {"dlogD":>8s}')
    dl = []
    for m in common:
        a, b = A[m], B[m]
        dl.append(math.log10(a) - math.log10(b))
        print(f'{m:5s} {a:10.2f} {b:9.2f} {a/b:9.1f} {math.log10(a):9.3f} {math.log10(b):9.3f} {dl[-1]:+8.3f}')

    # ---- 表 2：绝对效应 vs 相对效应
    print('\n=== 表 2：分离因子 SF(A/B金属对) 与配体-条件比 ===')
    print(f'{"对":8s} {"A_SF":>10s} {"B_SF":>9s} {"SF比 A/B":>11s} {"绝对D比范围":>14s}')
    sf_pairs = []
    for hi, lo in PAIRS:
        if hi not in A or lo not in A or hi not in B or lo not in B:
            continue
        sfA, sfB = A[hi] / A[lo], B[hi] / B[lo]
        ratio = sfA / sfB
        sf_pairs.append((f'{hi}/{lo}', sfA, sfB, ratio))
        # 该对两个金属的绝对 D 比值范围
        ra, rb = A[hi] / B[hi], A[lo] / B[lo]
        print(f'{hi+"/"+lo:8s} {sfA:10.3f} {sfB:9.3f} {ratio:11.1f} '
              f'{min(ra,rb):6.1f}~{max(ra,rb):6.1f}')

    # ---- 汇总
    print('\n=== 汇总 ===')
    abs_ratio = [A[m] / B[m] for m in common]
    print(f'  绝对 D 比值（A/B）: 范围 {min(abs_ratio):.1f}× ~ {max(abs_ratio):.1f}×，'
          f'跨 {math.log10(max(abs_ratio)/min(abs_ratio)):.1f} 个数量级')
    print(f'    最大: {common[abs_ratio.index(max(abs_ratio))]} = {max(abs_ratio):.1f}×')
    print(f'    最小: {common[abs_ratio.index(min(abs_ratio))]} = {min(abs_ratio):.1f}×')
    print()
    sf_r = [x[3] for x in sf_pairs]
    print(f'  分离因子比值（A_SF/B_SF）: 范围 {min(sf_r):.2f}× ~ {max(sf_r):.2f}×，'
          f'中位 {statistics.median(sf_r):.2f}×')
    print()
    print(f'  ⇒ 绝对 D 差 {max(abs_ratio)/min(abs_ratio):.0f} 倍（跨 3 个数量级），')
    print(f'    但分离因子只差 {max(sf_r):.1f} 倍。')
    print(f'    **这正说明：不能因绝对 D 差异大就推断选择性同等变化。**')

    # ---- 方向一致性
    print('\n=== 方向一致性 ===')
    same_dir = sum(1 for _, a, b, _ in sf_pairs if (a > 1) == (b > 1))
    print(f'  {same_dir}/{len(sf_pairs)} 个金属对方向一致')
    for name, a, b, _ in sf_pairs:
        d = '同' if (a > 1) == (b > 1) else '**翻转**'
        print(f'    {name:8s} A={"重" if a>1 else "轻"} B={"重" if b>1 else "轻"}  {d}')

    # ---- 写 CSV
    p1 = os.path.join(OUT, 'PC01_DMDODGA_PER_METAL.csv')
    with io.open(p1, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['metal', 'D_Liu2020', 'D_Mowafy2014', 'ratio_A_over_B',
                    'logD_Liu2020', 'logD_Mowafy2014', 'delta_logD'])
        for m in common:
            a, b = A[m], B[m]
            w.writerow([m, a, b, round(a / b, 4),
                        round(math.log10(a), 6), round(math.log10(b), 6),
                        round(math.log10(a) - math.log10(b), 6)])

    p2 = os.path.join(OUT, 'PC01_DMDODGA_SF.csv')
    with io.open(p2, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['metal_pair', 'SF_Liu2020', 'SF_Mowafy2014', 'SF_ratio_A_over_B',
                    'abs_D_ratio_hi', 'abs_D_ratio_lo', 'direction_same'])
        for name, a, b, ratio in sf_pairs:
            hi, lo = name.split('/')
            w.writerow([name, round(a, 6), round(b, 6), round(ratio, 4),
                        round(A[hi] / B[hi], 4), round(A[lo] / B[lo], 4),
                        (a > 1) == (b > 1)])

    print(f'\n已写:\n  {p1}\n  {p2}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
