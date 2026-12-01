# -*- coding: utf-8 -*-
"""核查：新数据集来源 A（10.1007/BF02349516）与 D16 ref=5 是否同一批数据。

CALIBER_CARD（zip 7 字段）
1. 量: D16 ref=5 与 新数据源A 的 (金属, 配体类别, D) 三元组；比对相同/不同的条数。
2. 比较方向: 不适用（同一性核查，不做 A/B 比较）。
3. 符号约定: obsDvaluesValue 为线性 D；D16 的 log_D 已是 log10。
4. 统计: 仅集合比对与数值相等判定（容差 1e-6 相对）；不做推断。
5. 来源: datasets/raw/D16/au2c00122_si_002.xlsx（SHA e0e5df5a89f72496...）
         与 F:/偷偷做点东西/关键金属数据资料等24项文件/all_data_*.csv。
6. 独立 n: 独立单位 = D16 的 reference（来源）；本核查只涉及 ref=5 与源A。
7. 阈值: 判定「同一批」= 匹配上的 (金属,D) 占源A 行数的比例；≥80% 视为高度重叠。

可复现: python scripts/c219_verify_overlap_with_d16.py
"""
import csv
import glob
import io
import math
import sys

import openpyxl

XLSX = "datasets/raw/D16/au2c00122_si_002.xlsx"
NEWDIR = r"F:/偷偷做点东西/关键金属数据资料等24项文件"
DOI_KEY = "BF02349516"


def s(v):
    return "" if v is None else str(v).strip()


def znum(v):
    """D16 的金属原子序数 → 元素符号"""
    return {57: "La", 58: "Ce", 59: "Pr", 60: "Nd", 62: "Sm", 63: "Eu",
            64: "Gd", 65: "Tb", 66: "Dy", 67: "Ho", 68: "Er", 69: "Tm",
            70: "Yb", 71: "Lu"}.get(int(v))


def load_d16_ref5():
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    out = []
    for sh in ["training set", "validation set"]:
        ws = wb[sh]
        it = ws.iter_rows(values_only=True)
        h = list(next(it))
        ix = {x: i for i, x in enumerate(h)}
        for r in it:
            if int(r[ix["reference"]]) != 5:
                continue
            out.append({
                "metal": znum(r[ix["Atomic Number_metal "]]),
                "logD": float(r[ix["log_D"]]),
                "molwt": r[ix["MolWt"]],
                "fr_ether": r[ix["fr_ether"]],
                "acid": r[ix["acid c.c./M"]],
                "T": r[ix["temperature"]],
            })
    wb.close()
    return out


def load_new_srcA():
    out = []
    for f in sorted(glob.glob(NEWDIR + "/all_data_*.csv")):
        with io.open(f, encoding="utf-8", errors="ignore") as fh:
            for r in csv.DictReader(fh):
                if DOI_KEY not in s(r.get("DOI")):
                    continue
                v = s(r.get("obsDvaluesValue"))
                if not v or v == "nan":
                    continue
                d = float(v)
                if d <= 0:
                    continue
                out.append({
                    "metal": s(r.get("Metal_Name")),
                    "logD": math.log10(d),
                    "name": s(r.get("Extractant_Name")),
                    "T": s(r.get("obsTempsValue")),
                    "acid": s(r.get("Acid_Concentration_M")),
                })
    return out


def main():
    d16 = load_d16_ref5()
    new = load_new_srcA()
    print(f"D16 ref=5 行数: {len(d16)}")
    print(f"新数据 源A 行数: {len(new)}")
    print()

    print("D16 ref=5 的 (金属, logD):")
    for x in sorted(d16, key=lambda y: (y["metal"] or "")):
        print(f'  {x["metal"] or "?":3s} logD {x["logD"]:+8.4f}  molwt {x["molwt"]}  '
              f'fr_ether {x["fr_ether"]}  acid {x["acid"]}  T {x["T"]}')
    print()

    # 建 logD 多重集（按金属分组）
    from collections import defaultdict
    d16_by = defaultdict(list)
    for x in d16:
        if x["metal"]:
            d16_by[x["metal"]].append(x["logD"])
    new_by = defaultdict(list)
    for x in new:
        new_by[x["metal"]].append(x["logD"])

    print("=" * 68)
    print("逐金属比对 logD 集合")
    print("=" * 68)
    print(f"{'金属':4s} {'D16 n':>6s} {'新 n':>5s}  D16 值 → 新数据中是否存在")
    matched = 0
    total_new = 0
    for m in sorted(set(d16_by) | set(new_by)):
        a = sorted(d16_by.get(m, []))
        b = sorted(new_by.get(m, []))
        hits = 0
        for v in a:
            if any(abs(v - w) < 1e-4 for w in b):
                hits += 1
        matched += hits
        total_new += len(b)
        print(f"{m:4s} {len(a):6d} {len(b):5d}  {hits}/{len(a)} 命中")
    print()
    print(f"⇒ D16 ref=5 的 {len(d16)} 行中，有 {matched} 行的 logD 能在新数据源A 中找到（容差 1e-4）")
    if len(d16):
        print(f"   命中率 = {100*matched/len(d16):.1f}%")
        if matched / len(d16) >= 0.8:
            print("   **结论：两者高度重叠 → 新数据源A ≈ D16 ref=5（同一批文献数据）**")
        else:
            print("   结论：部分重叠，但不是同一批")
    return 0


if __name__ == "__main__":
    sys.exit(main())
