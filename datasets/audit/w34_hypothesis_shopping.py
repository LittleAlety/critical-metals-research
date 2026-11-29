#!/usr/bin/env python3
# W34 「假说购物」自检：随便切一刀会不会也显著？
#
# ## 口径卡
# 1. 量      ：logD；ΔlogD = mean(logD_Nd) − mean(logD_Dy)
# 2. 比较方向：ΔlogD > 0.02 ⇒ Nd 优先
# 3. 符号约定：无反向
# 4. 统计    ：按 ref 聚类的置换检验（每个切分都算一次）
# 5. 来源    ：R06（D16）
# 6. 独立 n  ：ref
# 7. 阈值    ：ΔlogD 阈值 0.02；置换 1000 次
#
# 动机：
#   我在本项目里换了几次假说（给体数 → 有醚/无醚 → 五类 → 二分）。
#   这有「假说购物」的风险：多试几次，总会有一个显著。
#
#   自检方法：**用无意义的切分做同样的检验**。
#   若「按分子量中位数切」「按重原子数切」「随机切」也显著
#   ⇒ 我的「醚氧」切分没有特殊性。
#   若只有「醚氧」显著 ⇒ 有真信号。
#
# 依赖：openpyxl + stdlib + numpy

import os
import collections
import statistics

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")
N_PERM = 1000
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
                el=r[I["Atomic Number_metal "]])
            for k in ["fr_amide", "fr_ether", "MolWt", "HeavyAtomCount",
                      "NumRotatableBonds", "NumHeteroatoms", "NumAromaticRings"]:
                v = r[I[k]] if k in I else 0
                try:
                    d[k] = float(v) if v is not None else 0.0
                except (TypeError, ValueError):
                    d[k] = 0.0
            rows.append(d)
    return rows


def cluster_perm(obs, stat, rng):
    """obs: [(ref, group, delta)]；按 ref 置换组标签"""
    refgrp = {}
    byref = collections.defaultdict(list)
    for r, g, d in obs:
        byref[r].append((g, d))
    for r, v in byref.items():
        gs = [g for g, _ in v]
        refgrp[r] = max(set(gs), key=gs.count)
    refs = list(refgrp)
    labels = [refgrp[r] for r in refs]
    null = []
    for _ in range(N_PERM):
        perm = rng.permutation(labels)
        m = dict(zip(refs, perm))
        a = [d for r, g, d in obs if m[r] == m[refs[0]]]
        b = [d for r, g, d in obs if m[r] != m[refs[0]]]
        if len(a) < 3 or len(b) < 3:
            continue
        null.append(statistics.median(a) - statistics.median(b))
    return np.array(null)


def main():
    rows = load()
    fpd = {}
    for r in rows:
        fpd.setdefault(r["fp"], r)

    # 只看二酰胺
    diam = {fp: d for fp, d in fpd.items() if d["fr_amide"] >= 2}
    print("=" * 92)
    print("W34 「假说购物」自检：随便切一刀会不会也显著？")
    print("=" * 92)
    print("二酰胺配体数:", len(diam))
    print("Nd/Dy，按 ref 聚类置换 %d 次\n" % N_PERM)

    pk = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
        pk[k][r["el"]].append(r["logD"])
    obs_all = []
    for k, p in pk.items():
        if 60 in p and 66 in p and k[1] in diam:
            obs_all.append((k[0], k[1], statistics.mean(p[60]) - statistics.mean(p[66])))
    print("观测数（二酰胺，Nd/Dy）:", len(obs_all))
    print()

    # 候选切分
    def split_by(pred, name):
        obs = [(r, "A" if pred(diam[fp]) else "B", d) for r, fp, d in obs_all]
        na = sum(1 for _, g, _ in obs if g == "A")
        nb = len(obs) - na
        if na < 5 or nb < 5:
            return None
        a = [d for _, g, d in obs if g == "A"]
        b = [d for _, g, d in obs if g == "B"]
        return (name, na, nb, statistics.median(a), statistics.median(b),
                statistics.median(a) - statistics.median(b), obs)

    med_mw = statistics.median([d["MolWt"] for d in diam.values()])
    med_ha = statistics.median([d["HeavyAtomCount"] for d in diam.values()])
    med_rb = statistics.median([d["NumRotatableBonds"] for d in diam.values()])
    med_ht = statistics.median([d["NumHeteroatoms"] for d in diam.values()])

    cands = [
        ("**醚氧（我的假说）**", lambda d: d["fr_ether"] > 0),
        ("分子量 ≥ 中位", lambda d: d["MolWt"] >= med_mw),
        ("重原子数 ≥ 中位", lambda d: d["HeavyAtomCount"] >= med_ha),
        ("可旋转键 ≥ 中位", lambda d: d["NumRotatableBonds"] >= med_rb),
        ("杂原子数 ≥ 中位", lambda d: d["NumHeteroatoms"] >= med_ht),
        ("芳环数 > 0", lambda d: d["NumAromaticRings"] > 0),
    ]

    rng = np.random.default_rng(SEED)
    print("%-24s%6s%6s%10s%10s%10s%9s" % (
        "切分方式", "nA", "nB", "Δ(A)", "Δ(B)", "Δ差", "p"))
    print("-" * 80)
    results = []
    for name, pred in cands:
        r = split_by(pred, name)
        if r is None:
            continue
        name, na, nb, da, db, diff, obs = r
        null = cluster_perm(obs, None, rng)
        if len(null) < 50:
            p = float("nan")
        else:
            p = float((null <= diff).mean())
        results.append((name, diff, p))
        print("%-24s%6d%6d%+10.3f%+10.3f%+10.3f%9.4f%s" % (
            name, na, nb, da, db, diff, p,
            "  **显著**" if (not np.isnan(p) and p < 0.05) else ""))

    # 随机切分对照
    print()
    print("随机切分（20 次，每次随机一半配体标为 A）:")
    fps = list(diam)
    prands = []
    for t in range(20):
        half = set(rng.choice(fps, size=len(fps) // 2, replace=False))
        obs = [(r, "A" if fp in half else "B", d) for r, fp, d in obs_all]
        a = [d for _, g, d in obs if g == "A"]
        b = [d for _, g, d in obs if g == "B"]
        if len(a) < 5 or len(b) < 5:
            continue
        null = cluster_perm(obs, None, rng)
        if len(null) < 50:
            continue
        diff = statistics.median(a) - statistics.median(b)
        prands.append(float((null <= diff).mean()))
    if prands:
        print("  p 的中位 %.3f，范围 %.3f–%.3f" % (
            statistics.median(prands), min(prands), max(prands)))
        print("  p<0.05 的比例: %d/%d" % (sum(1 for x in prands if x < 0.05), len(prands)))

    print()
    print("=" * 92)
    print("判读")
    print("=" * 92)
    sig = [n for n, d, p in results if not np.isnan(p) and p < 0.05]
    print("  显著的切分:", sig if sig else "无")
    print()
    if len(sig) == 1 and "醚氧" in sig[0]:
        print("  ⇒ **只有「醚氧」显著** ⇒ 不是随便切一刀就有的结果，H_ether 有真信号。")
    elif len(sig) >= 3:
        print("  ⇒ **多个无意义切分也显著** ⇒ 这是「假说购物」的征兆，醚氧不特殊。")
    else:
        print("  ⇒ 部分切分也显著，需谨慎解读。")

    print()
    print("⚠ 局限：")
    print("  1. 候选切分不是全部可能的切分（只试了 6 种）。")
    print("  2. 每个切分内 nA/nB 不同，功效不同。")
    print("  3. 未做多重比较校正（但本检視的目的是看「特异性」，不是「显著性」）。")


if __name__ == "__main__":
    main()
