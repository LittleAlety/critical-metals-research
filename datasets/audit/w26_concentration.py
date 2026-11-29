#!/usr/bin/env python3
# W26 最后一个混杂：配体浓度；以及 ref=6 例外
#
# ## 口径卡
# 1. 量      ：logD；ΔlogD = mean(logD_Nd) − mean(logD_Dy)（同一严格条件键内）
# 2. 比较方向：ΔlogD > 0.02 ⇒ Nd 优先
# 3. 符号约定：无反向
# 4. 统计    ：描述统计 + 分层比较
# 5. 来源    ：R06（D16）单一来源
# 6. 独立 n  ：按键计；按 ref 聚类
# 7. 阈值    ：ΔlogD 阈值 0.02
#
# 动机：
#   W25 已排除「酸度/溶剂」混杂。剩下的未控变量是**配体浓度**（ligand c.c./mM）——
#   不同浓度会改变络合物组成（Ln:L = 1:2 vs 1:3），进而改变序。
#
#   本文件：
#     Q1 两类的配体浓度分布是否重叠？
#     Q2 在「相同浓度档」下，两类方向是否仍相反？
#     Q3 ref=6 的配体是什么（为何与其他 DGA 相反）？
#
# 依赖：numpy + openpyxl + stdlib

import os
import collections
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

PAIR = (60, 66)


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
                amide=float(r[I["fr_amide"]] or 0), ether=float(r[I["fr_ether"]] or 0),
                ester=float(r[I["fr_ester"]] or 0), ketone=float(r[I["fr_ketone"]] or 0),
                ether_cnt=float(r[I["fr_ether"]] or 0)))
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
    print("W26 配体浓度混杂 + ref=6 例外")
    print("=" * 92)

    # Q1 浓度分布
    print("\n=== Q1 配体浓度分布（ligand c.c./mM）===")
    print("%-14s%5s%10s%10s  取值分布" % ("类别", "n", "中位", "范围"))
    print("-" * 70)
    for c in ["DGA型", "丙二酰胺型", "单酰胺", "非酰胺"]:
        vs = []
        seen = set()
        for r in rows:
            if fpcls.get(r["fp"]) != c:
                continue
            k = (r["fp"], r["acid"], r["T"], r["ra"], r["rb"], r["ligc"])
            if k in seen:
                continue
            seen.add(k)
            if r["ligc"] is not None:
                try:
                    vs.append(float(r["ligc"]))
                except (TypeError, ValueError):
                    pass
        if vs:
            cnt = collections.Counter(round(v, 3) for v in vs)
            print("%-14s%5d%10.3f%10s  %s" % (c, len(vs), statistics.median(vs),
                                              "%.2f–%.2f" % (min(vs), max(vs)),
                                              dict(sorted(cnt.items())[:8])))

    # Q2 相同浓度档下比较
    print()
    print("=== Q2 在相同浓度档下比较两类 ===")
    pk = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"], r["ligc"])
        pk[k][r["el"]].append(r["logD"])

    # 浓度档 = (ligc, acid) 组合
    band = collections.defaultdict(lambda: collections.defaultdict(list))
    for k, p in pk.items():
        if PAIR[0] in p and PAIR[1] in p:
            d = statistics.mean(p[PAIR[0]]) - statistics.mean(p[PAIR[1]])
            band[(round(k[6], 3) if k[6] is not None else None, k[2])][fpcls.get(k[1], "?")].append(d)

    both = {b: v for b, v in band.items()
            if v.get("DGA型") and v.get("丙二酰胺型")}
    print("  两类都有的 (浓度, 酸度) 组合数:", len(both))
    if both:
        print()
        print("%-26s%10s%10s  %s" % ("(ligc, acid)", "DGA Δ", "丙二 Δ", ""))
        print("-" * 62)
        n_opp = 0
        for b, v in sorted(both.items(), key=lambda x: str(x[0])):
            dd = statistics.median(v["DGA型"])
            dm = statistics.median(v["丙二酰胺型"])
            opp = (dd > 0.02) != (dm > 0.02) and abs(dd) > 0.02 and abs(dm) > 0.02
            if opp:
                n_opp += 1
            print("%-26s%+10.2f%+10.2f  %s" % (str(b)[:26], dd, dm,
                                                "**相反**" if opp else ""))
        print()
        print("  ⇒ %d 个共同(浓度,酸度)组合中，%d 个方向相反。" % (len(both), n_opp))
    else:
        print("  ⇒ **没有两类共享的 (浓度, 酸度) 组合** ⇒ 浓度无法控制。")

    # Q3 ref=6 是什么
    print()
    print("=== Q3 ref=6 的配体诊断（那个 +0.19 的 DGA 例外）===")
    r6 = [r for r in rows if r["ref"] == 6]
    if r6:
        fps = sorted(set(r["fp"] for r in r6))
        print("  配体数:", len(fps))
        for fp in fps[:4]:
            a, e = fpfg[fp]
            print("    配体: fr_amide=%.0f fr_ether=%.0f 类别=%s" % (a, e, fpcls[fp]))
        print("  条件:", sorted(set((r["acid"], r["T"], r["ra"], r["rb"], r["ligc"]) for r in r6))[:4])
        # 该配体的全部 ΔlogD
        p6 = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in r6:
            k = (r["fp"], r["acid"], r["T"], r["ra"], r["rb"], r["ligc"])
            p6[k][r["el"]].append(r["logD"])
        print("  各键的 ΔlogD(Nd/Dy):")
        for k, p in p6.items():
            if PAIR[0] in p and PAIR[1] in p:
                d = statistics.mean(p[PAIR[0]]) - statistics.mean(p[PAIR[1]])
                print("    fp=%s acid=%s ligc=%s → Δ=%+.2f" % (str(k[0])[:8], k[1], k[5], d))

    print()
    print("⚠ 局限：")
    print("  1. 浓度档用 (ligc, acid) 定义，粒度可能过粗/过细。")
    print("  2. ref=6 的配体只有 1 个，无法判断是「配体异常」还是「数据异常」。")
    print("  3. 未考虑离子强度、稀释剂种类等未记录变量。")


if __name__ == "__main__":
    main()
