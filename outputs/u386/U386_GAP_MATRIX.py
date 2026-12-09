# -*- coding: utf-8 -*-
"""
u386_gap_matrix.py — U386-G：文献缺口矩阵
=====================================================================================
CALIBER_CARD
  C  Context      : U386-G 要求先检索现有文献，只有无法解决时才设计新实验。
                    ★ 本脚本把「需要什么数据 / 本地有没有 / 哪个文件 / 缺口性质」
                      做成机器可读矩阵，供审计。
  A  Assumption   : 「本地有没有」依据已清点的 40 个 PDF 与 6 个数据文件。
  L. Limitation   : 只覆盖本地资料；不排除外部文献存在但未获取。
  I  Input        : research/raw_literature/u37/U37_LOCAL_PDF_INVENTORY.csv
  B  Bounds       : 写 outputs/u386/
  E  Expectation  : 逐项 gap 与状态。
  R  Reproduce    : python scripts/u386/u386_gap_matrix.py
"""
import csv
import io
import os

OUT = os.path.join('outputs', 'u386')

# need, have_locally, evidence_file, gap_type, resolves
GAPS = [
    ('配体浓度序列（≥5 点，≥5× 跨度）', 'NO',
     'Stamberga/Mowafy 均为单一 0.1 M；其余文献零散',
     'CRITICAL_GAP', 'K2 vs K3 不可分'),
    ('同酸不同稀释剂（受控对比）', 'NO', '无',
     'CRITICAL_GAP', '稀释剂效应'),
    ('同稀释剂不同酸（受控对比）', 'NO', '无',
     'CRITICAL_GAP', '酸效应；当前 4/5 翻转的归因'),
    ('有机相酸负载', 'NO', 'U386_CONDITION_LEDGER: acid_loading 100% UNKNOWN',
     'CRITICAL_GAP', '酸加合物 M3'),
    ('有机相水负载', 'NO', 'U386_CONDITION_LEDGER: water_loading 100% UNKNOWN',
     'CRITICAL_GAP', '水加合物 M4'),
    ('自由配体活度（实测）', 'NO', '全部文献只报总配体',
     'CRITICAL_GAP', 'L_free vs L_total；ML3↔ML2 循环'),
    ('配位计量（跨配体 EXAFS/光谱）', 'PARTIAL',
     'Stamberga 有 Eu-TODGA EXAFS/DFT，但单配体单介质',
     'PARTIAL_GAP', '配位几何机制'),
    ('温度依赖（多配体）', 'PARTIAL', 'Mowafy 有 TDDGA 的 ΔH/ΔS',
     'PARTIAL_GAP', '熵/焓分离'),
    ('聚集/散射数据', 'NO', '无',
     'CRITICAL_GAP', 'M5 聚集模型'),
    ('平衡时间曲线', 'NO', '两来源均只报单点接触时间',
     'MODERATE_GAP', '动力学 vs 平衡'),
    ('活度系数（3 M HCl/HNO3）', 'NO', '无',
     'NEEDS_LITERATURE_LOOKUP', 'K\' -> K° 转换'),
    ('第三相边界', 'NO', '无',
     'MODERATE_GAP', '高配体浓度实验可行性'),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, 'U386_LITERATURE_GAP_MATRIX.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['need', 'have_locally', 'evidence', 'gap_type',
                    'what_it_would_resolve'])
        for g in GAPS:
            w.writerow(g)
    print("-> %s (%d 项)" % (p, len(GAPS)))
    print()
    from collections import Counter
    c = Counter(g[3] for g in GAPS)
    print("  缺口分级:")
    for k, v in c.most_common():
        print("    %-26s %d" % (k, v))
    print()
    print("  CRITICAL 缺口（阻断核心结论）:")
    for g in GAPS:
        if g[3] == 'CRITICAL_GAP':
            print("    · %s  ->  %s" % (g[0], g[4]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())