#!/usr/bin/env python3
# W6 真层次聚类（average linkage）替代 ref 代理
#
# 背景：
#   W5 用 `reference`（论文）当「配体族」代理，发现族内方向一致性显著高于零模型。
#   但 `ref` 不是结构聚类——同一论文可能含不同骨架。
#   DEC-029 已记：**单连接（single linkage）聚类有链式效应**（Tanimoto≥0.35
#   连通分量给出 74/93 一个簇），不能用。
#
#   本文件实现 **average linkage（UPGMA）**——不受链式效应影响，
#   且只需 numpy + stdlib（不需要 rdkit）。
#
# 要回答：
#   Q1 average linkage 给出的簇结构合理吗？（簇数、簇大小分布）
#   Q2 用结构簇当「族」，方向一致性是否也显著高于零模型？
#   Q3 结构簇 vs ref 代理，哪个更好？（用「簇多数类」预测方向的准确率比）
#   Q4 ECFP kNN 是否仍优于簇多数类？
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


def average_linkage(D, n):
    """UPGMA。返回合并历史 [(i,j,dist,newsize)] 与最终的簇分配函数。
    D: n×n 距离矩阵（会被内部复制）。
    """
    # 新簇 id 会到 2n-1，所以矩阵要预留到 2n
    Dm = np.full((2 * n, 2 * n), np.inf, dtype=float)
    Dm[:n, :n] = D
    clusters = {i: [i] for i in range(n)}
    active = list(range(n))
    hist = []
    next_id = n
    while len(active) > 1:
        # 找最小的平均距离
        best = None
        for ii in range(len(active)):
            for jj in range(ii + 1, len(active)):
                a, b = active[ii], active[jj]
                v = Dm[a, b]
                if best is None or v < best[2]:
                    best = (a, b, v, ii, jj)
        a, b, v, ii, jj = best
        sa, sb = clusters[a], clusters[b]
        # 平均距离（UPGMA）：两簇所有成员对的距离均值
        sub = D[np.ix_(sa, sb)]
        newdist = float(sub.mean())
        # 合并
        newid = next_id
        next_id += 1
        clusters[newid] = sa + sb
        hist.append((a, b, newid, newdist, len(clusters[newid])))
        # 更新距离：新簇到其他簇的平均距离
        for c in active:
            if c in (a, b):
                continue
            sub2 = D[np.ix_(clusters[newid], clusters[c])]
            Dm[newid, c] = Dm[c, newid] = float(sub2.mean())
        Dm[newid, newid] = np.inf
        active = [c for c in active if c not in (a, b)] + [newid]
    return hist, clusters


def label_at(hist, n, k):
    """在合并历史中截断到 k 个簇，返回每个原始点的簇标签"""
    parent = list(range(2 * n))   # 簇 id 会到 2n-1
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    # hist 的长度 = n-1；要得到 k 个簇，只做前 n-k 次合并
    for idx in range(n - k):
        a, b, newid, dist, size = hist[idx]
        # 关键：必须把 newid 也纳入 union，否则后续以 newid 为端点的合并无法回溯到叶
        for x, y in ((a, newid), (b, newid)):
            rx, ry = find(x), find(y)
            if rx != ry:
                parent[ry] = rx
    return [find(i) for i in range(n)]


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
    Tan = np.zeros((n, n))
    for i in range(n):
        for j in range(i, n):
            u = sums[i] + sums[j] - Ddot[i, j]
            Tan[i, j] = Tan[j, i] = Ddot[i, j] / u if u > 0 else 0.0
    Dist = 1.0 - Tan

    print("=" * 90)
    print("W6 average linkage 聚类（UPGMA）—— 替代 ref 代理")
    print("=" * 90)
    print(f"93 个配体，2048 位 ECFP，距离 = 1 − Tanimoto")
    print(f"全对 Tanimoto：中位 {np.median(Tan[np.triu_indices(n,1)]):.3f}，"
          f"均值 {Tan[np.triu_indices(n,1)].mean():.3f}\n")

    hist, _ = average_linkage(Dist, n)

    # Q1 簇结构
    print("[Q1] 合并历史（最后 15 次，看簇如何形成）")
    print(f"{'步':>4} {'合并距离':>10} {'新簇大小':>8}")
    for i, (a, b, nid, d, sz) in enumerate(hist[-15:], start=len(hist) - 14):
        print(f"{i:4} {d:10.3f} {sz:8}")
    print()
    print("不同 k 下的簇大小分布：")
    for k in (4, 6, 8, 10, 12, 15, 20, 25, 30):
        lab = label_at(hist, n, k)
        c = collections.Counter(lab)
        sizes = sorted(c.values(), reverse=True)
        print(f"  k={k:2}: 实际簇数={len(c):2}  最大簇={max(sizes):2}  "
              f"大小分布={sizes[:8]}{'...' if len(sizes)>8 else ''}")

    # 选 k：用「平均轮廓」的粗代理——簇内平均距离 vs 簇间
    print("\n  选 k 的参考：簇内平均 Tanimoto（越高越紧）")
    for k in (6, 8, 10, 12, 15, 20):
        lab = label_at(hist, n, k)
        intra = []
        for cl in set(lab):
            idx = [i for i in range(n) if lab[i] == cl]
            if len(idx) < 2:
                continue
            sub = Tan[np.ix_(idx, idx)]
            iu = np.triu_indices(len(idx), 1)
            intra.append(sub[iu].mean())
        print(f"    k={k:2}: 平均簇内 Tanimoto = {statistics.mean(intra):.3f}")

    # Q2/Q3：用结构簇当族
    print("\n" + "=" * 90)
    print("[Q2/Q3] 结构簇 vs ref 代理")
    print("=" * 90)
    K = 10
    lab = label_at(hist, n, K)
    print(f"取 k={K}（实际簇数 {len(set(lab))}）\n")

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

    print(f"{'对':8} {'n':>4} {'结构簇多数':>10} {'ref多数':>9} {'ECFPkNN':>9}  {'簇-零模型':>10}")
    print("-" * 68)
    for a, b, nm in PAIRS:
        vals, labels, refs = {}, {}, {}
        for i, fp in enumerate(ligs):
            d = lig_delta(fp, a, b)
            if d is not None:
                vals[i] = d
                labels[i] = lab[i]
                refs[i] = lig_ref(fp)
        if len(vals) < 10:
            continue
        idxs = np.array(sorted(vals))
        y = np.array([vals[i] for i in idxs])
        lb = [labels[i] for i in idxs]
        rf = [refs[i] for i in idxs]
        Ss = Tan[np.ix_(idxs, idxs)]

        def fam_acc(fam):
            h = t = 0
            for p in range(len(y)):
                mates = [q for q in range(len(y)) if fam[q] == fam[p] and q != p]
                if not mates:
                    continue
                mv = statistics.mean(y[mates])
                if abs(y[p]) > 0.02:
                    t += 1
                    if abs(mv) > 0.02 and np.sign(mv) == np.sign(y[p]):
                        h += 1
            return h / t if t else float("nan"), t

        acc_c, tc = fam_acc(lb)
        acc_r, tr = fam_acc(rf)

        # ECFP kNN
        best = None
        for k in (1, 3, 5):
            h = t = 0
            for p in range(len(y)):
                trn = np.delete(np.arange(len(y)), p)
                sims = Ss[p, trn]
                o = np.argsort(-sims)[:k]
                w = sims[o]
                pred = float(np.dot(w, y[trn][o]) / w.sum()) if w.sum() > 0 else y[trn].mean()
                if abs(pred) > 0.02 and abs(y[p]) > 0.02:
                    t += 1
                    if np.sign(pred) == np.sign(y[p]):
                        h += 1
            a1 = h / t if t else 0
            if best is None or a1 > best:
                best = a1

        # 结构簇的零模型：纯同向簇占比 vs 期望
        bycl = collections.defaultdict(list)
        for q in range(len(y)):
            bycl[lb[q]].append(y[q])
        multi = {k2: [x for x in v if abs(x) > 0.02] for k2, v in bycl.items()}
        multi = {k2: v for k2, v in multi.items() if len(v) >= 2}
        pos = sum(1 for x in y if x > 0.02); neg = sum(1 for x in y if x < -0.02)
        p_pos = pos / (pos + neg) if pos + neg else 0.5
        pure = sum(1 for v in multi.values() if len({1 if x > 0 else 0 for x in v}) == 1)
        exp = sum(p_pos ** len(v) + (1 - p_pos) ** len(v) for v in multi.values())
        nf = len(multi)
        z = f"{pure}/{nf}({exp:.1f})" if nf else "n/a"

        print(f"{nm:8} {len(y):4} {acc_c:10.1%} {acc_r:9.1%} {best:9.1%}  {z:>10}")

    print("\n⚠ 局限：")
    print("  1. k=10 是我选的，未做内部验证（缺 silhouette 的标准实现）。")
    print("  2. UPGMA 假设簇等方差，对 ECFP 的稀疏二值向量不一定最优。")
    print("  3. 结构簇数量远少于 ref 数（46→10），簇更大 ⇒ 簇多数类更容易「蒙对」。")
    print("     这是本文件最需要注意的偏差。")
    print("  4. 仍未解决：ECFP 是否捕捉了化学相关的「族」概念。")


if __name__ == "__main__":
    main()
