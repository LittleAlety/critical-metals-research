# -*- coding: utf-8 -*-
"""PC02 扩展：TODGA 的条件响应（加入 PM24 的相改性剂系列）。

CALIBER_CARD（zip 7 字段）
1. 量: 同一配体 TODGA 在 9 种相改性剂条件下的分离因子（含不确定性）
2. 比较方向: 相对「无改性剂」基线；比值 >1 表示该改性剂提升选择性
3. 符号约定: SF(重/轻)；SF>1 表示重稀土优先
4. 统计:
   - 报告点估计 ± 原文不确定性（括号末位法，**语义未定义为 SD/SE**）
   - 条件间差异用「区间是否重叠」判断，**不做显著性检验**
   - 所有条件除改性剂外完全一致 ⇒ 这是本数据集中唯一的**受控条件序列**
5. 来源: PLAN_C/raw/tables/PM24_acsomega_4c06084.csv（DOI 10.1021/acsomega.4c06084）
6. 独立 n: 1 篇文献、1 个实验室；9 个条件是**同一实验设计内的不同处理**，不是 9 次独立实验
7. 阈值: 区间不重叠才称为「差异超出报告不确定性」

可复现: python scripts/pc02b_pm24_modifier_series.py
"""
import csv
import io
import os
import re
import statistics

REPO = r'F:/偷偷做点东西/Critical-Metals-Research-v0.2'
RAW = os.path.join(REPO, 'PLAN_C', 'raw', 'tables')
OUT = os.path.join(REPO, 'PLAN_C', 'analysis', 'PC02')

PAIRS = ['Lu/La', 'Nd/La', 'Eu/Nd', 'Ho/Eu', 'Lu/Ho']
MODIFIERS = [
    ('none', 0.0),
    ('chlorooctane', 5.0), ('chlorooctane', 10.0), ('chlorooctane', 30.0),
    ('octane nitrile', 5.0), ('octane nitrile', 10.0), ('octane nitrile', 30.0),
]


def clean_pm(s):
    """修掉浮点表示噪声（如 0.30000000000000004）。"""
    try:
        return round(float(s), 4)
    except (TypeError, ValueError):
        return ''


def main():
    os.makedirs(OUT, exist_ok=True)

    rows = list(csv.DictReader(io.open(f'{RAW}/PM24_acsomega_4c06084.csv', encoding='utf-8-sig')))
    sf = [r for r in rows if r['metric'] == 'reported_SF']

    # 建索引：(modifier, vol%) -> {pair: (val, pm)}
    data = {}
    for r in sf:
        key = (r['modifier'].strip(), round(float(r['modifier_vol_pct']), 1))
        data.setdefault(key, {})[r['metal_or_pair'].strip()] = (
            float(r['value']), clean_pm(r['reported_uncertainty']))

    print('=== PC02 扩展：TODGA 相改性剂系列（PM24）===')
    print('  固定条件：0.1 M TODGA / 3 M HNO3 / n-dodecane / O:A=1:1 / 30 min')
    print('  ⇒ **除相改性剂外全部相同** —— 本数据集中唯一的受控条件序列')
    print('  DOI 10.1021/acsomega.4c06084')
    print()
    print('  ⚠ 不确定性为括号末位法（如 3.6(8) = 3.6±0.8），**语义未定义为 SD/SE**')
    print('  ⚠ 独立实验批次 = 1；9 个条件是同一设计内的处理，不是 9 次独立实验')
    print()

    # 表：每个 pair × 每个条件
    for pair in PAIRS:
        print(f'=== {pair} ===')
        print(f'{"modifier":16s} {"vol%":>5s} {"SF":>8s} {"±":>7s} {"相对基线":>9s} {"区间":>18s}')
        base = None
        for mod, vol in MODIFIERS:
            k = (mod, vol)
            if k not in data or pair not in data[k]:
                continue
            v, pm = data[k][pair]
            if base is None:
                base = v
            lo = v - pm if pm != '' else None
            hi = v + pm if pm != '' else None
            rng = f'[{lo:.2f}, {hi:.2f}]' if lo is not None else '—'
            rel = f'{v/base:.2f}×' if base else '—'
            print(f'{mod:16s} {vol:5.1f} {v:8.2f} {pm if pm!="" else "—":>7} {rel:>9s} {rng:>18s}')
        print()

    # ---- 关键检验：改性剂是否改变选择性
    print('=== 关键检验：改性剂是否改变选择性 ===')
    for pair in PAIRS:
        vals = []
        for mod, vol in MODIFIERS:
            k = (mod, vol)
            if k in data and pair in data[k]:
                vals.append((f'{mod} {vol:.0f}%', *data[k][pair]))
        if len(vals) < 2:
            continue
        base_v, base_pm = vals[0][1], vals[0][2]
        base_lo, base_hi = base_v - base_pm, base_v + base_pm
        beyond = []
        for name, v, pm in vals[1:]:
            lo, hi = v - pm, v + pm
            if hi < base_lo or lo > base_hi:
                beyond.append((name, v, pm, lo, hi))
        print(f'  {pair:8s} 基线 {base_v:6.2f}±{base_pm:5}  '
              f'9 条件中 {len(beyond)} 个区间不重叠')
        for name, v, pm, lo, hi in beyond:
            print(f'      {name:18s} {v:6.2f}±{pm:<5} [{lo:.2f},{hi:.2f}] '
                  f'{"低于" if v<base_v else "高于"}基线')

    # ---- 写 CSV
    p = os.path.join(OUT, 'PC02B_TODGA_MODIFIER_SERIES.csv')
    with io.open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['metal_pair', 'modifier', 'modifier_vol_pct', 'SF',
                    'SF_uncertainty', 'SF_lower', 'SF_upper',
                    'relative_to_none', 'uncertainty_semantics'])
        for pair in PAIRS:
            base = None
            for mod, vol in MODIFIERS:
                k = (mod, vol)
                if k not in data or pair not in data[k]:
                    continue
                v, pm = data[k][pair]
                if base is None:
                    base = v
                lo = round(v - pm, 4) if pm != '' else ''
                hi = round(v + pm, 4) if pm != '' else ''
                w.writerow([pair, mod, vol, v, pm, lo, hi,
                            round(v / base, 4) if base else '',
                            'parentheses last-digit; SD/SE not stated'])

    print(f'\n已写: {p}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
