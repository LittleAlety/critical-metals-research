#!/usr/bin/env python3
# W7 分解方向预测准确率：同论文记忆 vs 跨论文结构
#
# W6 发现 ECFP k=1 近邻 49.5% 同论文（随机 2.9%）。
# 所以 81.0% 里可能有一部分是「记住了同一篇论文的结论」，不是结构泛化。
#
# 本文件把准确率分解成三档（对每一对、按 k 三档全报，不只报最优）：
#   A 全近邻        （现状，81.0% 类）
#   B 只用跨文献近邻 （真正的跨研究泛化）
#   C 只用同文献近邻 （纯记忆）
#   基线 = 多数类
#
# 关键问题：
#   Q1 B（跨文献）比基线高多少？那才是真实泛化力。
#   Q2 C 是否显著高于 A、B？（若是，说明同文献记忆很强）
#   Q3 A − B 就是「同文献记忆」的贡献 —— 报告这个数。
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
KS = (1, 3, 5)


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

    print("=" * 96)
    print("W7 方向预测准确率分解：同论文记忆 vs 跨论文结构")
    print("=" * 96)
    print("三档：A 全近邻 / B 只用跨文献近邻（真实泛化）/ C 只用同文献近邻（纯记忆）")
    print("每档报 k=1/3/5 三值（不只报最优，按 DEC-031）\n")

    for a, b, nm in PAIRS:
        vals, refs = {}, {}
        for i, fp in enumerate(ligs):
            d = lig_delta(fp, a, b)
            if d is not None:
                vals[i] = d
                refs[i] = lig_ref(fp)
        if len(vals) < 10:
            continue
        idxs = np.array(sorted(vals))
        y = np.array([vals[i] for i in idxs])
        rf = [refs[i] for i in idxs]
        Ss = S[np.ix_(idxs, idxs)]
        pos = int((y > 0.02).sum()); neg = int((y < -0.02).sum())
        base = max(pos, neg) / (pos + neg) if (pos + neg) else float("nan")

        def acc(mode, k):
            h = t = 0
            for p in range(len(y)):
                tr = np.delete(np.arange(len(y)), p)
                if mode == "cross":
                    tr2 = np.array([q for q in tr if rf[q] != rf[p]])
                elif mode == "same":
                    tr2 = np.array([q for q in tr if rf[q] == rf[p]])
                else:
                    tr2 = tr
                if len(tr2) < 1:
                    continue
                sims = Ss[p, tr2]
                o = np.argsort(-sims)[:k]
                w = sims[o]
                pred = float(np.dot(w, y[tr2][o]) / w.sum()) if w.sum() > 0 else y[tr2].mean()
                if abs(pred) > 0.02 and abs(y[p]) > 0.02:
                    t += 1
                    if np.sign(pred) == np.sign(y[p]):
                        h += 1
            return h / t if t else float("nan")

        A = {k: acc("all", k) for k in KS}
        B = {k: acc("cross", k) for k in KS}
        C = {k: acc("same", k) for k in KS}
        fmt = lambda d: " ".join(f"{d[k]:5.1%}" if not np.isnan(d[k]) else "  n/a" for k in KS)
        print(f"### {nm}（n={len(y)}，基线 {base:.1%}）")
        print(f"    A 全近邻      {fmt(A)}")
        print(f"    B 跨文献      {fmt(B)}")
        print(f"    C 同文献      {fmt(C)}")
        # 用 k=3（中位 k）做分解
        kk = 3
        gap = A[kk] - B[kk]
        print(f"    → A−B（同文献记忆贡献，k={kk}）= {gap:+.1%}")
        print(f"    → B − 基线（真实泛化增量）= {B[kk]-base:+.1%}")
        print()

    print("=" * 96)
    print("判读说明")
    print("=" * 96)
    print("  · A **不是**泛化能力，它是「同文献记忆 + 跨文献结构」的混合。")
    print("  · **B 才是跨研究泛化能力**，应作为主报告数字。")
    print("  · C 高于 A 说明同文献记忆确实强；C 的样本极小（同文献配体常只有 1–4 个）。")
    print("  · 若 B 只比基线高几个百分点 ⇒ 「结构跨研究泛化」基本不成立。")
    print()
    print("⚠ 局限：")
    print("  1. `ref` 是「论文」不是「化学体系」，同文献也可能含不同骨架。")
    print("  2. B 档里可用邻居数骤减（跨文献的近邻），k 大时可能不足。")
    print("  3. C 档邻居通常 <5 个，n 极小，波动大。")
    print("  4. 未做置换检验：B − 基线 的显著性未算。这是本文件最大缺口。")


if __name__ == "__main__":
    main()
