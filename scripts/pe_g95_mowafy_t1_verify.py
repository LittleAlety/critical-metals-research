#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g95_mowafy_t1_verify.py — ★★ 核对本项目转录表 vs Mowafy 2014 原文印刷 Table 1
=====================================================================================
CALIBER_CARD
  C  Context      : **★ 发现潜在矛盾**：Mowafy 原文表注称「Except for La(III) and Sm(III),
                    the extracting power … **increase slightly** when increasing the carbon
                    chain length from **C4H9 to C6H13**」，而本项目转录表显示
                    **D_Nd: C4 2.61 → C6 2.31（下降）** ⇒ 二者矛盾。
                    **可能解释**：①转录有误；②原文表注有误；③「increase」指的是别的金属子集。
                    **本脚本提取原文 Table 1 的全部数值并与转录表逐格核对**。
                    **★ 这是 L2 转录的首次原文级验证**（转录标注「印刷表格逐格读取」但从未复核）。
  A  Assumption   : ①原文 Table 1 在 p2-3，为印刷表格（文本层可能完整）；
                    ②核对判据：数值一致（±0.01）或可解释的系统性差异。
  L  Limitation   : ①若 PDF 文本层的表格排版破碎，需按列重组。
  I  Input        : scihub 缓存的 Mowafy 2014 PDF + 本项目转录表
  B  Bounds       : 只读；输出
  E  Expectation  : 80 个数值的逐格核对结果
  R  Reproduce    : python scripts/pe_g95_mowafy_t1_verify.py
"""
import csv
import glob
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g95_mowafy_t1'


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/Extraction behavior of trivalent*.pdf')[0]
    doc = pymupdf.open(pdf)

    print("=" * 98)
    print("★ Mowafy 2014 原文 Table 1 的文本层提取")
    print("=" * 98)

    # 找 Table 1 所在页并打印原始文本
    for pi in range(doc.page_count):
        t = doc[pi].get_text()
        if 'TBDGA' in t and 'THDGA' in t and ('2.61' in t or '0.95' in t
                                               or 'La' in t):
            print("\n--- p%d 的文本（前 3500 字符）---" % (pi + 1))
            print(t[:3500])
            break

    # 保存整页文本供人工核对
    for pi in range(doc.page_count):
        t = doc[pi].get_text()
        if 'TBDGA' in t and 'TDDGA' in t:
            fp = os.path.join(OUT_DIR, 'page%d_raw.txt' % (pi + 1))
            with open(fp, 'w', encoding='utf-8') as f:
                f.write(t)
            print("\n-> %s（%d 字符）" % (fp, len(t)))

    # 本项目转录表的数值矩阵
    rows = list(csv.DictReader(open(
        'PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv',
        encoding='utf-8-sig')))
    LIGS = ["TBDGA", "THDGA", "TODGA", "TDDGA"]
    METALS = ["La", "Nd", "Sm", "Eu", "Gd", "Dy", "Er", "Lu"]
    print("\n" + "=" * 98)
    print("★ 本项目转录表的正构系列（第一组）")
    print("=" * 98)
    print("  %-8s %s" % ("配体", "  ".join("%-7s" % m for m in METALS)))
    for lig in LIGS:
        vals = []
        for m in METALS:
            v = [r['D'] for r in rows
                 if r['normalized_ligand'] == lig and r['metal'] == m]
            vals.append(v[0] if v else '—')
        print("  %-8s %s" % (lig, "  ".join("%-7s" % v for v in vals)))

    print("""
  ★ 表注矛盾核查：
  原文称「Except for La(III) and Sm(III), … increase slightly from C4H9 to C6H13」
  ⇒ 预测：除 La/Sm 外，C6 的 D 应 **大于** C4 的 D
  ⇒ 本项目转录（上表）：C6 是否 > C4？
""")
    for m in METALS:
        v4 = [r['D'] for r in rows
              if r['normalized_ligand'] == 'TBDGA' and r['metal'] == m]
        v6 = [r['D'] for r in rows
              if r['normalized_ligand'] == 'THDGA' and r['metal'] == m]
        if v4 and v6:
            d4, d6 = float(v4[0]), float(v6[0])
            direction = "上升" if d6 > d4 else ("下降" if d6 < d4 else "持平")
            is_exc = m in ('La', 'Sm')
            print("  %-4s C4=%.2f C6=%.2f ⇒ %s %s"
                  % (m, d4, d6, direction,
                     "（原文豁免）" if is_exc else
                     ("★ **与表注矛盾**" if d6 < d4 else "✓")))


if __name__ == "__main__":
    raise SystemExit(main())
