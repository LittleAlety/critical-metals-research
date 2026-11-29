#!/usr/bin/env python3
# G3 第一步（决定性）：条件基线检验 —— C5' 的补丁
#
# 问题：G2 证明了「配体结构 kNN」优于「多数类基线」。
#       但没证明它优于「只用条件（酸/温/相比）的 kNN」。
#       若结构不优于条件，则「结构预测」可能只是「结构代理了条件」。
#
# 设计（三种预测器，同一 LOO 框架）：
#   P0 基线      : 训练集均值 / 多数类
#   P1 条件 kNN  : 只用 (酸浓度, 温度, ratio_a, ratio_b) 的欧氏距离
#   P2 结构 kNN  : 只用 2048 位 ECFP Tanimoto
#   P3 混合 kNN  : 条件距离 + 结构距离 联合（归一化后加权）
#
# 判定：
#   若 P2 <= P1  ⇒ 结构无增量价值，「结构预测」结论失效（最重要）
#   若 P2 >  P1  ⇒ 结构携带条件之外的信息，G2 结论成立
#   若 P3 >  max(P1,P2) ⇒ 两者互补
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

    # 结构距离：1 - Tanimoto
    sums = X.sum(axis=1)
    D = X @ X.T
    Tan = np.zeros((n, n))
    for i in range(n):
        for j in range(i, n):
            u = sums[i] + sums[j] - D[i, j]
            Tan[i, j] = Tan[j, i] = D[i, j] / u if u > 0 else 0.0
    Sdist = 1.0 - Tan

    # 条件画像：每配体（在其所有键上）的条件中位数
    cond = np.zeros((n, 4))
    for i, fp in enumerate(ligs):
        acids = [r["acid"] for r in fp2rows[fp]]
        Ts = [r["T"] for r in fp2rows[fp]]
        ras = [r["ra"] for r in fp2rows[fp]]
        rbs = [r["rb"] for r in fp2rows[fp]]
        cond[i] = [statistics.median(acids), statistics.median(Ts),
                   statistics.median(ras), statistics.median(rbs)]
    # 归一化条件（z-score），避免酸浓度量级压倒其它
    cm = cond.mean(axis=0)
    cs = cond.std(axis=0)
    cs[cs == 0] = 1.0
    condz = (cond - cm) / cs
    Cdist = np.zeros((n, n))
    for i in range(n):
        Cdist[i] = np.sqrt(((condz - condz[i]) ** 2).sum(axis=1))

    def lig_delta(fp, a, b):
        pk = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in fp2rows[fp]:
            k = (r["ref"], r["lig"], r["acid"], r["T"], r["ra"], r["rb"])
            pk[k][r["el"]].append(r["logD"])
        ds = [statistics.mean(p[a]) - statistics.mean(p[b])
              for p in pk.values() if a in p and b in p]
        return statistics.mean(ds) if ds else None

    def loo_pred(dist, y, k):
        """用距离矩阵做 kNN，返回 (方向准确率, MAE, n有效)"""
        m = len(y)
        hits = tot = 0
        errs = []
        for pos in range(m):
            tr = np.delete(np.arange(m), pos)
            d = dist[pos, tr]
            o = np.argsort(d)[:k]          # 距离最小
            w = 1.0 / (d[o] + 1e-9)
            pred = float(np.dot(w, y[tr][o]) / w.sum())
            errs.append(abs(y[pos] - pred))
            if abs(pred) > 0.02 and abs(y[pos]) > 0.02:
                tot += 1
                if np.sign(pred) == np.sign(y[pos]):
                    hits += 1
        return (hits / tot if tot else 0.0), statistics.mean(errs), tot

    print("=" * 78)
    print("G3-① 条件基线检验（C5'）：结构 kNN 是否优于条件 kNN？")
    print("=" * 78)
    print("三种预测器同框架 LOO。若 P2(结构) <= P1(条件)，则「结构预测」失效。\n")
    print(f"{'pair':8} {'n':>3} {'k':>2} {'base':>6} {'P1条件':>7} {'P2结构':>7} "
          f"{'P3混合':>7}  判定")
    results = {}
    for a, b, name in PAIRS:
        vals = {}
        for i, fp in enumerate(ligs):
            d = lig_delta(fp, a, b)
            if d is not None:
                vals[i] = d
        if len(vals) < 10:
            print(f"{name:8} 配体不足，跳过")
            continue
        idxs = np.array(sorted(vals))
        y = np.array([vals[i] for i in idxs])
        Sd = Sdist[np.ix_(idxs, idxs)]
        Cd = Cdist[np.ix_(idxs, idxs)]
        # 混合：各归一化到 [0,1] 后相加
        Sn = Sd / (Sd.max() or 1)
        Cn = Cd / (Cd.max() or 1)
        Md = Sn + Cn

        pos = (y > 0.02).sum(); neg = (y < -0.02).sum()
        base = max(pos, neg) / (pos + neg) if (pos + neg) else float("nan")

        best = {}
        for tag, dist in (("P1", Cd), ("P2", Sd), ("P3", Md)):
            bb = None
            for k in (1, 3, 5, 7):
                acc, mae, tot = loo_pred(dist, y, k)
                if bb is None or acc > bb[1]:
                    bb = (k, acc, mae, tot)
            best[tag] = bb

        k1, a1, m1, t1 = best["P1"]
        k2, a2, m2, t2 = best["P2"]
        k3, a3, m3, t3 = best["P3"]
        # 判定：结构 vs 条件
        if a2 > a1 + 0.02:
            v = "结构优于条件 ✓"
        elif a2 < a1 - 0.02:
            v = "**结构劣于条件 ✗**"
        else:
            v = "结构≈条件（无增量）"
        results[name] = (a1, a2, a3, base, v)
        print(f"{name:8} {len(y):3} {k2:2} {base:6.1%} {a1:7.1%} {a2:7.1%} {a3:7.1%}  {v}")

    print("\n" + "=" * 78)
    print("汇总判定")
    print("=" * 78)
    better = [k for k, v in results.items() if "✓" in v[4]]
    equal = [k for k, v in results.items() if "无增量" in v[4]]
    worse = [k for k, v in results.items() if "✗" in v[4]]
    print(f"结构显著优于条件 (>+2pp): {better if better else '无'}")
    print(f"结构≈条件（±2pp 内）:      {equal if equal else '无'}")
    print(f"结构显著劣于条件:          {worse if worse else '无'}")
    print()
    if not worse and len(better) >= len(results) / 2:
        print("⇒ **G2 的「结构预测」结论成立**：结构携带条件之外的信息。")
    elif worse:
        print("⇒ **G2 结论需要修正**：在部分金属对上，结构不如条件。")
        print("  这些对上「结构预测」实际是「条件预测」的代理。")
    else:
        print("⇒ **结论不明**：多数对上结构≈条件，无法判定结构有增量价值。")
    print()
    print("⚠ 注意：本检验用『每配体的条件中位数』画像。若某配体只有 1 个条件键，")
    print("   其条件画像就是那个键的条件，条件 kNN 可能因此被高估（数据泄漏到条件侧）。")
    print("   这是本检验的已知偏差方向——它**偏向**让条件赢。因此「结构优于条件」是强结论，")
    print("   而「结构≈条件」则可能被低估了结构的价值。")


if __name__ == "__main__":
    main()
