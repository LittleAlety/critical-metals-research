#!/usr/bin/env python3
# W35 W33 自己的置换检验（REV-14 §6 要求）
#
# ## 口径卡
# 1. 量      ：logD；ΔlogD = mean(logD_Nd) − mean(logD_Dy)
# 2. 比较方向：ΔlogD > 0.02 ⇒ Nd 优先
# 3. 符号约定：无反向
# 4. 统计    ：**按 ref 聚类的置换检验**（本轮正确实现）；阈值敏感性
# 5. 来源    ：R06（D16）
# 6. 独立 n  ：ref
# 7. 阈值    ：ΔlogD 阈值 0.02（并做 0.01/0.05/0.10 敏感性）
#
# REV-14 指出：W32 的 p=0.0075 是「DGA vs 丙二酰胺」（42 配体），
#              W33 是「有醚 vs 无醚」（64 配体，无醚组含菲罗啉二酰胺）——**不等价**。
#              所以 W33 必须自己算。
#
# 依赖：openpyxl + stdlib + numpy

import os
import collections
import statistics

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")
N_PERM = 2000
SEED = 20261129
PAIRS = [(60, 66, "Nd/Dy"), (57, 58, "La/Ce"), (62, 63, "Sm/Eu"),
         (63, 64, "Eu/Gd"), (64, 65, "Gd/Tb"), (59, 60, "Pr/Nd")]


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
            for k in ["fr_amide", "fr_ether", "MolWt"]:
                v = r[I[k]] if k in I else 0
                try:
                    d[k] = float(v) if v is not None else 0.0
                except (TypeError, ValueError):
                    d[k] = 0.0
            rows.append(d)
    return rows


def build_obs(rows, fpd, a, b, thresh=0.02):
    """返回 [(ref, group, delta)]，只取二酰胺"""
    pk = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
        pk[k][r["el"]].append(r["logD"])
    obs = []
    for k, p in pk.items():
        d0 = fpd.get(k[1])
        if d0 is None or d0["fr_amide"] < 2:
            continue
        if a in p and b in p:
            delta = statistics.mean(p[a]) - statistics.mean(p[b])
            g = "有醚" if d0["fr_ether"] > 0 else "无醚"
            obs.append((k[0], g, delta))
    return obs


def perm_test(obs, rng, n_perm=N_PERM):
    """按 ref 聚类置换：每个 ref 的组标签整体打乱"""
    refgrp = collections.defaultdict(list)
    for r, g, _ in obs:
        refgrp[r].append(g)
    refs = list(refgrp)
    labels = [max(set(refgrp[r]), key=refgrp[r].count) for r in refs]

    actual = (statistics.median([d for _, g, d in obs if g == "有醚"])
              - statistics.median([d for _, g, d in obs if g == "无醚"]))

    null = []
    for _ in range(n_perm):
        perm = rng.permutation(labels)
        m = dict(zip(refs, perm))
        h = [d for r, _, d in obs if m[r] == "有醚"]
        w = [d for r, _, d in obs if m[r] == "无醚"]
        if len(h) < 3 or len(w) < 3:
            continue
        null.append(statistics.median(h) - statistics.median(w))
    return actual, np.array(null)


def main():
    rows = load()
    fpd = {}
    for r in rows:
        fpd.setdefault(r["fp"], r)
    dia = [fp for fp, d in fpd.items() if d["fr_amide"] >= 2]
    print("=" * 92)
    print("W35 W33 自己的置换检验（REV-14 §6）")
    print("=" * 92)
    print("二酰胺配体:", len(dia), "（有醚", sum(1 for fp in dia if fpd[fp]["fr_ether"] > 0),
          "/ 无醚", sum(1 for fp in dia if fpd[fp]["fr_ether"] == 0), "）")
    print()

    rng = np.random.default_rng(SEED)
    print("%-10s%5s%5s%10s%10s%10s%10s%8s" % (
        "对", "键", "refs", "实际Δ差", "零均值", "零5%左", "零95%右", "p"))
    print("-" * 74)
    results = {}
    for a, b, nm in PAIRS:
        obs = build_obs(rows, fpd, a, b)
        if len(obs) < 10:
            continue
        nref = len(set(r for r, _, _ in obs))
        actual, null = perm_test(obs, rng)
        if len(null) < 50:
            print("%-10s%5d%5d  零分布样本不足" % (nm, len(obs), nref))
            continue
        p = float((null <= actual).mean())
        results[nm] = (len(obs), nref, actual, p)
        print("%-10s%5d%5d%+10.3f%+10.3f%+10.3f%+10.3f%8.4f%s" % (
            nm, len(obs), nref, actual, null.mean(),
            np.percentile(null, 5), np.percentile(null, 95), p,
            "  **显著**" if p < 0.05 else ""))

    # 阈值敏感性
    print()
    print("=" * 92)
    print("阈值敏感性（Nd/Dy，不同 ΔlogD 阈值下的一致率）")
    print("=" * 92)
    print("%-10s%14s%14s%14s%14s" % ("阈值", "有醚一致率", "无醚一致率", "差距", "有醚键数"))
    print("-" * 66)
    for th in (0.01, 0.02, 0.05, 0.10):
        obs = build_obs(rows, fpd, 60, 66, th)
        out = [th]
        bases = []
        for g in ["有醚", "无醚"]:
            v = [d for _, gg, d in obs if gg == g]
            if not v:
                bases.append(float("nan"))
                continue
            pos = sum(1 for x in v if x > th)
            neg = sum(1 for x in v if x < -th)
            bases.append(max(pos, neg) / (pos + neg) if (pos + neg) else 0)
        out += [bases[0], bases[1], abs(bases[0] - bases[1]) if not any(np.isnan(bases)) else float("nan"),
                len([d for _, gg, d in obs if gg == "有醚"])]
        print("%-10.2f%13.0f%%%13.0f%%%13.0f%%%14d" % (
            out[0], out[1] * 100, out[2] * 100, out[3] * 100, out[4]))

    # 大 MW 组的 ref
    print()
    print("=" * 92)
    print("REV-14 §2：大 MW 组的 ref 分布")
    print("=" * 92)
    big = [fp for fp in dia if fpd[fp]["fr_ether"] > 0 and fpd[fp]["MolWt"] >= 500]
    refs_big = collections.Counter()
    for r in rows:
        if r["fp"] in big:
            refs_big[r["ref"]] += 1
    print("  大 MW 有醚配体:", len(big), "个")
    print("  涉及 ref:", dict(refs_big))
    print()
    print("  ⚠ 若 refs 少于 5 或集中在少数几篇，稳健性论证不成立。")

    print()
    print("⚠ 局限：")
    print("  1. 每 ref 一个「多数类」标签。")
    print("  2. 2000 次置换的 p 分辨率约 0.0005。")
    print("  3. 未考虑从 W24 到 W33 的多次分类调整（REV-14 §5 的「假说购物」）。")


if __name__ == "__main__":
    main()
