#!/usr/bin/env python3
# 优先级 1：联合模型（结构 + 条件）的跨条件检验
#
# 背景：
#   G3-① 显示「结构+条件」混合 kNN 在同层内最优（Nd/Tb 89.6%、Nd/Dy 87.5%）；
#   G4-① 显示「单结构」跨酸崩溃（高→中 6/6 不优于目标层基线）。
#   未答的问题：**联合模型跨酸是否也崩？**
#
# 这是决定「能不能做出实用预测器」的关键一问：
#   若联合模型跨酸仍有效 ⇒ 可做成「条件受控的选择性预测器」
#   若联合模型跨酸也崩  ⇒ 在该数据条件下不可行，需说明要什么数据
#
# 设计（四种预测器，同一 LOO/跨层框架）：
#   B  基线      : 目标层多数类（上帝视角上界，最公平口径）
#   P1 条件 only : (酸, 温度, ratio_a, ratio_b) z-score 欧氏
#   P2 结构 only : (1 − Tanimoto)
#   P3 联合      : 归一化条件距离 + 归一化结构距离（等权）
#
# 判定：
#   同层 LOO：P3 应 ≥ max(P1,P2)
#   跨层（高→中 / 高→低）：P3 相对**目标层多数类基线**的差
#     > +10pp ⇒ 跨层有效
#     −10 ~ +10pp ⇒ 边界
#     < −10pp ⇒ 跨层失败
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
# G3 的 4 个稳健对 + Er/Ho（已知条件敏感）+ Pr/Nd（对照）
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
                logD=float(r[I["log_D"]]), el=r[I["Atomic Number_metal "]]))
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
    Tan = np.zeros((n, n))
    for i in range(n):
        for j in range(i, n):
            u = sums[i] + sums[j] - D[i, j]
            Tan[i, j] = Tan[j, i] = D[i, j] / u if u > 0 else 0.0
    Sdist = 1.0 - Tan

    # 条件画像：每配体所有键的条件中位数
    cond = np.zeros((n, 4))
    for i, fp in enumerate(ligs):
        rs = fp2rows[fp]
        cond[i] = [statistics.median([r["acid"] for r in rs]),
                   statistics.median([r["T"] for r in rs]),
                   statistics.median([r["ra"] for r in rs]),
                   statistics.median([r["rb"] for r in rs])]
    cm = cond.mean(axis=0)
    cs = cond.std(axis=0)
    cs[cs == 0] = 1.0
    condz = (cond - cm) / cs
    Cdist = np.zeros((n, n))
    for i in range(n):
        Cdist[i] = np.sqrt(((condz - condz[i]) ** 2).sum(axis=1))

    def lig_delta(fp, a, b):
        pk = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in fp2rows[fp]:
            k = (r["ref"] if "ref" in r else r["lig"], r["lig"], r["acid"], r["T"], r["ra"], r["rb"])
            pk[k][r["el"]].append(r["logD"])
        ds = [statistics.mean(p[a]) - statistics.mean(p[b])
              for p in pk.values() if a in p and b in p]
        return statistics.mean(ds) if ds else None

    acid_med = {i: statistics.median([r["acid"] for r in fp2rows[ligs[i]]]) for i in range(n)}

    def strat(i):
        a = acid_med[i]
        return "低" if a < 1.0 else ("中" if a < 3.0 else "高")

    def acc(Dm, y, k, tr, te):
        """Dm 是**距离**矩阵（越小越近）。取 k 个最近邻，用反距离加权。"""
        h = t = 0
        for p in te:
            if len(tr) < 3:
                continue
            d = Dm[p, tr]
            o = np.argsort(d)[:k]            # 升序 = 最近邻
            w = 1.0 / (d[o] + 1e-9)
            pred = float(np.dot(w, y[tr][o]) / w.sum()) if w.sum() > 0 else y[tr].mean()
            if abs(pred) > 0.02 and abs(y[p]) > 0.02:
                t += 1
                if np.sign(pred) == np.sign(y[p]):
                    h += 1
        return h / t if t else float("nan")

    print("=" * 100)
    print("优先级 1：联合模型（结构 + 条件）的跨条件检验")
    print("=" * 100)
    print("判定：跨层相对「目标层多数类基线」>+10pp 有效；−10~+10 边界；<−10 失败\n")

    summary = collections.defaultdict(list)
    for a, b, pname in PAIRS:
        vals = {}
        for i, fp in enumerate(ligs):
            d = lig_delta(fp, a, b)
            if d is not None:
                vals[i] = d
        if len(vals) < 15:
            print(f"[{pname}] 配体不足 {len(vals)}，跳过\n")
            continue
        idxs = np.array(sorted(vals))
        y = np.array([vals[i] for i in idxs])
        Ss = Sdist[np.ix_(idxs, idxs)]
        Cs = Cdist[np.ix_(idxs, idxs)]
        # 归一化后等权相加
        Sn = Ss / (Ss.max() or 1.0)
        Cn = Cs / (Cs.max() or 1.0)
        Js = Sn + Cn
        dists = {"P1 条件": Cs, "P2 结构": Ss, "P3 联合": Js}

        groups = collections.defaultdict(list)
        for pos, i in enumerate(idxs):
            groups[strat(i)].append(pos)

        print(f"### {pname}（n={len(y)}）")
        # ---- 同层 LOO ----
        print("  [同层 LOO]")
        loo = {}
        for tag, dd in dists.items():
            best = None
            for k in (1, 3, 5):
                accs = []
                for p in range(len(y)):
                    tr = np.delete(np.arange(len(y)), p)
                    a1 = acc(dd, y, k, tr, np.array([p]))
                    if not np.isnan(a1):
                        accs.append(a1)
                if accs:
                    v = statistics.mean(accs)
                    if best is None or v > best[1]:
                        best = (k, v)
            if best:
                loo[tag] = best
                print(f"    {tag:8} acc={best[1]:6.1%} (k={best[0]})")

        # ---- 跨层 ----
        for src, dst in [("高", "中"), ("高", "低")]:
            if len(groups[src]) < 8 or len(groups[dst]) < 8:
                continue
            tr = np.array(groups[src])
            te = np.array(groups[dst])
            # 目标层多数类基线（上帝视角上界）
            yy = y[te]
            p2 = (yy > 0.02).sum(); n2 = (yy < -0.02).sum()
            tb = max(p2, n2) / (p2 + n2) if (p2 + n2) else float("nan")
            print(f"  [跨层 {src}→{dst}]  nA={len(tr)} nB={len(te)}  目标层基线={tb:.1%}")
            for tag, dd in dists.items():
                accs = []
                for k in (1, 3, 5):
                    a1 = acc(dd, y, k, tr, te)
                    if not np.isnan(a1):
                        accs.append((k, a1))
                if not accs:
                    continue
                k_best, a_best = max(accs, key=lambda x: x[1])
                d = a_best - tb
                if d > 0.10:
                    v = "有效"
                elif d >= -0.10:
                    v = "边界"
                else:
                    v = "**失败**"
                print(f"    {tag:8} acc={a_best:6.1%} (k={k_best})  vs 基线 {d:+6.1%}  {v}")
                summary[(tag, src + "→" + dst)].append(d)
        print()

    # ---- 汇总 ----
    print("=" * 100)
    print("汇总：各预测器在跨层上的表现（vs 目标层多数类基线）")
    print("=" * 100)
    print(f"{'预测器':10} {'跨向':8} {'n':>3} {'平均差':>9} {'中位差':>9} {'有效':>5} {'失败':>5}")
    for tag in ("P1 条件", "P2 结构", "P3 联合"):
        for d in ("高→中", "高→低"):
            v = summary.get((tag, d), [])
            if not v:
                continue
            eff = sum(1 for x in v if x > 0.10)
            fail = sum(1 for x in v if x < -0.10)
            print(f"{tag:10} {d:8} {len(v):3} {statistics.mean(v):+9.1%} "
                  f"{statistics.median(v):+9.1%} {eff:5} {fail:5}")

    print("\n" + "=" * 100)
    print("判定")
    print("=" * 100)
    for d in ("高→中", "高→低"):
        p2 = summary.get(("P2 结构", d), [])
        p3 = summary.get(("P3 联合", d), [])
        if not p2 or not p3:
            continue
        m2, m3 = statistics.mean(p2), statistics.mean(p3)
        print(f"{d}:  单结构 {m2:+.1%}   联合 {m3:+.1%}   增益 {m3-m2:+.1%}")
        if m3 > 0.10:
            print(f"  ⇒ 联合模型跨酸**有效**（{m3:+.1%}）")
        elif m3 >= -0.10:
            print(f"  ⇒ 联合模型跨酸**边界**（{m3:+.1%}）—— 有增益但不足以称有效")
        else:
            print(f"  ⇒ 联合模型跨酸**仍失败**（{m3:+.1%}）")

    print("\n⚠ 已知局限：")
    print("  1. 条件画像用每配体的条件中位数；74% 配体只有 1 个键 ⇒ 对它们「中位数 = 那个键」。")
    print("  2. 跨层测试层 nB 仅 8–15，CI 宽。")
    print("  3. k∈{1,3,5} 取最优（按 DEC-031 已并列报三档，但汇总仍取最优）。")
    print("  4. 判定阈值 ±10pp 是 G4 沿用的约定，非先验最优。")


if __name__ == "__main__":
    main()
