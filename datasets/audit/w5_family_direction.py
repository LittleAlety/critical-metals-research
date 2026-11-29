#!/usr/bin/env python3
# W5 R06 上的「族内 vs 族间」方向一致性
#
# W4 在 D22 上发现：同一配体族内方向 0/6 翻转，全部符合镧系序。
# 但 R06 的 Nd/Dy 多数类基线只有 51.7%（近平衡）——说明 R06 里有大量方向变化。
#
# 关键问题：R06 的方向变化是「族内」还是「族间」？
#   若族内稳定、族间变化 ⇒ 子问题 A（族内方向）在 R06 上也成立，且只需族标签
#   若族内也多变       ⇒ 有机磷体系更混乱，需另找原因
#
# 族标签的代理：`reference`（同一篇论文通常研究同族配体）。
#   这是代理，不是结构聚类——已在 DEC-029 记录结构聚类的链式问题。
#
# 依赖：openpyxl + stdlib

import os
import collections
import statistics
from itertools import combinations

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

AN = {57: "La", 58: "Ce", 59: "Pr", 60: "Nd", 62: "Sm", 63: "Eu", 64: "Gd",
      65: "Tb", 66: "Dy", 67: "Ho", 68: "Er", 69: "Tm", 70: "Yb", 71: "Lu"}
PAIRS = [(60, 66, "Nd/Dy"), (59, 60, "Pr/Nd"), (64, 65, "Gd/Tb"),
         (57, 58, "La/Ce"), (60, 65, "Nd/Tb"), (65, 66, "Tb/Dy")]


def load():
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
            rows.append(dict(
                fp=tuple(r[0:2048]), lig=r[I["ligand c.c./mM"]],
                acid=r[I["acid c.c./M"]], T=r[I["temperature"]],
                ra=r[I["volume ratio of solvent a"]], rb=r[I["volume ratio of solvent b"]],
                logD=float(r[I["log_D"]]), ref=r[I["reference"]],
                el=r[I["Atomic Number_metal "]]))
    return rows


def main():
    rows = load()
    print("=" * 92)
    print("W5 R06 上的「族内 vs 族间」方向一致性")
    print("=" * 92)
    print("族标签代理 = reference（同一篇论文通常研究同族配体）")
    print("⚠ 这是代理，不是结构聚类（DEC-029 已记结构聚类的链式问题）\n")

    # 每 (ref, fp) 的 ΔlogD
    def collect(a, b):
        pk = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in rows:
            k = (r["ref"], r["fp"], r["lig"], r["acid"], r["T"], r["ra"], r["rb"])
            pk[k][r["el"]].append(r["logD"])
        out = []  # (ref, delta)
        for k, p in pk.items():
            if a in p and b in p:
                out.append((k[0], statistics.mean(p[a]) - statistics.mean(p[b])))
        return out

    print(f"{'对':8} {'总键':>5} {'族数':>5} {'族内同向族':>10} {'族内混向族':>10} "
          f"{'族内纯族占比':>12}  整体基线")
    print("-" * 88)
    summary = []
    for a, b, nm in PAIRS:
        obs = collect(a, b)
        if len(obs) < 10:
            print(f"{nm:8} 观测不足 {len(obs)}")
            continue
        byref = collections.defaultdict(list)
        for ref, d in obs:
            byref[ref].append(d)
        # 只算有 >=2 个键的族
        multi = {k: v for k, v in byref.items() if len(v) >= 2}
        pure = mixed = 0
        for k, v in multi.items():
            signs = {"+" if x > 0.02 else "-" for x in v if abs(x) > 0.02}
            if len(signs) <= 1:
                pure += 1
            else:
                mixed += 1
        nf = pure + mixed
        pos = sum(1 for _, d in obs if d > 0.02)
        neg = sum(1 for _, d in obs if d < -0.02)
        base = max(pos, neg) / (pos + neg) if (pos + neg) else float("nan")
        pct = pure / nf if nf else float("nan")
        print(f"{nm:8} {len(obs):5} {nf:5} {pure:10} {mixed:10} "
              f"{pct:11.0%}  {base:8.1%}")
        summary.append((nm, len(obs), nf, pure, mixed, pct, base))

    print("\n" + "=" * 92)
    print("汇总与判定")
    print("=" * 92)
    if summary:
        pcts = [s[5] for s in summary if not (s[5] != s[5])]
        bases = [s[6] for s in summary if not (s[6] != s[6])]
        print(f"  族内纯同向族的占比（中位，跨 {len(summary)} 个对）: {statistics.median(pcts):.0%}")
        print(f"  整体多数类基线（中位）: {statistics.median(bases):.1%}")
        print()
        # 关键对比：族内纯族的占比 vs 整体基线
        print("  **关键对比**：")
        print(f"    若族内稳定且族间变化 ⇒ 族内纯族占比应**远高于**整体基线")
        print(f"    实测：族内纯族中位 {statistics.median(pcts):.0%}，整体基线中位 {statistics.median(bases):.1%}")
        print()
        if statistics.median(pcts) > statistics.median(bases) + 0.15:
            print("  ⇒ **族内确实比整体更一致** ⇒ 「方向变化主要在族间」在 R06 上成立。")
            print("     子问题 A（族内方向）可用族标签解决，不需要结构模型。")
        elif statistics.median(pcts) < statistics.median(bases) - 0.05:
            print("  ⇒ **族内并布比整体更一致** ⇒ 同族配体之间方向也不稳。")
            print("     ⇒ 有机磷体系比菲罗啉更混乱，需要另找原因。")
        else:
            print("  ⇒ 族内一致性与整体基线相当 ⇒ 族标签不能解释方向变化。")

    # 逐族明细（Nd/Dy）
    print("\n" + "=" * 92)
    print("Nd/Dy 逐族明细（≥3 个键的族）")
    print("=" * 92)
    obs = collect(60, 66)
    byref = collections.defaultdict(list)
    for ref, d in obs:
        byref[ref].append(d)
    print(f"{'ref':>6} {'键数':>5} {'中位Δ':>8} {'正/负':>7}  方向")
    print("-" * 40)
    for ref, v in sorted(byref.items(), key=lambda x: -len(x[1])):
        if len(v) < 3:
            continue
        pos = sum(1 for x in v if x > 0.02)
        neg = sum(1 for x in v if x < -0.02)
        sd = "同向" if (pos == 0 or neg == 0) else "**混合**"
        print(f"{ref:>6} {len(v):5} {statistics.median(v):+8.3f} {pos:3}/{neg:<3}  {sd}")

    print("\n⚠ 局限：")
    print("  1. `reference` 是族代理，同一篇论文也可能研究不同骨架。")
    print("  2. 只有 45 个 ref，且多数族只有 1–2 个键 ⇒ 族内统计极弱。")
    print("  3. 族内「纯同向」在小样本下容易偶然成立（1–2 个键当然同向）。")
    print("     本文件只统计 ≥2 键的族，但仍不能排除该偏差。")
    print("  4. 与 D22 的 5 配体（同族）不可直接合并比较。")


if __name__ == "__main__":
    main()
