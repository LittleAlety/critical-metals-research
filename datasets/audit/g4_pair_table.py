#!/usr/bin/env python3
# G4-② 91 个镧系对的完整可预测性表
#
# 目标：产出一张可复用的表，回答「哪些镧系对的结构预测有效、哪些无效」。
# 每个对给出：
#   - 配体数、方向准确率、多数类基线
#   - 归一化 lift = lift/(1−基线)（按 DEC-039，跨对唯一可比的 lift 口径）
#   - Bonferroni M=91 校正后的 p（M 取「全部可能镧系对」，最保守）
#   - k=1/3/5 三档准确率（按 DEC-031，不只报最优 k）
#   - 分类：结构有效 / 边界 / 无效 / 数据不足
#
# 分类标准（预先声明，跑之前定）：
#   结构有效：三档 k 全部 > 基线 +10pp 且 Bonf(M=91) p<0.05
#   边界    ：三档 k 中至少两档 > 基线 +10pp，或 Bonf p<0.05 但不满足三档
#   无效    ：其余（但配体数足够）
#   数据不足：配体 < 15 或有效方向样本 < 10
#
# 依赖：numpy + stdlib

import os
import math
import collections
import statistics
from itertools import combinations

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

AN = {57: "La", 58: "Ce", 59: "Pr", 60: "Nd", 62: "Sm", 63: "Eu", 64: "Gd",
      65: "Tb", 66: "Dy", 67: "Ho", 68: "Er", 69: "Tm", 70: "Yb", 71: "Lu"}
M_PAIRS = 91   # 14 选 2
MIN_LIG = 15
MIN_DIR = 10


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
    sums = X.sum(axis=1); D = X @ X.T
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

    present = sorted({r["el"] for r in rows})
    print(f"扫描 {len(present)} 个金属的 {len(list(combinations(present,2)))} 个对...")
    recs = []
    for a, b in combinations(present, 2):
        vals = {}
        for i, fp in enumerate(ligs):
            d = lig_delta(fp, a, b)
            if d is not None:
                vals[i] = d
        if len(vals) < MIN_LIG:
            recs.append(dict(name=f"{AN[a]}/{AN[b]}", n_lig=len(vals), status="数据不足"))
            continue
        idxs = np.array(sorted(vals))
        y = np.array([vals[i] for i in idxs])
        Ssub = S[np.ix_(idxs, idxs)]
        pos = int((y > 0.02).sum()); neg = int((y < -0.02).sum())
        if pos + neg < MIN_DIR:
            recs.append(dict(name=f"{AN[a]}/{AN[b]}", n_lig=len(vals), status="数据不足"))
            continue
        base = max(pos, neg) / (pos + neg)

        accs = {}
        for k in (1, 3, 5):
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
            accs[k] = (h / t if t else float("nan"), h, t)
        kbest = max(accs, key=lambda k: accs[k][0] if not np.isnan(accs[k][0]) else -1)
        acc, h, t = accs[kbest]
        lift = acc - base
        cap = 1 - base
        norm = lift / cap if cap > 0 else float("nan")
        p_raw = binom_sf(h, t, base)
        p_bonf = min(1.0, p_raw * M_PAIRS)
        # 三档稳健性
        lifts = {k: (accs[k][0] - base if not np.isnan(accs[k][0]) else float("nan")) for k in accs}
        n_ok = sum(1 for k in lifts if not np.isnan(lifts[k]) and lifts[k] >= 0.10)

        if n_ok == 3 and p_bonf < 0.05:
            status = "结构有效"
        elif n_ok >= 2 or (p_bonf < 0.05 and n_ok >= 1):
            status = "边界"
        else:
            status = "无效"
        recs.append(dict(name=f"{AN[a]}/{AN[b]}", n_lig=len(vals), base=base,
                         acc=acc, k=kbest, lift=lift, norm=norm, cap=cap,
                         p_raw=p_raw, p_bonf=p_bonf, n_ok=n_ok,
                         lifts=lifts, t=t, status=status))

    # ---- 输出表 ----
    order = {"结构有效": 0, "边界": 1, "无效": 2, "数据不足": 3}
    recs.sort(key=lambda r: (order[r["status"]],
                             -(r.get("norm") if r.get("norm") is not None and not np.isnan(r.get("norm", float("nan"))) else -9)))
    print("\n" + "=" * 108)
    print(f"G4-② 镧系对可预测性全表（Bonferroni M={M_PAIRS}；lift 归一化 = lift/(1−基线)）")
    print("=" * 108)
    print(f"{'对':9} {'n配体':>5} {'基线':>6} {'acc':>6} {'k':>2} {'归一lift':>9} "
          f"{'p_bonf':>10} {'三档过':>6} {'状态':>8}")
    print("-" * 108)
    for r in recs:
        if r["status"] == "数据不足":
            print(f"{r['name']:9} {r['n_lig']:5} {'—':>6} {'—':>6} {'—':>2} {'—':>9} "
                  f"{'—':>10} {'—':>6} {r['status']:>8}")
            continue
        print(f"{r['name']:9} {r['n_lig']:5} {r['base']:6.1%} {r['acc']:6.1%} {r['k']:2} "
              f"{r['norm']:9.3f} {r['p_bonf']:10.2e} {r['n_ok']:6} {r['status']:>8}")

    c = collections.Counter(r["status"] for r in recs)
    print("-" * 108)
    print(f"合计 {len(recs)} 对：", dict(c))

    # ---- 四类明细 ----
    for st in ("结构有效", "边界", "无效"):
        sub = [r for r in recs if r["status"] == st]
        print(f"\n### {st}（{len(sub)} 对）")
        for r in sub[:20]:
            print(f"  {r['name']:9} n={r['n_lig']:2} 基线={r['base']:.1%} acc={r['acc']:.1%} "
                  f"归一lift={r['norm']:+.3f} 三档过={r['n_ok']} p_bonf={r['p_bonf']:.1e}")
        if len(sub) > 20:
            print(f"  ...（共 {len(sub)} 对）")

    # ---- 与 G2/G3 的 4 个稳健对对照 ----
    print("\n" + "=" * 108)
    print("与 G2/G3 关注的 6 个对对照")
    print("=" * 108)
    focus = ["Nd/Dy", "La/Ce", "Nd/Tb", "Gd/Tb", "Er/Ho", "Pr/Nd"]
    for nm in focus:
        r = next((x for x in recs if x["name"] == nm), None)
        if not r:
            continue
        if r["status"] == "数据不足":
            print(f"  {nm:8} 数据不足")
        else:
            print(f"  {nm:8} {r['status']:8} acc={r['acc']:.1%} 基线={r['base']:.1%} "
                  f"归一lift={r['norm']:+.3f} 三档过={r['n_ok']}/3 p_bonf={r['p_bonf']:.1e}")


if __name__ == "__main__":
    main()
