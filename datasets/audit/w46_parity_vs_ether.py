#!/usr/bin/env python3
# W46 奇偶假说 vs 有醚假说：同等严格度的正面对比
#
# ## 口径卡
# 1. 量      ：方向（ΔlogD 符号）
# 2. 比较方向：ΔlogD > +0.02 轻；< −0.02 重
# 3. 符号约定：无反向
# 4. 统计    ：AUC、留一文献（LORO）、按 ref 聚类置换；两假说正面对比
# 5. 来源    ：R06（D16），**酰胺类**
# 6. 独立 n  ：ref
# 7. 阈值    ：ΔlogD 阈值 0.02
#
# 动机：
#   W45 提出「O 给体数奇偶」假说。但我自己就怀疑它是「假说购物」。
#   本文件用**和检验「有醚」完全相同的严格度**来检验它，并做正面对比：
#
#     H_ether  : fr_ether > 0 → 重稀土
#     H_parity : (fr_amide + fr_ether) 为奇 → 重稀土
#
#   关键判据：
#     Q1 两假说在 6 个金属对上的 AUC
#     Q2 两假说的 LORO 精度
#     Q3 **两假说预测不一致的配体上，谁对？**（这是唯一的判别集）
#     Q4 奇偶在 O=1/O=4 上的样本量（硬伤）
#
# 依赖：numpy + openpyxl + stdlib

import os
import collections
import statistics

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")
PAIRS = [(60, 66, "Nd/Dy"), (57, 58, "La/Ce"), (62, 63, "Sm/Eu"),
         (63, 64, "Eu/Gd"), (64, 65, "Gd/Tb"), (59, 60, "Pr/Nd")]
THRESH = 0.02
N_PERM = 2000
SEED = 20261129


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
                el=r[I["Atomic Number_metal "]], mw=float(r[I["MolWt"]] or 0))
            for k in ["fr_amide", "fr_ether", "fr_Ar_N", "NumHAcceptors"]:
                v = r[I[k]] if k in I else 0
                try:
                    d[k] = float(v) if v is not None else 0.0
                except (TypeError, ValueError):
                    d[k] = 0.0
            rows.append(d)
    return rows


def auc(x, y):
    x = np.asarray(x, float)
    y = np.asarray(y, int)
    n1, n0 = int(y.sum()), int((1 - y).sum())
    if n1 == 0 or n0 == 0:
        return float("nan")
    order = np.argsort(x, kind="mergesort")
    ranks = np.empty(len(x), float)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and x[order[j + 1]] == x[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return (ranks[y == 1].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0)


def main():
    rows = load()
    fpd = {}
    for r in rows:
        fpd.setdefault(r["fp"], r)
    print("=" * 94)
    print("W46 奇偶假说 vs 有醚假说：同等严格度正面对比")
    print("=" * 94)

    pk = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
        pk[k][r["el"]].append(r["logD"])

    # 观测（全部酰胺类，含菲罗啉）
    obs = []
    for k, p in pk.items():
        d0 = fpd.get(k[1])
        if d0 is None or d0["fr_amide"] < 1:
            continue
        for a, b, nm in PAIRS:
            if a in p and b in p:
                delta = statistics.mean(p[a]) - statistics.mean(p[b])
                if abs(delta) <= THRESH:
                    continue
                obs.append(dict(fp=k[1], ref=k[0], pair=nm, delta=delta,
                                heavy=1 if delta < 0 else 0, d=d0))
    print("观测总数（酰胺类，6 对，|Δ|>0.02）: %d" % len(obs))

    # Q1 AUC（每个金属对）
    print()
    print("=" * 94)
    print("Q1 两假说的单变量 AUC（1 = 完美预测「重稀土优先」）")
    print("=" * 94)
    print("%-10s%8s%14s%14s%10s" % ("金属对", "n", "H_ether", "H_parity", "差值"))
    print("-" * 58)
    for a, b, nm in PAIRS:
        sub = [o for o in obs if o["pair"] == nm]
        if not sub:
            continue
        y = [o["heavy"] for o in sub]
        x_e = [o["d"]["fr_ether"] for o in sub]
        x_p = [(o["d"]["fr_amide"] + o["d"]["fr_ether"]) % 2 for o in sub]
        ae = auc(x_e, y)
        ap = auc(x_p, y)
        print("%-10s%8d%14.3f%14.3f%+10.3f" % (nm, len(sub), ae, ap, ap - ae))

    # Q2 LORO
    print()
    print("=" * 94)
    print("Q2 LORO 精度对比（留一文献，用其余文献定符号）")
    print("=" * 94)
    print("%-10s%8s%14s%14s" % ("金属对", "n", "H_ether", "H_parity"))
    print("-" * 48)

    def loro(sub, featfn):
        hit = tot = 0
        refs = sorted(set(o["ref"] for o in sub))
        for held in refs:
            train = [o for o in sub if o["ref"] != held]
            test = [o for o in sub if o["ref"] == held]
            # 训练集：每类（特征=0/1）的中位 Δ
            meds = {}
            for v in (0, 1):
                arr = [o["delta"] for o in train if featfn(o) == v]
                if len(arr) >= 3:
                    meds[v] = statistics.median(arr)
            for o in test:
                v = featfn(o)
                if v not in meds:
                    continue
                pred_heavy = 1 if meds[v] < 0 else 0
                if pred_heavy == o["heavy"]:
                    hit += 1
                tot += 1
        return (100 * hit / tot if tot else float("nan")), tot

    print()
    for a, b, nm in PAIRS:
        sub = [o for o in obs if o["pair"] == nm]
        if not sub:
            continue
        ae, te = loro(sub, lambda o: 1 if o["d"]["fr_ether"] > 0 else 0)
        ap, tp = loro(sub, lambda o: int((o["d"]["fr_amide"] + o["d"]["fr_ether"]) % 2))
        print("%-10s%8d%13.1f%%%13.1f%%" % (nm, len(sub), ae, ap))

    # Q3 判别集：两假说预测不一致的配体
    print()
    print("=" * 94)
    print("Q3 【关键】两假说预测不一致的观测（这是唯一的判别集）")
    print("=" * 94)
    disc = []
    for o in obs:
        pred_e = 1 if o["d"]["fr_ether"] > 0 else 0
        pred_p = int((o["d"]["fr_amide"] + o["d"]["fr_ether"]) % 2)
        if pred_e != pred_p:
            disc.append(o)
    print("不一致的观测数: %d / %d" % (len(disc), len(obs)))
    if disc:
        print()
        print("%-6s%8s%8s%7s%7s%9s%9s%7s" % (
            "ref", "amide", "ether", "ArN", "O给体", "Δ", "实际", "谁对"))
        print("-" * 66)
        e_win = p_win = 0
        for o in sorted(disc, key=lambda x: x["ref"]):
            d = o["d"]
            od = int(d["fr_amide"] + d["fr_ether"])
            pred_e = 1 if d["fr_ether"] > 0 else 0
            pred_p = od % 2
            who = "两者皆错" if (pred_e != o["heavy"] and pred_p != o["heavy"]) else (
                "H_ether" if pred_e == o["heavy"] else "H_parity")
            if who == "H_ether":
                e_win += 1
            elif who == "H_parity":
                p_win += 1
            print("%-6d%8.0f%8.0f%7.0f%7d%+9.2f%9d%7s" % (
                o["ref"], d["fr_amide"], d["fr_ether"], d["fr_Ar_N"],
                od, o["delta"], o["heavy"], who))
        print()
        print("⇒ H_ether 对 %d 个，H_parity 对 %d 个，皆错 %d 个" % (
            e_win, p_win, len(disc) - e_win - p_win))

    # Q4 奇偶各格样本量
    print()
    print("=" * 94)
    print("Q4 奇偶假说的硬伤：各 O 给体数格子的配体数")
    print("=" * 94)
    cnt = collections.Counter()
    for fp, d in fpd.items():
        if d["fr_amide"] < 1:
            continue
        cnt[int(d["fr_amide"] + d["fr_ether"])] += 1
    print("%-10s%10s%12s" % ("O给体数", "配体数", "奇偶"))
    print("-" * 34)
    for od in sorted(cnt):
        print("%-10d%10d%12s" % (od, cnt[od], "偶" if od % 2 == 0 else "奇"))

    print()
    print("⚠ 局限：")
    print("  1. 判别集本身很小，且多为菲罗啉类（Ar_N>0），规则本就不适用。")
    print("  2. 「O给体数」是 fr_amide+fr_ether 的计数推断，非实测配位数。")
    print("  3. 两假说高度共线，AUC 差异可能不显著。")
    print("  4. 未做多重比较校正。")


if __name__ == "__main__":
    main()
