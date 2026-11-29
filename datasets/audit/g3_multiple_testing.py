#!/usr/bin/env python3
# G3-② 多重性校正：G2 的 4 个「稳健对」是看过 8 对后选的，必须校正
#
# 问题：G2 测了 8 个金属对，挑出「三档 k 全过 + 超基线 ≥10pp」的 4 个报告为通过。
#       这是典型的多重比较。若 8 对同时在 alpha=0.05 下检验，
#       Bonferroni 校正后单对阈值应为 0.05/8 = 0.00625。
#
# 做法：对每对做精确二项检验（H0: 准确率 = 多数类基线），
#       分别报 未校正 p、Bonferroni 校正 p（×8）、Benjamini-Hochberg FDR。
#       并对「整个方向 A 成立」这个复合假设做检验（Fisher 合并 / min-p 校正）。
#
# 依赖：numpy + stdlib

import os
import math
import collections
import statistics

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

# G2/G3 测过的全部 8 对（这就是「族」，family size = 8）
PAIRS = [(59, 60, "Pr/Nd"), (65, 66, "Tb/Dy"), (60, 66, "Nd/Dy"),
         (68, 67, "Er/Ho"), (57, 58, "La/Ce"), (60, 65, "Nd/Tb"),
         (63, 64, "Eu/Gd"), (64, 65, "Gd/Tb")]
M = len(PAIRS)   # 族大小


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
    """单侧 P(X >= k | n, p) 精确二项"""
    if k <= 0:
        return 1.0
    if k > n:
        return 0.0
    return sum(math.comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k, n + 1))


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

    print("=" * 84)
    print(f"G3-② 多重性校正（族大小 M = {M} 个金属对同时检验）")
    print("=" * 84)
    print("H0: 结构 kNN 方向准确率 = 多数类基线（精确二项，单侧）\n")
    print(f"{'pair':8} {'n':>3} {'准确':>6} {'基线':>6} {'k':>2} "
          f"{'p_raw':>9} {'p_Bonf':>9} {'p_BH':>9}  {'未校正':>7} {'Bonf':>6} {'FDR':>5}")

    recs = []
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
        Ssub = S[np.ix_(idxs, idxs)]
        pos = int((y > 0.02).sum()); neg = int((y < -0.02).sum())
        base = max(pos, neg) / (pos + neg) if (pos + neg) else float("nan")

        best = None
        for k in (1, 3, 5, 7):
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
        p_raw = binom_sf(h, t, base)
        recs.append(dict(name=name, n=len(y), acc=acc, base=base, k=k,
                         h=h, t=t, p_raw=p_raw))

    # Bonferroni
    for r in recs:
        r["p_bonf"] = min(1.0, r["p_raw"] * M)

    # Benjamini-Hochberg
    ordered = sorted(recs, key=lambda x: x["p_raw"])
    for rank, r in enumerate(ordered, start=1):
        r["p_bh"] = min(1.0, r["p_raw"] * M / rank)
    # 单调化（BH 要求 p_bh 非降）
    prev = 1.0
    for r in reversed(ordered):
        r["p_bh"] = min(r["p_bh"], prev)
        prev = r["p_bh"]

    for r in recs:
        unc = "✓" if r["p_raw"] < 0.05 else "—"
        bon = "✓" if r["p_bonf"] < 0.05 else "—"
        bh = "✓" if r["p_bh"] < 0.05 else "—"
        print(f"{r['name']:8} {r['n']:3} {r['acc']:6.1%} {r['base']:6.1%} {r['k']:2} "
              f"{r['p_raw']:9.2e} {r['p_bonf']:9.2e} {r['p_bh']:9.2e}  "
              f"{unc:>7} {bon:>6} {bh:>5}")

    print("\n" + "=" * 84)
    print("汇总")
    print("=" * 84)
    n_unc = sum(1 for r in recs if r["p_raw"] < 0.05)
    n_bon = sum(1 for r in recs if r["p_bonf"] < 0.05)
    n_bh = sum(1 for r in recs if r["p_bh"] < 0.05)
    print(f"未校正显著 (p<0.05):        {n_unc}/{len(recs)}")
    print(f"Bonferroni 显著 (p*M<0.05): {n_bon}/{len(recs)}")
    print(f"BH-FDR 显著 (q<0.05):       {n_bh}/{len(recs)}")
    surv_bon = [r["name"] for r in recs if r["p_bonf"] < 0.05]
    surv_bh = [r["name"] for r in recs if r["p_bh"] < 0.05]
    print(f"\nBonferroni 存活: {surv_bon if surv_bon else '无'}")
    print(f"FDR 存活:        {surv_bh if surv_bh else '无'}")

    # 与 G2 的「4 个稳健对」对照
    g2_robust = ["Nd/Dy", "La/Ce", "Nd/Tb", "Gd/Tb"]
    print(f"\nG2 报告的 4 个稳健对: {g2_robust}")
    print(f"  其中 Bonferroni 存活: {[x for x in g2_robust if x in surv_bon]}")
    print(f"  其中 FDR 存活:        {[x for x in g2_robust if x in surv_bh]}")

    # Fisher 合并：对整个方向 A（任一金属对有效）做复合检验
    # 用 min-p 校正更合适：p_min_corrected = 1 - (1 - p_min)^M
    p_min = min(r["p_raw"] for r in recs)
    p_min_corr = 1 - (1 - p_min) ** M
    print(f"\n复合假设（至少一对有效）min-p 校正：")
    print(f"  p_min = {p_min:.2e}  校正后 = {p_min_corr:.2e}  "
          f"→ {'显著' if p_min_corr < 0.05 else '不显著'}")

    print("\n" + "=" * 84)
    print("判读")
    print("=" * 84)
    if n_bon >= 1:
        print("⇒ **即使在最严格的 Bonferroni 校正下，仍有金属对显著。**")
        print("   这说明「配体结构携带选择性信息」不是多重比较的假象。")
    else:
        print("⇒ **Bonferroni 校正后无一对显著。**")
        print("   G2 的「4 个稳健对」可能是多重比较的产物，需重新评估。")
    print()
    print("⚠ 校正说明：")
    print(f"  族大小 M={M} 取「实际测过的对」，这是保守的做法。")
    print("  若认为族应为「全部 91 个可能的镧系对」，M 应取 91，")
    print("  则 Bonferroni 阈值更严（0.05/91=5.5e-4）。")
    print()
    print("  ▼ 更保守口径 M=91（全部镧系对）下的存活情况：")
    surv91 = [r for r in recs if r["p_raw"] * 91 < 0.05]
    for r in recs:
        mark = "✓" if r["p_raw"] * 91 < 0.05 else "—"
        print(f"    {r['name']:8} p_raw={r['p_raw']:.2e}  p*91={r['p_raw']*91:.2e}  {mark}")
    print(f"  M=91 存活: {[r['name'] for r in surv91] if surv91 else '无'}")
    print()
    print("  主报 M=8（只对实际做过的 8 次检验校正，标准做法）；M=91 作为最保守边界。")


if __name__ == "__main__":
    main()
