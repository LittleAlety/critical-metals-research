# -*- coding: utf-8 -*-
"""PLAN C 归一化数据构建：ligand_identity / extraction_measurements /
experimental_conditions / speciation / structure_descriptors。

CALIBER_CARD（zip 7 字段）
1. 量: 配体身份、单金属分配比 D 与 logD、实验条件、络合物种、结构描述符
2. 比较方向: 无（长表，D 为线性分配比）
3. 符号约定: D = [M]_org/[M]_aq；logD = log10(D)
4. 统计: 不做统计，只做归一化；每个 D 带 provenance（source / 源文件 / 行号）
5. 来源: PLAN_C/raw/tables/ 下 7 个已验证表 + Liu2020 原文（PDF）
6. 独立 n: 独立单位 = (原始实验批次)；Liu2022 的 LI 列是 Liu2020 的转录，**非独立**
7. 阈值: 无

可复现: python scripts/pc_build_normalized.py
"""
import csv
import io
import math
import os

from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors, rdMolDescriptors

RDLogger.DisableLog('rdApp.*')

REPO = r'F:/偷偷做点东西/Critical-Metals-Research-v0.2'
RAW = os.path.join(REPO, 'PLAN_C', 'raw', 'tables')
OUT = os.path.join(REPO, 'PLAN_C', 'normalized')

S_AMIDE = Chem.MolFromSmarts('[NX3][CX3](=[OX1])')
S_ETHER = Chem.MolFromSmarts('[OD2]([#6])[#6]')
S_ESTER = Chem.MolFromSmarts('[CX3](=O)[OX2H0][#6]')
S_ANH = Chem.MolFromSmarts('[CX3](=O)[OX2][CX3](=O)')

LANTHANIDES = ['La', 'Ce', 'Pr', 'Nd', 'Pm', 'Sm', 'Eu', 'Gd', 'Tb',
               'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu']

# ---------------------------------------------------------------- 配体身份
# provenance 说明：
#   source_structure  = 原文结构图/表头 R,R' 直接核过
#   inferred_from_RR  = 从原文 Table 1 的 R/R' + DGA 骨架定义构造
#   inferred_from_name= 仅从名称推断（风险最高）
LIGANDS = [
    # key, name_printed, formula, smiles, n_ether, prov, note
    ('DMDODGA', 'DMDODGA', 'C22H44N2O3',
     'CN(CCCCCCCC)C(=O)COCC(=O)N(C)CCCCCCCC', 1, 'inferred_from_RR',
     'Mowafy Table1 R=CH3,R0=C8H17（每N各1）；Liu2020/Liu2022 LI 同名同构'),
    ('TODGA', 'TODGA', 'C36H72N2O3',
     'CCCCCCCCN(CCCCCCCC)C(=O)COCC(=O)N(CCCCCCCC)CCCCCCCC', 1, 'inferred_from_RR',
     'Mowafy R=R0=C8H17；Chen2020 同名'),
    ('T2EHDGA', 'T2EHGGA', 'C36H72N2O3',
     'CC(CC)CCCCN(CC(CC)CCCC)C(=O)COCC(=O)N(CC(CC)CCCC)CC(CC)CCCC', 1, 'inferred_from_RR',
     'Mowafy 表印 T2EHGGA，正文 T2EHDGA；R=R0=C2H5C6H12（2-乙基己基）'),
    ('D2EHDODGA', 'D2EHDODGA', 'C36H72N2O3',
     'CCCCCCCCN(CC(CC)CCCC)C(=O)COCC(=O)N(CC(CC)CCCC)CCCCCCCC', 1, 'inferred_from_RR',
     'Mowafy R=C8H17, R0=C2H5C6H12'),
    ('TBDGA', 'TBDGA', 'C20H40N2O3',
     'CCCCN(CCCC)C(=O)COCC(=O)N(CCCC)CCCC', 1, 'inferred_from_RR',
     'Mowafy R=R0=C4H9'),
    ('TIBDGA', 'TIBDGA', 'C20H40N2O3',
     'CC(C)CN(CC(C)C)C(=O)COCC(=O)N(CC(C)C)CC(C)C', 1, 'inferred_from_RR',
     'Mowafy R=R0=CH3C3H6（异丁基）'),
    ('THDGA', 'THDGA', 'C28H56N2O3',
     'CCCCCCN(CCCCCC)C(=O)COCC(=O)N(CCCCCC)CCCCCC', 1, 'inferred_from_RR',
     'Mowafy R=R0=C6H13'),
    ('DIBDODGA', 'DIBDODGA', 'C28H56N2O3',
     'CCCCCCCCN(CC(C)C)C(=O)COCC(=O)N(CC(C)C)CCCCCCCC', 1, 'inferred_from_RR',
     'Mowafy R=C8H17, R0=CH3C3H6'),
    ('TDDGA', 'TDDGA', 'C52H104N2O3',
     'CCCCCCCCCCCCN(CCCCCCCCCCCC)C(=O)COCC(=O)N(CCCCCCCCCCCC)CCCCCCCCCCCC', 1, 'inferred_from_RR',
     'Mowafy R=R0=C12H25（**C12，非 C10**）'),
    ('DMDPhDGA', 'DMDPhDGA', 'C18H20N2O3',
     'CN(c1ccccc1)C(=O)COCC(=O)N(C)c1ccccc1', 1, 'inferred_from_RR',
     'Mowafy R=CH3, R0=Ph（苯基，非苄基）'),
    ('LI', 'LI (L1)', 'C22H44N2O3',
     'CN(CCCCCCCC)C(=O)COCC(=O)N(C)CCCCCCCC', 1, 'source_structure',
     'Liu2022 Fig1b 核过；= DMDODGA'),
    ('LII', 'LII (L11)', 'C22H44N2O3',
     'CN(C)C(=O)COCC(=O)N(CCCCCCCC)CCCCCCCC', 1, 'source_structure',
     'Liu2022 Fig1c 核过；一端双甲基、一端双辛基'),
]

# 同一化合物的等价名（用于跨文献对齐）
EQUIV = {
    'LI': 'DMDODGA',
    'LII': None,          # LII 无跨文献等价
    'DMDODGA': 'LI',
}


def desc_of(smi):
    m = Chem.MolFromSmiles(smi)
    if m is None:
        return None
    ether = 0
    if not (m.HasSubstructMatch(S_ESTER) or m.HasSubstructMatch(S_ANH)):
        ether = len(m.GetSubstructMatches(S_ETHER))
    return {
        'canonical_smiles': Chem.MolToSmiles(m),
        'formula_calc': rdMolDescriptors.CalcMolFormula(m),
        'n_ether': ether,
        'n_amide': len(m.GetSubstructMatches(S_AMIDE)),
        'MolWt': round(Descriptors.MolWt(m), 3),
        'TPSA': round(Descriptors.TPSA(m), 2),
        'MolLogP': round(Descriptors.MolLogP(m), 4),
        'NumRotatableBonds': Descriptors.NumRotatableBonds(m),
        'BertzCT': round(Descriptors.BertzCT(m), 4),
        'BalabanJ': round(Descriptors.BalabanJ(m), 4),
        'Kappa2': round(Descriptors.Kappa2(m), 4),
        'Chi0v': round(Descriptors.Chi0v(m), 4),
        'FractionCSP3': round(Descriptors.FractionCSP3(m), 4),
        'RingCount': Descriptors.RingCount(m),
    }


def main():
    os.makedirs(OUT, exist_ok=True)

    # ---- 1. ligand_identity + structure_descriptors
    ident_rows, desc_rows = [], []
    for key, printed, formula, smi, ne, prov, note in LIGANDS:
        d = desc_of(smi)
        assert d, key
        assert d['formula_calc'] == formula, f'{key}: {d["formula_calc"]} != {formula}'
        assert d['n_ether'] == ne, f'{key}: nEther {d["n_ether"]} != {ne}'
        ident_rows.append({
            'ligand_key': key, 'name_as_printed': printed,
            'formula': formula, 'n_ether': ne,
            'equivalent_to': EQUIV.get(key) or '',
            'structure_provenance': prov, 'note': note,
            'smiles_input': smi,
        })
        desc_rows.append({'ligand_key': key, **d})

    with io.open(f'{OUT}/ligand_identity.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(ident_rows[0].keys()))
        w.writeheader()
        w.writerows(ident_rows)
    with io.open(f'{OUT}/structure_descriptors.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(desc_rows[0].keys()))
        w.writeheader()
        w.writerows(desc_rows)
    print(f'ligand_identity: {len(ident_rows)} 行')
    print(f'structure_descriptors: {len(desc_rows)} 行')

    # ---- 2. experimental_conditions（每 source × ligand 一行）
    cond_rows = []
    # Liu 2020（ref.16）—— 原文 p.410 + 图注
    cond_rows.append({
        'condition_id': 'C_Liu2020', 'source': 'Liu2020_JRNC_325_409',
        'source_file': 's10967-020-07242-1.pdf (外部，未入 raw/tables)',
        'ligand_key': 'DMDODGA',
        'acid': 'HNO3', 'acid_M': 3.0,
        'ligand_M': 0.024, 'diluent': '40/60 (V/V)% 1-octanol/kerosene',
        'O_A': '1:1', 'temp_C': 25, 'contact_min': 120,
        'feed_mM': 3.0, 'replicates': 3,
        'replicate_note': '3 extraction experiments × 2 aliquots = 6 samples averaged; SD/SE not reported',
        'page': 'p.410 Experimental + Fig 2/3/4 captions',
    })
    # Liu 2022（LII）
    cond_rows.append({
        'condition_id': 'C_Liu2022', 'source': 'Liu2022_RSCAdv_12_790',
        'source_file': 'raw/tables/liu2022_table1_D_condition_aware.csv',
        'ligand_key': 'LII',
        'acid': 'HNO3', 'acid_M': 3.0,
        'ligand_M': 0.024, 'diluent': '40/60 (v/v)% n-octanol/kerosene',
        'O_A': '1:1', 'temp_C': '', 'contact_min': 30,
        'feed_mM': 3.0, 'replicates': '',
        'replicate_note': 'Table1 未报重复；± 语义未定义',
        'page': 'p.791-792 Table1 + Experimental',
    })
    # Mowafy 2014（10 配体共用条件）
    cond_rows.append({
        'condition_id': 'C_Mowafy2014', 'source': 'Mowafy2014_SPT_128_18',
        'source_file': 'raw/tables/mowafy2014_table1_D_transcribed.csv',
        'ligand_key': 'ALL_MOWAFY_10',
        'acid': 'HNO3', 'acid_M': 1.5,
        'ligand_M': 0.1, 'diluent': 'toluene',
        'O_A': '1:1', 'temp_C': 25, 'contact_min': 15,
        'feed_mM': 5.0, 'replicates': '',
        'replicate_note': 'Table1 未报重复；无 ±',
        'page': 'printed p.19-20 Table1',
    })
    # Chen 2020
    cond_rows.append({
        'condition_id': 'C_Chen2020', 'source': 'Chen2020_ICA_513_119928',
        'source_file': 'raw/tables/chen2020_transcription_audit_44.csv',
        'ligand_key': 'TODGA',
        'acid': 'HNO3', 'acid_M': 3.0,
        'ligand_M': 0.10, 'diluent': '30/70 (v/v) n-octanol/kerosene',
        'O_A': '1:1', 'temp_C': 25, 'contact_min': 60,
        'feed_mM': '', 'replicates': 3,
        'replicate_note': '萃取实验与荧光滴定 triplicate；仅报 ± ，语义未定义。进料 1000 ppm 单金属',
        'page': 'p.5 Table1 caption',
    })
    with io.open(f'{OUT}/experimental_conditions.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(cond_rows[0].keys()))
        w.writeheader()
        w.writerows(cond_rows)
    print(f'experimental_conditions: {len(cond_rows)} 行')

    # ---- 3. extraction_measurements（长表）
    meas = []

    # Liu 2022 Table 1（LI 与 LII）
    liu = list(csv.DictReader(io.open(f'{RAW}/liu2022_table1_D_condition_aware.csv', encoding='utf-8-sig')))
    # 行号从 2 起（1 是表头）
    for i, r in enumerate(liu, start=2):
        lig = r['ligand'].strip()
        D = float(r['D'])
        pm = r.get('reported_plusminus', '').strip()
        # LI 是 Liu2020 的转录 ⇒ 归属 Liu2020
        src = 'Liu2020_JRNC_325_409' if lig == 'LI' else 'Liu2022_RSCAdv_12_790'
        key = 'DMDODGA' if lig == 'LI' else 'LII'
        meas.append({
            'measurement_id': f'M_LIU22_r{i}',
            'source': src,
            'source_file': 'raw/tables/liu2022_table1_D_condition_aware.csv',
            'source_row': i,
            'reported_ligand': lig,
            'ligand_key': key,
            'metal': r['metal'].strip(),
            'Z': r['Z'],
            'D_linear': D,
            'logD': round(math.log10(D), 6),
            'reported_pm': pm,
            'pm_defined_as': 'unknown (原文未声明 SD/SE)',
            'condition_id': 'C_Liu2020' if lig == 'LI' else 'C_Liu2022',
            'provenance_note': ('Liu2022 Table1 标注 "Literature 16 Previous study" ⇒ 实为 Liu2020 数据，非本文新测'
                                if lig == 'LI' else 'Liu2022 本文新测'),
        })

    # Mowafy 2014
    mow = list(csv.DictReader(io.open(f'{RAW}/mowafy2014_table1_D_transcribed.csv', encoding='utf-8-sig')))
    NAME2KEY = {
        'TBDGA': 'TBDGA', 'THDGA': 'THDGA', 'TODGA': 'TODGA', 'TDDGA': 'TDDGA',
        'TIBDGA': 'TIBDGA', 'T2EHGGA': 'T2EHDGA', 'DMDPhDGA': 'DMDPhDGA',
        'DMDODGA': 'DMDODGA', 'DIBDODGA': 'DIBDODGA', 'D2EHDODGA': 'D2EHDODGA',
    }
    for i, r in enumerate(mow, start=2):
        lig = r['ligand_as_printed'].strip()
        try:
            D = float(r['D'])
        except (ValueError, TypeError):
            continue
        if D <= 0:
            continue
        meas.append({
            'measurement_id': f'M_MOW14_r{i}',
            'source': 'Mowafy2014_SPT_128_18',
            'source_file': 'raw/tables/mowafy2014_table1_D_transcribed.csv',
            'source_row': i,
            'reported_ligand': lig,
            'ligand_key': NAME2KEY.get(lig, lig),
            'metal': r['metal'].strip(),
            'Z': {'La': 57, 'Nd': 60, 'Sm': 62, 'Eu': 63, 'Gd': 64, 'Dy': 66, 'Er': 68, 'Lu': 71}.get(r['metal'].strip(), ''),
            'D_linear': D,
            'logD': round(math.log10(D), 6),
            'reported_pm': '',
            'pm_defined_as': 'not reported',
            'condition_id': 'C_Mowafy2014',
            'provenance_note': 'Table1 印名保留；T2EHGGA→T2EHDGA 为同一化合物',
        })

    with io.open(f'{OUT}/extraction_measurements.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(meas[0].keys()))
        w.writeheader()
        w.writerows(meas)
    print(f'extraction_measurements: {len(meas)} 行')

    # ---- 4. speciation（来自 Liu2020 Table1 + Table2 + Liu2022 DFT）
    spec = []
    STOICH = {
        'La': (2.03, '1:2'), 'Ce': (2.16, '1:2'), 'Pr': (2.11, '1:2'),
        'Nd': (3.09, '1:3'), 'Sm': (3.03, '1:3'), 'Eu': (2.85, '1:3'),
        'Gd': (2.94, '1:3'), 'Tb': (2.86, '1:3'), 'Dy': (2.95, '1:3'),
        'Ho': (3.06, '1:3'), 'Er': (2.91, '1:3'), 'Tm': (3.04, '1:3'),
        'Yb': (2.97, '1:3'), 'Lu': (3.04, '1:3'),
    }
    LOGK = {
        'La': 1.95, 'Ce': 2.35, 'Pr': 2.50, 'Nd': 4.40, 'Sm': 4.87, 'Eu': 4.86,
        'Gd': 4.96, 'Tb': 5.04, 'Dy': 5.32, 'Ho': 5.37, 'Er': 5.36, 'Tm': 5.61,
        'Yb': 5.70, 'Lu': 5.72,
    }
    # Table 2 的 ΔH/ΔS（原始印刷），ΔG 用正确公式重算
    THERMO = {
        'La': (-13.53, -10.91), 'Ce': (-15.68, -17.10), 'Pr': (-18.39, -18.42),
        'Nd': (-27.47, -34.08), 'Sm': (-41.97, -45.38), 'Eu': (-43.93, -46.43),
        'Gd': (-43.15, -47.03), 'Tb': (-47.10, -46.61), 'Dy': (-48.37, -48.23),
        'Ho': (-49.55, -47.66), 'Er': (-56.13, -66.67), 'Tm': (-55.52, -62.03),
        'Yb': (-56.42, -66.43), 'Lu': (-57.64, -68.68),
    }
    T = 298.0
    for m in LANTHANIDES:
        if m not in STOICH:
            continue
        n, species = STOICH[m]
        dh, ds = THERMO[m]
        dg_correct = dh - T * ds / 1000.0
        spec.append({
            'metal': m,
            'ligand_key': 'DMDODGA',
            'source': 'Liu2020_JRNC_325_409',
            'stoich_n': n,
            'species': species,
            'logK_298': LOGK[m],
            'dH_kJ_mol': dh,
            'dS_J_mol_K': ds,
            'dG_recalc_kJ_mol': round(dg_correct, 3),
            'dG_as_printed_kJ_mol': round(dh + T * ds / 1000.0, 3),
            'dG_note': 'OBSERVED: 原文印刷的 ΔG = ΔH + T·ΔS（符号错），此处另列重算值',
            'evidence_type': 'slope_analysis + Pitzer model',
        })
    with io.open(f'{OUT}/speciation.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(spec[0].keys()))
        w.writeheader()
        w.writerows(spec)
    print(f'speciation: {len(spec)} 行')

    return 0


if __name__ == '__main__':
    raise SystemExit(main())
