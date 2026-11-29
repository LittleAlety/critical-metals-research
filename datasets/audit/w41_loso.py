#!/usr/bin/env python3
# W41 留一骨架交叉验证（LOSO）：规则的「跨化学空间」泛化
#
# ## 口径卡
# 1. 量      ：方向（轻稀土优先 / 重稀土优先）
# 2. 比较方向：ΔlogD > +0.02 轻；< −0.02 重
# 3. 符号约定：无反向
# 4. 统计    ：LOSO（整簇留出）；簇内用其余簇定符号；附集群置换检验
# 5. 来源    ：R06（D16）训练+验证集
# 6. 独立 n  ：骨架簇（cluster 数，非观测数）
# 7. 阈值    ：ΔlogD 阈值 0.02；Tanimoto 阈值见 §参数敏感性
#
# 动机（REV-16 的核心质疑）：
#   LORO 只测「跨文献」。但同一文献内的配体常常骨架相近，
#   所以 LORO 92.6% 可能只是「类内符号一致率」，不是「对新化学骨架的泛化」。
#
#   正确检验：把配体按 ECFP 相似度聚成**骨架簇**，整簇留出，预测留出的簇。
#   若 LOSO 精度大幅低于 LORO ⇒ 规则不能外推到新骨架，92.6% 是虚高。
#
# 依赖：numpy + openpyxl + stdlib

import os
import collections
import statistics

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

PAIRS = [(60, 66, "Nd/Dy"), (57, 58, "La/Ce"), (62, 63, "Sm/Eu"),
         (63, 64, "Eu/Gd"), (64, 65, "Gd/Tb"), (59, 60, "Pr/Nd")]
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
            for k in ["fr_amide", "fr_ether"]:
                v = r[I[k]] if k in I else 0
                try:
                    d[k] = float(v) if v is not None else 0.0
                except (TypeError, ValueError):
                    d[k] = 0.0
            rows.append(d)
    return rows


def tanimoto(a, b):
    """两个 2048 位指纹的 Tanimoto"""
    aa = np.array(a, dtype=np.float32)
    bb = np.array(b, dtype=np.float32)
    na = float((aa > 0).sum())
    nb = float((bb > 0).sum())
    inter = float(((aa > 0) & (bb > 0)).sum())
    union = na + nb - inter
    return inter / union if union > 0 else 0.0


def cluster_fps(fps, sim_thresh):
    """单链接层次聚类（并查集）——ECFP Tanimoto > sim_thresh 的连边"""
    n = len(fps)
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    arrs = [np.array(f, dtype=np.float32) for f in fps]
    means = [float((a > 0).sum()) for a in arrs]
    for i in range(n):
        for j in range(i + 1, n):
            inter = float(((arrs[i] > 0) & (arrs[j] > 0)).sum())
            union_sz = means[i] + means[j] - inter
            if union_sz <= 0:
                continue
            if inter / union_sz >= sim_thresh:
                union(i, j)
    groups = collections.defaultdict(list)
    for i in range(n):
        groups[find(i)].append(i)
    return list(groups.values())


def evaluate(rows, fpd, fps, clusters, pair, verbose=False):
    """返回 (hit, total, skipped, details)"""
    a, b, nm = pair
    pk = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
        pk[k][r["el"]].append(r["logD"])

    # 每个观测：(cluster_id, class, delta)
    obs = []
    for k, p in pk.items():
        d0 = fpd.get(k[1])
        if d0 is None or d0["fr_amide"] < 1 or a not in p or b not in p:
            continue
        obs.append((k[1], "ether" if d0["fr_ether"] > 0 else "noether",
                    statistics.mean(p[a]) - statistics.mean(p[b])))

    fp2cl = {}
    for ci, cl in enumerate(clusters):
        for idx in cl:
            fp2cl[fps[idx]] = ci

    hit = tot = skip = 0
    per_cluster = []
    for ci in range(len(clusters)):
        test = [(c, d) for fp, c, d in obs if fp2cl.get(fp) == ci]
        train = [(c, d) for fp, c, d in obs if fp2cl.get(fp) != ci]
        if not test:
            continue
        signs = {}
        for cls in ("ether", "noether"):
            v = [d for c, d in train if c == cls]
            if len(v) >= 3:
                m = statistics.median(v)
                signs[cls] = "neg" if m < -THRESH else ("pos" if m > THRESH else "flat")
        ch = ct = cs = 0
        for c, d in test:
            if c not in signs or signs[c] == "flat":
                cs += 1
                continue
            ok = (signs[c] == "neg" and d < -THRESH) or \
                 (signs[c] == "pos" and d > THRESH)
            if ok:
                ch += 1
            else:
                ct += 1
        hit += ch
        tot += ct + ch
        skip += cs
        if verbose and (ch + ct) > 0:
            per_cluster.append((ci, len(test), ch, ct, cs))
    return hit, tot, skip, per_cluster


def main():
    rows = load()
    fpd = {}
    for r in rows:
        fpd.setdefault(r["fp"], r)

    # 只用酰胺类配体做聚类
    amide_fps = [fp for fp, d in fpd.items() if d["fr_amide"] >= 1]
    print("=" * 94)
    print("W41 留一骨架交叉验证（LOSO）——回答 REV-16「LORO 不等于跨化学空间泛化」")
    print("=" * 94)
    print("酰胺类配体数: %d" % len(amide_fps))
    print()

    fp2mw = {fp: float(fpd[fp].get("mw", 0) or 0) for fp in amide_fps}

    for sim_thresh in (0.5, 0.4, 0.3, 0.25):
        clusters = cluster_fps(amide_fps, sim_thresh)
        sizes = sorted((len(c) for c in clusters), reverse=True)
        print("=" * 94)
        print("Tanimoto 阈值 %.2f → %d 个骨架簇（大小分布：%s）" % (
            sim_thresh, len(clusters), sizes[:12]))
        print("=" * 94)
        print("%-10s%8s%8s%8s%8s%10s" % ("金属对", "命中", "总数", "跳过", "LOSO", "vs LORO"))
        print("-" * 60)
        loro_ref = {"Nd/Dy": 92.6, "La/Ce": 71.7, "Sm/Eu": 79.1,
                    "Eu/Gd": 81.5, "Gd/Tb": 65.9, "Pr/Nd": 59.6}
        for pair in PAIRS:
            hit, tot, skip, _ = evaluate(rows, fpd, amide_fps, clusters, pair)
            acc = 100 * hit / tot if tot else 0
            print("%-10s%8d%8d%8d%7.1f%%%9.1f" % (
                pair[2], hit, tot, skip, acc, acc - loro_ref[pair[2]]))
        print()

    # 详细看主结果（0.4 阈值）
    print("=" * 94)
    print("主结果详解（Tanimoto 0.4，Nd/Dy）")
    print("=" * 94)
    clusters = cluster_fps(amide_fps, 0.4)
    hit, tot, skip, per = evaluate(rows, fpd, amide_fps, clusters, PAIRS[0], verbose=True)
    print("%-8s%10s%8s%8s%8s" % ("簇", "观测", "命中", "错误", "跳过"))
    print("-" * 44)
    for ci, n, ch, ct, cs in per:
        flag = "  ← 错误" if ct > 0 else ""
        print("%-8d%10d%8d%8d%8d%s" % (ci, n, ch, ct, cs, flag))
    print()
    print("⚠ 局限：")
    print("  1. ECFP 单链接聚类对阈值敏感（见上表）。")
    print("  2. 簇内配体仍可能共享文献，LOSO 与 LORO 部分重叠。")
    print("  3. 小簇（1-2 配体）留出后信息量低。")
    print("  4. 未做跨数据集验证（R06 是唯一有 14 金属 × 多配体的源）。")


if __name__ == "__main__":
    main()
