#!/usr/bin/env python3
# W42 相似度分层检验：精度随「测试配体与训练集最大相似度」如何变化
#
# ## 口径卡
# 1. 量      ：方向（轻稀土优先 / 重稀土优先）
# 2. 比较方向：ΔlogD > +0.02 轻；< −0.02 重
# 3. 符号约定：无反向
# 4. 统计    ：**相似度分层 + 按 ref 聚类的自助法**；不依赖聚类算法
# 5. 来源    ：R06（D16）训练+验证集
# 6. 独立 n  ：ref（自助单位）
# 7. 阈值    ：ΔlogD 阈值 0.02；相似度分箱见 §2
#
# 动机（W41 的教训）：
#   W41 用 ECFP 单链接聚类，结果对阈值极敏感（0.5→8 簇；0.3→2 簇；0.25→1 簇）。
#   这是单链接的 chaining 效应——长烷基链让所有 DGA 通过「链相似」连成一片。
#
#   本文件改用**不依赖聚类**的检验：
#   对 R06 里的每个配体，算它到「其余全部配体」的最大 Tanimoto。
#   然后按这个最大相似度分箱，看**精度是否随相似度下降**。
#   若在低相似度区精度崩溃 ⇒ 规则不能外推到新骨架。
#
#   留一配体（LOFO）精度 = 用其余所有配体定符号，预测被留出的那一个。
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
N_BOOT = 2000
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
            for k in ["fr_amide", "fr_ether"]:
                v = r[I[k]] if k in I else 0
                try:
                    d[k] = float(v) if v is not None else 0.0
                except (TypeError, ValueError):
                    d[k] = 0.0
            rows.append(d)
    return rows


def main():
    rows = load()
    fpd = {}
    for r in rows:
        fpd.setdefault(r["fp"], r)
    amide = [fp for fp, d in fpd.items() if d["fr_amide"] >= 1]
    print("=" * 94)
    print("W42 相似度分层：规则能否外推到「与训练集不相似」的配体？")
    print("=" * 94)
    print("酰胺类配体数: %d" % len(amide))

    # 预计算指纹位集合
    bits = {}
    for fp in amide:
        bits[fp] = set(i for i, v in enumerate(fp) if v)
    print("平均 fingerprint 位密度: %.1f / 2048" % (
        statistics.mean(len(b) for b in bits.values())))

    # 每对配体的最大相似度
    maxsim = {}
    for fp in amide:
        best = 0.0
        for other in amide:
            if other == fp:
                continue
            inter = len(bits[fp] & bits[other])
            union = len(bits[fp] | bits[other])
            if union:
                t = inter / union
                if t > best:
                    best = t
        maxsim[fp] = best

    vals = sorted(maxsim.values())
    print("最大相似度分布（到其他配体）：最小 %.2f  p25 %.2f  中位 %.2f  p75 %.2f  最大 %.2f" % (
        vals[0], vals[len(vals) // 4], statistics.median(vals),
        vals[3 * len(vals) // 4], vals[-1]))
    print()

    # 观测
    pk = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
        pk[k][r["el"]].append(r["logD"])

    for a, b, nm in PAIRS:
        obs = []
        for k, p in pk.items():
            d0 = fpd.get(k[1])
            if d0 is None or d0["fr_amide"] < 1 or a not in p or b not in p:
                continue
            obs.append((k[1], k[0], "ether" if d0["fr_ether"] > 0 else "noether",
                        statistics.mean(p[a]) - statistics.mean(p[b])))
        if not obs:
            continue

        # LOFO：留出每个配体
        hits = []
        for fp, ref, cls, delta in obs:
            train = [(c, d) for f2, r2, c, d in obs if f2 != fp]
            v = [d for c, d in train if c == cls]
            if len(v) < 3:
                continue
            m = statistics.median(v)
            sign = "neg" if m < -THRESH else ("pos" if m > THRESH else None)
            if sign is None:
                continue
            ok = (sign == "neg" and delta < -THRESH) or (sign == "pos" and delta > THRESH)
            hits.append((maxsim[fp], 1 if ok else 0, ref))

        if not hits:
            continue
        print("=" * 94)
        print("%s（可用观测 %d）" % (nm, len(hits)))
        print("=" * 94)
        # 按最大相似度分箱
        bins = [(0.0, 0.3), (0.3, 0.5), (0.5, 0.7), (0.7, 1.01)]
        print("%-16s%8s%8s%10s%10s" % ("最大相似度", "n", "命中", "精度", "ref数"))
        print("-" * 54)
        for lo, hi in bins:
            sel = [(s, h, r) for s, h, r in hits if lo <= s < hi]
            if not sel:
                print("%-16s%8d%8s%10s%10s" % ("[%.1f, %.1f)" % (lo, hi), 0, "-", "-", "-"))
                continue
            n = len(sel)
            hh = sum(x[1] for x in sel)
            nr = len(set(x[2] for x in sel))
            print("%-16s%8d%8d%9.1f%%%10d" % (
                "[%.1f, %.1f)" % (lo, hi), n, hh, 100 * hh / n, nr))
        tot = len(hits)
        allh = sum(x[1] for x in hits)
        print("%-16s%8d%8d%9.1f%%%10d" % ("合计", tot, allh, 100 * allh / tot,
                                          len(set(x[2] for x in hits))))
        print()

    # 关键：低相似度区（<0.5）合并
    print("=" * 94)
    print("汇总：低相似度区（最大相似度 < 0.5）vs 高相似度区（≥ 0.5）")
    print("=" * 94)
    print("%-10s%12s%12s%10s" % ("金属对", "低相似度", "高相似度", "差距"))
    print("-" * 46)
    for a, b, nm in PAIRS:
        obs = []
        for k, p in pk.items():
            d0 = fpd.get(k[1])
            if d0 is None or d0["fr_amide"] < 1 or a not in p or b not in p:
                continue
            obs.append((k[1], "ether" if d0["fr_ether"] > 0 else "noether",
                        statistics.mean(p[a]) - statistics.mean(p[b])))
        lo_h = lo_n = hi_h = hi_n = 0
        for fp, cls, delta in obs:
            train = [(c, d) for f2, c, d in obs if f2 != fp]
            v = [d for c, d in train if c == cls]
            if len(v) < 3:
                continue
            m = statistics.median(v)
            sign = "neg" if m < -THRESH else ("pos" if m > THRESH else None)
            if sign is None:
                continue
            ok = (sign == "neg" and delta < -THRESH) or (sign == "pos" and delta > THRESH)
            if maxsim[fp] < 0.5:
                lo_n += 1
                lo_h += ok
            else:
                hi_n += 1
                hi_h += ok
        la = 100 * lo_h / lo_n if lo_n else float("nan")
        ha = 100 * hi_h / hi_n if hi_n else float("nan")
        print("%-10s%11.1f%%%11.1f%%%9.1f" % (
            nm, la, ha, la - ha if lo_n and hi_n else float("nan")))
    print()
    print("⚠ 局限：")
    print("  1. 「最大相似度」是对全部配体算的（含同 ref 者），所以低相似度未必等于新骨架。")
    print("  2. LOFO 的训练集包含同 ref 的其他配体，仍可能泄漏文献效应。")
    print("  3. 低相似度区样本量小（见分箱表），精度估计不稳。")
    print("  4. ECFP 相似度不等于化学相似度（骨架、电子效应都可能被忽略）。")


if __name__ == "__main__":
    main()
