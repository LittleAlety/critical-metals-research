#!/usr/bin/env python3
# G2-② 阶段 5：结构能预测「幅度」还是「方向」？
#
# 阶段 4 显示：结构 LOO 对 Nd/Dy、Nd/Tb、La/Ce、Eu/Gd、Gd/Tb 明显优于基线，
# 但对 Pr/Nd、Tb/Dy、Er/Ho 几乎无用。
# 观察：前者恰是 G1 里 IQR 大 / 方向不稳的对；后者是方向一致但效应极小的对。
# 假设 H：结构预测的是「选择性幅度（离散度）」，不是「方向」。
#         即结构能告诉你"这两个金属会被分得多开"，但不能告诉你"谁先被萃取"。
# 检验：把因变量拆成 (a) 有符号 ΔlogD、 (b) |ΔlogD|，分别做 LOO 预测。
#
# 依赖：numpy + stdlib

import os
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

    def lig_delta(fp, a, b):
        perkey = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in fp2rows[fp]:
            k = (r["ref"], r["lig"], r["acid"], r["T"], r["ra"], r["rb"])
            perkey[k][r["el"]].append(r["logD"])
        ds = [statistics.mean(p[a]) - statistics.mean(p[b])
              for p in perkey.values() if a in p and b in p]
        return statistics.mean(ds) if ds else None

    def loo(S_sub, y, k):
        """返回 (MAE, 方向准确率)。方向 = 预测与真值同号。"""
        m = len(y)
        errs, hits, tot = [], 0, 0
        for pos in range(m):
            tr = np.delete(np.arange(m), pos)
            sims = S_sub[pos, tr]
            o = np.argsort(-sims)[:k]
            w = sims[o]
            pred = float(np.dot(w, y[tr][o]) / w.sum()) if w.sum() > 0 else y[tr].mean()
            errs.append(abs(y[pos] - pred))
            if abs(pred) > 0.02 and abs(y[pos]) > 0.02:
                tot += 1
                if np.sign(pred) == np.sign(y[pos]):
                    hits += 1
        return statistics.mean(errs), (hits / tot if tot else float("nan")), tot

    print("=== 结构预测：方向 vs 幅度 ===")
    print("有符号 ΔlogD = 方向+幅度；|ΔlogD| = 纯幅度")
    print("若「幅度」的改善远大于「方向」的改善，则结构只编码了『分得多开』而非『谁先』\n")
    print(f"{'pair':8} {'n':>3} {'k':>2} | {'有符号MAE':>9} {'改善':>7} {'方向准确':>8} "
          f"| {'|Δ|MAE':>8} {'改善':>7}  判读")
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
        yabs = np.abs(y)

        def best_k(yv):
            bb = None
            for k in (1, 3, 5):
                m, acc, tot = loo(S_sub, yv, k)
                if bb is None or m < bb[1]:
                    bb = (k, m, acc, tot)
            return bb

        k1, mae1, acc, tot = best_k(y)
        base1 = statistics.mean(abs(y[p] - np.delete(y, p).mean()) for p in range(len(y)))
        imp1 = (base1 - mae1) / base1 if base1 else 0

        k2, mae2, _, _ = best_k(yabs)
        base2 = statistics.mean(abs(yabs[p] - np.delete(yabs, p).mean()) for p in range(len(yabs)))
        imp2 = (base2 - mae2) / base2 if base2 else 0

        tag = "幅度可预测 > 方向" if imp2 > imp1 + 0.10 else ("两者相当" if abs(imp2 - imp1) <= 0.10 else "方向更可预测")
        print(f"{name:8} {len(y):3} {k1:2} | {mae1:9.4f} {imp1:+7.1%} {acc:8.0%}(n={tot:2}) "
              f"| {mae2:8.4f} {imp2:+7.1%}  {tag}")

    # ---- 决定性：方向的「多数类基线」----
    print("\n=== 方向预测的多数类基线（若只猜「多数方向」能有多准）===")
    print("若结构模型的方向准确率不高于这个基线，则它没有预测方向的能力。")
    for a, b, name in PAIRS:
        vals = {}
        for i, fp in enumerate(ligs):
            d = lig_delta(fp, a, b)
            if d is not None:
                vals[i] = d
        if len(vals) < 10:
            continue
        y = np.array([v for v in vals.values()])
        pos = (y > 0.02).sum()
        neg = (y < -0.02).sum()
        base = max(pos, neg) / (pos + neg) if (pos + neg) else float("nan")
        print(f"{name:8} 正号{pos:3} 负号{neg:3} 零{len(y)-pos-neg:2} "
              f"多数类基线={base:.0%}")


if __name__ == "__main__":
    main()
