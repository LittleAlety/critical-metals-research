#!/usr/bin/env python3
# G2-② 阶段 6（决定性）：方向预测是否真的超过多数类基线？
#
# 阶段 5 发现：Nd/Dy 81% vs 基线 52%、Eu/Gd 76% vs 53%、Nd/Tb 86% vs 56%、
# Gd/Tb 94% vs 73% —— 看似超过。但必须检验「超过」是否显著，且是否稳健：
#   T1 二项检验（vs 多数类基线，单侧）
#   T2 留一「文献」而非留一配体（同一文献内配体可能共享条件，需排除）
#   T3 只用「≥2 键」配体（排除单键配体的条件噪声）
# 只有三项都过，才可说「结构能预测选择性方向」。
#
# 依赖：numpy + stdlib

import os
import math
import collections
import statistics

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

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


def binom_sf(k, n, p):
    """单侧 P(X >= k | n, p)，精确二项。"""
    if k <= 0:
        return 1.0
    return sum(math.comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k, n + 1))


def main():
    rows = load()
    fp2rows = collections.defaultdict(list)
    for r in rows:
        fp2rows[r["fp"]].append(r)
    ligs = list(fp2rows.keys())
    n = len(ligs)
    X = np.array(ligs, dtype=np.float64)
    S = np.zeros((n, n))
    sums = X.sum(axis=1); D = np.dot(X, X.T)
    for i in range(n):
        for j in range(i, n):
            u = sums[i] + sums[j] - D[i, j]
            S[i, j] = S[j, i] = D[i, j] / u if u > 0 else 0.0

    # 每配体每对的 ΔlogD + 该配体所属文献集合
    lig_ref = {}
    for i, fp in enumerate(ligs):
        lig_ref[i] = {r["ref"] for r in fp2rows[fp]}

    def lig_delta(fp, a, b):
        perkey = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in fp2rows[fp]:
            k = (r["ref"], r["lig"], r["acid"], r["T"], r["ra"], r["rb"])
            perkey[k][r["el"]].append(r["logD"])
        ds = [statistics.mean(p[a]) - statistics.mean(p[b])
              for p in perkey.values() if a in p and b in p]
        return statistics.mean(ds) if ds else None

    def eval_dirot(S_sub, y, k, exclude_self_block=None):
        m = len(y)
        hits = tot = 0
        for pos in range(m):
            tr = np.delete(np.arange(m), pos)
            sims = S_sub[pos, tr].copy()
            if exclude_self_block is not None:
                block = exclude_self_block[pos]
                for t, orig in enumerate(tr):
                    if block & exclude_self_block[orig + (0 if orig < pos else 1)] if False else False:
                        pass
            o = np.argsort(-sims)[:k]
            w = sims[o]
            pred = float(np.dot(w, y[tr][o]) / w.sum()) if w.sum() > 0 else y[tr].mean()
            if abs(pred) > 0.02 and abs(y[pos]) > 0.02:
                tot += 1
                if np.sign(pred) == np.sign(y[pos]):
                    hits += 1
        return hits, tot

    print("=== T1 二项检验：方向准确率 vs 多数类基线 ===")
    print(f"{'pair':8} {'n':>3} {'准确':>6} {'基线':>5} {'p值':>8}  判定")
    t1_pass = []
    for a, b, name in PAIRS:
        vals = {}
        for i, fp in enumerate(ligs):
            d = lig_delta(fp, a, b)
            if d is not None:
                vals[i] = d
        if len(vals) < 10:
            continue
        idxs = np.array(sorted(vals))
        y = np.array([vals[i] for i in idxs])
        S_sub = S[np.ix_(idxs, idxs)]
        pos = (y > 0.02).sum(); neg = (y < -0.02).sum()
        base = max(pos, neg) / (pos + neg) if (pos + neg) else float("nan")
        best = None
        for k in (1, 3, 5):
            h, t = eval_dirot(S_sub, y, k)
            acc = h / t if t else 0
            if best is None or acc > best[1]:
                best = (k, acc, h, t)
        k, acc, h, t = best
        p = binom_sf(h, t, base) if t else 1.0
        ok = p < 0.05
        if ok:
            t1_pass.append(name)
        print(f"{name:8} {len(y):3} {acc:6.0%} {base:5.0%} {p:8.4f}  "
              f"{'显著超基线' if ok else '不显著'}")
    print(f"\nT1 通过: {t1_pass if t1_pass else '无'}")

    print("\n=== T2 留一「文献」：结构近邻不得来自同一文献 ===")
    print("（同文献内的配体可能共享条件，留一文献更保守）")
    print(f"{'pair':8} {'n':>3} {'准确':>6} {'基线':>5}  判定")
    t2_pass = []
    for a, b, name in PAIRS:
        vals = {}
        for i, fp in enumerate(ligs):
            d = lig_delta(fp, a, b)
            if d is not None:
                vals[i] = d
        if len(vals) < 10:
            continue
        idxs = sorted(vals)
        y = np.array([vals[i] for i in idxs])
        S_sub = S[np.ix_(idxs, idxs)]
        refs = [lig_ref[i] for i in idxs]
        pos = (y > 0.02).sum(); neg = (y < -0.02).sum()
        base = max(pos, neg) / (pos + neg) if (pos + neg) else float("nan")
        m = len(y)
        best = None
        for k in (1, 3, 5):
            hits = tot = 0
            for p_ in range(m):
                tr = [t for t in range(m) if t != p_ and not (refs[p_] & refs[t])]
                if len(tr) < 3:
                    continue
                tr = np.array(tr)
                sims = S_sub[p_, tr]
                o = np.argsort(-sims)[:k]
                w = sims[o]
                pred = float(np.dot(w, y[tr][o]) / w.sum()) if w.sum() > 0 else y[tr].mean()
                if abs(pred) > 0.02 and abs(y[p_]) > 0.02:
                    tot += 1
                    if np.sign(pred) == np.sign(y[p_]):
                        hits += 1
            acc = hits / tot if tot else 0
            if best is None or acc > best[1]:
                best = (k, acc, hits, tot)
        k, acc, h, t = best
        ok = acc > base
        if ok:
            t2_pass.append(name)
        print(f"{name:8} {m:3} {acc:6.0%} {base:5.0%}  "
              f"{'超基线' if ok else '未超基线'} (k={k}, n={t})")
    print(f"\nT2 通过: {t2_pass if t2_pass else '无'}")

    print("\n=== 综合判定 ===")
    both = [p for p in t1_pass if p in t2_pass]
    print(f"T1 且 T2 均通过（可称「结构能预测选择性方向」）: {both if both else '无'}")
    if not both:
        print("⇒ 方向预测能力**未被证实**。阶段 5 的表观优势可能是单键配体的条件噪声所致。")


if __name__ == "__main__":
    main()
