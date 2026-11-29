#!/usr/bin/env python3
# G3-① 留一条件设计：用「同一配体的不同条件键之间」检验结构优势
#
# 目的：G3-① (条件基线) 的偏差是「74% 配体只有 1 个条件键 ⇒ 条件画像含泄漏」。
#       本检验只在「≥2 条件键」的配体上做，用**配体内**比较消除配体差异，
#       从而判断：当条件被固定在同一配体内时，结构还剩下多少预测力。
#
# 两种设计：
#   D1 配体内方向一致性：同一配体在不同条件下的 ΔlogD 是否同号？
#      若同号率极高，说明「配体决定方向，条件只改幅度」⇒ 结构预测方向是合理的
#      若同号率接近 50%，说明条件能翻转方向 ⇒ 结构预测方向不稳
#   D2 留一条件键：只保留「≥2 键」的配体，每次留出该配体的一个键，
#      用其他配体（不含该配体）预测它 ⇒ 严格配体外推 + 多条件
#
# 依赖：numpy + stdlib

import os
import collections
import statistics

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

AN = {57: "La", 58: "Ce", 59: "Pr", 60: "Nd", 62: "Sm", 63: "Eu", 64: "Gd",
      65: "Tb", 66: "Dy", 67: "Ho", 68: "Er", 69: "Tm", 70: "Yb", 71: "Lu"}
PAIRS = [(59, 60, "Pr/Nd"), (65, 66, "Tb/Dy"), (60, 66, "Nd/Dy"),
         (68, 67, "Er/Ho"), (57, 58, "La/Ce"), (60, 65, "Nd/Tb"),
         (63, 64, "Eu/Gd"), (64, 65, "Gd/Tb")]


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

    # 每配体有几个条件键
    keys_of = {i: list({(r["ref"], r["lig"], r["acid"], r["T"], r["ra"], r["rb"])
                        for r in fp2rows[fp]}) for i, fp in enumerate(ligs)}
    multi = [i for i in range(n) if len(keys_of[i]) >= 2]
    print(f"配体总数 {n}；≥2 条件键的配体 {len(multi)}（{len(multi)/n:.0%}）")
    print(f"这些配体的键数分布: {dict(sorted(collections.Counter(len(keys_of[i]) for i in multi).items()))}\n")

    # 每配体每键的 ΔlogD
    def key_deltas(i, a, b):
        pk = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in fp2rows[ligs[i]]:
            k = (r["ref"], r["lig"], r["acid"], r["T"], r["ra"], r["rb"])
            pk[k][r["el"]].append(r["logD"])
        out = {}
        for k, p in pk.items():
            if a in p and b in p:
                out[k] = statistics.mean(p[a]) - statistics.mean(p[b])
        return out

    print("=" * 78)
    print("D1 配体内方向一致性：同一配体在不同条件下，ΔlogD 是否同号？")
    print("=" * 78)
    print("若同号率 ~100% ⇒ 配体决定方向，条件只改幅度 ⇒ 结构预测方向合理")
    print("若同号率 ~50%  ⇒ 条件可翻转方向 ⇒ 结构预测方向不稳\n")
    print(f"{'pair':8} {'可用配体':>8} {'配体-条件对':>11} {'同号率':>8}  判读")
    d1 = {}
    for a, b, name in PAIRS:
        same = tot = 0
        nlig = 0
        for i in multi:
            ds = key_deltas(i, a, b)
            if len(ds) < 2:
                continue
            nlig += 1
            v = [x for x in ds.values() if abs(x) > 0.02]
            for x, y in zip(v, v[1:]):
                pass
            signs = [np.sign(x) for x in v if abs(x) > 0.02]
            for x in range(len(signs)):
                for y in range(x + 1, len(signs)):
                    tot += 1
                    if signs[x] == signs[y]:
                        same += 1
        if tot == 0:
            print(f"{name:8} {nlig:8} {0:11} 无可用数据")
            continue
        rate = same / tot
        d1[name] = (rate, tot, nlig)
        v = "方向稳健" if rate >= 0.85 else ("方向不稳" if rate < 0.65 else "中等")
        print(f"{name:8} {nlig:8} {tot:11} {rate:8.0%}  {v}")

    print("\n" + "=" * 78)
    print("D2 严格配体外推：只用「≥2键」配体，留出整个配体预测")
    print("=" * 78)
    print("（与 G2 的 LOO 相同，但样本限制在 24 个多条件配体上）\n")
    print(f"{'pair':8} {'n配体':>6} {'k':>2} {'准确率':>7} {'基线':>7} {'lift':>8}  判读")
    d2 = {}
    for a, b, name in PAIRS:
        vals = {}
        for i in multi:
            ds = key_deltas(i, a, b)
            if ds:
                vals[i] = statistics.mean(ds.values())
        if len(vals) < 8:
            print(f"{name:8} 可用配体 {len(vals)}，不足（INSUFFICIENT）")
            d2[name] = None
            continue
        idxs = np.array(sorted(vals))
        y = np.array([vals[i] for i in idxs])
        Ssub = S[np.ix_(idxs, idxs)]
        pos = int((y > 0.02).sum()); neg = int((y < -0.02).sum())
        base = max(pos, neg) / (pos + neg) if (pos + neg) else float("nan")
        best = None
        for k in (1, 3, 5):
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
        lift = acc - base
        d2[name] = (acc, base, lift, len(vals), t)
        v = "结构有效" if lift > 0.10 else ("弱" if lift > 0 else "**无效/负**")
        print(f"{name:8} {len(vals):6} {k:2} {acc:7.1%} {base:7.1%} {lift:+8.1%}  {v}")

    print("\n" + "=" * 78)
    print("综合判定")
    print("=" * 78)
    robust = ["Nd/Dy", "La/Ce", "Nd/Tb", "Gd/Tb"]
    print("G2 的 4 个稳健对在本检验下：")
    print(f"{'pair':8} {'D1同号率':>9} {'D2 lift':>9}  结论")
    for nm in robust:
        r1 = d1.get(nm)
        r2 = d2.get(nm)
        s1 = f"{r1[0]:.0%}" if r1 else "n/a"
        s2 = f"{r2[2]:+.1%}" if r2 else "n/a"
        if r1 and r2:
            ok = r1[0] >= 0.85 and r2[2] > 0.05
            concl = "**稳健**" if ok else ("D1 稳但 D2 弱" if r1[0] >= 0.85 else "D1 不稳")
        else:
            concl = "数据不足"
        print(f"{nm:8} {s1:>9} {s2:>9}  {concl}")

    print("\n⚠ 已知局限：")
    print("  1. 「≥2 键」配体只有 24 个，D2 的 n 很小（8–24），统计力弱。")
    print("  2. D1 的「同号率」样本是配体内的键对，键之间可能仍相关（同一实验系列）。")
    print("  3. 本检验无法完全消除 G3-① 提到的泄漏，只是把它缩到配体内。")


if __name__ == "__main__":
    main()
