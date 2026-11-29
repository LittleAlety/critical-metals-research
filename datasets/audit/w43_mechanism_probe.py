#!/usr/bin/env python3
# W43 机制探针 A：有醚/无醚 是不是某个连续描述符的粗糙二分？
#
# ## 口径卡
# 1. 量      ：方向（ΔlogD 符号）
# 2. 比较方向：ΔlogD > +0.02 轻；< −0.02 重
# 3. 符号约定：无反向
# 4. 统计    ：单变量 AUC + 逻辑回归（2 参数 vs 单描述符）；按 ref 聚类的置换
# 5. 来源    ：R06（D16）训练+验证集，**仅酰胺类**
# 6. 独立 n  ：ref
# 7. 阈值    ：ΔlogD 阈值 0.02；只比较「方向明确」的观测（|Δ|>0.02）
#
# 动机：
#   「有醚/无醚」是一个二值特征。若某个**连续**描述符（如 H 受体数、
#   TopoPSA、可旋转键、MolWt）能同样好地分开方向，那「醚氧」就不是特殊变量，
#   只是那条连续轴的极化。
#
#   本文件：
#     Q1 单变量 AUC：哪些描述符能分方向？
#     Q2 逻辑回归：`fr_ether>0` 的系数在控制其他描述符后还有多大？
#     Q3 二分 vs 连续：用「醚氧数目」代替二值，是否更好？
#
# 依赖：numpy + openpyxl + stdlib

import os
import collections
import statistics

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")
THRESH = 0.02
SEED = 20261129

DESCRIPTORS = [
    "fr_ether", "fr_amide", "NumHAcceptors", "NumHDonors",
    "NumHeteroatoms", "NumRotatableBonds", "MolWt", "HeavyAtomCount",
    "NumAromaticRings", "NumValenceElectrons", "TPSA", "MolLogP",
    "FractionCSP3", "NumAliphaticRings",
]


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
            d = dict(
                fp=tuple(r[0:2048]), acid=r[I["acid c.c./M"]], T=r[I["temperature"]],
                ra=r[I["volume ratio of solvent a"]], rb=r[I["volume ratio of solvent b"]],
                ref=r[I["reference"]], logD=float(r[I["log_D"]]),
                el=r[I["Atomic Number_metal "]])
            for k in DESCRIPTORS:
                v = r[I[k]] if k in I else None
                try:
                    d[k] = float(v) if v is not None else 0.0
                except (TypeError, ValueError):
                    d[k] = 0.0
            rows.append(d)
    return rows


def auc(x, y):
    """AUC，y∈{0,1}"""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=int)
    n1 = int(y.sum())
    n0 = len(y) - n1
    if n1 == 0 or n0 == 0:
        return float("nan")
    order = np.argsort(x, kind="mergesort")
    ranks = np.empty(len(x), dtype=float)
    # 处理并列：平均秩
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and x[order[j + 1]] == x[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    s1 = ranks[y == 1].sum()
    return (s1 - n1 * (n1 + 1) / 2.0) / (n1 * n0)


def main():
    rows = load()
    fpd = {}
    for r in rows:
        fpd.setdefault(r["fp"], r)
    print("=" * 94)
    print("W43 机制探针：「有醚/无醚」是不是某个连续描述符的粗糙二分？")
    print("=" * 94)
    print("仅酰胺类（fr_amide≥1）")

    # Nd/Dy 观测
    pk = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
        pk[k][r["el"]].append(r["logD"])

    obs = []
    for k, p in pk.items():
        d0 = fpd.get(k[1])
        if d0 is None or d0["fr_amide"] < 1 or 60 not in p or 66 not in p:
            continue
        delta = statistics.mean(p[60]) - statistics.mean(p[66])
        if abs(delta) <= THRESH:
            continue
        obs.append((k[1], k[0], 1 if delta < 0 else 0, d0, delta))
    print("方向明确的观测数（|Δ|>0.02）: %d" % len(obs))
    print("其中 重稀土优先(1): %d，轻稀土优先(0): %d" % (
        sum(o[2] for o in obs), sum(1 - o[2] for o in obs)))
    print()

    y = [o[2] for o in obs]
    print("=" * 94)
    print("Q1 单变量 AUC（1 = 完美区分「重稀土优先」）")
    print("=" * 94)
    print("%-22s%8s%10s" % ("描述符", "AUC", "方向"))
    print("-" * 42)
    res = []
    for k in DESCRIPTORS:
        x = [o[3].get(k, 0.0) for o in obs]
        a = auc(x, y)
        if np.isnan(a):
            continue
        res.append((k, a))
    for k, a in sorted(res, key=lambda t: -abs(t[1] - 0.5)):
        arrow = "↑重稀土" if a > 0.5 else "↑轻稀土"
        print("%-22s%8.3f%10s" % (k, a, arrow))
    print()

    # Q2 逻辑回归（手工梯度下降，numpy）
    print("=" * 94)
    print("Q2 逐步逻辑回归：控制其他描述符后，fr_ether 的系数还剩多少？")
    print("=" * 94)

    def fit_lr(X, y, l2=1e-3, lr=0.1, iters=4000):
        n, p = X.shape
        w = np.zeros(p)
        b = 0.0
        for _ in range(iters):
            z = X @ w + b
            z = np.clip(z, -30, 30)
            pr = 1.0 / (1.0 + np.exp(-z))
            g = pr - y
            w -= lr * (X.T @ g / n + l2 * w)
            b -= lr * g.mean()
        return w, b

    def standardize(X):
        mu = X.mean(0)
        sd = X.std(0)
        sd[sd == 0] = 1.0
        return (X - mu) / sd, mu, sd

    for name, cols in [
        ("仅 fr_ether", ["fr_ether"]),
        ("仅 NumHAcceptors", ["NumHAcceptors"]),
        ("仅 NumRotatableBonds", ["NumRotatableBonds"]),
        ("仅 MolWt", ["MolWt"]),
        ("fr_ether + NumRotatableBonds", ["fr_ether", "NumRotatableBonds"]),
        ("所有描述符", DESCRIPTORS),
    ]:
        X = np.array([[o[3].get(c, 0.0) for c in cols] for o in obs], dtype=float)
        Xs, mu, sd = standardize(X)
        yy = np.array(y, dtype=float)
        w, b = fit_lr(Xs, yy)
        # 训练精度
        z = np.clip(Xs @ w + b, -30, 30)
        pr = 1.0 / (1.0 + np.exp(-z))
        acc = float(((pr > 0.5).astype(int) == yy).mean())
        coefs = " ".join("%s=%+.2f" % (c, wi) for c, wi in zip(cols, w)) if len(cols) <= 3 else "(太多)"
        print("%-34s 精度 %5.1f%%  %s" % (name, 100 * acc, coefs))
    print()

    # Q3 醚氧数目（0/1/2+）的剂量效应
    print("=" * 94)
    print("Q3 醚氧数目的剂量效应（二分 vs 连续）")
    print("=" * 94)
    by_n = collections.defaultdict(list)
    for fp, ref, lab, d0, delta in obs:
        n_e = int(d0["fr_ether"])
        by_n[min(n_e, 3)].append(delta)
    print("%-12s%8s%12s%10s%10s" % ("醚氧数", "n观测", "Δ中位", "重稀土占比", "ref数"))
    print("-" * 54)
    for n_e in sorted(by_n):
        v = by_n[n_e]
        neg = sum(1 for x in v if x < -THRESH)
        refs = set(o[1] for o in obs if min(int(o[3]["fr_ether"]), 3) == n_e)
        print("%-12s%8d%+12.3f%9.0f%%%10d" % (
            "%d" % n_e if n_e < 3 else "3+", len(v), statistics.median(v),
            100 * neg / len(v), len(refs)))
    print()
    print("⚠ 局限：")
    print("  1. 逻辑回归是手工实现（无正则调参、无交叉验证），只作探索性。")
    print("  2. 只用了 Nd/Dy 一对，其他对未测。")
    print("  3. 描述符高度共线（NumHeteroatoms 与 fr_ether 相关），系数不稳。")
    print("  4. 「训练精度」不是泛化精度，见 W41/W42。")
    print("  5. 观测不独立（同 ref 内多配体）。")


if __name__ == "__main__":
    main()
