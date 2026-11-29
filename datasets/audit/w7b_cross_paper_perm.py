#!/usr/bin/env python3
# W7b 对「跨文献（B 档）」准确率做置换检验
#
# W7 分解出 B 档（只用跨文献近邻）：
#   Nd/Dy +22.4pp、Nd/Tb +28.0pp、Gd/Tb +20.4pp、La/Ce +11.3pp（vs 基线）
#   Tb/Dy −0.7pp、Pr/Nd +1.1pp（几乎无泛化）
#
# 但 B 档可用邻居数骤减（跨文献近邻），准确率的标准误更大。
# 必须做置换检验，否则无法判断 +11~+28pp 是否显著。
#
# 设计：打乱 y（结构↔标签解耦），在同样的「跨文献近邻」约束下重算准确率，
#       重复 500 次，得到 B 档的零分布，再与实测比。
#
# 依赖：numpy + openpyxl + stdlib

import os
import collections
import statistics

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

AN = {57: "La", 58: "Ce", 59: "Pr", 60: "Nd", 62: "Sm", 63: "Eu", 64: "Gd",
      65: "Tb", 66: "Dy", 67: "Ho", 68: "Er", 69: "Tm", 70: "Yb", 71: "Lu"}
PAIRS = [(60, 66, "Nd/Dy"), (57, 58, "La/Ce"), (60, 65, "Nd/Tb"),
         (64, 65, "Gd/Tb"), (65, 66, "Tb/Dy"), (59, 60, "Pr/Nd")]
N_PERM = 500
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
            rows.append(dict(
                fp=tuple(r[0:2048]), lig=r[I["ligand c.c./mM"]],
                acid=r[I["acid c.c./M"]], T=r[I["temperature"]],
                ra=r[I["volume ratio of solvent a"]], rb=r[I["volume ratio of solvent b"]],
                logD=float(r[I["log_D"]]), ref=r[I["reference"]],
                el=r[I["Atomic Number_metal "]]))
    return rows


def main():
    rows = load()
    fp2 = collections.defaultdict(list)
    for r in rows:
        fp2[r["fp"]].append(r)
    ligs = list(fp2.keys())
    n = len(ligs)
    X = np.array(ligs, dtype=np.float64)
    sums = X.sum(axis=1)
    Ddot = X @ X.T
    S = np.zeros((n, n))
    for i in range(n):
        for j in range(i, n):
            u = sums[i] + sums[j] - Ddot[i, j]
            S[i, j] = S[j, i] = Ddot[i, j] / u if u > 0 else 0.0

    def lig_delta(fp, a, b):
        pk = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in fp2[fp]:
            k = (r["ref"], r["lig"], r["acid"], r["T"], r["ra"], r["rb"])
            pk[k][r["el"]].append(r["logD"])
        ds = [statistics.mean(p[a]) - statistics.mean(p[b])
              for p in pk.values() if a in p and b in p]
        return statistics.mean(ds) if ds else None

    def lig_ref(fp):
        return collections.Counter(r["ref"] for r in fp2[fp]).most_common(1)[0][0]

    rng = np.random.default_rng(SEED)
    print("=" * 92)
    print("W7b 跨文献（B 档）准确率的置换检验（500 次）")
    print("=" * 92)
    print("零假设：结构↔方向 的对应不重要（打乱 y）")
    print("零分布构建：每次打乱 y，在同样的「跨文献近邻」约束下重算 B 档准确率\n")

    print(f"{'对':8} {'B(k=3)':>8} {'零均值':>8} {'零95%':>8} {'p':>7}  {'B−基线':>8}  判定")
    print("-" * 78)
    for a, b, nm in PAIRS:
        vals, refs = {}, {}
        for i, fp in enumerate(ligs):
            d = lig_delta(fp, a, b)
            if d is not None:
                vals[i] = d
                refs[i] = lig_ref(fp)
        if len(vals) < 10:
            continue
        idxs = np.array(sorted(vals))
        y = np.array([vals[i] for i in idxs])
        rf = [refs[i] for i in idxs]
        Ss = S[np.ix_(idxs, idxs)]
        pos = int((y > 0.02).sum()); neg = int((y < -0.02).sum())
        base = max(pos, neg) / (pos + neg) if (pos + neg) else float("nan")

        def acc_cross(yy, k=3):
            h = t = 0
            for p in range(len(yy)):
                tr = np.array([q for q in range(len(yy)) if q != p and rf[q] != rf[p]])
                if len(tr) < 1:
                    continue
                sims = Ss[p, tr]
                o = np.argsort(-sims)[:k]
                w = sims[o]
                pred = float(np.dot(w, yy[tr][o]) / w.sum()) if w.sum() > 0 else yy[tr].mean()
                if abs(pred) > 0.02 and abs(yy[p]) > 0.02:
                    t += 1
                    if np.sign(pred) == np.sign(yy[p]):
                        h += 1
            return h / t if t else float("nan")

        obs = acc_cross(y)
        null = []
        for _ in range(N_PERM):
            yp = rng.permutation(y)
            v = acc_cross(yp)
            if not np.isnan(v):
                null.append(v)
        null = np.array(null)
        if len(null) == 0:
            continue
        pv = float((null >= obs).mean())
        nm95 = float(np.percentile(null, 95))
        d = obs - base
        if pv < 0.05:
            verdict = "**显著**"
        elif pv < 0.10:
            verdict = "边缘"
        else:
            verdict = "**不显著**"
        print(f"{nm:8} {obs:8.1%} {null.mean():8.1%} {nm95:8.1%} {pv:7.3f}"
              f"  {d:+8.1%}  {verdict}")

    print("\n" + "=" * 92)
    print("判定")
    print("=" * 92)
    print("  · 若 B 显著高于零分布且 B−基线 大 ⇒ **真实的跨研究泛化**")
    print("  · 若 B 不显著 ⇒ **之前报的 81–90% 主要来自同文献记忆**")
    print()
    print("⚠ 局限：")
    print("  1. 打乱 y 会破坏 y 与 ref 的关系，但零分布仍保留「跨文献近邻」的稀疏结构。")
    print("  2. 500 次置换的 p 分辨率约 0.002。")
    print("  3. `ref` 是论文代理，不是化学体系。")
    print("  4. 未校正多重比较（6 个对同时检验）。")


if __name__ == "__main__":
    main()
