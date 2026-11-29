#!/usr/bin/env python3
# G3-④b 混杂排查：lift 与配体数的相关（ρ=+0.372）是不是致命问题？
#
# 上一步发现：
#   lift vs 配体数  ρ = +0.372   ← 这是混杂警告
#   lift vs 效应量  ρ = +0.143
#   lift vs 离散    ρ = +0.463
#
# 若 lift 主要来自「配体多 ⇒ 结构空间密 ⇒ kNN 更准」，
# 则 G2/G3 的结论就不是「结构编码选择性」，而是「样本多就好」。
#
# 必须做三件事：
#   T1 分层：按配体数分层，看层内 lift 是否仍 > 0
#   T2 配对控制：把每对与「配体数相近的对照组」比较
#   T3 置换零分布：在**同等样本量**下重算 null，看实测 lift 是否仍超
#
# 依赖：numpy + stdlib

import os
import collections
import statistics
from itertools import combinations

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

AN = {57: "La", 58: "Ce", 59: "Pr", 60: "Nd", 62: "Sm", 63: "Eu", 64: "Gd",
      65: "Tb", 66: "Dy", 67: "Ho", 68: "Er", 69: "Tm", 70: "Yb", 71: "Lu"}
ROBUST = {"Nd/Dy", "La/Ce", "Nd/Tb", "Gd/Tb"}   # G2 的 4 个稳健对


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
                fp=tuple(r[0:2048]), lig=r[I["ligand c.c./mM"]],
                acid=r[I["acid c.c./M"]], T=r[I["temperature"]],
                ra=r[I["volume ratio of solvent a"]], rb=r[I["volume ratio of solvent b"]],
                logD=float(r[I["log_D"]]), ref=r[I["reference"]],
                el=r[I["Atomic Number_metal "]]))
    return rows


def rank(v):
    order = np.argsort(v, kind="mergesort")
    r = np.empty(len(v)); i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        r[order[i:j + 1]] = (i + j) / 2.0 + 1
        i = j + 1
    return r


def spear(x, y):
    return float(np.corrcoef(rank(np.asarray(x)), rank(np.asarray(y)))[0, 1])


def main():
    rows = load()
    fp2rows = collections.defaultdict(list)
    for r in rows:
        fp2rows[r["fp"]].append(r)
    ligs = list(fp2rows.keys())
    n = len(ligs)
    X = np.array(ligs, dtype=np.float64)
    sums = X.sum(axis=1); D = X @ X.T
    S = np.zeros((n, n))
    for i in range(n):
        for j in range(i, n):
            u = sums[i] + sums[j] - D[i, j]
            S[i, j] = S[j, i] = D[i, j] / u if u > 0 else 0.0

    def lig_delta(fp, a, b):
        pk = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in fp2rows[fp]:
            k = (r["ref"], r["lig"], r["acid"], r["T"], r["ra"], r["rb"])
            pk[k][r["el"]].append(r["logD"])
        ds = [statistics.mean(p[a]) - statistics.mean(p[b])
              for p in pk.values() if a in p and b in p]
        return statistics.mean(ds) if ds else None

    def eval_pair(a, b, rng=None):
        """返回 (lift, acc, base, n_lig, y, Ssub) ；rng 给定时做置换 null"""
        vals = {}
        for i, fp in enumerate(ligs):
            d = lig_delta(fp, a, b)
            if d is not None:
                vals[i] = d
        if len(vals) < 10:
            return None
        idxs = np.array(sorted(vals))
        y = np.array([vals[i] for i in idxs])
        if rng is not None:
            y = y[rng.permutation(len(y))]
        Ssub = S[np.ix_(idxs, idxs)]
        pos = int((y > 0.02).sum()); neg = int((y < -0.02).sum())
        if pos + neg == 0:
            return None
        base = max(pos, neg) / (pos + neg)
        best = None
        for k in (1, 3, 5, 7):
            h = t = 0
            for p in range(len(y)):
                tr = np.delete(np.arange(len(y)), p)
                sims = Ssub[p, tr]
                o = np.argsort(-sims)[:k]
                w = sims[o]
                pred = float(np.dot(w, y[tr][o]) / w.sum()) if w.sum() > 0 else y[tr].mean()
                if abs(pred) > 0.02 and abs(y[p]) > 0.02:
                    t += 1
                    if np.sign(pred) == np.sign(y[p]):
                        h += 1
            acc = h / t if t else 0.0
            if best is None or acc > best[1]:
                best = (k, acc, h, t)
        k, acc, h, t = best
        if t < 10:
            return None
        return dict(name=f"{AN[a]}/{AN[b]}", lift=acc - base, acc=acc, base=base,
                    n_lig=len(y), t=t, k=k)

    print("扫描全部对...")
    present = sorted({r["el"] for r in rows})
    recs = []
    for a, b in combinations(present, 2):
        r = eval_pair(a, b)
        if r:
            recs.append(r)
    print(f"可检验对: {len(recs)}\n")

    # ---------- T1 分层 ----------
    print("=" * 78)
    print("T1 按配体数分层，看层内 lift 是否仍 > 0")
    print("=" * 78)
    ns = sorted(r["n_lig"] for r in recs)
    q1, q2 = ns[len(ns) // 3], ns[2 * len(ns) // 3]
    strata = [("少配体 ≤%d" % q1, [r for r in recs if r["n_lig"] <= q1]),
              ("中配体 %d-%d" % (q1, q2), [r for r in recs if q1 < r["n_lig"] <= q2]),
              ("多配体 >%d" % q2, [r for r in recs if r["n_lig"] > q2])]
    print(f"{'层':20} {'n对':>4} {'配体范围':>12} {'平均lift':>10} {'中位lift':>10} {'平均acc':>8}")
    for label, grp in strata:
        if not grp:
            continue
        li = [r["lift"] for r in grp]
        print(f"{label:20} {len(grp):4} [{min(r['n_lig'] for r in grp)},{max(r['n_lig'] for r in grp)}]"
              f" {statistics.mean(li):+10.1%} {statistics.median(li):+10.1%} "
              f"{statistics.mean([r['acc'] for r in grp]):8.1%}")

    # ---------- T2 配对控制 ----------
    print("\n" + "=" * 78)
    print("T2 配对控制：每对与其「配体数最接近」的其他对比较")
    print("=" * 78)
    print(f"{'对':10} {'n_lig':>5} {'lift':>8} | {'最接近组的平均lift':>18} {'差':>8}")
    for nm in ["Nd/Dy", "La/Ce", "Nd/Tb", "Gd/Tb", "Er/Ho", "Pr/Nd"]:
        tgt = [r for r in recs if r["name"] == nm]
        if not tgt:
            continue
        t = tgt[0]
        peers = sorted([r for r in recs if r["name"] != nm],
                       key=lambda r: abs(r["n_lig"] - t["n_lig"]))[:5]
        pl = statistics.mean([r["lift"] for r in peers])
        print(f"{nm:10} {t['n_lig']:5} {t['lift']:+8.1%} | {pl:+18.1%} {t['lift']-pl:+8.1%}")
        print(f"{'':10} 邻居: {[r['name'] for r in peers]}")

    # ---------- T3 同等样本量置换 ----------
    print("\n" + "=" * 78)
    print("T3 同等样本量置换零分布（每个对内部置换标签 300 次）")
    print("=" * 78)
    print("若实测 lift 落在零分布内，则该对的 lift 可能只是「样本量带来的」")
    rng = np.random.default_rng(20261128)
    print(f"{'对':10} {'n':>4} {'实测lift':>9} {'零均值':>8} {'零95%':>8} {'p':>7}  判定")
    for nm in ["Nd/Dy", "La/Ce", "Nd/Tb", "Gd/Tb", "Er/Ho", "Pr/Nd"]:
        tgt = [r for r in recs if r["name"] == nm]
        if not tgt:
            continue
        t = tgt[0]
        # 找对应 a,b
        pair = [(a, b) for a, b in combinations(present, 2)
                if f"{AN[a]}/{AN[b]}" == nm]
        if not pair:
            continue
        a, b = pair[0]
        null = []
        for _ in range(300):
            r2 = eval_pair(a, b, rng)
            if r2:
                null.append(r2["lift"])
        if not null:
            continue
        null = np.array(null)
        p = float((null >= t["lift"]).mean())
        print(f"{nm:10} {t['n_lig']:4} {t['lift']:+9.1%} {null.mean():+8.1%} "
              f"{np.percentile(null, 95):+8.1%} {p:7.3f}  "
              f"{'超零分布' if p < 0.05 else '**在零分布内**'}")

    # ---------- 4 个稳健对 vs 其余 ----------
    print("\n" + "=" * 78)
    print("G2 的 4 个稳健对 vs 其余 87 对")
    print("=" * 78)
    rob = [r for r in recs if r["name"] in ROBUST]
    oth = [r for r in recs if r["name"] not in ROBUST]
    print(f"{'组':16} {'n对':>4} {'中位n_lig':>10} {'平均lift':>10} {'中位lift':>10}")
    for label, grp in (("4 个稳健对", rob), ("其余", oth)):
        if not grp:
            continue
        print(f"{label:16} {len(grp):4} {statistics.median([r['n_lig'] for r in grp]):10.0f} "
              f"{statistics.mean([r['lift'] for r in grp]):+10.1%} "
              f"{statistics.median([r['lift'] for r in grp]):+10.1%}")
    if rob and oth:
        print(f"\n稳健对的配体数中位数 {statistics.median([r['n_lig'] for r in rob]):.0f} "
              f"vs 其余 {statistics.median([r['n_lig'] for r in oth]):.0f}")
        print("⚠ 若两者差距大，说明「稳健」部分由样本量决定，不是纯结构效应。")


if __name__ == "__main__":
    main()
