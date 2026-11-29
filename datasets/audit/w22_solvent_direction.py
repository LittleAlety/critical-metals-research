#!/usr/bin/env python3
# W22 R06 的方向是否由溶剂（稀释剂）决定？
#
# 动机：R06 的配体几乎都是有机磷类（H_O 预测应同为 6 O ⇒ 序应一致），
#       但 Nd/Dy 的多数类基线只有 55.1%（近平衡）。变异来源可能是溶剂。
#
# 关键方法学问题：78 个观测只共享 13 个溶剂值 ⇒ 独立样本量是 13，不是 78。
#   必须先按键聚合（每个溶剂一个点），否则 ρ 的显著性被严重高估。
#
# 依赖：numpy + openpyxl + stdlib

import os
import collections
import statistics

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

PAIR = (60, 66)   # Nd/Dy
SOLV_COLS = [
    "Molar mass(a)", "density(a)", "boiling point(a)", "melting point(a)",
    "Dipole moment(a)", "Solubility in water(a)", "log P(a)",
    "Molar mass(b)", "density(b)", "boiling point(b)", "melting point(b)",
    "Dipole moment(b)", "Solubility in water(b)", "log P(b)",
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
                fp=tuple(r[0:2048]), ref=r[I["reference"]],
                acid=r[I["acid c.c./M"]], T=r[I["temperature"]],
                ra=r[I["volume ratio of solvent a"]], rb=r[I["volume ratio of solvent b"]],
                logD=float(r[I["log_D"]]), el=r[I["Atomic Number_metal "]])
            for c in SOLV_COLS:
                d[c] = r[I[c]] if c in I else None
            rows.append(d)
    return rows


def spearman(a, b):
    n = len(a)
    if n < 4:
        return float("nan")
    ra = np.argsort(np.argsort(a))
    rb = np.argsort(np.argsort(b))
    if ra.std() == 0 or rb.std() == 0:
        return float("nan")
    return float(np.corrcoef(ra, rb)[0, 1])


def main():
    rows = load()
    a, b = PAIR
    pk = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
        pk[k][r["el"]].append(r["logD"])

    obs = []
    for k, p in pk.items():
        if a in p and b in p:
            obs.append((k, statistics.mean(p[a]) - statistics.mean(p[b])))

    print("=" * 92)
    print("W22 R06：Nd/Dy 方向是否由溶剂决定？")
    print("=" * 92)
    print("观测数:", len(obs), "（每个 = 一个严格条件键的 ΔlogD = logD_Nd − logD_Dy）")
    pos = sum(1 for _, d in obs if d > 0.02)
    neg = sum(1 for _, d in obs if d < -0.02)
    print("方向: %d 正（Nd 高）/ %d 负（Dy 高），基线 %.1f%%"
          % (pos, neg, 100 * max(pos, neg) / (pos + neg)))
    print()

    key2solv = {}
    for r in rows:
        k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
        key2solv.setdefault(k, {c: r[c] for c in SOLV_COLS})

    # ---- 第一版（错误做法）：把每个观测当独立 ----
    print("=" * 92)
    print("第一版（错误做法）：把 78 个观测当独立样本")
    print("=" * 92)
    print("%-28s%5s%10s%10s" % ("描述符", "n", "ρ", "唯一值"))
    print("-" * 56)
    naive = []
    for c in SOLV_COLS:
        xs, ys = [], []
        for k, d in obs:
            v = key2solv.get(k, {}).get(c)
            if v is None:
                continue
            try:
                xs.append(float(v))
            except (TypeError, ValueError):
                continue
            ys.append(d)
        if len(xs) < 10:
            continue
        rho = spearman(xs, ys)
        uq = len(set(round(x, 6) for x in xs))
        naive.append((c, len(xs), rho, uq))
        print("%-28s%5d%10.3f%10d" % (c, len(xs), rho, uq))
    print()
    print("  ⇒ 看起来 density(a) ρ=0.537、dipole(a) ρ=0.508「显著」。")
    print("  ⇒ **但唯一值只有 12–13 ⇒ 独立样本量是 13，不是 78。这个 ρ 的显著性被严重高估。**")

    # ---- 第二版（正确做法）：按键聚合 ----
    print()
    print("=" * 92)
    print("第二版（正确做法）：每个溶剂值聚合为一个点")
    print("=" * 92)
    print("%-28s%7s%11s%12s" % ("描述符", "唯一值", "ρ(聚合)", "方向基线"))
    print("-" * 60)
    agg = []
    for c in SOLV_COLS:
        byv = collections.defaultdict(list)
        for k, d in obs:
            v = key2solv.get(k, {}).get(c)
            if v is None:
                continue
            try:
                byv[float(v)].append(d)
            except (TypeError, ValueError):
                pass
        if len(byv) < 4:
            continue
        xs = sorted(byv)
        ys = [statistics.median(byv[x]) for x in xs]
        rho = spearman(xs, ys)
        posv = sum(1 for y in ys if y > 0.02)
        negv = sum(1 for y in ys if y < -0.02)
        base = max(posv, negv) / (posv + negv) if (posv + negv) else float("nan")
        agg.append((c, len(byv), rho, base))
        print("%-28s%7d%11.3f%11.1f%%" % (c, len(byv), rho, 100 * base))

    print()
    print("=" * 92)
    print("判读")
    print("=" * 92)
    valid = [t for t in agg if not np.isnan(t[2]) and t[1] >= 5]
    if not valid:
        print("  聚合后样本太少，无法判定。")
    else:
        valid.sort(key=lambda t: -abs(t[2]))
        for c, u, r, bs in valid[:6]:
            flag = "强" if abs(r) >= 0.6 else ("中" if abs(r) >= 0.4 else "弱")
            print("  %-28s 唯一=%2d  ρ=%+.3f  [%s]" % (c, u, r, flag))
        top = valid[0]
        print()
        print("  最强: %s（唯一值 %d，ρ=%+.3f）" % (top[0], top[1], top[2]))
        print("  n=%d 很小 ⇒ ρ 的 95%% CI 约 ±0.6 ⇒ **不能据此断言溶剂决定方向。**" % top[1])

    print()
    print("⚠ 局限：")
    print("  1. **聚合后 n 只有 4–13**，任何 ρ 的置信区间都很宽。")
    print("  2. 溶剂与配体、酸度高度混杂（同一论文用同一溶剂+同族配体）⇒ ρ 可能是论文效应。")
    print("  3. 溶剂 a/b 谁是稀释剂未说明。")
    print("  4. **本文件不能证明「溶剂决定方向」**，只能说明「值得在控制配体后再检验」。")
    print("  5. 未做聚类稳健的显著性检验。")


if __name__ == "__main__":
    main()
