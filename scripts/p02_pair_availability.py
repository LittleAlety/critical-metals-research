#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P02 金属对比较：从两个已审计数据源实测计算同条件配对数量。

## 为什么这样做
P02 PROMPT 要求对每个候选金属对评分，其中「同条件配对数据」权重 20%，
且明确警告「不得虚高」。所以本脚本**不引用任何估计值**，
只从已有审计文件（D01_audit.md / D16_audit.md）和原始数据重算。

## 口径卡
1. 量      ：同条件键内的金属配对（ΔlogD）
2. 比较方向：ΔlogD = logD(轻) − logD(重)；< 0 表示重稀土优先
3. 符号约定：无反向
4. 统计    ：计数 + 中位数
5. 来源    ：datasets/raw/D01/*.csv（MARIS, CC BY 4.0）
             datasets/raw/D16/au2c00122_si_002.xlsx（R06）
6. 独立 n  ：条件键（同配体同条件的行集合）
7. 阈值    ：键 = (配体, 浓度, pH/酸度, 温度, 相比)，缺项按源的实际能力降级

## 关键纪律
- **不跨源合并**：D01 与 R06 分别统计，绝不加总
- 每个数字都注明来自哪个源
- 缺失字段明确写「源不提供」，不填补

产物：outputs/p02/PAIR_DATA_AVAILABILITY.csv
"""
import csv
import os
import statistics
from collections import defaultdict

ROOT = r"F:/偷偷做点东西/Critical-Metals-Research-v0.2"
OUT = os.path.join(ROOT, "outputs", "p02")
D01 = os.path.join(ROOT, "datasets", "raw", "D01", "ree_lgD_pH_data_clean.csv")
D16 = os.path.join(ROOT, "datasets", "raw", "D16", "au2c00122_si_002.xlsx")

PAIRS = [("Pr", "Nd"), ("Tb", "Dy"), ("Nd", "Dy"), ("La", "Ce"),
         ("Eu", "Gd"), ("Gd", "Tb"), ("Er", "Ho"), ("Sm", "Eu"),
         ("Tm", "Yb"), ("La", "Nd"), ("Nd", "Sm"), ("Dy", "Ho")]


# ---------------------------------------------------------------- D01 / MARIS
def load_d01():
    """D01 列：group,subgroup,source_ref,extractant,concentration_M,pH,
    element,lgD,confidence,... （以实际表头为准）"""
    rows = []
    with open(D01, encoding="utf-8") as fh:
        rd = csv.DictReader(fh)
        cols = rd.fieldnames
        for r in rd:
            rows.append(r)
    return cols, rows


def d01_pairs():
    cols, rows = load_d01()
    # 条件键：extractant × concentration_M × pH（审计文件已确认这是可定义上界）
    # 实际列名：group_id,subgroup_id,extractant,concentration_M,ree,pH,lg_D,...
    def key(r):
        return (r.get("extractant", "").strip(),
                r.get("concentration_M", "").strip(),
                r.get("pH", "").strip())

    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        el = (r.get("ree") or "").strip()
        lg = (r.get("lg_D") or "").strip()
        if not el or not lg:
            continue
        try:
            v = float(lg)
        except ValueError:
            continue
        by[key(r)][el].append(v)

    out = {}
    for a, b in PAIRS:
        n = 0
        deltas = []
        for k, m in by.items():
            if a in m and b in m:
                n += 1
                deltas.append(statistics.mean(m[a]) - statistics.mean(m[b]))
        out[(a, b)] = {
            "pairs": n,
            "median_delta": statistics.median(deltas) if deltas else None,
            "keys_total": len(by),
        }
    return out, len(rows), len(by), cols


# ---------------------------------------------------------------- R06 / D16
def r06_pairs():
    import openpyxl
    wb = openpyxl.load_workbook(D16, read_only=True, data_only=True)
    rows = []
    for sheet in ["training set", "validation set"]:
        ws = wb[sheet]
        it = ws.iter_rows(values_only=True)
        hdr = list(next(it))
        I = {h: i for i, h in enumerate(hdr) if h}
        for r in it:
            if r[I["log_D"]] is None:
                continue
            rows.append({
                "fp": tuple(r[0:2048]),
                "acid": r[I["acid c.c./M"]],
                "T": r[I["temperature"]],
                "ra": r[I["volume ratio of solvent a"]],
                "rb": r[I["volume ratio of solvent b"]],
                "ligc": r[I["ligand c.c./mM"]],
                "logD": float(r[I["log_D"]]),
                "ref": r[I["reference"]],
                "el": r[I["Atomic Number_metal "]],
            })
    # 条件键必须含配体指纹（D16_audit 已证：漏了指纹会把不同配体混进同键）
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"], r["ligc"])
        by[k][r["el"]].append(r["logD"])

    Z = {"La": 57, "Ce": 58, "Pr": 59, "Nd": 60, "Sm": 62, "Eu": 63,
         "Gd": 64, "Tb": 65, "Dy": 66, "Ho": 67, "Er": 68, "Tm": 69,
         "Yb": 70, "Lu": 71}
    out = {}
    for a, b in PAIRS:
        za, zb = Z[a], Z[b]
        n = 0
        deltas = []
        for k, m in by.items():
            if za in m and zb in m:
                n += 1
                deltas.append(statistics.mean(m[za]) - statistics.mean(m[zb]))
        out[(a, b)] = {
            "pairs": n,
            "median_delta": statistics.median(deltas) if deltas else None,
            "keys_total": len(by),
        }
    return out, len(rows), len(by)


def main():
    os.makedirs(OUT, exist_ok=True)

    print("=" * 84)
    print("P02 同条件配对数据可得量（实测，两源分别统计，不合并）")
    print("=" * 84)

    d01, d01_rows, d01_keys, cols = d01_pairs()
    print(f"\nD01 / MARIS: {d01_rows} 行，条件键 {d01_keys} 个")
    print(f"  条件键定义 = extractant × concentration_M × pH")
    print(f"  ⚠ 温度/相比/离子强度：源不提供（见 D01_audit.md §3.1）")

    r06, r06_rows, r06_keys = r06_pairs()
    print(f"\nR06 / D16: {r06_rows} 行，条件键 {r06_keys} 个")
    print(f"  条件键定义 = ref × 配体指纹 × 酸度 × 温度 × 相比 × 配体浓度")
    print(f"  ⚠ 离子强度：源不提供")

    print("\n" + "=" * 84)
    print(f"{'金属对':10}{'D01配对数':>12}{'D01 Δ中位':>12}{'R06配对数':>12}{'R06 Δ中位':>12}")
    print("-" * 60)
    rows_out = []
    for a, b in PAIRS:
        k = (a, b)
        d1 = d01[k]
        r6 = r06[k]
        def fmt(x):
            return "—" if x is None else f"{x:+.2f}"
        print(f"{a+'/'+b:10}{d1['pairs']:>12}{fmt(d1['median_delta']):>12}"
              f"{r6['pairs']:>12}{fmt(r6['median_delta']):>12}")
        rows_out.append({
            "pair": f"{a}/{b}",
            "d01_pairs": d1["pairs"],
            "d01_median_delta": "" if d1["median_delta"] is None else round(d1["median_delta"], 3),
            "r06_pairs": r6["pairs"],
            "r06_median_delta": "" if r6["median_delta"] is None else round(r6["median_delta"], 3),
            "max_single_source": max(d1["pairs"], r6["pairs"]),
            "sources_with_data": sum(1 for x in (d1["pairs"], r6["pairs"]) if x > 0),
        })

    dst = os.path.join(OUT, "PAIR_DATA_AVAILABILITY.csv")
    with open(dst, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows_out[0].keys()),
                           quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows_out)

    print(f"\n→ {dst}")
    print("\n关键提醒：")
    print("  1. **两源不可相加** —— D01 与 R06 无共享配体标识符（D16_audit 已证）")
    print("  2. **配对数据最多的对，不等于最适合研究的对** —— 还须看条件覆盖与机制清晰度")
    print("  3. 有些对在单源里有几十对，但**来自同一篇论文**，独立样本量远小于配对数")


if __name__ == "__main__":
    main()
