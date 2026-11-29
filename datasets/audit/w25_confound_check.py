#!/usr/bin/env python3
# W25 关键混杂检验：两类酰胺是否在相同条件下测量？
#
# ## 口径卡
# 1. 量      ：logD；ΔlogD = mean(logD_A) − mean(logD_B)（同一严格条件键内）
# 2. 比较方向：ΔlogD > 0.02 ⇒ A 优先
# 3. 符号约定：无反向
# 4. 统计    ：条件分布比较（描述统计 + 分层后的方向一致率）
# 5. 来源    ：R06（D16）单一来源
# 6. 独立 n  ：按键计（不是按行）
# 7. 阈值    ：ΔlogD 阈值 0.02
#
# 动机：
#   W24 发现两类酰胺（DGA 型 / 丙二酰胺型）方向相反。
#   但若两类在**不同酸度/溶剂**下测量，方向差异可能来自条件而非子类。
#
#   本文件检验：
#     Q1 两类的酸度分布是否重叠？
#     Q2 两类的溶剂描述符分布是否重叠？
#     Q3 **在相同酸度 + 相同溶剂下**，两类方向是否仍相反？
#
#   Q3 是决定性的：若在共同条件下仍相反 ⇒ 子类效应。
#                    若在共同条件下不再相反 ⇒ 条件效应（W24 需降级）。
#
# 依赖：numpy + openpyxl + stdlib

import os
import collections
import statistics

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

PAIR = (60, 66)  # Nd/Dy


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
                fp=tuple(r[0:2048]), acid=r[I["acid c.c./M"]], T=r[I["temperature"]],
                ra=r[I["volume ratio of solvent a"]], rb=r[I["volume ratio of solvent b"]],
                da=r[I["density(a)"]], db=r[I["density(b)"]],
                ligc=r[I["ligand c.c./mM"]],
                logD=float(r[I["log_D"]]), ref=r[I["reference"]],
                el=r[I["Atomic Number_metal "]],
                amide=float(r[I["fr_amide"]] or 0), ether=float(r[I["fr_ether"]] or 0)))
    return rows


def cls(amide, ether):
    if amide >= 2 and ether > 0:
        return "DGA型"
    if amide >= 2:
        return "丙二酰胺型"
    if amide == 1:
        return "单酰胺"
    if amide == 0:
        return "非酰胺"
    return "?"


def main():
    rows = load()
    fpfg = {}
    for r in rows:
        fpfg.setdefault(r["fp"], (r["amide"], r["ether"]))
    fpcls = {fp: cls(a, e) for fp, (a, e) in fpfg.items()}

    print("=" * 92)
    print("W25 混杂检验：两类酰胺是否在相同条件下测量？")
    print("=" * 92)
    print("配体类别分布:", dict(collections.Counter(fpcls.values())))
    print()

    # Q1 酸度分布
    print("=== Q1 酸度分布（按配体类别，取每个 (配体,条件) 的唯一酸度）===")
    print("%-14s%5s%10s%20s" % ("类别", "n键", "中位酸度", "酸度取值分布"))
    print("-" * 56)
    for c in ["DGA型", "丙二酰胺型", "单酰胺", "非酰胺"]:
        acids = []
        seen = set()
        for r in rows:
            if fpcls.get(r["fp"]) != c:
                continue
            k = (r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
            if k in seen:
                continue
            seen.add(k)
            if r["acid"] is not None:
                acids.append(float(r["acid"]))
        if not acids:
            continue
        cnt = collections.Counter(round(a, 2) for a in acids)
        print("%-14s%5d%10.2f   %s" % (c, len(acids), statistics.median(acids),
                                       dict(sorted(cnt.items())[:8])))

    # Q2 溶剂分布
    print()
    print("=== Q2 溶剂密度分布（density(a)）===")
    print("%-14s%5s%10s%10s" % ("类别", "n", "中位", "范围"))
    print("-" * 40)
    for c in ["DGA型", "丙二酰胺型", "单酰胺", "非酰胺"]:
        ds = []
        seen = set()
        for r in rows:
            if fpcls.get(r["fp"]) != c:
                continue
            k = (r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
            if k in seen:
                continue
            seen.add(k)
            if r["da"] is not None:
                try:
                    ds.append(float(r["da"]))
                except (TypeError, ValueError):
                    pass
        if ds:
            print("%-14s%5d%10.2f%10s" % (c, len(ds), statistics.median(ds),
                                          "%.1f–%.1f" % (min(ds), max(ds))))

    # Q3 共同条件下比较
    print()
    print("=" * 92)
    print("=== Q3 【决定性】在「相同酸度 + 相同溶剂 + 相同温度」下比较两类 ===")
    print("=" * 92)

    pk = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
        pk[k][r["el"]].append(r["logD"])

    # 条件指纹 = (acid, T, ra, rb)，不含 ref（跨论文共享条件）和 fp
    cond = collections.defaultdict(lambda: collections.defaultdict(list))
    for k, p in pk.items():
        if PAIR[0] in p and PAIR[1] in p:
            d = statistics.mean(p[PAIR[0]]) - statistics.mean(p[PAIR[1]])
            cf = (k[2], k[3], k[4], k[5])
            cond[cf][fpcls.get(k[1], "?")].append(d)

    print("共同条件（同 acid+T+ra+rb）下，两类都有的条件：")
    both = {cf: v for cf, v in cond.items()
            if len(v.get("DGA型", [])) >= 1 and len(v.get("丙二酰胺型", [])) >= 1}
    print("  符合条件的条件数:", len(both))
    if both:
        print()
        print("%-34s%10s%10s" % ("条件 (acid,T,ra,rb)", "DGA Δ", "丙二 Δ"))
        print("-" * 56)
        for cf, v in sorted(both.items(), key=lambda x: str(x[0])):
            dd = statistics.median(v["DGA型"])
            dm = statistics.median(v["丙二酰胺型"])
            flag = "  **相反**" if (dd > 0.02) != (dm > 0.02) and (abs(dd) > 0.02 and abs(dm) > 0.02) else ""
            print("%-34s%+10.2f%+10.2f%s" % (str(cf)[:34], dd, dm, flag))
        n_opp = 0
        n_both = 0
        for cf, v in both.items():
            dd = statistics.median(v["DGA型"])
            dm = statistics.median(v["丙二酰胺型"])
            if abs(dd) > 0.02 and abs(dm) > 0.02:
                n_both += 1
                if (dd > 0) != (dm > 0):
                    n_opp += 1
        print()
        print("  在两类都有且都显著的 %d 个共同条件里，方向相反的有 **%d** 个。" % (n_both, n_opp))
    else:
        print("  ⇒ **没有两类共享的共同条件** ⇒ 无法在共同条件下比较。")
        print("  ⇒ W24 的「子类效应」仍可能与条件效应混杂。")

    # Q4 只看 ref=5（同论文同条件的机会最大）
    print()
    print("=" * 92)
    print("=== Q4 ref=5 内的条件是否一致？===")
    print("=" * 92)
    c5 = collections.defaultdict(set)
    for r in rows:
        if r["ref"] != 5:
            continue
        c = fpcls.get(r["fp"], "?")
        c5[c].add((r["acid"], r["T"], r["ra"], r["rb"]))
    for c, s in c5.items():
        print("  %-14s 条件数=%d  %s" % (c, len(s), sorted(s)[:4]))

    print()
    print("⚠ 局限：")
    print("  1. 「共同条件」要求 acid/T/ra/rb 完全相同——数值精度可能导致错过近似相同的条件。")
    print("  2. 每个共同条件内的样本可能极小（1–2 个配体）。")
    print("  3. 未控制配体浓度（ligand c.c./mM），不同浓度会改变络合物组成。")
    print("  4. 未做统计检验。")


if __name__ == "__main__":
    main()
