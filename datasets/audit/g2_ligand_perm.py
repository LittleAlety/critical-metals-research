#!/usr/bin/env python3
# G2-② 阶段 3：对 LOO「结构可转化」结果做置换检验 + 混杂因素排查
#
# 阶段 2 发现 Nd/Dy、La/Ce、Nd/Tb、Eu/Gd、Gd/Tb 的 MAE 改善 15–50%。
# 但有三个可能的假象必须排除：
#   H1 每个配体只有 1–2 个条件键 => 该配体的 ΔlogD 本身是条件噪声，
#      「结构预测」可能只是在预测噪声的实现。
#   H2 改善来自少数近邻对（结构极相似的几个配体主导），不是普遍规律。
#   H3 只是随机性。用置换检验（打乱 配体↔结构 的对应）验证。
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


def rng_():
    return np.random.default_rng(20261128)


def mae_struct(S, idxs, y, k):
    errs = []
    for pos in range(len(idxs)):
        tr = np.delete(np.arange(len(idxs)), pos)
        sims = S[idxs[pos], idxs[tr]]
        order = np.argsort(-sims)[:k]
        w = sims[order]
        pred = float(np.dot(w, y[tr][order]) / w.sum()) if w.sum() > 0 else y[tr].mean()
        errs.append(abs(y[pos] - pred))
    return statistics.mean(errs)


def main():
    rows = load()
    fp2rows = collections.defaultdict(list)
    for r in rows:
        fp2rows[r["fp"]].append(r)
    ligs = list(fp2rows.keys())
    n = len(ligs)
    X = np.array(ligs, dtype=np.float64)

    # ---- H1：每个配体有几个条件键？ ----
    print("=== H1 混杂排查：每个配体的条件键数 ===")
    nkeys = []
    for fp in ligs:
        ks = {(r["ref"], r["lig"], r["acid"], r["T"], r["ra"], r["rb"]) for r in fp2rows[fp]}
        nkeys.append(len(ks))
    import collections as C
    print(f"每配体条件键数分布: {dict(sorted(C.Counter(nkeys).items()))}")
    print(f"中位数={statistics.median(nkeys)}  只有1个键的配体={sum(1 for x in nkeys if x==1)}/{n} "
          f"({sum(1 for x in nkeys if x==1)/n:.0%})")
    print("⚠ 若多数配体只有 1 个键，则其 ΔlogD 无法与条件噪声分离。\n")

    # Tanimoto
    S = np.zeros((n, n))
    sums = X.sum(axis=1)
    D = np.dot(X, X.T)
    for i in range(n):
        for j in range(i, n):
            u = sums[i] + sums[j] - D[i, j]
            S[i, j] = S[j, i] = D[i, j] / u if u > 0 else 0.0

    def lig_delta(fp, a, b):
        perkey = C.defaultdict(lambda: C.defaultdict(list))
        for r in fp2rows[fp]:
            k = (r["ref"], r["lig"], r["acid"], r["T"], r["ra"], r["rb"])
            perkey[k][r["el"]].append(r["logD"])
        ds = [statistics.mean(p[a]) - statistics.mean(p[b])
              for p in perkey.values() if a in p and b in p]
        return statistics.mean(ds) if ds else None

    print("=== H3 置换检验（打乱 配体↔结构 对应，500 次）===")
    print(f"{'pair':8} {'k':>3} {'MAE_struct':>11} {'MAE_base':>10} {'改善':>8} {'置换p':>8}  判定")
    rng = rng_()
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
        # 选最优 k
        best = None
        for k in (1, 3, 5):
            m = mae_struct(S, idxs, y, k)
            if best is None or m < best[1]:
                best = (k, m)
        k, mae_s = best
        mae_b = statistics.mean(abs(y[pos] - np.delete(y, pos).mean())
                                for pos in range(len(y)))
        imp = (mae_b - mae_s) / mae_b if mae_b else 0.0

        # 置换：打乱结构标签（即打乱 S 的行列顺序）
        null = []
        for _ in range(500):
            perm = rng.permutation(len(idxs))
            # 用打乱后的结构映射：把 idxs 的结构位置随机重排
            Sp = S[np.ix_(idxs[perm], idxs[perm])]
            # y 保持原序（打乱的是「哪个结构对应哪个 y」——等价于打乱 S 的对应）
            m = mae_struct(Sp, np.arange(len(idxs)), y, k)
            null.append((mae_b - m) / mae_b if mae_b else 0.0)
        null = np.array(null)
        pval = float((null >= imp).mean())
        verdict = "显著" if pval < 0.05 else "不显著（可能是随机）"
        print(f"{name:8} {k:3} {mae_s:11.4f} {mae_b:10.4f} {imp:+7.1%} {pval:8.3f}  {verdict}")

    # ---- H2：改善是否高度依赖少数近邻 ----
    print("\n=== H2 是否少数近邻主导 ===")
    for a, b, name in [(60, 66, "Nd/Dy"), (60, 65, "Nd/Tb"), (57, 58, "La/Ce")]:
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
        yh = np.zeros(len(y))
        nn_sim = np.zeros(len(y))
        for pos in range(len(y)):
            tr = np.delete(np.arange(len(y)), pos)
            sims = S_sub[pos, tr]
            o = np.argsort(-sims)[:3]
            w = sims[o]
            yh[pos] = float(np.dot(w, y[tr][o]) / w.sum()) if w.sum() > 0 else y[tr].mean()
            nn_sim[pos] = sims.max()
        resid = np.abs(y - yh)
        base_resid = np.abs(y - y.mean())
        # 按最近邻相似度分组看改善
        hi = nn_sim >= np.median(nn_sim)
        print(f"{name:8} 近邻高相似组(n={hi.sum()}): 改善={(base_resid[hi].mean()-resid[hi].mean())/base_resid[hi].mean():+.1%}  "
              f"低相似组(n={(~hi).sum()}): 改善={(base_resid[~hi].mean()-resid[~hi].mean())/base_resid[~hi].mean():+.1%}")


if __name__ == "__main__":
    main()
