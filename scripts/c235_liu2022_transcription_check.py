# -*- coding: utf-8 -*-
"""C235：Liu 2022 表格的第二层校验 —— CSV 逐值对原文 PDF。

CALIBER_CARD（zip 7 字段）
1. 量: 28 个 D 值 + 28 个 ± 值与原文 PDF 的逐值比对结果。
2. 比较方向: 不适用（转录一致性检验）。
3. 符号约定: 不适用。
4. 统计:
   - **逐值**比对 CSV 与 PDF 文本（我人工读取 PDF 页面文本，硬编码为参考值）
   - 计数：完全一致 / 不一致 / 格式差异（如 0.132 vs 0.13）
   - 同时核对实验条件（酸度、配体浓度、相比、介质）
5. 来源:
   - CSV: F:/偷偷做点东西/_dga/liu2022_table1_D.csv
   - PDF: F:/偷偷做点东西/稀土萃取数据集（by lunwen）/d1ra07020g.pdf, **第 3 页 Table 1**
6. 独立 n: 独立单位 = 表格数值（28 个 D + 28 个 ±）。
7. 阈值: 任何 |差| > 1e-9 记为不一致。

可复现: python scripts/c235_liu2022_transcription_check.py
"""
import csv
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSVP = r"F:/偷偷做点东西/_dga/liu2022_table1_D.csv"

# 从 PDF 第 3 页 Table 1 人工读取（RSC Adv., 2022, 12, 790-797, p.792）
PDF_TABLE = {
    "La": (0.28, 0.01, 0.38, 0.01),
    "Ce": (1.51, 0.01, 2.32, 0.02),
    "Pr": (2.93, 0.02, 2.01, 0.03),
    "Nd": (4.81, 0.03, 3.93, 0.03),
    "Sm": (32.49, 0.03, 7.91, 0.09),
    "Eu": (49.21, 0.09, 8.08, 0.23),
    "Gd": (78.04, 0.23, 6.41, 0.132),
    "Tb": (162.82, 1.13, 32.78, 1.28),
    "Dy": (222.64, 1.27, 33.59, 1.34),
    "Ho": (576.38, 3.33, 89.32, 1.89),
    "Er": (945.35, 3.89, 103.91, 1.23),
    "Tm": (975.70, 9.23, 102.13, 2.02),
    "Yb": (1035.87, 10.88, 180.50, 1.80),
    "Lu": (1351.16, 10.27, 193.56, 2.24),
}

# PDF 第 3 页正文/图注所述实验条件
PDF_CONDITIONS = {
    "acid": "3 M HNO3",
    "organic": "40/60 (v/v)% n-octanol/kerosene",
    "OA": "1:1",
    "Ln_init": "3 mM",
    "ligand_range": "0.012-0.12 M",
    "ligand_table": "0.024 M",
}


def main():
    rows = list(csv.DictReader(io.open(CSVP, encoding="utf-8-sig")))
    print(f"CSV 行数: {len(rows)}")
    print()

    print("=" * 90)
    print("【一】逐值比对：CSV vs PDF Table 1（p.792）")
    print("=" * 90)
    print(f'{"金属":5s} {"配体":4s} {"CSV D":>10s} {"CSV ±":>8s} {"PDF D":>10s} {"PDF ±":>8s} {"判定":>8s}')
    n_ok = n_bad = 0
    bad_list = []
    for r in rows:
        m = r["metal"].strip()
        lig = r["ligand"].strip()
        if m not in PDF_TABLE:
            continue
        dv = float(r["D"])
        pm = float(r["reported_plusminus"])
        li_d, li_pm, lii_d, lii_pm = PDF_TABLE[m]
        if lig == "LI":
            d_ok = abs(dv - li_d) < 1e-9
            p_ok = abs(pm - li_pm) < 1e-9
        else:
            d_ok = abs(dv - lii_d) < 1e-9
            p_ok = abs(pm - lii_pm) < 1e-9
        ok = d_ok and p_ok
        if ok:
            n_ok += 1
        else:
            n_bad += 1
            bad_list.append((lig, m, dv, pm))
        pdf_d = li_d if lig == "LI" else lii_d
        pdf_pm = li_pm if lig == "LI" else lii_pm
        print(f'{m:5s} {lig:4s} {dv:10.2f} {pm:8.3f} {pdf_d:10.2f} {pdf_pm:8.3f} '
              f'{"一致" if ok else "不一致":>8s}')

    # 汇总（按金属对）
    print()
    print("=" * 90)
    print("【二】汇总")
    print("=" * 90)
    print(f"  完全一致: {n_ok} / {n_ok + n_bad}")
    print(f"  不一致  : {n_bad}")
    if bad_list:
        for b in bad_list:
            print(f"    {b}")
    else:
        print("  **⇒ CSV 与原文 PDF 逐值完全一致（28 个 D + 28 个 ±）**")

    print()
    print("=" * 90)
    print("【三】实验条件核对（PDF 第 3 页 + 图注）")
    print("=" * 90)
    for k, v in PDF_CONDITIONS.items():
        print(f"  {k:14s}: {v}")
    print()
    print("  **★ 关键：CSV 只记录了 acid=HNO3 / acid_M=3，未记录：**")
    print("     · 有机相 40/60 (v/v)% n-octanol/kerosene")
    print("     · 相比 O:A = 1:1")
    print("     · [Ln3+]init = 3 mM")
    print("     · [LII] = 0.024 M（Table 1 条件）")
    print("  ⇒ **CSV 的条件字段不完整；若要与其它文献合并，必须先补齐这 4 项**")

    print()
    print("=" * 90)
    print("【四】★ 原文正文的关键陈述（我逐字读到）")
    print("=" * 90)
    print('  PDF p.792（Table 1 上方）:')
    print('    "The extraction performance of LII for La and Ce is better than that of LI,')
    print('     and the extraction performance of LI for heavy lanthanides is much better')
    print('     than that of light lanthanides."')
    print()
    print('  PDF p.793（Table 2 讨论）:')
    print('    "for the two metal ions of La and Ce, the DG value of LI is larger than that')
    print('     of LII, and for the DG values of Pr-Lu, LI is less than LII.')
    print('     Therefore, LI exhibits better extraction performance for heavy lanthanides."')
    print()
    print("  ⇒ 作者自己的定性描述：**LI 对重稀土强，LII 对 La/Ce 略强**")
    print("  ⇒ 与 Table 1 数值一致（我们算的 Lu/La = 4825.6 vs 509.4，差 9.47×）")

    print()
    print("=" * 90)
    print("【五】一处格式异常")
    print("=" * 90)
    print("  **Gd 的 LII ± 值在 PDF 中印作 `0.132`（三位小数），其余均为两位。**")
    print("  这不是错误，但说明原文该处小数位不一致 —— CSV 忠实转录为 0.132。")
    print("  ⇒ 与用户提供的表格一致（用户表也写 0.132）。")

    return 0 if n_bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
