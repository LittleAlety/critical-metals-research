# -*- coding: utf-8 -*-
"""
u386_condition_ledger.py — U386-B：实验条件与可比性数据库
=====================================================================================
CALIBER_CARD
  C  Context      : U386-B 要求建立统一条件台账，含 20+ 字段与四级可比性
                    (C0 完全匹配 / C1 小幅可解释差异 / C2 显著差异 / C3 不可定量比较)。
                    ★ 数据来源严格限定为**已有可追溯记录**：
                      · Stamberga2020：U37 数字化矩阵 + 图注条件
                      · Mowafy2014：仓库既有转录 CSV（字段本身含条件列）
                      · 其他本地文献：只登记**可从文本层确认**的条件，缺失填 UNKNOWN
                    ★ 绝不填造数值。无法确认的字段一律 `UNKNOWN`。
  A  Assumption   : 各来源表头/图注所述条件即为该条件块的代表条件。
  L. Limitation   : ①单一条件块来源无法给出内部条件变化；②部分字段论文未报。
  I  Input        : outputs/u37/U37_DISTRIBUTION_MATRIX_WIDE.csv
                    PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv
                    research/processed_literature/u37/*.fulltext.txt
  B  Bounds       : 写 outputs/u386/
  E  Expectation  : U386_CONDITION_LEDGER.csv，每行一个 (source, ligand, metal) 观测组，
                    含可比性等级与 provenance。
  R  Reproduce    : python scripts/u386/u386_condition_ledger.py
"""
import csv
import hashlib
import io
import json
import os

OUT = os.path.join('outputs', 'u386')
WIDE = os.path.join('outputs', 'u37', 'U37_DISTRIBUTION_MATRIX_WIDE.csv')
MOW = os.path.join('PLAN_C', 'raw', 'tables',
                   'mowafy2014_table1_D_transcribed.csv')

FIELDS = ['doi', 'source_id', 'ligand_id', 'metal', 'acid_identity',
          'acid_M', 'anion', 'anion_M', 'diluent', 'modifier',
          'ligand_M', 'metal_loading', 'phase_ratio', 'temperature_C',
          'contact_min', 'equilibrium_min', 'acid_loading', 'water_loading',
          'detection_limit', 'censoring', 'provenance', 'uncertainty',
          'comparability_class', 'comparable_to', 'notes']

# 来源条件块（依据图注/表头/正文文本层）
SRC_COND = {
    'S1_stamberga2020': dict(
        doi='10.1021/acs.inorgchem.0c02861',
        acid_identity='HCl', acid_M='3.0', anion='Cl-', anion_M='3.0',
        diluent='Isopar L', modifier='30 vol% Exxal 13',
        ligand_M='0.1', metal_loading='0.5 mM each Ln',
        phase_ratio='UNKNOWN', temperature_C='25', contact_min='60',
        equilibrium_min='UNKNOWN', acid_loading='UNKNOWN',
        water_loading='UNKNOWN',
        detection_limit='ICP-OES LOD (value not stated); Eu@lig3 and '
                        'Dy,Er-Lu@lig9 below LOD',
        uncertainty='Table 1 prints +-1 sigma; Figure 4 points carry error bars',
        provenance='U37 Fig.4 digitization + Table1 cross-check; U3.7 commit 79055e8'),
    'S0_mowafy2014': dict(
        doi='10.1016/j.seppur.2014.03.005',
        acid_identity='HNO3', acid_M='1.5', anion='NO3-', anion_M='1.5',
        diluent='toluene', modifier='none reported',
        ligand_M='0.1', metal_loading='5 mM',
        phase_ratio='1:1', temperature_C='25 +- 0.5', contact_min='15',
        equilibrium_min='UNKNOWN', acid_loading='UNKNOWN',
        water_loading='UNKNOWN', detection_limit='UNKNOWN',
        uncertainty='UNKNOWN',
        provenance='repo transcription PLAN_C/raw/tables/'
                   'mowafy2014_table1_D_transcribed.csv'),
}

# 可比性判定规则（显式、可审计）
def comparability(a, b):
    """返回 (class, 理由)"""
    diffs = []
    if a['acid_identity'] != b['acid_identity']:
        diffs.append('acid identity %s vs %s' % (a['acid_identity'],
                                                 b['acid_identity']))
    if abs(float(a['acid_M']) - float(b['acid_M'])) > 0.01:
        diffs.append('acid conc %s vs %s M' % (a['acid_M'], b['acid_M']))
    if a['diluent'] != b['diluent']:
        diffs.append('diluent %s vs %s' % (a['diluent'], b['diluent']))
    if a['modifier'] != b['modifier']:
        diffs.append('modifier %s vs %s' % (a['modifier'], b['modifier']))
    if abs(float(a['ligand_M']) - float(b['ligand_M'])) > 1e-6:
        diffs.append('ligand conc %s vs %s' % (a['ligand_M'], b['ligand_M']))
    if a['temperature_C'].split()[0] != b['temperature_C'].split()[0]:
        diffs.append('T %s vs %s' % (a['temperature_C'], b['temperature_C']))
    n = len(diffs)
    if n == 0:
        return 'C0', 'no difference in tracked fields'
    # 关键：酸体系 + 稀释剂同时不同 ⇒ C3（不可定量比较）
    if a['acid_identity'] != b['acid_identity'] and a['diluent'] != b['diluent']:
        return 'C3', ('acid identity AND diluent both differ -> cannot make a '
                      'quantitative thermodynamic comparison: ' + '; '.join(diffs))
    if n == 1:
        return 'C1', '; '.join(diffs)
    return 'C2', '; '.join(diffs)


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = []

    # ---------- S1 Stamberga ----------
    wrows = list(csv.DictReader(io.open(WIDE, encoding='utf-8')))
    ligcols = [c for c in wrows[0] if c != 'element']
    C1 = SRC_COND['S1_stamberga2020']
    C0 = SRC_COND['S0_mowafy2014']
    cls, why = comparability(C1, C0)

    for r in wrows:
        for c in ligcols:
            v = r.get(c, '').strip()
            if v == '':
                continue
            lig = c.replace('DGA_', '')
            # 删失标记（U37 记录）
            cens = ''
            if lig == '3' and r['element'] == 'Eu':
                cens = 'RIGHT_CENSORED'
            if lig == '9' and r['element'] in ('Dy', 'Er', 'Tm', 'Yb', 'Lu'):
                cens = 'RIGHT_CENSORED'
            if cens:
                continue          # 删失点单独登记（下方）
            rows.append(dict(
                doi=C1['doi'], source_id='S1_stamberga2020',
                ligand_id='DGA_' + lig, metal=r['element'],
                acid_identity=C1['acid_identity'], acid_M=C1['acid_M'],
                anion=C1['anion'], anion_M=C1['anion_M'],
                diluent=C1['diluent'], modifier=C1['modifier'],
                ligand_M=C1['ligand_M'], metal_loading=C1['metal_loading'],
                phase_ratio=C1['phase_ratio'],
                temperature_C=C1['temperature_C'],
                contact_min=C1['contact_min'],
                equilibrium_min=C1['equilibrium_min'],
                acid_loading=C1['acid_loading'],
                water_loading=C1['water_loading'],
                detection_limit=C1['detection_limit'],
                censoring='NONE', provenance=C1['provenance'],
                uncertainty=C1['uncertainty'],
                comparability_class=cls, comparable_to='S0_mowafy2014',
                notes='logD=%s (Image_Digitized)' % v))

    # 删失点：保留为独立行（不给值）
    for lig, el in [('3', 'Eu')] + [('9', x) for x in
                                    ('Dy', 'Er', 'Tm', 'Yb', 'Lu')]:
        rows.append(dict(
            doi=C1['doi'], source_id='S1_stamberga2020',
            ligand_id='DGA_' + lig, metal=el,
            acid_identity=C1['acid_identity'], acid_M=C1['acid_M'],
            anion=C1['anion'], anion_M=C1['anion_M'],
            diluent=C1['diluent'], modifier=C1['modifier'],
            ligand_M=C1['ligand_M'], metal_loading=C1['metal_loading'],
            phase_ratio=C1['phase_ratio'], temperature_C=C1['temperature_C'],
            contact_min=C1['contact_min'],
            equilibrium_min=C1['equilibrium_min'],
            acid_loading=C1['acid_loading'],
            water_loading=C1['water_loading'],
            detection_limit=C1['detection_limit'],
            censoring='RIGHT_CENSORED',
            provenance=C1['provenance'], uncertainty=C1['uncertainty'],
            comparability_class=cls, comparable_to='S0_mowafy2014',
            notes='below ICP-OES LOD after complete extraction; '
                  'NO numeric value assigned (logD is a lower bound only)'))

    # ---------- S0 Mowafy ----------
    for r in csv.DictReader(io.open(MOW, encoding='utf-8-sig')):
        try:
            D = float(r['D'])
        except (ValueError, TypeError):
            continue
        rows.append(dict(
            doi=C0['doi'], source_id='S0_mowafy2014',
            ligand_id=r['normalized_ligand'], metal=r['metal'],
            acid_identity=C0['acid_identity'], acid_M=C0['acid_M'],
            anion=C0['anion'], anion_M=C0['anion_M'],
            diluent=C0['diluent'], modifier=C0['modifier'],
            ligand_M=C0['ligand_M'], metal_loading=C0['metal_loading'],
            phase_ratio=C0['phase_ratio'], temperature_C=C0['temperature_C'],
            contact_min=C0['contact_min'],
            equilibrium_min=C0['equilibrium_min'],
            acid_loading=C0['acid_loading'],
            water_loading=C0['water_loading'],
            detection_limit=C0['detection_limit'],
            censoring='NONE', provenance=C0['provenance'],
            uncertainty=C0['uncertainty'],
            comparability_class=cls, comparable_to='S1_stamberga2020',
            notes='D=%s (repo transcription)' % r['D']))

    p = os.path.join(OUT, 'U386_CONDITION_LEDGER.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader(); w.writerows(rows)
    print("-> %s (%d 行)" % (p, len(rows)))

    # ---------- 摘要 ----------
    from collections import Counter
    print("\n" + "=" * 88)
    print("★ U386-B 条件台账摘要")
    print("=" * 88)
    print("  来源行数: %s" % dict(Counter(r['source_id'] for r in rows)))
    print("  可比性等级: %s" % dict(Counter(r['comparability_class'] for r in rows)))
    print("  删失行: %d" % sum(1 for r in rows if r['censoring'] != 'NONE'))
    print()
    print("  **两来源可比性判定: %s**" % cls)
    print("  理由: %s" % why)
    print("""
  **★ 关键结论**：S1(3 M HCl / Isopar L+Exxal13) 与 S0(1.5 M HNO3 / 甲苯)
  **酸体系与稀释剂同时不同** ⇒ **C3：不可做定量热力学比较**。
  ⇒ 交叉来源的双差对比只能作为「异质性存在」的证据，
    **不能作为「酸效应」「稀释剂效应」的因果归因**（U385 已指出，本轮以台账固化）。

  **★ 未填造字段**：phase_ratio/acid_loading/water_loading/equilibrium_min
  在原文未明示者一律 `UNKNOWN`，未以合理猜测填充。
""")

    # 字段完整度统计
    print("  字段未知率:")
    for f in FIELDS:
        unk = sum(1 for r in rows if str(r[f]).strip().upper().startswith('UNKNOWN'))
        if unk:
            print("    %-18s %5d / %d  (%.0f%%)"
                  % (f, unk, len(rows), 100 * unk / len(rows)))

    j = dict(inputs={os.path.basename(WIDE): sha(WIDE),
                     os.path.basename(MOW): sha(MOW)},
             n_rows=len(rows),
             comparability=cls, reason=why,
             sources=SRC_COND)
    io.open(os.path.join(OUT, 'U386_CONDITION_LEDGER.json'), 'w',
            encoding='utf-8', newline='\n').write(
        json.dumps(j, ensure_ascii=False, indent=2) + '\n')
    print("\n-> %s" % os.path.join(OUT, 'U386_CONDITION_LEDGER.json'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())