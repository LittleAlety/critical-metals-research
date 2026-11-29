#!/usr/bin/env python3
# G4-① 跨条件外推检验（核心）
#
# 问题：G2/G3 的结构 kNN 完全不用条件特征。它学到的「配体结构 → ΔlogD」
#       映射，可能只在特定酸度/温度/相比区间成立。
#       若跨条件外推失效，则「结构预测」的实际价值大幅缩水。
#
# 设计：
#   对每个条件维度（酸浓度、温度、相比）把配体分成若干层；
#   训练层 A（用 A 层配体的 ΔlogD + 结构）→ 预测层 B 的配体；
#   对比「同层 LOO」的准确率。
#
# 判定（预设）：
#   跨层准确率相对同层下降 > 20pp ⇒ 不能跨该条件外推
#   下降 10–20pp ⇒ 部分可外推（降级）
#   下降 < 10pp ⇒ 可跨该条件外推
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

# G3 的 4 个稳健对 + Er/Ho（④ 要验证）+ Pr/Nd（对照）
PAIRS = [(60, 66, "Nd/Dy"), (57, 58, "La/Ce"), (60, 65, "Nd/Tb"),
         (64, 65, "Gd/Tb"), (68, 67, "Er/Ho"), (59, 60, "Pr/Nd")]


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
    sums = X.sum(axis=1)
    D = X @ X.T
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

    def lig_profile(i):
        """该配体的条件画像（用其所有键的中位数）"""
        acids = [r["acid"] for r in fp2rows[ligs[i]]]
        Ts = [r["T"] for r in fp2rows[ligs[i]]]
        ras = [r["ra"] for r in fp2rows[ligs[i]]]
        return (statistics.median(acids), statistics.median(Ts), statistics.median(ras))

    prof = {i: lig_profile(i) for i in range(n)}

    def acc_given(Ssub, y, k, train_mask, test_mask):
        """用 train_mask 的样本训练，预测 test_mask 的样本"""
        h = t = 0
        for p in np.where(test_mask)[0]:
            tr = np.where(train_mask)[0]
            if len(tr) < 3:
                continue
            sims = Ssub[p, tr]
            o = np.argsort(-sims)[:k]
            w = sims[o]
            pred = float(np.dot(w, y[tr][o]) / w.sum()) if w.sum() > 0 else y[tr].mean()
            if abs(pred) > 0.02 and abs(y[p]) > 0.02:
                t += 1
                if np.sign(pred) == np.sign(y[p]):
                    h += 1
        return (h / t if t else float("nan")), t

    def acc_loo(Ssub, y, k):
        m = len(y)
        h = t = 0
        for p in range(m):
            tr = np.delete(np.arange(m), p)
            sims = Ssub[p, tr]
            o = np.argsort(-sims)[:k]
            w = sims[o]
            pred = float(np.dot(w, y[tr][o]) / w.sum()) if w.sum() > 0 else y[tr].mean()
            if abs(pred) > 0.02 and abs(y[p]) > 0.02:
                t += 1
                if np.sign(pred) == np.sign(y[p]):
                    h += 1
        return (h / t if t else float("nan")), t

    def strata(dim, i):
        """按维度给层标签"""
        acid, T, ra = prof[i]
        if dim == "acid":
            if acid < 1.0:
                return "低酸<1M"
            if acid < 3.0:
                return "中酸1-3M"
            return "高酸≥3M"
        if dim == "T":
            return "298K" if abs(T - 298) < 1 else "非298K"
        if dim == "ratio":
            return "10:0" if abs(ra - 10) < 0.5 else "其他相比"
        raise ValueError(dim)

    print("=" * 82)
    print("G4-① 跨条件外推检验")
    print("=" * 82)
    print("设计：训练一层 → 测试另一层。对比同层 LOO 准确率。")
    print("判定：下降 >20pp = 不能外推；10–20pp = 部分；<10pp = 可外推\n")

    for a, b, pname in PAIRS:
        vals = {}
        for i, fp in enumerate(ligs):
            d = lig_delta(fp, a, b)
            if d is not None:
                vals[i] = d
        if len(vals) < 10:
            print(f"[{pname}] 配体不足 {len(vals)}，跳过\n")
            continue
        idxs = np.array(sorted(vals))
        y = np.array([vals[i] for i in idxs])
        Ssub = S[np.ix_(idxs, idxs)]
        pos = (y > 0.02).sum(); neg = (y < -0.02).sum()
        base = max(pos, neg) / (pos + neg) if (pos + neg) else float("nan")

        # 同层基准（LOO）
        loo = {}
        for k in (1, 3, 5):
            loo[k] = acc_loo(Ssub, y, k)[0]
        best_k = max(loo, key=lambda k: loo[k])
        loo_acc = loo[best_k]

        print(f"### {pname}（n={len(y)}，多数类基线 {base:.1%}，同层 LOO={loo_acc:.1%} @k={best_k}）")

        for dim, label in (("acid", "酸浓度"), ("T", "温度"), ("ratio", "相比")):
            groups = collections.defaultdict(list)
            for pos_, i in enumerate(idxs):
                groups[strata(dim, i)].append(pos_)
            keys = [g for g in groups if len(groups[g]) >= 8]
            if len(keys) < 2:
                print(f"  {label}: 不足两层（各层 n={[len(groups[g]) for g in groups]}），跳过")
                continue
            print(f"  {label}: 层 = {[(g, len(groups[g])) for g in groups]}")
            for src in keys:
                for dst in keys:
                    if src == dst:
                        continue
                    tr_mask = np.zeros(len(y), dtype=bool)
                    tr_mask[groups[src]] = True
                    te_mask = np.zeros(len(y), dtype=bool)
                    te_mask[groups[dst]] = True
                    # 测试层内部的方向基线（用训练层的多数类）
                    tr_y = y[tr_mask]
                    tr_pos = (tr_y > 0.02).sum(); tr_neg = (tr_y < -0.02).sum()
                    tr_base = max(tr_pos, tr_neg) / (tr_pos + tr_neg) if (tr_pos + tr_neg) else float("nan")
                    accs = []
                    for k in (1, 3, 5):
                        ac, t = acc_given(Ssub, y, k, tr_mask, te_mask)
                        if not np.isnan(ac):
                            accs.append((k, ac, t))
                    if not accs:
                        continue
                    k_best, ac, t = max(accs, key=lambda x: x[1])
                    drop = loo_acc - ac
                    if drop > 0.20:
                        v = "**不能外推**"
                    elif drop > 0.10:
                        v = "部分"
                    else:
                        v = "可外推"
                    print(f"    {src} → {dst}: acc={ac:.1%} (k={k_best}, n={t}) "
                          f"训练层基线={tr_base:.1%}  相对同层 {drop:+.1%}  {v}")
        print()

    # ---- 汇总：跨条件 vs 同层 ----
    print("=" * 82)
    print("汇总：跨条件外推的平均下降")
    print("=" * 82)
    summary = collections.defaultdict(list)
    for a, b, pname in PAIRS:
        vals = {}
        for i, fp in enumerate(ligs):
            d = lig_delta(fp, a, b)
            if d is not None:
                vals[i] = d
        if len(vals) < 10:
            continue
        idxs = np.array(sorted(vals))
        y = np.array([vals[i] for i in idxs])
        Ssub = S[np.ix_(idxs, idxs)]
        loo = max(acc_loo(Ssub, y, k)[0] for k in (1, 3, 5))
        for dim in ("acid", "T", "ratio"):
            groups = collections.defaultdict(list)
            for pos_, i in enumerate(idxs):
                groups[strata(dim, i)].append(pos_)
            keys = [g for g in groups if len(groups[g]) >= 8]
            if len(keys) < 2:
                continue
            for src in keys:
                for dst in keys:
                    if src == dst:
                        continue
                    trM = np.zeros(len(y), dtype=bool); trM[groups[src]] = True
                    teM = np.zeros(len(y), dtype=bool); teM[groups[dst]] = True
                    acs = [acc_given(Ssub, y, k, trM, teM)[0] for k in (1, 3, 5)]
                    acs = [x for x in acs if not np.isnan(x)]
                    if acs:
                        summary[dim].append(loo - max(acs))
    for dim, label in (("acid", "酸浓度"), ("T", "温度"), ("ratio", "相比")):
        if summary[dim]:
            d = summary[dim]
            print(f"{label:6}: n={len(d):3}  平均下降={statistics.mean(d):+.1%}  "
                  f"中位={statistics.median(d):+.1%}  max={max(d):+.1%}")

    print("\n⚠ 局限：")
    print("  1. 层标签用配体的「条件中位数」，不是每个键的真实条件 —— 同一配体跨层的情况被抹平。")
    print("  2. 各层配体数不等，小层（n≈8）的准确率 CI 很宽。")
    print("  3. 训练层与测试层的配体可能结构上不相似（这是外推的本质），失败可能是结构外推失败而非条件外推失败。")


if __name__ == "__main__":
    main()
