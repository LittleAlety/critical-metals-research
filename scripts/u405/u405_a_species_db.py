# -*- coding: utf-8 -*-
"""
u405_a_species_db.py — U405-A：镧系–DGA 配位物种与计量数据库
=====================================================================================
★ 任务（U405 §4，U405-A）
  检索镧系–DGA 配位计量、晶体结构、溶液物种证据，构建**独立物种数据库**，
  供 U405-C（四态初始配合物）与 U405-E（系综自由能）使用。

★ 来源纪律（不可违反）
  1. 每条必须能追溯到仓库内文件 + 行号/字段（`source_file`, `row_ref`）。
  2. **区分证据等级**：`DIRECT_OR_SOURCE_REPORTED` / `SOURCE_SPECIFIC_INFERRED` /
     `MECHANISTIC_MODEL_NOT_EQUILIBRIUM_SPECIES` / `ASSUMPTION` / `REFERENCE`。
  3. **不得编造**任何晶体结构、配位数、键长或 DOI；仓库没有的标 `MISSING`。
  4. **不得**把 LI/LII 的选择性答案写进数据库（那是盲测目标，见 U405 §8）。

★ 为什么这一步不可省
  U405-C 要构建 Lu/La × LI/LII 四态配合物，必须先知道：
    · 配位计量 n（ML2 还是 ML3，还是混合）
    · 是否含硝酸根、水、酸加合物
    · 金属：配体比例
  这些在 U404/U387 里只零散出现，本数据库把它们汇总并标出**缺口**。

CALIBER_CARD
  C  Context      : U405-A 物种数据库（纯文献/仓库证据，无需算力）
  A  Assumption   : 仓库内 U38/U386/U063/U218 的证据是当前可得的最全来源
  L  Limitation   : ①无晶体结构坐标（只有文字描述）；②无键长；③部分来源只给
                     "reported species" 而无条件；④不同来源的机制不可直接合并
  I  Input        : outputs/u38/U382_STOICHIOMETRY_EVIDENCE.csv、
                    outputs/u063/SPECIES_REGISTRY.csv、
                    outputs/u386/U386_REACTION_CATALOG.csv、
                    outputs/u218/EXPERIMENT_MATRIX_DGA.csv、
                    outputs/u386/U386_SPECIES_IDENTIFIABILITY.md
  B  Bounds       : outputs/u405/species_db/
  E  Expectation  : 每条可追溯；缺口明确列出；不引入未验证数据
  R Reproduce     : python scripts/u405/u405_a_species_db.py
"""
import csv
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
# ROOT: 向上找到含 outputs/u386 的仓库根（兼容在仓库内或仓库外运行）
_c = HERE
ROOT = None
for _ in range(8):
    _c = os.path.dirname(_c)
    for _cand in (_c, os.path.join(_c, 'Critical-Metals-Research-v0.2')):
        if os.path.isdir(os.path.join(_cand, 'outputs', 'u386')):
            ROOT = _cand
            break
    if ROOT is not None:
        break
if ROOT is None:
    raise SystemExit('cannot locate repo root (outputs/u386) from %s' % HERE)
OUT = os.path.join(ROOT, 'outputs', 'u405', 'species_db')

SRC = {
    'stoich': os.path.join(ROOT, 'outputs', 'u38', 'U382_STOICHIOMETRY_EVIDENCE.csv'),
    'species': os.path.join(ROOT, 'outputs', 'u063', 'SPECIES_REGISTRY.csv'),
    'reaction': os.path.join(ROOT, 'outputs', 'u386', 'U386_REACTION_CATALOG.csv'),
    'ident': os.path.join(ROOT, 'outputs', 'u386', 'U386_SPECIES_IDENTIFIABILITY.md'),
}


def read_csv(path):
    if not os.path.isfile(path):
        return []
    return list(csv.DictReader(io.open(path, encoding='utf-8-sig')))


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 96)
    print("U405-A 镧系–DGA 配位物种与计量数据库")
    print("=" * 96)

    rows = []

    # ---------- 1. 化学计量证据（U382）----------
    st = read_csv(SRC['stoich'])
    print("\n【1】化学计量证据（%s，%d 行）"
          % (os.path.relpath(SRC['stoich'], ROOT), len(st)))
    for i, r in enumerate(st, start=2):
        print("  %-18s | %-22s | %-30s | %s"
              % (r.get('source_id', ''), r.get('ligand_class', ''),
                 r.get('reported_species', '')[:30],
                 r.get('assignment_status', '')))
        rows.append(dict(
            record_type='STOICHIOMETRY_EVIDENCE',
            record_id='STOICH-%s' % r.get('source_id', ''),
            species_or_system=r.get('reported_species', ''),
            mechanism_class=r.get('mechanism_class', ''),
            ligand_class=r.get('ligand_class', ''),
            metal_scope=r.get('metal_scope', ''),
            condition_scope=r.get('condition_scope', ''),
            evidence_type=r.get('evidence_type', ''),
            assignment_status=r.get('assignment_status', ''),
            free_ligand_basis=r.get('free_ligand_basis', ''),
            doi=r.get('doi', ''),
            notes=r.get('notes', ''),
            source_file='outputs/u38/U382_STOICHIOMETRY_EVIDENCE.csv',
            row_ref='L%d' % i,
        ))

    # ---------- 2. 物种登记（U063）----------
    sp = read_csv(SRC['species'])
    print("\n【2】物种登记（%s，%d 行）"
          % (os.path.relpath(SRC['species'], ROOT), len(sp)))
    for i, r in enumerate(sp, start=2):
        print("  %-16s | %-10s | %-6s | %-28s | %s"
              % (r.get('species_id', ''), r.get('family', ''),
                 r.get('phase', ''), r.get('formula', '')[:28],
                 r.get('source', '')))
        rows.append(dict(
            record_type='SPECIES',
            record_id='SPEC-%s' % r.get('species_id', ''),
            species_or_system=r.get('species_name', ''),
            mechanism_class='',
            ligand_class=r.get('family', ''),
            metal_scope='',
            condition_scope=r.get('phase', ''),
            evidence_type=r.get('source', ''),
            assignment_status=r.get('notes', '')[:60],
            free_ligand_basis=r.get('activity_basis', ''),
            doi='',
            notes='charge=%s formula=%s' % (r.get('charge', ''),
                                            r.get('formula', '')),
            source_file='outputs/u063/SPECIES_REGISTRY.csv',
            row_ref='L%d' % i,
        ))

    # ---------- 3. 反应目录（U386）----------
    rx = read_csv(SRC['reaction'])
    print("\n【3】反应目录（%s，%d 行）"
          % (os.path.relpath(SRC['reaction'], ROOT), len(rx)))
    for i, r in enumerate(rx, start=2):
        print("  %-28s | stoich=%-3s | %-9s | %s"
              % (r.get('reaction_id', ''), r.get('ligand_stoich', ''),
                 r.get('status', ''), (r.get('note', '') or '')[:50]))
        rows.append(dict(
            record_type='REACTION',
            record_id='RX-%s' % r.get('reaction_id', ''),
            species_or_system=r.get('mechanism', ''),
            mechanism_class=r.get('mechanism', ''),
            ligand_class='',
            metal_scope='',
            condition_scope=r.get('phase', ''),
            evidence_type='BALANCED_REACTION',
            assignment_status=r.get('status', ''),
            free_ligand_basis='ligand_stoich=%s' % r.get('ligand_stoich', ''),
            doi='',
            notes=(r.get('note', '') or '')[:120],
            source_file='outputs/u386/U386_REACTION_CATALOG.csv',
            row_ref='L%d' % i,
        ))

    # ---------- 4. 关键缺口（U386 可识别性）----------
    print("\n【4】关键缺口（来自 U386 可识别性判定）")
    gaps = [
        ('GAP-NO-CRYSTAL', '晶体结构坐标', 'MISSING',
         '仓库内无任何 Ln–DGA 晶体结构坐标（只有文字描述）',
         'U405-C 无法直接取键长；只能用量子化学优化'),
        ('GAP-NO-BONDLEN', 'Ln–O 键长', 'MISSING',
         '仓库内无 Ln–O 键长数值',
         'U405-B R4 的几何判据（≤0.05 Å）无法在仓库内验证'),
        ('GAP-NO-COORDNUM', '配位数（CN）', 'MISSING',
         '仓库内未记录 Ln–DGA 配合物的配位数',
         'U405-C 的初始结构需自行判断 CN（通常 8–9）'),
        ('GAP-NO-MIXED', 'ML2/ML3 共存证据', 'NOT_ESTABLISHED',
         'U386：只有单一配体浓度 0.1 M ⇒ K2/K3 不可分；'
         'ML2/ML3 共存是假说而非证据',
         'U405-E 若需混合物种，必须先补配体浓度序列数据'),
        ('GAP-NO-ACIDLOAD', '酸加合物（HNO3 共萃）', 'MISSING',
         'U386：acid_loading 100% 缺失',
         'U405-C 无法确定是否需显式 HNO3'),
        ('GAP-NO-WATER', '水加合物', 'MISSING',
         'U386：water_loading 100% 缺失',
         'U405-C/D 需自行假设水分子数并做收敛测试'),
        ('GAP-NO-AGG', '聚集/寡聚', 'MISSING',
         'U386：无散射/光谱或浓度依赖数据',
         'U405-C 只能按单体处理，需在 U405-F 声明'),
        ('GAP-NO-LN-DFT', '镧系 DFT 方法验证', 'BLOCKED',
         '本机无 ORCA/xTB/CREST/HPC',
         'U405-B R4–R6 无法执行'),
    ]
    for g in gaps:
        print("  %-18s %-12s %-16s %s" % (g[0], g[1], g[2], g[3][:60]))
        rows.append(dict(
            record_type='GAP',
            record_id=g[0],
            species_or_system=g[1],
            mechanism_class='',
            ligand_class='',
            metal_scope='',
            condition_scope='',
            evidence_type='',
            assignment_status=g[2],
            free_ligand_basis='',
            doi='',
            notes=g[3] + ' ⇒ ' + g[4],
            source_file='outputs/u386/U386_SPECIES_IDENTIFIABILITY.md',
            row_ref='§二',
        ))

    # ---------- 5. 汇总统计 ----------
    print("\n" + "=" * 96)
    print("【5】汇总")
    print("=" * 96)
    from collections import Counter
    ct = Counter(r['record_type'] for r in rows)
    for k, v in ct.items():
        print("  %-24s %d" % (k, v))
    print("\n  ★ 最关键的三条：")
    print("   1. 配位计量不唯一：U382 记录 La-Ce-Pr 为 M:L=1:2，其余为 1:3；")
    print("      R4_ML2_pathway 与 R1/R2 的计量不同（2 vs 3）⇒ **不可直接相减**。")
    print("   2. 仓库内**没有**晶体结构坐标、Ln–O 键长、配位数 ⇒ U405-C 必须自行优化。")
    print("   3. 酸加合物/水加合物/聚集 **全部缺失** ⇒ U405-C/D 必须做假设并报告敏感性。")

    # ---------- 保存 ----------
    p = os.path.join(OUT, 'SPECIES_DATABASE.csv')
    fields = ['record_type', 'record_id', 'species_or_system', 'mechanism_class',
              'ligand_class', 'metal_scope', 'condition_scope', 'evidence_type',
              'assignment_status', 'free_ligand_basis', 'doi', 'notes',
              'source_file', 'row_ref']
    with io.open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, '') for k in fields})
    print("\n-> %s  (%d 行)" % (p, len(rows)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
