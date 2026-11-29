#!/usr/bin/env python3
# W31 R06 的完整五类划分 + 各类方向
#
# ## 口径卡
# 1. 量      ：logD；ΔlogD = mean(logD_A) − mean(logD_B)（同一严格条件键内）
# 2. 比较方向：ΔlogD > 0.02 ⇒ A 优先
# 3. 符号约定：无反向
# 4. 统计    ：类内方向一致率；符号检验按 ref 计（双侧）
# 5. 来源    ：R06（D16）；D25（JACS Au 2022）确认 DGA 侧
# 6. 独立 n  ：93 个配体；符号检验按 ref
# 7. 阈值    ：ΔlogD 阈值 0.02
#
# 五类判据（W30 + 本轮 W31）：
#   DGA                  ：amide≥2, ether>0, Ar_N=0        → 杂原子 5、H受体 3
#   菲罗啉二酰胺          ：amide≥2, ether=0, Ar_N>0        → 杂原子 6、H受体 4
#   丙二酰胺              ：amide≥2, ether=0, Ar_N=0        → 杂原子 4、H受体 2
#   菲罗啉-非二酰胺        ：amide≤1, Ar_N>0                 → 杂原子 6、H受体 6
#   单酰胺-菲罗啉         ：amide=1, Ar_N>0                 → 杂原子 4、H受体 3
#   其他                  ：其余
#
# 依赖：openpyxl + stdlib

import os
import collections
import statistics
import math

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

PAIRS = [(60, 66, "Nd/Dy"), (57, 58, "La/Ce"), (59, 60, "Pr/Nd"),
         (64, 65, "Gd/Tb"), (62, 63, "Sm/Eu"), (63, 64, "Eu/Gd")]

KEYS = ["fr_amide", "fr_ether", "fr_Ar_N", "fr_pyridine",
        "NumHeteroatoms", "NumHAcceptors", "NumAromaticRings"]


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
                ligc=r[I["ligand c.c./mM"]], ref=r[I["reference"]],
                logD=float(r[I["log_D"]]), el=r[I["Atomic Number_metal "]])
            for k in KEYS:
                v = r[I[k]] if k in I else 0
                try:
                    d[k] = float(v) if v is not None else 0.0
                except (TypeError, ValueError):
                    d[k] = 0.0
            rows.append(d)
    return rows


def cls(d):
    a, e, n = d["fr_amide"], d["fr_ether"], d["fr_Ar_N"]
    if a >= 2 and e > 0 and n == 0:
        return "DGA"
    if a >= 2 and e == 0 and n > 0:
        return "菲罗啉二酰胺"
    if a >= 2 and e == 0 and n == 0:
        return "丙二酰胺"
    if a == 1 and n > 0:
        return "单酰胺-菲罗啉"
    if a <= 1 and n > 0:
        return "菲罗啉-非二酰胺"
    return "其他"


def main():
    rows = load()
    fpd = {}
    for r in rows:
        fpd.setdefault(r["fp"], r)
    fpcls = {fp: cls(d) for fp, d in fpd.items()}

    print("=" * 92)
    print("W31 R06 的完整五类划分")
    print("=" * 92)
    print("%-16s%4s%9s%9s%9s%9s" % ("类别", "n", "杂原子", "H受体", "芳环N", "芳环数"))
    print("-" * 58)
    byc = collections.defaultdict(list)
    for fp, d in fpd.items():
        byc[fpcls[fp]].append(d)
    order = ["DGA", "菲罗啉二酰胺", "丙二酰胺", "单酰胺-菲罗啉", "菲罗啉-非二酰胺", "其他"]
    for c in order:
        v = byc.get(c, [])
        if not v:
            continue
        med = lambda k: statistics.median([x[k] for x in v])
        print("%-16s%4d%9.0f%9.0f%9.0f%9.0f" % (
            c, len(v), med("NumHeteroatoms"), med("NumHAcceptors"),
            med("fr_Ar_N"), med("NumAromaticRings")))

    print()
    print("**结构核对**：")
    print("  DGA 预期 5 杂原子 / 3 H受体")
    print("  菲罗啉二酰胺 预期 6 / 4")
    print("  丙二酰胺 预期 4 / 2")
    print("  菲罗啉-非二酰胺 预期 6 / 6（2 吡啶 N + 其他）")
    print("  单酰胺-菲罗啉 预期 4 / 3")

    print()
    print("=" * 92)
    print("各类方向")
    print("=" * 92)
    for a, b, nm in PAIRS:
        pk = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in rows:
            k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
            pk[k][r["el"]].append(r["logD"])
        by = collections.defaultdict(list)
        for k, p in pk.items():
            if a in p and b in p:
                by[fpcls.get(k[1], "其他")].append(
                    statistics.mean(p[a]) - statistics.mean(p[b]))
        print("\n### %s" % nm)
        print("%-16s%6s%10s%9s" % ("类别", "n键", "Δ中位", "一致率"))
        print("-" * 44)
        for c in order:
            v = by.get(c, [])
            if len(v) < 3:
                continue
            pos = sum(1 for x in v if x > 0.02)
            neg = sum(1 for x in v if x < -0.02)
            base = max(pos, neg) / (pos + neg) if (pos + neg) else 0
            print("%-16s%6d%+10.3f%8.0f%%" % (c, len(v), statistics.median(v), 100 * base))

    # 符号检验
    print()
    print("=" * 92)
    print("符号检验（按 ref 计，Nd/Dy）")
    print("=" * 92)
    pk = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
        pk[k][r["el"]].append(r["logD"])
    byref = collections.defaultdict(lambda: collections.defaultdict(list))
    for k, p in pk.items():
        if 60 in p and 66 in p:
            byref[fpcls.get(k[1], "其他")][k[0]].append(
                statistics.mean(p[60]) - statistics.mean(p[66]))
    for c in order:
        rs = byref.get(c, {})
        if not rs:
            continue
        dirs = []
        for ref, v in rs.items():
            m = statistics.median(v)
            if abs(m) > 0.02:
                dirs.append(1 if m > 0 else -1)
        n = len(dirs)
        if n < 3:
            print("  %-16s ref数=%2d  太少" % (c, n))
            continue
        k = max(dirs.count(1), dirs.count(-1))
        p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n)
        print("  %-16s ref数=%2d  多数=%s  p=%.4f%s" % (
            c, n, "正" if dirs.count(1) > dirs.count(-1) else "负", p,
            "  **显著**" if p < 0.05 else ""))

    print()
    print("⚠ 局限：")
    print("  1. 分类依赖 RDKit 描述符，未与原文逐一核对。")
    print("  2. 观测不独立（同 ref 内多观测）。")
    print("  3. 各类的配体数不均匀（丙二酰胺 10、DGA 32）。")
    print("  4. 「菲罗啉-非二酰胺」是推断，未确认其配位化学。")


if __name__ == "__main__":
    main()
