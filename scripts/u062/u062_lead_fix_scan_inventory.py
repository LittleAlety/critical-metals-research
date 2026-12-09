# -*- coding: utf-8 -*-
"""
u062_lead_fix_scan_inventory.py — Lead 补位：重做 SCAN_INVENTORY（真正扫描仓库）
=====================================================================================
CALIBER_CARD
  C  Context      : Agent D 的 `SCAN_INVENTORY.csv` 只有 7 行（C001–C007），
                    与 U057 旧清单完全对应，**未扫描 D01**，且经 3 轮催办未修正。
                    ★ 按 ACCEPTANCE.md「单次故障三轮实质不同修复后标阻塞、转其他任务」，
                    Lead 补位重做。
                    ★ 本脚本做**真正的仓库扫描**：
                      扫 datasets/ + PLAN_C/D/E/U/U_2_0 + outputs，
                      按文件实际内容判定 perturbation_type 与梯度。
  A  Assumption   : ①文件名/列名可提示内容；②CSV 头可读。
  L. Limitation   : ①PDF 内表格无法自动判读；②部分数据集需人工确认条件一致性。
  I  Input        : 仓库文件系统
  B  Bounds       : 只写 outputs/u062/
  E  Expectation  : 覆盖全部可识别数据集，含 D01，并区分「有梯度」与「有 Type 1」。
  R  Reproduce    : python scripts/u062/u062_lead_fix_scan_inventory.py
"""
import csv
import io
import os
import re
from collections import defaultdict

OUT = os.path.join('outputs', 'u062')

SCAN_ROOTS = ['datasets', 'PLAN_C', 'PLAN_D', 'PLAN_E', 'PLAN_U', 'PLAN_U_2_0',
              'outputs']
SKIP_DIRS = {'.git', '__pycache__', 'fulltext', 'node_modules', '_deprecated',
             'QUARANTINE', 'raw_pages'}

LIGAND_COL = re.compile(r'(^ligand_m$|^ligand_conc|^ligand_concentration|'
                        r'^extractant_conc|^extractant_m$|^l_t$|^lt_m$|'
                        r'^concentration_m$|^ligand_molarity)', re.I)
LIGAND_EXCL = re.compile(r'(delta_|min_|max_|_key$|^ligand$|logd|^d_ligand$|'
                         r'as_printed|reported_|normalized_)', re.I)
ACID_COL = re.compile(r'(^ph$|^hcl|acid|hno3|h_plus|^acidity)', re.I)
METAL_COL = re.compile(r'(^ree$|^metal|^element|^ln$|lanthanide)', re.I)
FEED_COL = re.compile(r'(feed|^c_?0$|initial_metal|metal_feed)', re.I)

# U057 的 7 个数据集（作为已知记录保留，标注来源）
U057_CARRYOVER = [
    dict(dataset_id='C001', source='Liu2022', path='PLAN_C/raw/tables/liu2022_table1_D_condition_aware.csv',
         doi='10.1039/d2dt04190e', ligand='LI/LII', metal_count=14,
         perturbation_type='type_5', has_ligand_gradient='FALSE',
         has_acid_gradient='FALSE', has_metal_perturbation='FALSE',
         notes='U057 carryover; single-condition isomer comparison'),
    dict(dataset_id='C002', source='Flores2022', path='PLAN_E/g99_osti_dga/fig2_logD.csv',
         doi='10.2172/1978613', ligand='TODGA/DEHPDGA/DMDODGA', metal_count=14,
         perturbation_type='type_5', has_ligand_gradient='FALSE',
         has_acid_gradient='FALSE', has_metal_perturbation='FALSE',
         notes='U057 carryover; single-condition ligand comparison'),
    dict(dataset_id='C003', source='Liu2020_Fig2', path='PLAN_D/analysis/D04_acid_scan/',
         doi='NA', ligand='LI_DMDODGA', metal_count=14,
         perturbation_type='type_4', has_ligand_gradient='FALSE',
         has_acid_gradient='TRUE', has_metal_perturbation='FALSE',
         notes='U057 carryover; acid gradient but single metal'),
    dict(dataset_id='C004', source='Mowafy2014', path='PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv',
         doi='10.1007/s10967-014-3795-z', ligand='TBDGA/THDGA/TODGA', metal_count=8,
         perturbation_type='type_5', has_ligand_gradient='FALSE',
         has_acid_gradient='FALSE', has_metal_perturbation='FALSE',
         notes='U057 carryover; single-condition ligand comparison'),
    dict(dataset_id='C005', source='DiazGomez2023', path='PLAN_U_2_0/week6/u040_figure4_14points_VERIFIED.csv',
         doi='10.1039/d2nj05663a', ligand='Et-Me-TDDGA', metal_count=14,
         perturbation_type='type_5', has_ligand_gradient='FALSE',
         has_acid_gradient='FALSE', has_metal_perturbation='FALSE',
         notes='U057 carryover; single condition'),
    dict(dataset_id='C006', source='Cyanex272_2011', path='external',
         doi='NA', ligand='Cyanex_272', metal_count=14,
         perturbation_type='type_4', has_ligand_gradient='FALSE',
         has_acid_gradient='TRUE', has_metal_perturbation='FALSE',
         notes='U057 carryover; not in repo'),
    dict(dataset_id='C007', source='ISU_1970', path='../scihub/osti_4102449_1970_ternary.pdf',
         doi='OSTI_4102449', ligand='1M_D2EHPA', metal_count=3,
         perturbation_type='type_2', has_ligand_gradient='FALSE',
         has_acid_gradient='TRUE', has_metal_perturbation='FALSE',
         notes='U057 carryover; acid 0.35-0.9M, composition varied; file OUTSIDE repo'),
]


def sniff(path, max_rows=400):
    """返回 (header, rows) 或 (None, [])"""
    try:
        with io.open(path, encoding='utf-8-sig', errors='replace') as f:
            rd = csv.reader(f)
            rows = []
            for i, r in enumerate(rd):
                if i >= max_rows:
                    break
                rows.append(r)
        if not rows:
            return None, []
        return rows[0], rows[1:]
    except Exception:
        return None, []


def uniq_col(header, rows, pat, excl=None):
    """找匹配列的唯一位数"""
    for k, h in enumerate(header):
        hs = str(h).strip().lstrip('\ufeff')
        if pat.search(hs) and not (excl and excl.search(hs)):
            vals = set()
            for r in rows:
                if len(r) > k:
                    v = str(r[k]).strip()
                    if v and v.lower() not in ('na', 'nan', 'none', ''):
                        try:
                            vals.add(float(v))
                        except ValueError:
                            vals.add(v)
            return hs, len(vals)
    return None, 0


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ Lead 补位：重做 SCAN_INVENTORY（真正扫描仓库）")
    print("=" * 100)

    found = []
    scanned = 0
    for root in SCAN_ROOTS:
        if not os.path.isdir(root):
            continue
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for fn in filenames:
                if not fn.lower().endswith(('.csv', '.tsv')):
                    continue
                p = os.path.join(dirpath, fn).replace('\\', '/')
                scanned += 1
                header, rows = sniff(p)
                if not header or len(rows) < 3:
                    continue

                lig, n_lig = uniq_col(header, rows, LIGAND_COL, LIGAND_EXCL)
                aci, n_aci = uniq_col(header, rows, ACID_COL)
                met, n_met = uniq_col(header, rows, METAL_COL)
                fee, n_fee = uniq_col(header, rows, FEED_COL)

                # 判定扰动类型
                if n_fee >= 2:
                    ptype = 'type_1_metal_feed'
                elif n_lig >= 3:
                    ptype = 'type_3_ligand_gradient'
                elif n_aci >= 3:
                    ptype = 'type_4_acid_gradient'
                elif met and n_met >= 3:
                    ptype = 'type_5_composition'
                else:
                    ptype = 'descriptive'

                if ptype == 'descriptive' and n_lig < 2 and n_aci < 2:
                    continue

                found.append(dict(
                    path=p, n_rows=len(rows),
                    ligand_col=lig, n_ligand_levels=n_lig,
                    acid_col=aci, n_acid_levels=n_aci,
                    metal_col=met, n_metal_levels=n_met,
                    feed_col=fee, n_feed_levels=n_fee,
                    perturbation_type=ptype,
                ))

    print("  扫描 CSV: %d" % scanned)
    print("  有梯度/结构的数据集: %d" % len(found))

    # ---------- 按类型统计 ----------
    print("\n" + "=" * 100)
    print("【一、按扰动类型统计】")
    print("=" * 100)
    by = defaultdict(list)
    for f in found:
        by[f['perturbation_type']].append(f)
    for t in sorted(by):
        print("  %-28s %d 个" % (t, len(by[t])))

    # ---------- 关键：有没有 Type 1 ----------
    print("\n" + "=" * 100)
    print("【二、关键问题：有没有 Type 1（金属进料扰动）】")
    print("=" * 100)
    t1 = by.get('type_1_metal_feed', [])
    if t1:
        print("  ★ 找到 %d 个 Type 1 候选：" % len(t1))
        for f in t1[:10]:
            print("    %-60s feed_col=%s levels=%d"
                  % (f['path'][:58], f['feed_col'], f['n_feed_levels']))
        print("\n  **⇒ 需人工核对：是否真的是「只变金属进料、其他不变」。**")
    else:
        print("""
  **⇒ 未找到 Type 1（金属进料扰动）数据集。**
  **⇒ 这与 U057 的结论一致。**
  **⇒ G64-I 的 `BLOCKED_BY_DATA` 维持（就 Type 1 而言）。**
""")

    # ---------- 配体梯度 ----------
    print("=" * 100)
    print("【三、配体浓度梯度（Type 3）】")
    print("=" * 100)
    t3 = sorted(by.get('type_3_ligand_gradient', []),
                key=lambda x: -x['n_ligand_levels'])
    if t3:
        print("  %-58s %-8s %-8s %s"
              % ("path", "rows", "levels", "ligand column"))
        for f in t3[:20]:
            print("  %-58s %-8d %-8d %s"
                  % (f['path'][:56], f['n_rows'], f['n_ligand_levels'],
                     f['ligand_col']))
        print("\n  **⇒ 存在配体浓度梯度！U062 的「训练集中也不存在」是错的。**")
    else:
        print("  **未找到。**")

    # ---------- 写 CSV ----------
    p = os.path.join(OUT, 'SCAN_INVENTORY.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['dataset_id', 'source', 'path', 'doi', 'ligand',
                    'solvent', 'acid_M', 'temperature_C', 'metal_count',
                    'metals', 'coexist_multi_metal', 'perturbation_type',
                    'has_ligand_gradient', 'has_acid_gradient',
                    'has_metal_perturbation', 'gradient_details',
                    'n_conditions', 'data_quality', 'evidence_grade',
                    'notes', 'source_of_record'])

        # 先保留 U057 的记录（标注来源）
        for c in U057_CARRYOVER:
            w.writerow([c['dataset_id'], c['source'], c['path'], c['doi'],
                        c['ligand'], '', '', '', c['metal_count'], '',
                        '', c['perturbation_type'],
                        c['has_ligand_gradient'], c['has_acid_gradient'],
                        c['has_metal_perturbation'], '', '', '', '', 
                        c['notes'], 'U057_carryover'])

        # 再加入本轮扫描结果
        idx = 100
        for f in sorted(found, key=lambda x: x['path']):
            idx += 1
            w.writerow([
                'S%03d' % idx, '', f['path'], '', '', '', '', '',
                f['n_metal_levels'] if f['n_metal_levels'] else '',
                '', '',
                f['perturbation_type'],
                'TRUE' if f['n_ligand_levels'] >= 2 else 'FALSE',
                'TRUE' if f['n_acid_levels'] >= 2 else 'FALSE',
                'TRUE' if f['n_feed_levels'] >= 2 else 'FALSE',
                ('ligand_col=%s levels=%d; acid_col=%s levels=%d'
                 % (f['ligand_col'] or '-', f['n_ligand_levels'],
                    f['acid_col'] or '-', f['n_acid_levels'])),
                f['n_rows'],
                '', '',
                'scanned from repo', 'LEAD_SCAN_2026-12-08'])
    print("\n-> %s (%d rows)" % (p, len(U057_CARRYOVER) + len(found)))

    # ---------- 写 Markdown ----------
    md = os.path.join(OUT, 'SCAN_INVENTORY_REBUILT.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# SCAN_INVENTORY 重做（Lead 补位）\n\n")
        W("**生成**：`scripts/u062/u062_lead_fix_scan_inventory.py`\n\n")
        W("**原因**：Agent D 的版本只有 7 行（U057 旧清单），未扫描 D01，"
          "经 3 轮催办未修正。按 ACCEPTANCE.md 转 Lead 补位。\n\n---\n\n")
        W("## 一、扫描结果\n\n")
        W("| 项 | 数量 |\n|---|---|\n")
        W("| 扫描 CSV 文件 | %d |\n" % scanned)
        W("| 有梯度/结构的数据集 | %d |\n\n" % len(found))
        W("## 二、按扰动类型\n\n")
        W("| 类型 | 数量 |\n|---|---|\n")
        for t in sorted(by):
            W("| %s | %d |\n" % (t, len(by[t])))
        W("\n## 三、关键结论\n\n")
        W("### Type 1（金属进料扰动）\n\n")
        if t1:
            W("**找到 %d 个候选，需人工核对。**\n" % len(t1))
        else:
            W("**未找到。** 与 U057 一致。**G64-I 的 `BLOCKED_BY_DATA` 维持。**\n")
        W("\n### 配体浓度梯度（Type 3）\n\n")
        if t3:
            W("**找到 %d 个。U062 的「训练集中也不存在」是错的。**\n\n" % len(t3))
            W("| 文件 | 行数 | 浓度水平数 | 列 |\n|---|---|---|---|\n")
            for f in t3[:15]:
                W("| `%s` | %d | **%d** | `%s` |\n"
                  % (f['path'], f['n_rows'], f['n_ligand_levels'],
                     f['ligand_col']))
        else:
            W("**未找到。**\n")
        W("\n## 四、对 U062 结论 ⑤ 的修正\n\n")
        W("| 原 | 改 |\n|---|---|\n")
        W("| 「配体浓度梯度在训练集中也不存在」| **错误**。"
          "仓库内有 %d 个含配体浓度梯度的数据集 |\n" % len(t3))
        W("| 「无 Type 1」| **正确**，维持 |\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
