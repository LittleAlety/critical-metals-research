# -*- coding: utf-8 -*-
"""PC06：结构描述符与计算模型可用性审计。

CALIBER_CARD（zip 7 字段）
1. 量: 配体结构完整性、描述符区分力、计算-实验对应性
2. 比较方向: LI vs LII 的描述符差异（作为「模型能否区分」的硬测试）
3. 符号约定: 描述符为无符号量
4. 统计:
   - **不做模型训练**（PLAN C 明确暂不训练）
   - 只做「可用性审计」：哪些能用于跨配体预测、哪些不能
   - LI/LII 作为**特殊测试对**：任何描述符集必须能区分它们
5. 来源: PLAN_C/normalized/ligand_identity.csv、structure_descriptors.csv
6. 独立 n: 12 个配体条目（但只有 11 个不同分子，LI=DMDODGA）
7. 阈值: 描述符在 LI/LII 上「相同」= 无法区分

可复现: python scripts/pc06_structure_audit.py
"""
import csv
import io
import os
from collections import defaultdict

REPO = r'F:/偷偷做点东西/Critical-Metals-Research-v0.2'
NORM = os.path.join(REPO, 'PLAN_C', 'normalized')
OUT = os.path.join(REPO, 'PLAN_C', 'analysis', 'PC06')

DESCRIPTORS = ['MolWt', 'TPSA', 'MolLogP', 'NumRotatableBonds', 'BertzCT',
               'BalabanJ', 'Kappa2', 'Chi0v', 'FractionCSP3', 'RingCount',
               'n_ether', 'n_amide']


def main():
    os.makedirs(OUT, exist_ok=True)

    ident = list(csv.DictReader(io.open(f'{NORM}/ligand_identity.csv', encoding='utf-8-sig')))
    desc = {r['ligand_key']: r for r in
            csv.DictReader(io.open(f'{NORM}/structure_descriptors.csv', encoding='utf-8-sig'))}

    print('=== PC06 结构描述符与模型可用性审计 ===')
    print()

    # ---- 1. 结构完整性
    print('--- 1. 结构完整性 ---')
    prov = defaultdict(list)
    for r in ident:
        prov[r['structure_provenance']].append(r['ligand_key'])
    for k, v in prov.items():
        print(f'  {k:22s} {len(v)} 个: {v}')
    print()
    n_total = len(ident)
    n_source = len(prov.get('source_structure', []))
    print(f'  ⇒ 原文结构直接核过: {n_source}/{n_total}')
    print(f'  ⇒ 从 R/R\' 推断: {len(prov.get("inferred_from_RR", []))}/{n_total}')
    print(f'  ⇒ 仅从名称推断: {len(prov.get("inferred_from_name", []))}/{n_total}')

    # ---- 2. 唯一分子数（LI = DMDODGA）
    print('\n--- 2. 唯一分子数 ---')
    eq = {r['ligand_key']: r['equivalent_to'] for r in ident}
    # 并查集式归并：把指向同一 canonical 的合并
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for k in eq:
        find(k)
    for k, v in eq.items():
        if v:
            union(k, v)
    groups = defaultdict(list)
    for k in eq:
        groups[find(k)].append(k)
    n_unique = len(groups)
    print(f'  条目数: {len(ident)}')
    print(f'  唯一分子数: {n_unique}')
    for root, members in groups.items():
        if len(members) > 1:
            print(f'    等价组: {sorted(members)}')
    print(f'  ⇒ **实际不同分子 = {n_unique}，不是 {len(ident)}**')

    # ---- 3. LI/LII 硬测试
    print('\n--- 3. ★ LI/LII 硬测试：描述符能否区分？---')
    li, lii = desc['LI'], desc['LII']
    print(f'  {"descriptor":22s} {"LI":>12s} {"LII":>12s} {"相同?":>7s}')
    same, diff = [], []
    for d in DESCRIPTORS:
        a, b = li[d], lii[d]
        try:
            same_val = abs(float(a) - float(b)) < 1e-9
        except (TypeError, ValueError):
            same_val = (a == b)
        (same if same_val else diff).append(d)
        print(f'  {d:22s} {a:>12s} {b:>12s} {"**同**" if same_val else "异":>7s}')
    print(f'\n  ⇒ 相同: {len(same)}/{len(DESCRIPTORS)} → {same}')
    print(f'  ⇒ 不同: {len(diff)}/{len(DESCRIPTORS)} → {diff}')
    print(f'\n  ⇒ **只有 {len(diff)} 个描述符能区分 LI/LII**')
    print(f'  ⇒ 若用「相同」的 {len(same)} 个做特征，模型对 LI/LII 会给出**完全相同的预测**')
    print(f'  ⇒ 而它们的 Lu/La 实际差 9.47×')

    # ---- 4. 描述符在 12 个配体上的变异
    print('\n--- 4. 描述符在各配体上的变异（能否用于跨配体预测）---')
    print(f'  {"descriptor":22s} {"min":>10s} {"max":>10s} {"范围":>10s} {"唯一值数":>9s}')
    for d in DESCRIPTORS:
        vals = []
        for k in desc:
            try:
                vals.append(float(desc[k][d]))
            except (TypeError, ValueError):
                pass
        if not vals:
            continue
        uniq_n = len(set(vals))
        print(f'  {d:22s} {min(vals):10.3f} {max(vals):10.3f} {max(vals)-min(vals):10.3f} {uniq_n:9d}')
    print('\n  ⇒ 唯一值数 = 1 的描述符无信息量（如 n_ether 全为 1）')

    # ---- 5. 计算数据与实验标签的对应
    print('\n--- 5. 计算数据与实验标签的对应性 ---')
    dft = list(csv.DictReader(io.open(f'{NORM}/../raw/tables/liu2022_LIU22Q_values.csv', encoding='utf-8-sig')))
    dft_lig = sorted({r['ligand'] for r in dft})
    dft_met = sorted({r['metal'] for r in dft})
    print(f'  DFT 数据: 配体 {dft_lig}，金属 {dft_met}')
    print(f'  ⇒ DFT 只覆盖 2 个配体（LI/LII）、5 个金属')
    print(f'  ⇒ 而实验数据覆盖 11 个分子、8–14 个金属')
    print(f'  ⇒ **计算与实验的重叠只有 LI/LII × 5 金属**')
    print()
    meas = list(csv.DictReader(io.open(f'{NORM}/extraction_measurements.csv', encoding='utf-8-sig')))
    exp_lig = sorted({r['ligand_key'] for r in meas})
    # 归一化：LI 与 DMDODGA 是同一化合物，统一到 canonical 名
    canon = {'LI': 'DMDODGA'}
    exp_canon = sorted({canon.get(l, l) for l in exp_lig})
    dft_canon = sorted({canon.get(l, l) for l in dft_lig})
    print(f'  实验配体（原始名）: {exp_lig}')
    print(f'  实验配体（归一化）: {exp_canon}')
    print(f'  有 DFT 的配体（归一化）: {dft_canon}')
    overlap = [l for l in dft_canon if l in exp_canon]
    print(f'  重叠: {overlap}')
    print(f'  ⇒ **可用于「计算-实验对照」的配体: {len(overlap)} 个（{overlap}）**')
    print(f'  ⚠ 若不做名称归一化，会误判为只有 LII 重叠（LI 在实验数据里记作 DMDODGA）')

    # ---- 6. 适用域评估
    print('\n--- 6. 适用域（能不能跨配体预测）---')
    print('  训练集规模: 11 个不同分子')
    print('  独立来源: 3（Liu2020、Liu2022、Mowafy2014）')
    print('  独立实验批次: 3')
    print()
    print('  ⚠ 若做「配体留一」：每次留 1 个，训练 10 个')
    print('  ⚠ 但 11 个分子里 7 个来自同一张 Mowafy 表（同一次实验）')
    print('  ⇒ **有效的独立单元可能只有 3–4 个**')
    print('  ⇒ **不足以训练跨配体预测模型**')

    # ---- 写 CSV
    p = os.path.join(OUT, 'PC06_DESCRIPTOR_AUDIT.csv')
    with io.open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['descriptor', 'LI_value', 'LII_value', 'identical_for_LI_LII',
                    'min_across_ligands', 'max_across_ligands', 'n_unique_values',
                    'usable_for_model'])
        for d in DESCRIPTORS:
            a, b = li[d], lii[d]
            try:
                same_val = abs(float(a) - float(b)) < 1e-9
            except (TypeError, ValueError):
                same_val = (a == b)
            vals = []
            for k in desc:
                try:
                    vals.append(float(desc[k][d]))
                except (TypeError, ValueError):
                    pass
            uniq_n = len(set(vals)) if vals else 0
            usable = (not same_val) and uniq_n > 2
            w.writerow([d, a, b, same_val,
                        round(min(vals), 4) if vals else '',
                        round(max(vals), 4) if vals else '',
                        uniq_n, usable])

    p2 = os.path.join(OUT, 'PC06_MODEL_READINESS.md')
    with io.open(p2, 'w', encoding='utf-8') as f:
        f.write(f"""# PC06 模型就绪度评估

- 唯一分子数: {n_unique}
- 独立来源: 3
- 独立实验批次: 3
- 能区分 LI/LII 的描述符: {len(diff)}/{len(DESCRIPTORS)}
- 有 DFT 的配体: {len(dft_lig)}
- 计算-实验重叠配体: {len(overlap)}

## 判定

**不建议在本阶段训练跨配体预测模型。**

理由：
1. 11 个分子中 7 个来自同一张表（同一次实验）⇒ 有效独立单元仅 3–4
2. {len(same)}/{len(DESCRIPTORS)} 个常用描述符在 LI/LII 上完全相同，而两者选择性差 9.47×
3. DFT 只覆盖 2 个配体、5 个金属
4. 无误差估计（除 PM24 的括号末位）

## LI/LII 作为硬测试对

任何模型若对 LI 与 LII 给出相同预测，必然抓不到这个 9.47× 的真实差异。
**建议把 LI/LII 设为所有后续模型的必测项，且不看随机划分的 R²。**
""")

    print(f'\n已写:\n  {p}\n  {p2}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
