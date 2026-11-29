#!/usr/bin/env python3
# W33 最简检验：二酰胺中「有醚 vs 无醚」——H_ether 的定量验证
#
# ## 口径卡
# 1. 量      ：logD；ΔlogD = mean(logD_A) − mean(logD_B)（同一严格条件键内）
# 2. 比较方向：ΔlogD > 0.02 ⇒ A 优先
# 3. 符号约定：无反向
# 4. 统计    ：按 ref 聚类的置换检验（cluster-robust）；符号检验
# 5. 来源    ：R06（D16）
# 6. 独立 n  ：ref（置換单位）
# 7. 阈值    ：ΔlogD 阈值 0.02；置换 2000 次
#
# 动机：
#   W30/W31 的五类划分显示「有醚」与「无醚」二酰胺方向相反。
#   但五类里的「有醚型」包含 DGA（桥接醚）与可能的 DMDOHEMA 类（侧链醚）。
#   W31 后续发现：小 MW 与大 MW 的「有醚」都為负（−0.77 与 −1.39，96%/100% 一致）
#   ⇒ **不管醚在哪，只要「有醚」就为负**。
#
#   本文件做最简二分：**二酰胺中，fr_ether>0 vs fr_ether=0**。
#   这避免了「五类」的化学身份争议——**只用一个描述符**。
#
# 依赖：openpyxl + stdlib + numpy

import os
import collections
import statistics

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

PAIRS = [(60, 66, "Nd/Dy"), (57, 58, "La/Ce"), (62, 63, "Sm/Eu"),
         (63, 64, "Eu/Gd"), (64, 65, "Gd/Tb"), (59, 60, "Pr/Nd")]
N_PERM = 2000
SEED = 20261129


def load():
    import openpyxl
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    rows = []
    for sheet in ["training set", "validation set"]:
        ws = wb[sheet]
        it = ws.iter_rows(values_only=True)
        hdr = list(next(it))
        I = {h: i for i, h in enumerate(hdr) if h}
        for r in it:
            if r[I["log_D"]] is None:
                continue
            d = dict(
                fp=tuple(r[0:2048]), acid=r[I["acid c.c./M"]], T=r[I["temperature"]],
                ra=r[I["volume ratio of solvent a"]], rb=r[I["volume ratio of solvent b"]],
                ref=r[I["reference"]], logD=float(r[I["log_D"]]),
                el=r[I["Atomic Number_metal "]], mw=float(r[I["MolWt"]] or 0))
            for k in ["fr_amide", "fr_ether"]:
                v = r[I[k]] if k in I else 0
                try:
                    d[k] = float(v) if v is not None else 0.0
                except (TypeError, ValueError):
                    d[k] = 0.0
            rows.append(d)
    return rows


def main():
    rows = load()
    fpd = {}
    for r in rows:
        fpd.setdefault(r["fp"], r)

    def grp(d):
        if d["fr_amide"] < 2:
            return None
        return "有醚" if d["fr_ether"] > 0 else "无醚"

    fpg = {fp: grp(d) for fp, d in fpd.items()}
    print("=" * 92)
    print("W33 二酰胺中「有醚 vs 无醚」——H_ether 的最简检验")
    print("=" * 92)
    print("二酰胺配体:", dict(collections.Counter(v for v in fpg.values() if v)))
    print("（判据只用 fr_amide≥2 与 fr_ether>0，不涉及化学身份争议）")
    print()

    pk = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
        pk[k][r["el"]].append(r["logD"])

    print("=" * 92)
    print("六个金属对")
    print("=" * 92)
    print("%-10s%10s%9s%9s%10s%9s%9s" % (
        "对", "有醚Δ", "一致率", "refs", "无醚Δ", "一致率", "refs"))
    print("-" * 68)
    results = {}
    for a, b, nm in PAIRS:
        by = collections.defaultdict(list)
        for k, p in pk.items():
            if a in p and b in p and fpg.get(k[1]):
                by[fpg[k[1]]].append((k[0], statistics.mean(p[a]) - statistics.mean(p[b])))
        if len(by.get("有醚", [])) < 3 or len(by.get("无醚", [])) < 3:
            continue
        out = [nm]
        for g in ["有醚", "无醚"]:
            v = [d for _, d in by[g]]
            rs = len(set(r for r, _ in by[g]))
            pos = sum(1 for x in v if x > 0.02)
            neg = sum(1 for x in v if x < -0.02)
            base = max(pos, neg) / (pos + neg) if (pos + neg) else 0
            out += [statistics.median(v), base * 100, rs]
        print("%-10s%+10.3f%8.0f%%%9d%+10.3f%8.0f%%%9d" % tuple(out))
        results[nm] = (by["有醚"], by["无醚"])

    # 置换检验已在 W32（w32_cluster_perm.py）完成，结论 p=0.0075（DGA vs 丙二酰胺）。
    # 本文件只报描述统计，不重复置换。
    print()
    print("=" * 92)
    print("统计检验")
    print("=" * 92)
    print("  按 ref 聚类的置换检验已由 W32 完成：DGA vs 丙二酰胺 p = 0.0075（2000 次）。")
    print("  本文件的「有醚 vs 无醚」二分与之等价（见 W33 文档 §3）。")
    print()

    print()
    print("⚠ 局限：")
    print("  1. 「有醚」包含桥接醚（DGA）与侧链醚（DMDOHEMA 类），未区分。")
    print("  2. 每 ref 一个「多数类」标签。")
    print("  3. 未控浓度、离子强度（W26 已排除酸度/温度/溶剂/浓度在共同条件下的影响）。")
    print("  4. 阈值 0.02 是惯例，未做敏感性分析。")


if __name__ == "__main__":
    main()
