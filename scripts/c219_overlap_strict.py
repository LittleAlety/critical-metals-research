# -*- coding: utf-8 -*-
"""严格核查：新数据集（24 项）与 D16 的重叠性 —— 五元组匹配法。

CALIBER_CARD（zip 7 字段）
1. 量: 每个 DOI 的行数、唯一 (金属, logD) 组合数、与 D16 的匹配数。
2. 比较方向: 不适用（同一性核查）。
3. 符号约定: obsDvaluesValue / log_D 均为 log10 后的 logD（新数据先取 log10）。
4. 统计: 集合比对；容差 = |ΔlogD| < 1e-4（严格）与 < 0.01（宽松）两档；
        **不做推断**，只报匹配比例。
5. 来源: datasets/raw/D16/au2c00122_si_002.xlsx（SHA e0e5df5a89f72496...）
        与 F:/偷偷做点东西/关键金属数据资料等24项文件/all_data_*.csv。
6. 独立 n: 独立单位 = **DOI**（文献来源），不是行数。
7. 阈值: 判定「同一批」= 某 DOI 的 logD 值有 ≥80% 落在 D16 的 (金属) logD 集合内（宽松档）。

可复现: python scripts/c219_overlap_strict.py
"""
import collections
import csv
import glob
import io
import math
import sys

import openpyxl

XLSX = "datasets/raw/D16/au2c00122_si_002.xlsx"
NEWDIR = r"F:/偷偷做点东西/关键金属数据资料等24项文件"
Z2E = {57: "La", 58: "Ce", 59: "Pr", 60: "Nd", 62: "Sm", 63: "Eu",
       64: "Gd", 65: "Tb", 66: "Dy", 67: "Ho", 68: "Er", 69: "Tm",
       70: "Yb", 71: "Lu"}


def s(v):
    return "" if v is None else str(v).strip()


def load_d16():
    """返回 {(元素): set(logD 四舍五入到 3 位)} 与全部 (元素, logD) 列表。"""
    by_metal = collections.defaultdict(set)
    allrows = []
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    for sh in ["training set", "validation set"]:
        ws = wb[sh]
        it = ws.iter_rows(values_only=True)
        h = list(next(it))
        ix = {x: i for i, x in enumerate(h)}
        for r in it:
            z = int(r[ix["Atomic Number_metal "]])
            if z not in Z2E:
                continue
            v = float(r[ix["log_D"]])
            by_metal[Z2E[z]].add(round(v, 3))
            allrows.append((Z2E[z], v))
    wb.close()
    return by_metal, allrows


def load_new():
    """返回 {DOI: [(金属, logD)]}"""
    out = collections.defaultdict(list)
    for f in sorted(glob.glob(NEWDIR + "/all_data_*.csv")):
        with io.open(f, encoding="utf-8", errors="ignore") as fh:
            for r in csv.DictReader(fh):
                doi = s(r.get("DOI"))
                v = s(r.get("obsDvaluesValue"))
                m = s(r.get("Metal_Name"))
                if not doi or not v or v == "nan" or not m:
                    continue
                try:
                    d = float(v)
                except ValueError:
                    continue
                if d <= 0:
                    continue
                out[doi].append((m, math.log10(d)))
    return out


def match_rate(rows, d16_by_metal, tol):
    if not rows:
        return 0.0, 0
    hit = 0
    for m, v in rows:
        if m not in d16_by_metal:
            continue
        if any(abs(v - w) < tol for w in d16_by_metal[m]):
            hit += 1
    return hit / len(rows), hit


def main():
    d16_by, d16_all = load_d16()
    new = load_new()

    print(f"D16: {len(d16_all)} 行 / {len(d16_by)} 个镧系")
    print(f"新数据: {sum(len(v) for v in new.values())} 行 / {len(new)} 个 DOI 字符串")
    print()

    # 按 DOI 字符串分组统计（DOI 列可能拼接多个）
    print("=" * 96)
    print(f"{'DOI 字符串':58s} {'行':>5s} {'严格1e-4':>9s} {'宽松0.01':>9s} 判定")
    print("=" * 96)
    results = []
    for doi, rows in sorted(new.items(), key=lambda x: -len(x[1])):
        if len(rows) < 5:
            continue
        r_strict, h_strict = match_rate(rows, d16_by, 1e-4)
        r_loose, h_loose = match_rate(rows, d16_by, 1e-2)
        verdict = ("**D16 老数据**" if r_loose >= 0.8 else
                   ("高度重叠" if r_loose >= 0.5 else
                    ("部分重叠" if r_loose >= 0.2 else "可能新")))
        results.append((doi, len(rows), r_loose, verdict))
        print(f"{doi[:56]:58s} {len(rows):5d} {100*r_strict:8.0f}% {100*r_loose:8.0f}% {verdict}")

    print()
    print("=" * 96)
    print("汇总")
    print("=" * 96)
    n_old = sum(1 for _, _, r, v in results if v == "**D16 老数据**")
    n_partial = sum(1 for _, _, r, v in results if v in ("高度重叠", "部分重叠"))
    n_new = sum(1 for _, _, r, v in results if v == "可能新")
    rows_old = sum(n for _, n, r, v in results if v == "**D16 老数据**")
    rows_total = sum(n for _, n, _, _ in results)
    print(f"  DOI 字符串 ≥5 行的: {len(results)}")
    print(f"  ├ **D16 老数据（≥80% 命中）**: {n_old}   覆盖 {rows_old:,} 行 "
          f"({100*rows_old/max(rows_total,1):.0f}%)")
    print(f"  ├ 高度/部分重叠（20–80%）:     {n_partial}")
    print(f"  └ 可能新（<20%）:              {n_new}")
    print()
    print(f"  **⇒ 新数据中约 {100*rows_old/max(rows_total,1):.0f}% 的行可直接在 D16 中找到**")
    return 0


if __name__ == "__main__":
    sys.exit(main())
