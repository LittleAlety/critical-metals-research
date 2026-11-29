#!/usr/bin/env python3
# W9 阈值敏感性：Tanimoto 0.3 / 0.4 / 0.5 / 0.6 / 0.7 下 v5 的 2 GO / 4 NO-GO 是否稳定
#
# W8 用 Tanimoto<0.5 定义一个「真外推」，得到 2 GO / 4 NO-GO。
# 但 0.5 是从 G3 沿用的阈值，不是最优。
# 若结论只在 0.5 附近成立，那它就是个阈值artifact。
#
# 本文件扫 5 个阈值，检查：
#   Q1 每个对在各阈值下是否仍「超基线 +10pp」？
#   Q2 Nd/Dy 与 Nd/Tb 的优势是否跨阈值稳健？
#   Q3 La/Ce、Gd/Tb、Tb/Dy、Pr/Nd 的失败是否跨阈值稳健？
#
# 判定：若某对的 GO/NO-GO 在 0.3–0.7 全部一致 ⇒ 该对判定稳健
#       若只在某个阈值成立 ⇒ 判定不稳健，须报出来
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
THRESHOLDS = [0.3, 0.4, 0.5, 0.6, 0.7]
GATE = 0.10   # 超基线 +10pp 才算有效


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

    print("=" * 96)
    print("W9 阈值敏感性：v5 的 2 GO / 4 NO-GO 是否在 Tanimoto 0.3–0.7 上稳健？")
    print("=" * 96)
    print(f"规则：跨文献（ref 不同）且 Tanimoto < 阈值；k=3；超基线 ≥{GATE:.0%} 才算有效\n")

    results = {}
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
        pos = int((y > 0.02).sum()); neg = int((y < -0.02).sum())
        base = max(pos, neg) / (pos + neg)

        row = {}
        for th in THRESHOLDS:
            h = t = 0
            avail = []
            for p in range(len(y)):
                cand = np.array([q for q in range(len(y))
                                 if q != p and rf[q] != rf[p] and Ss[p, q] < th])
                avail.append(len(cand))
                if len(cand) < 1:
                    continue
                o = np.argsort(-Ss[p, cand])[:3]
                tr = cand[o]
                w = Ss[p, tr]
                pred = float(np.dot(w, y[tr]) / w.sum()) if w.sum() > 0 else y[tr].mean()
                if abs(pred) > 0.02 and abs(y[p]) > 0.02:
                    t += 1
                    if np.sign(pred) == np.sign(y[p]):
                        h += 1
            acc = h / t if t else float("nan")
            row[th] = (acc, acc - base, statistics.median(avail), t)
        results[nm] = (base, row)

    # 打印
    hdr = "  ".join(f"{th:.1f}" for th in THRESHOLDS)
    print(f"{'对':8} {'基线':>7}   " + "  ".join(f"{'T<'+str(th):>8}" for th in THRESHOLDS) + "   稳健?")
    print("-" * 92)
    for nm, (base, row) in results.items():
        cells = []
        verdicts = []
        for th in THRESHOLDS:
            acc, d, nav, t = row[th]
            if np.isnan(acc):
                cells.append(f"{'n/a':>8}")
                verdicts.append(None)
            else:
                cells.append(f"{d:+8.1%}")
                verdicts.append(d >= GATE)
        real = [v for v in verdicts if v is not None]
        if not real:
            robust = "n/a"
        elif all(real):
            robust = "**全过**"
        elif not any(real):
            robust = "**全败**"
        else:
            robust = "**不稳定**"
        print(f"{nm:8} {base:7.1%}   " + "  ".join(cells) + f"   {robust}")

    print("\n" + "=" * 96)
    print("逐对判定（阈值稳健性）")
    print("=" * 96)
    for nm, (base, row) in results.items():
        ds = [row[th][1] for th in THRESHOLDS if not np.isnan(row[th][0])]
        navs = [row[th][2] for th in THRESHOLDS]
        print(f"  {nm:8} 增量范围 {min(ds):+.1%} ~ {max(ds):+.1%}  "
              f"可用邻居中位 {min(navs):.0f}–{max(navs):.0f}")
    print()
    print("  ⇒ 若 Nd/Dy 与 Nd/Tb 在全部阈值上 >+10pp，且其余四个对在全部阈值上 <+10pp，")
    print("     则 v5 的 2 GO / 4 NO-GO **不是阈值 artifact**。")

    print("\n⚠ 局限：")
    print("  1. 只在 6 个对上扫；阈值步长 0.1 较粗。")
    print("  2. 阈值越低 ⇒ 可用邻居越少（见中位数列），小样本波动越大。")
    print("  3. k 固定为 3，未扫 k。")
    print("  4. 未做置换检验——本文件只查「是否跨阈值同向」，不查显著性。")


if __name__ == "__main__":
    main()
