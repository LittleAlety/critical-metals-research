#!/usr/bin/env python3
# G3-④ 验证 C033 假说：「效应量小 ⇒ 结构预测力弱」
#
# 假说来源：G2/G3-① 观察到效应最小的 Er/Ho（|ΔlogD|=0.0164）是唯一
#           「结构劣于条件」的对。若假说成立，则：
#     H1: 结构预测力（准确率 - 基线）与该对的「跨配体选择性变异」正相关
#     H2: 且与「效应量大小」正相关
#
# 检验：对全部 91 个镧系对计算
#   - 效应量：|中位 ΔlogD|
#   - 跨配体变异：ΔlogD 在配体间的标准差（或 IQR）
#   - 结构预测力：(LOO 准确率 - 多数类基线)
# 然后看三者的 Spearman 相关。
#
# 若 H1/H2 成立，则可以用「效应量/变异」**事前预测**哪些对结构必然无力。
# 这是把结论从「8 对实测」推向「91 对可预测」的唯一途径。
#
# 依赖：numpy + stdlib

import os
import collections
import statistics
from itertools import combinations

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

AN = {57: "La", 58: "Ce", 59: "Pr", 60: "Nd", 62: "Sm", 63: "Eu", 64: "Gd",
      65: "Tb", 66: "Dy", 67: "Ho", 68: "Er", 69: "Tm", 70: "Yb", 71: "Lu"}
MIN_LIG = 10   # 至少这么多配体才做检验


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


def rank(v):
    order = np.argsort(v, kind="mergesort")
    r = np.empty(len(v))
    i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        r[order[i:j + 1]] = (i + j) / 2.0 + 1
        i = j + 1
    return r


def spear(x, y):
    rx, ry = rank(np.asarray(x)), rank(np.asarray(y))
    return float(np.corrcoef(rx, ry)[0, 1])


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

    # 收集全部对
    present = sorted({r["el"] for r in rows})
    recs = []
    print("扫描全部镧系对，计算效应量/变异/结构预测力...")
    for a, b in combinations(present, 2):
        vals = {}
        for i, fp in enumerate(ligs):
            d = lig_delta(fp, a, b)
            if d is not None:
                vals[i] = d
        if len(vals) < MIN_LIG:
            continue
        idxs = np.array(sorted(vals))
        y = np.array([vals[i] for i in idxs])
        Ssub = S[np.ix_(idxs, idxs)]
        pos = int((y > 0.02).sum()); neg = int((y < -0.02).sum())
        if pos + neg == 0:
            continue
        base = max(pos, neg) / (pos + neg)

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
        if t < 10:
            continue
        recs.append(dict(
            name=f"{AN[a]}/{AN[b]}",
            n_lig=len(y),
            eff=abs(statistics.median(y)),           # 效应量
            sd=statistics.pstdev(y),                 # 跨配体离散
            iqr=(statistics.quantiles(y, n=4)[2] - statistics.quantiles(y, n=4)[0]) if len(y) > 3 else 0.0,
            acc=acc, base=base, lift=acc - base, k=k, t=t))

    print(f"可检验的对: {len(recs)}（≥{MIN_LIG} 配体且有效方向样本 ≥10）\n")

    eff = [r["eff"] for r in recs]
    sd = [r["sd"] for r in recs]
    iqr = [r["iqr"] for r in recs]
    lift = [r["lift"] for r in recs]
    acc = [r["acc"] for r in recs]
    nl = [r["n_lig"] for r in recs]

    print("=" * 74)
    print("C033 假说检验：结构预测力 vs 效应量 / 跨配体变异")
    print("=" * 74)
    print(f"{'相关对':38} {'Spearman ρ':>12}  {'n':>4}")
    print(f"{'落点: lift vs |中位 ΔlogD| (效应量)':38} {spear(lift, eff):+12.3f}  {len(recs):4}")
    print(f"{'落点: lift vs 标准差 (跨配体离散)':38} {spear(lift, sd):+12.3f}  {len(recs):4}")
    print(f"{'落点: lift vs IQR':38} {spear(lift, iqr):+12.3f}  {len(recs):4}")
    print()
    print(f"{'落点: 准确率 vs 效应量':38} {spear(acc, eff):+12.3f}  {len(recs):4}")
    print(f"{'落点: 准确率 vs 标准差':38} {spear(acc, sd):+12.3f}  {len(recs):4}")
    print()
    print(f"{'对照: lift vs 配体数 (混杂检查)':38} {spear(lift, nl):+12.3f}  {len(recs):4}")
    print(f"{'对照: 效应量 vs 配体数':38} {spear(eff, nl):+12.3f}  {len(recs):4}")

    # 分层：按效应量三分位看 lift
    print("\n" + "=" * 74)
    print("分层：按效应量（|中位 ΔlogD|）三分位看结构预测力")
    print("=" * 74)
    order = np.argsort(eff)
    third = len(order) // 3
    groups = [("低效应（最小 1/3）", order[:third]),
              ("中效应", order[third:2 * third]),
              ("高效应（最大 1/3）", order[2 * third:])]
    print(f"{'组':20} {'n对':>4} {'效应范围':>16} {'平均lift':>10} {'平均准确率':>11}")
    for label, idxs in groups:
        es = [eff[i] for i in idxs]
        li = [lift[i] for i in idxs]
        ac = [acc[i] for i in idxs]
        print(f"{label:20} {len(idxs):4} [{min(es):.4f},{max(es):.4f}] "
              f"{statistics.mean(li):+10.1%} {statistics.mean(ac):11.1%}")

    # Er/Ho 定位
    eh = [r for r in recs if r["name"] in ("Er/Ho", "Ho/Er")]
    print("\n" + "=" * 74)
    print("Er/Ho 在全体中的位置")
    print("=" * 74)
    if eh:
        r = eh[0]
        pct_eff = sum(1 for x in eff if x < r["eff"]) / len(eff)
        pct_lift = sum(1 for x in lift if x < r["lift"]) / len(lift)
        print(f"Er/Ho: 效应量={r['eff']:.4f}（第 {pct_eff:.0%} 分位，越小越靠前）")
        print(f"        lift={r['lift']:+.1%}（第 {pct_lift:.0%} 分位）")
        print(f"        准确率={r['acc']:.1%}  基线={r['base']:.1%}  n={r['n_lig']}")
        print(f"  → 若假说成立，Er/Ho 应同时是「效应小」和「lift 低」，实测：", end="")
        ok = pct_eff < 0.33 and pct_lift < 0.50
        print("**一致**" if ok else "**不完全一致**")

    # 反例：lift 高但效应小的对
    print("\n" + "=" * 74)
    print("假说的反例检查（若有，假说需修正）")
    print("=" * 74)
    med_eff = statistics.median(eff)
    hilo = [r for r in recs if r["eff"] < med_eff and r["lift"] > 0.15]
    lohi = [r for r in recs if r["eff"] > med_eff and r["lift"] < 0.05]
    print(f"效应小（<中位 {med_eff:.4f}）但 lift 高（>15%）：{len(hilo)} 个")
    for r in hilo[:5]:
        print(f"   {r['name']:8} eff={r['eff']:.4f} lift={r['lift']:+.1%} n={r['n_lig']}")
    print(f"效应大（>中位）但 lift 低（<5%）：{len(lohi)} 个")
    for r in lohi[:5]:
        print(f"   {r['name']:8} eff={r['eff']:.4f} lift={r['lift']:+.1%} n={r['n_lig']}")

    # 结论
    print("\n" + "=" * 74)
    print("判定")
    print("=" * 74)
    r_sd = spear(lift, sd)
    r_eff = spear(lift, eff)
    if r_sd > 0.3 and r_eff > 0.2:
        print(f"⇒ **假说成立**：lift 与跨配体离散 ρ={r_sd:+.3f}、与效应量 ρ={r_eff:+.3f}。")
        print("  可用「跨配体选择性变异」事前预测哪些对结构必然无力。")
    elif r_sd > 0.3:
        print(f"⇒ **部分成立**：lift 与离散相关（ρ={r_sd:+.3f}），但与效应量关系弱（ρ={r_eff:+.3f}）。")
        print("  决定结构预测力的是「变异」而非「效应大小」。")
    else:
        print(f"⇒ **假说未获支持**：ρ(lift,离散)={r_sd:+.3f}、ρ(lift,效应)={r_eff:+.3f}。")
        print("  「效应小 ⇒ 结构无力」不是普遍规律，Er/Ho 可能是特例。")


if __name__ == "__main__":
    main()
