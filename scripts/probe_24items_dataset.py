# -*- coding: utf-8 -*-
"""探查「关键金属数据资料等24项文件」目录的数据集（all_data_*.csv）。

CALIBER_CARD（zip 7 字段）
1. 量: 行数 / 独立 DOI 数 / 配体数 / 酸类型数 / D 值统计（无量纲 log10 或线性，见 §5）。
2. 比较方向: 不适用（这是数据探查，不做 A/B 比较）。
3. 符号约定: 原始 `obsDvaluesValue` 为**线性 D**（非 logD）；本脚本只做描述统计。
4. 统计: 仅计数、中位、范围；不做推断。
5. 来源: 本地目录 `F:/偷偷做点东西/关键金属数据资料等24项文件/all_data_<Metal>.csv`。
6. 独立 n: 独立单位 = **DOI（文献来源）**；行数不是独立实验数。
7. 阈值: 无显著性阈值；只报「非空率」与「唯一值计数」。

可复现: python scripts/probe_24items_dataset.py
"""
import collections
import csv
import glob
import io
import os
import statistics
import sys

DIR = r"F:/偷偷做点东西/关键金属数据资料等24项文件"


def s(v):
    return "" if v is None else str(v).strip()


def main():
    rows = []
    for f in sorted(glob.glob(os.path.join(DIR, "all_data_*.csv"))):
        with io.open(f, encoding="utf-8", errors="ignore") as fh:
            rows += list(csv.DictReader(fh))
    n = len(rows)
    print(f"总数据行: {n:,}")
    print()

    # 独立来源
    dois = {s(r.get("DOI")) for r in rows if s(r.get("DOI"))}
    print(f"独立 DOI（文献来源）: {len(dois)}")

    # 配体
    ex = {s(r.get("Extractant_Name")) for r in rows if s(r.get("Extractant_Name"))}
    print(f"不同配体名: {len(ex)}")

    # 酸
    ac = collections.Counter(s(r.get("Acid_Name")) for r in rows)
    print(f"酸类型（前 8）: {ac.most_common(8)}")
    print(f"  酸类型唯一值: {len(ac)}")

    # 溶剂
    sv = collections.Counter(s(r.get("Solvent_Name")) for r in rows)
    print(f"溶剂（前 6）: {sv.most_common(6)}")

    # 温度单位
    tu = collections.Counter(s(r.get("obsTempUnit")) for r in rows)
    print(f"温度单位: {tu.most_common(5)}")

    # D 值
    raw = [s(r.get("obsDvaluesValue")) for r in rows]
    num = []
    bad = 0
    for x in raw:
        if x in ("", "nan", "NaN"):
            continue
        try:
            num.append(float(x))
        except ValueError:
            bad += 1
    print()
    print(f"obsDvaluesValue 可解析: {len(num):,} / {n:,}"
          f"  （不可解析 {bad}，空 {n - len(num) - bad}）")
    if num:
        print(f"  D 值中位: {statistics.median(num):.4g}")
        print(f"  范围: [{min(num):.3g}, {max(num):.3g}]")
        print(f"  D>1000 的比例: {100*sum(1 for x in num if x > 1000)/len(num):.1f}%")
        print(f"  D<0.001 的比例: {100*sum(1 for x in num if x < 0.001)/len(num):.1f}%")

    # 金属
    mt = collections.Counter(s(r.get("Metal_Name")) for r in rows)
    print()
    print(f"金属分布（前 12）: {mt.most_common(12)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
