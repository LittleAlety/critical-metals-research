# -*- coding: utf-8 -*-
"""
u37_deliverables.py — 生成 P0/P2 登记类交付物
=====================================================================================
CALIBER_CARD
  C  Context      : 生成 U37_SOURCE_REGISTER.csv、U37_EXPERIMENTAL_CONDITIONS.csv、
                    U37_DATA_PROVENANCE.json（含 SHA256），并把分析脚本复制到
                    outputs/u37/ 下的规定文件名。
  A  Assumption   : 条件块来自 Stamberga2020 图注与 Table 1 表头。
  L. Limitation   : 条件字段中「接触时间/重复数/误差定义」部分为论文未明示者标 UNKNOWN。
  I  Input        : 本地 PDF + 已生成矩阵
  B  Bounds       : outputs/u37/
  E  Expectation  : 三个登记文件 + 脚本副本。
  R  Reproduce    : python scripts/u37/u37_deliverables.py
"""
import csv
import hashlib
import io
import json
import os
import shutil

OUT = os.path.join('outputs', 'u37')
RAWL = os.path.join('research', 'raw_literature', 'u37')


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def main():
    os.makedirs(OUT, exist_ok=True)

    # ---------- 1. SOURCE_REGISTER ----------
    srcs = [
        dict(source_id='S1', doi='10.1021/acs.inorgchem.0c02861',
             authors='Stamberga, D.; Healy, M.R.; Bryantsev, V.S.; et al.',
             year='2020', journal='Inorganic Chemistry',
             title='Structure Activity Relationship Approach toward the Improved '
                   'Separation of Rare-Earth Elements Using Diglycolamides',
             role='PRIMARY independent matrix (Fig.4 + Table 1)',
             data_type='IMAGE_DIGITIZED (Fig.4) + PRINTED_TABLE (Table 1)',
             local_file='../scihub/stamberga2020_sar.pdf',
             sha256=sha256('../scihub/stamberga2020_sar.pdf'),
             n_ligands=15, n_lanthanides=14,
             independ_of_mowafy='YES (different lab ORNL, 3 M HCl, Isopar L+Exxal13)'),
        dict(source_id='S0', doi='10.1016/j.seppur.2014.03.005',
             authors='Mowafy, E.A.; Mohamed, D.', year='2014',
             journal='Separation and Purification Technology',
             title='Extraction behavior of trivalent lanthanides from nitric acid '
                   'medium by selected structurally related diglycolamides',
             role='PRIOR matrix (already in repo; NOT usable as independent validation)',
             data_type='PRINTED_TABLE (repo transcription)',
             local_file='PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv',
             sha256=sha256('PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv'),
             n_ligands=10, n_lanthanides=8,
             independ_of_mowafy='N/A (is Mowafy)'),
    ]
    p = os.path.join(OUT, 'U37_SOURCE_REGISTER.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(srcs[0].keys()))
        w.writeheader(); w.writerows(srcs)
    print("-> %s" % p)

    # ---------- 2. EXPERIMENTAL_CONDITIONS ----------
    cond = [
        dict(source_id='S1', condition_block='Fig4/Table1',
             acid='HCl', acid_M=3.0, ligand_M=0.1,
             diluent='Isopar L + 30 vol% Exxal 13',
             temperature_C=25, contact_min=60, O_A_ratio='UNKNOWN(reported 1:1 in text?)',
             metal_initial_mM=0.5, replicates='UNKNOWN(±1σ reported in Table1)',
             error_definition='1σ (Table 1 printed)', pH='UNKNOWN',
             match_status='NOT_MATCHED(diff acid/diluent vs S0)'),
        dict(source_id='S0', condition_block='Table1',
             acid='HNO3', acid_M=1.5, ligand_M=0.1,
             diluent='toluene', temperature_C='25 ± 0.5', contact_min=15,
             O_A_ratio='1:1', metal_initial_mM=5,
             replicates='UNKNOWN', error_definition='UNKNOWN',
             pH='UNKNOWN', match_status='NOT_MATCHED'),
    ]
    p = os.path.join(OUT, 'U37_EXPERIMENTAL_CONDITIONS.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(cond[0].keys()))
        w.writeheader(); w.writerows(cond)
    print("-> %s" % p)

    # ---------- 3. DATA_PROVENANCE ----------
    prov = {
        'plan': 'U3.7',
        'generated': '2026-12-09',
        'primary_matrix_source': {
            'doi': '10.1021/acs.inorgchem.0c02861',
            'figure': 'Figure 4 (p.4), panels a-h',
            'table': 'Table 1 (p.6)',
            'data_type': 'IMAGE_DIGITIZED from Figure 4; Table 1 values transcribed '
                         'from the printed page image (not OCR) as cross-check',
            'figure_sha256_png': sha256(os.path.join(
                'research', 'validation', 'u37', 'stamberga_fig4.png')),
            'table_page_sha256_png': sha256(os.path.join(
                'research', 'validation', 'u37', 'stamberga_table1.png')),
            'figure2_sha256_png': sha256(os.path.join(
                'research', 'validation', 'u37', 'fig2_struct.png')),
        },
        'digitization': {
            'method': 'pixel-level RGB colour classification per panel; x columns from '
                      'bottom element labels; y from left-axis tick fit',
            'panels': 'a-h',
            'validation_vs_table1': {
                'n_pairs_panel_a': 15,
                'median_abs_delta_logD': 0.011,
                'note': '14/15 agree within 0.044; the single outlier is ligand3-Nd '
                        'where the PRINTER table value D_Nd=482 is internally '
                        'inconsistent with SF_Nd/Pr=2.8 (482/17.5=27.5); Figure 4 and '
                        'the SF both imply D_Nd~48, matching the digitized value.'},
            'cross_panel_consistency_ligand1': {
                'n_elements': 14, 'median_range_logD': 0.054,
                'max_range_logD': 0.179},
        },
        'outputs': {
            'distribution_matrix': 'outputs/u37/U37_DISTRIBUTION_MATRIX.csv',
            'double_difference': 'outputs/u37/U37_DOUBLE_DIFFERENCE.csv',
            'stats': 'outputs/u37/U37_STATS.json',
        },
        'excluded_or_missing': {
            'ligand_9': 'partial coverage (7/14 elements) — colour overlap, NOT_RECOVERED fully',
            'ligand_12': 'partial coverage (5/14) — light-cyan faint markers',
            'Pm': 'no data (no stable isotope)',
            'censored_points': 'Eu(lig3), Dy&Er-Lu(lig9) are right-censored '
                               '(below detection after complete extraction) — NOT '
                               'assigned numeric values',
        },
    }
    p = os.path.join(OUT, 'U37_DATA_PROVENANCE.json')
    io.open(p, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(prov, ensure_ascii=False, indent=2) + '\n')
    print("-> %s" % p)

    # ---------- 4. 复制脚本到规定文件名 ----------
    copies = [
        ('scripts/u37/u37_build_matrix.py', 'U37_MATRIX_RECONSTRUCTION.py'),
        ('scripts/u37/u37_stats.py', 'U37_DOUBLE_DIFFERENCE.py'),
        ('scripts/u37/u37_stats.py', 'U37_LOW_RANK_VALIDATION.py'),
    ]
    for s, d in copies:
        shutil.copyfile(s, os.path.join(OUT, d))
        print("-> %s (copy of %s)" % (os.path.join(OUT, d), s))
    # 数字化脚本一起带上（可复现关键）
    for s in ['u37_digitize_all.py', 'u37_digitize_panelA.py',
              'u37_validate_digitization.py', 'u37_ligand_audit.py',
              'u37_cross_ligandpair.py']:
        shutil.copyfile(os.path.join('scripts', 'u37', s),
                        os.path.join(OUT, s))
    print("-> 另复制数字化/校验/结构脚本 5 个")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())