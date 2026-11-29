#!/usr/bin/env python3
# W12 调和 W11（换萃取剂方向 100% 一致）与 R06（Nd/Dy 30/28 近平衡）
#
# 矛盾：
#   W11：同一条件（0.1 M HCl）下，HDEHP vs EHEHPA 在 91/91 对上方向完全一致。
#        甚至 Aliquat 336（阴离子交换，机制完全不同）也与两者同向（Table 3.10，13 个相邻对）。
#        ⇒ 方向似乎由金属对本身决定，与萃取剂无关。
#
#   R06：Nd/Dy 的多数类基线只有 51.7%（30 正 / 28 负）⇒ 横跨 93 个配体，方向几乎对半分。
#
# 若 W11 对，那 R06 的 30/28 从哪来？三个假设：
#   H1 **约定不一致**：不同论文用 D_Nd/D_Dy 或 D_Dy/D_Nd，导致符号随机化。
#   H2 **条件驱动**：方向由酸度/溶剂等条件决定，不由配体决定。
#   H3 **真实机制差异**：不同配体族确实翻转方向。
#
# 检验：
#   H1 若真 ⇒ 同论文内方向应高度一致（符号per paper固定），跨论文随机。
#            这正是 W5 观察到的（族内纯同向 72% vs 零模型 25%）！
#   H2 若真 ⇒ 按酸度分组，组内方向应比按配体分组更一致。
#   H3 若真 ⇒ 按配体分组（控制条件后）仍有差异。
#
# 本文件把 R06 的 Nd/Dy 方向分别按 ref / 酸度分组，比较组内一致率。
# **关键：用原始 log_D 直接算，不经过任何报告的 SF**（避免约定问题）。
#
# 依赖：numpy + openpyxl + stdlib

import os
import collections
import statistics

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

PAIRS = [(60, 66, "Nd/Dy"), (57, 58, "La/Ce"), (59, 60, "Pr/Nd"), (64, 65, "Gd/Tb")]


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
            rows.append(dict(
                fp=tuple(r[0:2048]), ref=r[I["reference"]],
                acid=r[I["acid c.c./M"]], T=r[I["temperature"]],
                ra=r[I["volume ratio of solvent a"]], rb=r[I["volume ratio of solvent b"]],
                logD=float(r[I["log_D"]]), el=r[I["Atomic Number_metal "]]))
    return rows


def main():
    rows = load()
    print("=" * 92)
    print("W12 调和：R06 的 Nd/Dy 近平衡 vs W11 的 100% 一致")
    print("=" * 92)
    print("用原始 log_D 直接算 ΔlogD，不经过任何报告的 SF（避免约定问题）\n")

    for a, b, nm in PAIRS:
        pk = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in rows:
            k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
            pk[k][r["el"]].append(r["logD"])
        obs = []
        for k, p in pk.items():
            if a in p and b in p:
                obs.append((k[0], k[2], statistics.mean(p[a]) - statistics.mean(p[b]), k[1]))
        if len(obs) < 10:
            continue
        pos = sum(1 for o in obs if o[2] > 0.02)
        neg = sum(1 for o in obs if o[2] < -0.02)
        base = max(pos, neg) / (pos + neg) if (pos + neg) else float("nan")

        print(f"### {nm}  n={len(obs)}  基线 {base:.1%}（{pos} 正 / {neg} 负）")

        # 按 ref 分组
        byref = collections.defaultdict(list)
        for ref, acid, d, fp in obs:
            byref[ref].append(d)
        # 按酸度分组
        byacid = collections.defaultdict(list)
        for ref, acid, d, fp in obs:
            byacid[round(acid, 2) if acid is not None else None].append(d)

        def pure_rate(groups, minsize=2):
            g = {k: v for k, v in groups.items() if len(v) >= minsize}
            if not g:
                return float("nan"), 0, 0
            pure = sum(1 for v in g.values()
                       if len({1 if x > 0.02 else 0 for x in v if abs(x) > 0.02}) <= 1)
            return pure / len(g), pure, len(g)

        r_ref, p_ref, n_ref = pure_rate(byref)
        r_acid, p_acid, n_acid = pure_rate(byacid)

        # 零模型
        p_pos = pos / (pos + neg) if (pos + neg) else 0.5
        def expected(minsize=2):
            tot = 0.0
            cnt = 0
            for grp in (byref, byacid):
                g = {k: [x for x in v if abs(x) > 0.02] for k, v in grp.items()}
                g = {k: v for k, v in g.items() if len(v) >= minsize}
                for v in g.values():
                    tot += p_pos ** len(v) + (1 - p_pos) ** len(v)
                    cnt += 1
            return tot / cnt if cnt else float("nan")

        print(f"  按 ref 分组：  {p_ref}/{n_ref} = {r_ref:.0%} 纯同向")
        print(f"  按酸度分组：   {p_acid}/{n_acid} = {r_acid:.0%} 纯同向")
        print()

    print("=" * 92)
    print("判读")
    print("=" * 92)
    print("  H1（约定不一致）：同论文内方向高度一致 ⇒ 每篇论文用固定符号，跨论文可能不同")
    print("  H2（条件驱动）  ：按酸度分组比按 ref 分组更一致")
    print("  H3（机制差异）  ：两者都不能解释，需更细的配体化学特征")
    print()
    print("⚠ 局限：")
    print("  1. `reference` 是论文编号，同一论文可能报多个配体/条件。")
    print("  2. 酸度值在不同论文间不可比（不同萃取剂的最优酸度不同）。")
    print("  3. **未检验 H1 的直接证据**：需要看原文 SF 的定义方向——本项目无法获取所有原文。")
    print("  4. W11 的两表同源于 Bautista 1995 手册章节，可能存在共同约定。")


if __name__ == "__main__":
    main()
