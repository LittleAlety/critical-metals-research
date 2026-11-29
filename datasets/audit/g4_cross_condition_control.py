#!/usr/bin/env python3
# G4-①b 跨条件外推的「规模匹配随机对照」
#
# 上一版的问题（我自己发现）：同层 LOO 用 n−1 个样本训练；
# 跨层只用一个层（n≈8–29）训练。样本少了，准确率本来就会掉。
# 所以「跨层下降」可能只是「训练集变小」，不是「条件变了」。
#
# 修正设计：
#   对每个跨层比较（训 A 层 → 测 B 层，|A|=nA, |B|=nB）：
#     对照 = 随机挑 nA 个配体训练、nB 个配体测试，重复 200 次取均值。
#         （随机拆分打散条件，所以没有条件位移，只有样本量效应 + 结构外推）
#   判定：
#     若 跨层 acc ≈ 随机对照 acc  ⇒ 下降来自样本量，不是条件
#     若 跨层 acc << 随机对照 acc ⇒ 才是真正的条件外推失败
#
# 同时排除「训练层单一类」的退化情况（基线 ≥95% 或 ≤5% 不构成有效训练）。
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
PAIRS = [(60, 66, "Nd/Dy"), (57, 58, "La/Ce"), (60, 65, "Nd/Tb"),
         (64, 65, "Gd/Tb"), (68, 67, "Er/Ho"), (59, 60, "Pr/Nd")]
N_SPLITS = 200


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

    prof = {}
    for i in range(n):
        acids = [r["acid"] for r in fp2rows[ligs[i]]]
        Ts = [r["T"] for r in fp2rows[ligs[i]]]
        ras = [r["ra"] for r in fp2rows[ligs[i]]]
        prof[i] = (statistics.median(acids), statistics.median(Ts), statistics.median(ras))

    def strata(dim, i):
        acid, T, ra = prof[i]
        if dim == "acid":
            return "低" if acid < 1.0 else ("中" if acid < 3.0 else "高")
        if dim == "ratio":
            return "10:0" if abs(ra - 10) < 0.5 else "其他"
        raise ValueError(dim)

    def acc_pred(Ssub, y, k, tr, te):
        h = t = 0
        for p in te:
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
        return (h / t if t else float("nan"))

    rng = np.random.default_rng(20261129)
    print("=" * 88)
    print("G4-①b 跨条件外推（规模匹配随机对照）")
    print("=" * 88)
    print("对照 = 同规模随机拆分 200 次。只有「跨层 << 随机对照」才是真条件外推失败。\n")

    verdicts = collections.defaultdict(list)
    for a, b, pname in PAIRS:
        vals = {}
        for i, fp in enumerate(ligs):
            d = lig_delta(fp, a, b)
            if d is not None:
                vals[i] = d
        if len(vals) < 15:
            continue
        idxs = np.array(sorted(vals))
        y = np.array([vals[i] for i in idxs])
        Ssub = S[np.ix_(idxs, idxs)]

        print(f"### {pname}（n={len(y)}）")
        for dim, dlabel in (("acid", "酸浓度"), ("ratio", "相比")):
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
                    tr = np.array(groups[src]); te = np.array(groups[dst])
                    # 退化检查
                    tr_y = y[tr]
                    tp = (tr_y > 0.02).sum(); tn = (tr_y < -0.02).sum()
                    tr_base = max(tp, tn) / (tp + tn) if (tp + tn) else float("nan")
                    # 退化检查：训练层近乎单一类（多数类占比 >=95%）
                    # 注：tr_base = max(pos,neg)/(pos+neg) 恒 >= 0.5，
                    #     故只需上界；原写 `<= 0.55` 会误删均衡层（已修，REV-06）。
                    if tr_base >= 0.95:
                        print(f"  {dlabel} {src}→{dst}: 训练层退化（基线 {tr_base:.0%}），跳过")
                        continue
                    # 跨层
                    cross = max(acc_pred(Ssub, y, k, tr, te) for k in (1, 3, 5))
                    # 同规模随机对照
                    ctrl = []
                    for _ in range(N_SPLITS):
                        perm = rng.permutation(len(y))
                        rtr = perm[:len(tr)]; rte = perm[len(tr):len(tr) + len(te)]
                        accs = [acc_pred(Ssub, y, k, rtr, rte) for k in (1, 3, 5)]
                        accs = [x for x in accs if not np.isnan(x)]
                        if accs:
                            ctrl.append(max(accs))
                    if not ctrl:
                        continue
                    cm = statistics.mean(ctrl)
                    diff = cross - cm
                    # 判定：跨层 vs 随机对照
                    if diff < -0.20:
                        v = "**条件外推失败**"
                        verdicts[dim].append("fail")
                    elif diff < -0.10:
                        v = "条件外推受损"
                        verdicts[dim].append("partial")
                    else:
                        v = "与随机对照相当（下降是样本量）"
                        verdicts[dim].append("ok")
                    print(f"  {dlabel} {src}→{dst}: 跨层={cross:.1%}  "
                          f"随机对照={cm:.1%} (nA={len(tr)},nB={len(te)})  差={diff:+.1%}  {v}")
        print()

    print("=" * 88)
    print("汇总")
    print("=" * 88)
    for dim, label in (("acid", "酸浓度"), ("ratio", "相比")):
        v = verdicts[dim]
        if not v:
            continue
        c = collections.Counter(v)
        print(f"{label}: 共 {len(v)} 个有效跨层比较")
        print(f"   条件外推失败 (<-20pp): {c['fail']}")
        print(f"   条件外推受损 (-20~-10pp): {c['partial']}")
        print(f"   与随机对照相当 (≥-10pp): {c['ok']}")

    # ---- 按训练层规模分层（区分可靠与噪声）----
    print("\n" + "=" * 88)
    print("按训练层规模分层（nA≥20 才可靠；nA<15 视为噪声）")
    print("=" * 88)
    recs = []
    for a, b, pname in PAIRS:
        vals = {}
        for i, fp in enumerate(ligs):
            d = lig_delta(fp, a, b)
            if d is not None:
                vals[i] = d
        if len(vals) < 15:
            continue
        idxs = np.array(sorted(vals))
        y = np.array([vals[i] for i in idxs])
        Ssub = S[np.ix_(idxs, idxs)]
        for dim in ("acid", "ratio"):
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
                    tr = np.array(groups[src]); te = np.array(groups[dst])
                    tr_y = y[tr]
                    tp = (tr_y > 0.02).sum(); tn = (tr_y < -0.02).sum()
                    tr_base = max(tp, tn) / (tp + tn) if (tp + tn) else float("nan")
                    # 退化检查：训练层近乎单一类（多数类占比 >=95%）
                    # 注：tr_base = max(pos,neg)/(pos+neg) 恒 >= 0.5，
                    #     故只需上界；原写 `<= 0.55` 会误删均衡层（已修，REV-06）。
                    if tr_base >= 0.95:
                        continue
                    cross = max(acc_pred(Ssub, y, k, tr, te) for k in (1, 3, 5))
                    ctrl = []
                    for _ in range(N_SPLITS):
                        perm = rng.permutation(len(y))
                        rtr = perm[:len(tr)]; rte = perm[len(tr):len(tr) + len(te)]
                        accs = [acc_pred(Ssub, y, k, rtr, rte) for k in (1, 3, 5)]
                        accs = [x for x in accs if not np.isnan(x)]
                        if accs:
                            ctrl.append(max(accs))
                    if not ctrl:
                        continue
                    recs.append((dim, pname, f"{src}→{dst}", len(tr), len(te),
                                 cross, statistics.mean(ctrl),
                                 cross - statistics.mean(ctrl)))

    for lo, hi, label in [(20, 9999, "nA>=20 (reliable)"), (15, 20, "nA 15-19 (medium)"), (0, 15, "nA<15 (noise)")]:
        sub = [r for r in recs if lo <= r[3] < hi]
        if not sub:
            print(f"{label}: none")
            continue
        fail = [r for r in sub if r[7] < -0.20]
        ok = [r for r in sub if r[7] >= -0.10]
        print(f"{label}: n={len(sub)}  fail={len(fail)}  comparable={len(ok)}  "
              f"mean_diff={statistics.mean([r[7] for r in sub]):+.1%}")
        for r in sub:
            print(f"    {r[1]:8} {r[2]:12} nA={r[3]:3} nB={r[4]:2} "
                  f"cross={r[5]:.1%} ctrl={r[6]:.1%} diff={r[7]:+.1%}")

    print("\n判读：")
    for lo, hi, label in [(20, 9999, "nA>=20"), (0, 9999, "全部")]:
        sub = [r for r in recs if lo <= r[3] < hi]
        if not sub:
            continue
        for dim in ("acid", "ratio"):
            d = [r[7] for r in sub if r[0] == dim]
            if not d:
                continue
            failrate = sum(1 for x in d if x < -0.20) / len(d)
            print(f"  [{label}] {dim}: n={len(d)} fail={failrate:.0%} "
                  f"mean={statistics.mean(d):+.1%} median={statistics.median(d):+.1%}")


if __name__ == "__main__":
    main()
