# -*- coding: utf-8 -*-
"""同一 DOI（文献）内、不同配体之间的选择性差异 —— 控制来源的分析。

CALIBER_CARD（zip 7 字段）
1. 量: logD = log10(D)（原始 obsDvaluesValue 为线性 D）；同 DOI 内不同配体的 logD 差。
2. 比较方向: 同一 DOI 内以「配体」为比较单位；差值为 logD(配体A) − logD(配体B)，
       正值表示 A 的萃取更强。不取绝对值、不反转。
3. 符号约定: log10；D = 有机/水相浓度比。
4. 统计: 按 (DOI, 金属, 酸浓度) 分组，组内比较不同配体；只做描述（中位/范围/符号）；
       **不做显著性检验**（因为多数组 n 很小）。
5. 来源: C:/Users/Little Alety/Downloads/稀土溶剂萃取数据_文献修正合并版.xlsx 的「修正后数据」表。
6. 独立 n: 独立单位 = **DOI**（文献）；组内配体数不是独立实验数。
7. 阈值: 只报告「同组内 ≥2 个配体且每个配体 ≥2 个测量」的组；其余记为样本不足。

可复现: python scripts/c219_within_doi_ligand_contrast.py
"""
import collections
import io
import math
import os
import statistics
import sys

import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX = r"C:/Users/Little Alety/Downloads/稀土溶剂萃取数据_文献修正合并版.xlsx"
OUT = os.path.join(ROOT, "outputs", "c219", "WITHIN_DOI_LIGAND_CONTRAST.csv")

LANTH = {"La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"}


def s(v):
    return "" if v is None else str(v).strip()


def main():
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    ws = wb["修正后数据"]
    it = ws.iter_rows(values_only=True)
    h = list(next(it))
    ix = {n: i for i, n in enumerate(h)}

    # 按 (DOI, 金属, 酸浓度) 分组 → {配体: [logD]}
    groups = collections.defaultdict(lambda: collections.defaultdict(list))
    n_used = 0
    for r in it:
        if r[ix["exp_id"]] is None:
            continue
        metal = s(r[ix["Metal_Name"]])
        if metal not in LANTH:
            continue
        v = s(r[ix["obsDvaluesValue"]])
        if not v or v == "nan":
            continue
        try:
            d = float(v)
        except ValueError:
            continue
        if d <= 0:
            continue
        doi = s(r[ix["DOI_修正后"]])
        lig = s(r[ix["Extractant_Name"]])
        if not doi or not lig:
            continue
        acid = s(r[ix["Acid_Concentration_M"]])
        groups[(doi, metal, acid)][lig].append(math.log10(d))
        n_used += 1

    print(f"可用的镧系行: {n_used:,}")
    print(f"分组数 (DOI × 金属 × 酸浓度): {len(groups)}")
    print()

    # 只保留「组内 ≥2 配体 且 每配体 ≥2 测量」
    usable = []
    for k, ligs in groups.items():
        ok = {lg: v for lg, v in ligs.items() if len(v) >= 2}
        if len(ok) >= 2:
            usable.append((k, ok))

    print(f"满足「≥2 配体 × 每配体 ≥2 测量」的组: {len(usable)}")
    print()

    rows = []
    for (doi, metal, acid), ligs in usable:
        meds = {lg: statistics.median(v) for lg, v in ligs.items()}
        best = min(meds, key=meds.get)
        worst = max(meds, key=meds.get)
        rows.append({
            "doi": doi, "metal": metal, "acid_M": acid,
            "n_ligands": len(meds),
            "n_measurements": sum(len(v) for v in ligs.values()),
            "logD_min": round(meds[best], 4),
            "logD_max": round(meds[worst], 4),
            "logD_range": round(meds[worst] - meds[best], 4),
            "ligand_min": best, "ligand_max": worst,
        })

    rows.sort(key=lambda x: -x["logD_range"])
    print(f'{"DOI":46s} {"金属":4s} {"酸":>6s} {"配体":>4s} {"logD范围":>9s}')
    print("-" * 84)
    for r in rows[:20]:
        print(f'{r["doi"][:44]:46s} {r["metal"]:4s} {r["acid_M"][:6]:>6s} '
              f'{r["n_ligands"]:4d} {r["logD_range"]:9.2f}')

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cols = ["doi", "metal", "acid_M", "n_ligands", "n_measurements",
            "logD_min", "logD_max", "logD_range", "ligand_min", "ligand_max"]
    with io.open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        import csv
        w = csv.DictWriter(f, fieldnames=cols, quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)

    print()
    if rows:
        rng = [r["logD_range"] for r in rows]
        print(f"组内 logD 跨度: 中位 {statistics.median(rng):.2f}  最大 {max(rng):.2f}")
        by_doi = collections.Counter(r["doi"] for r in rows)
        print(f"涉及 DOI 数: {len(by_doi)}")
        print(f"每 DOI 的可用组数（前 8）: {by_doi.most_common(8)}")
    print(f"\n已写 {OUT}: {len(rows)} 组")
    wb.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
