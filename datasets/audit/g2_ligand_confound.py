#!/usr/bin/env python3
# G2-② 阶段 4：决定性混杂检验
#
# 阶段 3 的置换检验有两个问题必须先修正，且有一个致命混杂必须排除：
#   BUG1 置换零分布未必以 0 为中心（随机近邻加权平均会比全局均值更噪），
#        导致 p 值不可靠。改为报「零分布均值/分位」，并把效应量与零分布比。
#   BUG2 Pr/Nd 改善为负却报「显著」——判定语句写反。
#   CONF  致命混杂：若配体结构与其被研究的条件（酸度/温度/相比）相关，
#        则「结构预测 ΔlogD」可能只是「结构代理了条件」。
#        必须实测：结构相似度 vs 条件相似度 的相关性。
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
    sums = X.sum(axis=1)
    D = np.dot(X, X.T)
    for i in range(n):
        for j in range(i, n):
            u = sums[i] + sums[j] - D[i, j]
            S[i, j] = S[j, i] = D[i, j] / u if u > 0 else 0.0

    # ---- 每个配体的「条件指纹」：它被研究时的条件集合 ----
    # 用 (acid, T, ra) 的中位数 + 键数 作为条件画像
    cond = {}
    for i, fp in enumerate(ligs):
        acids = [r["acid"] for r in fp2rows[fp]]
        Ts = [r["T"] for r in fp2rows[fp]]
        ras = [r["ra"] for r in fp2rows[fp]]
        cond[i] = (statistics.median(acids), statistics.median(Ts),
                   statistics.median(ras), len({(r["ref"]) for r in fp2rows[fp]}))

    # ---- CONF：结构相似度 vs 条件相似度 ----
    print("=== CONF 致命混杂检验：结构相似 是否意味着 条件相似？ ===")
    print("若成立，则「结构预测选择性」可能只是「结构代理了条件」。\n")
    sims_all, dacid, dT, dra = [], [], [], []
    for i in range(n):
        for j in range(i + 1, n):
            sims_all.append(S[i, j])
            dacid.append(abs(cond[i][0] - cond[j][0]))
            dT.append(abs(cond[i][1] - cond[j][1]))
            dra.append(abs(cond[i][2] - cond[j][2]))
    sims_all = np.array(sims_all)
    for label, dd in [("酸浓度差", dacid), ("温度差", dT), ("相比差", dra)]:
        dd = np.array(dd, dtype=float)
        if dd.std() == 0:
            print(f"  {label}: 无变异（所有配体同条件）→ 不构成混杂")
            continue
        r = float(np.corrcoef(sims_all, dd)[0, 1])
        print(f"  {label}: corr(Tanimoto, 条件差) = {r:+.3f}")
    print("  判读：|r| 大且为负 => 结构相近的配体条件也相近 => 存在混杂风险。\n")

    # ---- 修正后的置换检验：报零分布均值与分位 ----
    def lig_delta(fp, a, b):
        perkey = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in fp2rows[fp]:
            k = (r["ref"], r["lig"], r["acid"], r["T"], r["ra"], r["rb"])
            perkey[k][r["el"]].append(r["logD"])
        ds = [statistics.mean(p[a]) - statistics.mean(p[b])
              for p in perkey.values() if a in p and b in p]
        return statistics.mean(ds) if ds else None

    def mae_struct(SS, y, k):
        m = len(y)
        errs = []
        for pos in range(m):
            tr = np.delete(np.arange(m), pos)
            sims = SS[pos, tr]
            o = np.argsort(-sims)[:k]
            w = sims[o]
            pred = float(np.dot(w, y[tr][o]) / w.sum()) if w.sum() > 0 else y[tr].mean()
            errs.append(abs(y[pos] - pred))
        return statistics.mean(errs)

    print("=== 修正后的置换检验（500 次，报零分布均值与 5%/95% 分位）===")
    print(f"{'pair':8} {'k':>3} {'MAE_struct':>11} {'MAE_base':>10} {'改善':>8} "
          f"{'零均值':>9} {'π95':>9}  判定")
    rng = np.random.default_rng(20261128)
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
        S_sub = S[np.ix_(idxs, idxs)]
        best = None
        for k in (1, 3, 5):
            m = mae_struct(S_sub, y, k)
            if best is None or m < best[1]:
                best = (k, m)
        k, mae_s = best
        mae_b = statistics.mean(abs(y[p] - np.delete(y, p).mean()) for p in range(len(y)))
        imp = (mae_b - mae_s) / mae_b if mae_b else 0.0
        null = []
        for _ in range(500):
            perm = rng.permutation(len(y))
            Sp = S_sub[np.ix_(perm, perm)]
            m = mae_struct(Sp, y, k)
            null.append((mae_b - m) / mae_b if mae_b else 0.0)
        null = np.array(null)
        nm, q95 = null.mean(), np.percentile(null, 95)
        # 正确判定：改善要明显超过零分布的上分位
        if imp > q95:
            v = "优于随机（可转化）"
        elif imp < np.percentile(null, 5):
            v = "显著劣于随机"
        else:
            v = "与随机无异"
        print(f"{name:8} {k:3} {mae_s:11.4f} {mae_b:10.4f} {imp:+7.1%} "
              f"{nm:+9.1%} {q95:+9.1%}  {v}")

    # ---- 只用「≥2 个键」的配体重做（去掉条件噪声最大的）----
    print("\n=== 敏感性：只用「≥2 个条件键」的配体（n 会大幅下降）===")
    multi = [i for i, fp in enumerate(ligs)
             if len({(r["ref"], r["lig"], r["acid"], r["T"], r["ra"], r["rb"])
                     for r in fp2rows[fp]}) >= 2]
    print(f"≥2 键的配体数: {len(multi)}/{n}")
    if len(multi) >= 10:
        for a, b, name in PAIRS:
            vals = {}
            for i in multi:
                d = lig_delta(ligs[i], a, b)
                if d is not None:
                    vals[i] = d
            if len(vals) < 8:
                print(f"  {name:8} 可用 {len(vals)}，不足")
                continue
            idxs = np.array(sorted(vals))
            y = np.array([vals[i] for i in idxs])
            S_sub = S[np.ix_(idxs, idxs)]
            best = None
            for k in (1, 3, 5):
                m = mae_struct(S_sub, y, k)
                if best is None or m < best[1]:
                    best = (k, m)
            k, mae_s = best
            mae_b = statistics.mean(abs(y[p] - np.delete(y, p).mean()) for p in range(len(y)))
            imp = (mae_b - mae_s) / mae_b if mae_b else 0.0
            print(f"  {name:8} n={len(vals):2} k={k} 改善={imp:+.1%} "
                  f"(MAE {mae_s:.4f} vs 基线 {mae_b:.4f})")
    else:
        print("  配体数不足，无法做敏感性分析")


if __name__ == "__main__":
    main()
