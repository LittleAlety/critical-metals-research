#!/usr/bin/env python3
# W27 用 R06 现有数据检验「同一配体、不同浓度 → 方向是否变？」
#
# ## 口径卡
# 1. 量      ：logD；ΔlogD = mean(logD_Nd) − mean(logD_Dy)
# 2. 比较方向：ΔlogD > 0.02 ⇒ Nd 优先
# 3. 符号约定：无反向
# 4. 统计    ：同一配体不同浓度下的方向变化；描述统计
# 5. 来源    ：R06（D16）单一来源
# 6. 独立 n  ：按 (配体, 酸度) 计；每个配体是一个独立单元
# 7. 阈值    ：ΔlogD 阈值 0.02；浓度变化阈值 = 2 倍
#
# 动机：
#   W26 发现 ref=6 的 DGA 在 700 mM（极高浓度）方向翻转（n=1）。
#   若「浓度改变方向」成立，那 W24 的「给体数决定方向」就要加一层。
#
#   本文件用 R06 现有数据直接检验：
#     Q1 有多少配体在「同一酸度、≥2 个不同浓度」下有数据？
#     Q2 这些配体的方向是否随浓度改变？
#     Q3 方向改变是否集中在高浓度？
#
# 依赖：numpy + openpyxl + stdlib

import os
import collections
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

PAIRS = [(60, 66, "Nd/Dy"), (57, 58, "La/Ce"), (59, 60, "Pr/Nd"), (64, 65, "Gd/Tb")]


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
                ligc=r[I["ligand c.c./mM"]], ref=r[I["reference"]],
                logD=float(r[I["log_D"]]), el=r[I["Atomic Number_metal "]],
                amide=float(r[I["fr_amide"]] or 0), ether=float(r[I["fr_ether"]] or 0)))
    return rows


def cls(a, e):
    if a >= 2 and e > 0:
        return "DGA型"
    if a >= 2:
        return "丙二酰胺型"
    if a == 1:
        return "单酰胺"
    return "非酰胺"


def main():
    rows = load()
    fpfg = {}
    for r in rows:
        fpfg.setdefault(r["fp"], (r["amide"], r["ether"]))
    fpcls = {fp: cls(a, e) for fp, (a, e) in fpfg.items()}

    print("=" * 92)
    print("W27 同一配体、不同浓度 → 方向是否变？")
    print("=" * 92)

    # 每个 (fp, acid, T, ra, rb) 下，按浓度算 ΔlogD
    for a, b, nm in PAIRS:
        pk = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in rows:
            k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"], r["ligc"])
            pk[k][r["el"]].append(r["logD"])

        # 按 (fp, acid, T, ra, rb) 分组，组内按 ligc 分
        bylig = collections.defaultdict(lambda: collections.defaultdict(list))
        for k, p in pk.items():
            if a in p and b in p:
                d = statistics.mean(p[a]) - statistics.mean(p[b])
                bylig[(k[1], k[2], k[3], k[4], k[5])][k[6]].append(d)

        # 找组内 ≥2 个不同浓度的
        multi = {}
        for gk, cmap in bylig.items():
            if len(cmap) >= 2:
                multi[gk] = {round(c, 3) if c is not None else None:
                             statistics.median(v) for c, v in cmap.items()}

        print("\n### %s" % nm)
        print("  在「同配体 + 同酸度 + 同温度 + 同溶剂」下，≥2 个不同浓度的组数: %d" % len(multi))

        if not multi:
            print("  ⇒ **没有可用的浓度系列** ⇒ R06 无法检验浓度效应。")
            continue

        flips = 0
        details = []
        for gk, cmap in multi.items():
            concs = sorted([c for c in cmap if c is not None])
            if len(concs) < 2:
                continue
            ds = [cmap[c] for c in concs]
            signs = set("+" if d > 0.02 else ("-" if d < -0.02 else "0") for d in ds)
            signs.discard("0")
            changed = len(signs) > 1
            if changed:
                flips += 1
            details.append((gk, concs, ds, changed))

        print("\n  逐组明细：")
        print("  %-46s%22s  %s" % ("配体/条件", "ΔlogD 按浓度", ""))
        print("  " + "-" * 78)
        for gk, concs, ds, changed in details[:15]:
            cstr = " / ".join("%.0f mM:%+.2f" % (c, d) for c, d in zip(concs, ds))
            print("  %-46s%22s  %s" % (
                "%s acid=%s" % (fpcls.get(gk[0], "?"), gk[1]), cstr[:22],
                "**翻转**" if changed else ""))

        print("\n  ⇒ %d 个浓度系列里，%d 个方向翻转（%.0f%%）" % (
            len(details), flips, 100 * flips / len(details) if details else 0))

    print("\n" + "=" * 92)
    print("判读")
    print("=" * 92)
    print("  若翻转率低（<20%）⇒ 浓度不是主要变量，W24 的「给体数决定方向」稳固")
    print("  若翻转率高（>50%）⇒ 浓度是主要变量，判定需大改")
    print()
    print("⚠ 局限：")
    print("  1. **R06 的浓度系列可能极少**——多数论文只用一个浓度。")
    print("  2. 浓度与配体、酸度混杂（同一论文可能只在一个浓度下测）。")
    print("  3. 未做显著性检验。")
    print("  4. 「翻转」用 0.02 阈值，小 ΔlogD 的符号本身不稳。")


if __name__ == "__main__":
    main()
