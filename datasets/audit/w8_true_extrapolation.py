#!/usr/bin/env python3
# W8 攻击 W7：跨文献近邻是不是仍然「结构上很像」？
#
# W7 的结论是「跨文献（排除同 ref）仍有 +22~+28pp 泛化」。
# 但「跨文献」≠「结构外推」：
#   若跨文献近邻的 Tanimoto 仍然很高（>0.5），那只是「同族不同论文」，
#   不是对新颖结构的泛化。
#
# 关键量：每个配体到其「最近的跨文献邻居」的 Tanimoto 分布。
#   若中位数 >= 0.5 ⇒ W7 的「跨文献泛化」实为「同族跨论文」
#   若中位 < 0.3     ⇒ 真的在做结构外推
#
# 另外做一档更严的检验：只保留 Tanimoto < 0.5 的跨文献近邻（真外推），
# 看准确率还剩多少。
#
# 依赖：numpy + openpyxl + stdlib

import os
import collections
import statistics

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

PAIRS = [(60, 66, "Nd/Dy"), (57, 58, "La/Ce"), (60, 65, "Nd/Tb"),
         (64, 65, "Gd/Tb"), (65, 66, "Tb/Dy"), (59, 60, "Pr/Nd")]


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

    refs = [lig_ref(fp) for fp in ligs]

    # ---- 关键量 1：每个配体到最近「跨文献」邻居的 Tanimoto ----
    print("=" * 88)
    print("W8 检验：跨文献近邻是不是仍然「结构上很像」？")
    print("=" * 88)
    nn_sim = []
    for i in range(n):
        sims = S[i].copy()
        sims[i] = -1
        # 只考虑跨文献
        mask = np.array([refs[j] != refs[i] for j in range(n)])
        cand = np.where(mask)[0]
        if len(cand) == 0:
            continue
        nn_sim.append(float(sims[cand].max()))
    nn_sim = np.array(nn_sim)
    print(f"每个配体到最近「跨文献」邻居的 Tanimoto（n={len(nn_sim)}）：")
    print(f"  中位 {np.median(nn_sim):.3f}   均值 {nn_sim.mean():.3f}")
    print(f"  分位: 10%={np.percentile(nn_sim,10):.3f}  25%={np.percentile(nn_sim,25):.3f}  "
          f"75%={np.percentile(nn_sim,75):.3f}  90%={np.percentile(nn_sim,90):.3f}")
    for t in (0.3, 0.4, 0.5, 0.6, 0.7):
        print(f"  Tanimoto >= {t}: {(nn_sim >= t).mean():.0%}")
    print()
    if np.median(nn_sim) >= 0.5:
        print("  ⇒ **跨文献近邻仍高度相似（中位 ≥0.5）** ⇒ W7 的「跨文献泛化」实为「同族跨论文」")
    elif np.median(nn_sim) >= 0.3:
        print("  ⇒ 跨文献近邻中等相似（0.3–0.5）⇒ 部分同族、部分外推")
    else:
        print("  ⇒ **跨文献近邻相似度低（中位 <0.3）** ⇒ W7 确实在测结构外推")

    # ---- 关键量 2：只保留 Tanimoto < 0.5 的跨文献近邻（真外推） ----
    print("\n" + "=" * 88)
    print("只保留 Tanimoto < 0.5 的跨文献近邻（真结构外推）后的准确率")
    print("=" * 88)
    print(f"{'对':8} {'n':>4} {'B(全部跨文献)':>14} {'B(<0.5 真外推)':>15} {'差':>8} {'可用邻居中位':>12}")
    print("-" * 76)
    for a, b, nm in PAIRS:
        vals, idx_refs = {}, {}
        for i, fp in enumerate(ligs):
            d = lig_delta(fp, a, b)
            if d is not None:
                vals[i] = d
                idx_refs[i] = refs[i]
        if len(vals) < 10:
            continue
        idxs = np.array(sorted(vals))
        y = np.array([vals[i] for i in idxs])
        rf = [idx_refs[i] for i in idxs]
        Ss = S[np.ix_(idxs, idxs)]

        def acc(max_sim, k=3):
            h = t = 0
            for p in range(len(y)):
                cand = np.array([q for q in range(len(y))
                                 if q != p and rf[q] != rf[p] and Ss[p, q] < max_sim])
                if len(cand) == 0:
                    continue
                o = np.argsort(-Ss[p, cand])[:k]
                tr = cand[o]
                w = Ss[p, tr]
                pred = float(np.dot(w, y[tr]) / w.sum()) if w.sum() > 0 else y[tr].mean()
                if abs(pred) > 0.02 and abs(y[p]) > 0.02:
                    t += 1
                    if np.sign(pred) == np.sign(y[p]):
                        h += 1
            return (h / t if t else float("nan")), t

        A_all, t_all = acc(1.01)
        A_tight, t_tight = acc(0.5)
        # 可用邻居数中位
        ncs = []
        for p in range(len(y)):
            cand = [q for q in range(len(y))
                    if q != p and rf[q] != rf[p] and Ss[p, q] < 0.5]
            ncs.append(len(cand))
        print(f"{nm:8} {len(y):4} {A_all:14.1%} {A_tight:15.1%} "
              f"{A_tight-A_all:+8.1%} {statistics.median(ncs):12.0f}")

    print("\n⚠ 局限：")
    print("  1. Tanimoto<0.5 的跨文献邻居可能很少（见最后一列），准确率的标准误会很大。")
    print("  2. 0.5 这个阈值沿用 G3 的「真外推」定义，非最优。")
    print("  3. 只测了 6 个对。")
    print("  4. 若可用邻居数过少（<3），该对的「真外推」准确率不可信。")


if __name__ == "__main__":
    main()
