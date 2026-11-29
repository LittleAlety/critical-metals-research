#!/usr/bin/env python3
# W49 「桥接醚 vs 侧链醚」能否在 R06 里区分？
#
# ## 口径卡
# 1. 量      ：方向（ΔlogD 符号）+ 可用描述符
# 2. 比较方向：ΔlogD > +0.02 轻；< −0.02 重
# 3. 符号约定：无反向
# 4. 统计    ：描述统计 + 子组比较；无显著性检验（子组太小）
# 5. 来源    ：R06（D16）training+validation set
# 6. 独立 n  ：配体 / 键
# 7. 阈值    ：ΔlogD 阈值 0.02
#
# 动机（W43 §6 留下的假设）：
#   「桥接醚（-CH2-O-CH2-，DGA 型）vs 侧链醚（烷氧基，DMDOHEMA 型）」
#   可能是比「有醚/无醚」更精确的变量。
#
#   问题：**R06 的 208 个 RDKit 描述符里，有没有能区分醚位置的？**
#
#   候选：
#     fr_ether     — 所有醚的总数（不区分位置）
#     fr_methoxy   — O-CH3（侧链醚的一种）
#     fr_C_O       — C-O 单键（含醚、醇）
#     EState/VSA   — 电拓扑/表面积分箱，可间接反映
#     NumRotatableBonds — 柔性（W34 已证与醚混杂）
#     MolWt        — W33 已用它做「大/小 MW」二分
#
# 依赖：openpyxl + stdlib

import os
import collections
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")
THRESH = 0.02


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
                el=r[I["Atomic Number_metal "]])
            for k in ["fr_amide", "fr_ether", "fr_Ar_N", "fr_methoxy", "fr_C_O",
                      "fr_C_O_noCOO", "fr_ester", "fr_ketone", "MolWt",
                      "NumRotatableBonds", "NumHeteroatoms", "NumHAcceptors",
                      "NumAromaticRings", "Kappa1", "BertzCT", "Chi0"]:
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

    # 只要「有醚的二酰胺」
    ether_amides = [fp for fp, d in fpd.items()
                    if d["fr_amide"] >= 2 and d["fr_ether"] > 0 and d["fr_Ar_N"] == 0]
    print("=" * 92)
    print("W49 「桥接醚 vs 侧链醚」能否在 R06 区分？")
    print("=" * 92)
    print("有醚的双酰胺配体数: %d" % len(ether_amides))

    # 先看可用描述符能否区分出子结构
    print()
    print("=== 候选描述符在「有醚双酰胺」上的分布 ===")
    print("%-22s%8s%8s%8s%8s" % ("描述符", ">0的数", "中位", "最小", "最大"))
    print("-" * 54)
    for k in ["fr_ether", "fr_methoxy", "fr_C_O", "fr_C_O_noCOO", "fr_ester",
              "fr_ketone", "NumRotatableBonds", "MolWt", "Kappa1", "BertzCT"]:
        v = [fpd[fp].get(k, 0.0) for fp in ether_amides]
        if not v:
            continue
        nz = sum(1 for x in v if x > 0)
        print("%-22s%8d%8.2f%8.2f%8.2f" % (
            k, nz, statistics.median(v), min(v), max(v)))

    # 关键检验：fr_methoxy 是否能分出侧链醚？
    print()
    print("=== 关键：fr_methoxy（O-CH3，侧链醚的一种）===")
    with_methoxy = [fp for fp in ether_amides if fpd[fp]["fr_methoxy"] > 0]
    without = [fp for fp in ether_amides if fpd[fp]["fr_methoxy"] == 0]
    print("  有 fr_methoxy: %d 个配体" % len(with_methoxy))
    print("  无 fr_methoxy: %d 个配体" % len(without))

    if with_methoxy and without:
        print()
        print("  ⚠ 但 fr_methoxy 只捕捉 O-CH3；DMDOHEMA 是 O-CH2-O 型侧链，")
        print("     未必被 fr_methoxy 捕捉。先看这两个子组的 MW 与 Δ：")
        print()
        print("  子组            n配体   MW中位    HW/HT 不能算，看描述符")

    # 用 ECFP 位做「子结构指纹」：找只在少数配体出现的位
    print()
    print("=" * 92)
    print("=== 用 ECFP 位做子结构探测 ===")
    print("=" * 92)
    bits = {}
    for fp in ether_amides:
        bits[fp] = set(i for i, v in enumerate(fp) if v)
    # 每个位在这批配体里出现的频率
    freq = collections.Counter()
    for fp in ether_amides:
        for b in bits[fp]:
            freq[b] += 1
    n = len(ether_amides)
    print("这批配体共用到 %d 个不同的 ECFP 位" % len(freq))
    # 找「多数有、少数无」的位（区分性位）
    common = [(b, c) for b, c in freq.items() if 0.4 * n < c < 0.95 * n]
    print("「多数有少数无」的位（40%%–95%% 频率）: %d 个" % len(common))
    print("（这些位可能对应「某类骨架特征」，但 ECFP 是哈希，**无法反查结构**）")

    # 用 ΔlogD 看这些位是否与方向相关
    pk = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
        pk[k][r["el"]].append(r["logD"])
    delta = collections.defaultdict(list)
    for k, p in pk.items():
        if 60 in p and 66 in p and k[1] in set(ether_amides):
            delta[k[1]].append(statistics.mean(p[60]) - statistics.mean(p[66]))
    delta = {fp: statistics.median(v) for fp, v in delta.items()}
    print()
    print("有 ΔlogD 数据的配体: %d / %d" % (len(delta), len(ether_amides)))

    # 若某位「有该位的配体 Δ 更负」，说明位与方向相关
    print()
    print("=== 与方向相关的 ECFP 位（top 8，按 |Δ差| 排序）===")
    print("%-8s%8s%10s%10s%10s" % ("位", "有位数", "有位的Δ", "无位的Δ", "差"))
    print("-" * 48)
    scored = []
    for b, c in common:
        yes = [delta[fp] for fp in delta if b in bits[fp]]
        no = [delta[fp] for fp in delta if b not in bits[fp]]
        if len(yes) >= 4 and len(no) >= 4:
            d = statistics.median(yes) - statistics.median(no)
            scored.append((b, len(yes), statistics.median(yes), statistics.median(no), d))
    for b, c, my, mn, d in sorted(scored, key=lambda x: -abs(x[4]))[:8]:
        print("%-8d%8d%+10.2f%+10.2f%+10.2f" % (b, c, my, mn, d))

    print()
    print("⚠ 局限：")
    print("  1. **ECFP 位是哈希，无法反查化学结构** ⇒ 即使找到相关位，也说不出是什么子结构。")
    print("  2. R06 没有 SMILES，无法算「桥接醚」的 SMARTS 匹配。")
    print("  3. fr_methoxy 只捕捉 O-CH3，不能代表所有侧链醚。")
    print("  4. 子组样本小，任何差异都可能只是噪声。")
    print("  5. 这是探索性分析，未做多重比较校正（试了很多位）。")


if __name__ == "__main__":
    main()
