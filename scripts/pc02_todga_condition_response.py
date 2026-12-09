# -*- coding: utf-8 -*-
"""PC02：同一配体（TODGA）的条件响应。

CALIBER_CARD（zip 7 字段）
1. 量: 同一配体在不同来源/条件下的 D、logD、分离因子
2. 比较方向: 比值 = Chen / Mowafy（>1 表示 Chen 条件下更大）
3. 符号约定: SF(A/B) = D_A/D_B；>1 表示 A（较重）优先
4. 统计:
   - 不做显著性检验（各源单批实验）
   - 逐金属对配对；n = 共有金属对数
   - **明确区分「绝对 D 可比」与「仅 SF 可比」**
5. 来源: PLAN_C/normalized/extraction_measurements.csv（Mowafy D）
        + PLAN_C/raw/tables/chen2020_transcription_audit_44.csv（Chen SF）
6. 独立 n: 独立实验批次 = 2（Mowafy、Chen）
7. 阈值: 无

可复现: python scripts/pc02_todga_condition_response.py
"""
import csv
import io
import math
import os
import statistics

REPO = r'F:/偷偷做点东西/Critical-Metals-Research-v0.2'
NORM = os.path.join(REPO, 'PLAN_C', 'normalized')
RAW = os.path.join(REPO, 'PLAN_C', 'raw', 'tables')
OUT = os.path.join(REPO, 'PLAN_C', 'analysis', 'PC02')

ORDER = ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu']


def main():
    os.makedirs(OUT, exist_ok=True)

    # Mowafy 的 TODGA 绝对 D
    m = list(csv.DictReader(io.open(f'{NORM}/extraction_measurements.csv', encoding='utf-8-sig')))
    mow = {r['metal']: float(r['D_linear']) for r in m
           if r['ligand_key'] == 'TODGA' and r['source'] == 'Mowafy2014_SPT_128_18'}

    # Chen 的 TODGA 分离因子
    chen = {}
    for r in csv.DictReader(io.open(f'{RAW}/chen2020_transcription_audit_44.csv', encoding='utf-8-sig')):
        if r['table'] == 'Table 1' and r['metric'] == 'separation_factor':
            chen[r['metal_or_pair'].strip()] = float(r['value'])

    print('=== PC02 TODGA 条件响应 ===')
    print('  Mowafy2014: 1.5 M HNO3 / toluene / 0.10 M / O:A=1:1 / 15 min / 25 C / 单次')
    print('  Chen2020  : 3.0 M HNO3 / 30:70 n-octanol:kerosene / 0.10 M / O:A=1:1 / 60 min / 25 C / triplicate')
    print()
    print('  ⚠ 关键限制：Chen 只报分离因子（SF），**未报绝对 D**')
    print('  ⇒ 绝对 D 只在 Mowafy 单条件下可得，无法跨条件比')
    print('  ⇒ 能做的只有「同一金属对的 SF 跨条件比较」')
    print()

    print('=== Mowafy TODGA 的绝对 D（单条件，无法跨条件比）===')
    print(f'{"metal":5s} {"D":>9s} {"logD":>8s}')
    for mt in ORDER:
        if mt in mow:
            print(f'{mt:5s} {mow[mt]:9.2f} {math.log10(mow[mt]):+8.3f}')

    # 可比的金属对：两源都有的
    print('\n=== 金属对：Mowafy SF vs Chen SF ===')
    pairs = []
    for i in range(len(ORDER)):
        for j in range(i + 1, len(ORDER)):
            # ORDER 是按原子序数升序，i<j ⇒ lo 是较轻、hi 是较重
            lo, hi = ORDER[i], ORDER[j]
            if hi in mow and lo in mow and f'{hi}/{lo}' in chen:
                sf_m = mow[hi] / mow[lo]
                sf_c = chen[f'{hi}/{lo}']
                pairs.append((f'{hi}/{lo}', sf_m, sf_c, sf_c / sf_m))

    print(f'{"对":9s} {"Mowafy SF":>11s} {"Chen SF":>10s} {"Chen/Mowafy":>12s} {"方向":>8s}')
    for name, a, b, r in pairs:
        dm = '重' if a > 1 else '轻'
        dc = '重' if b > 1 else '轻'
        flag = '' if dm == dc else '  **翻转**'
        print(f'{name:9s} {a:11.3f} {b:10.3f} {r:12.2f} {dm}->{dc}{flag}')

    # 汇总
    ratios = [x[3] for x in pairs]
    flips = [(x[0], x[1], x[2]) for x in pairs if (x[1] > 1) != (x[2] > 1)]
    print('\n=== 汇总 ===')
    print(f'  可比金属对: {len(pairs)}')
    print(f'  SF 比值: 范围 {min(ratios):.2f}× ~ {max(ratios):.2f}×，中位 {statistics.median(ratios):.2f}×')
    print(f'  方向翻转: {len(flips)}/{len(pairs)}')
    for name, a, b in flips:
        print(f'    **{name}: Mowafy {a:.3f}（{"重" if a>1 else "轻"}）→ Chen {b:.3f}（{"重" if b>1 else "轻"}）**')

    # Gd/Eu 专项
    print('\n=== Gd/Eu 专项（C244 的核心）===')
    if 'Gd' in mow and 'Eu' in mow:
        sf_m = mow['Gd'] / mow['Eu']
        sf_c = chen.get('Gd/Eu')
        print(f'  Mowafy: D_Gd={mow["Gd"]:.2f}, D_Eu={mow["Eu"]:.2f} ⇒ Gd/Eu = {sf_m:.4f}')
        print(f'  Chen  : Gd/Eu = {sf_c:.4f}')
        print(f'  ⇒ {"方向翻转" if (sf_m>1)!=(sf_c>1) else "方向一致"}')
        print(f'  ⇒ 两个 SF 都紧邻 1（{sf_m:.3f} 与 {sf_c:.3f}）')
        print(f'  ⇒ **接近 1 的金属对，方向最易受条件影响**')

    # 写 CSV
    p = os.path.join(OUT, 'PC02_TODGA_SF_COMPARISON.csv')
    with io.open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['metal_pair', 'SF_Mowafy_1p5M_toluene', 'SF_Chen_3M_octanolkerosene',
                    'SF_ratio_Chen_over_Mowafy', 'direction_Mowafy', 'direction_Chen', 'direction_flip'])
        for name, a, b, r in pairs:
            w.writerow([name, round(a, 6), round(b, 6), round(r, 4),
                        'heavy' if a > 1 else 'light', 'heavy' if b > 1 else 'light',
                        (a > 1) != (b > 1)])

    p2 = os.path.join(OUT, 'PC02_TODGA_MOWAFY_D.csv')
    with io.open(p2, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['metal', 'D_Mowafy', 'logD_Mowafy'])
        for mt in ORDER:
            if mt in mow:
                w.writerow([mt, mow[mt], round(math.log10(mow[mt]), 6)])

    print(f'\n已写:\n  {p}\n  {p2}')

    # 条件扫描的可用性
    print('\n=== 条件扫描序列的可用性核查 ===')
    print('  需要的：同一配体、多个酸度/配体浓度下的 D 或 SF')
    print('  现有 normalized 数据：')
    print('    Mowafy: 单条件（1.5 M / 甲苯 / 0.1 M）⇒ 无扫描')
    print('    Chen  : 单条件（3.0 M / 辛醇煤油 / 0.1 M）⇒ 无扫描（Table S1/S2 有 1.0/5.0 M 但未收录）')
    print('    Liu2020: Fig 2 有酸度扫描、Fig 3 有配体浓度扫描 ⇒ **在图中，需数字化**')
    print('    Liu2022: Fig 3 有酸度扫描、Fig 4 有配体浓度扫描 ⇒ **在图中，需数字化**')
    print('  ⇒ **PC02 的「条件响应系列」在现有表格数据中不存在**')
    print('  ⇒ 若要完成，必须数字化 Liu2020 Fig2/Fig3 或 Liu2022 Fig3/Fig4')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
