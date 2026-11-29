#!/usr/bin/env python3
# G5-③ 用 D20 独立检验「酸度是否驱动方向」
#
# 为什么 D20 更适合这个检验：
#   R06 的检验被两个问题拖累：① 74% 配体只有 1 个条件键；
#   ② 「酸度」是配体条件的中位数，不是逐键的真实酸度。
#   D20 没有这两个问题：
#     - 12 个条件（2 酸 × 3 HBD × 2 xTOPO × 5 金属），每格都是实测
#     - 酸度是实验设定，不是中位数推断
#     - 有 ±SD，可判「翻转是否可分辨」
#
# 设计（固定 HBD + 固定 xTOPO，只变酸度）：
#   对每个 (HBD, xTOPO, 金属对)：比较 1 M 与 6 M 下的 ΔlogD 方向
#   若方向相同 ⇒ 酸度不翻转该对的方向
#   若方向不同 ⇒ 酸度翻转该对方向（且用 ±SD 判是否可分辨）
#
# 判定：
#   翻转率 > 50% ⇒ 酸度是方向的主控因素，且条件模型「学酸度→方向」理论上有依据
#   翻转率 < 20% ⇒ 酸度不主控方向，方向由配体（HBD）决定
#
# 依赖：openpyxl + stdlib

import os
import re
import math
import collections
import statistics
from itertools import combinations

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D20_zenodo_23689464", "Ln_SX.xlsx")

METALS = [57, 60, 63, 65, 71]
AN = {57: "La", 60: "Nd", 63: "Eu", 65: "Tb", 71: "Lu"}


def pn(s):
    if s is None:
        return None, None
    t = str(s).replace("\xa0", " ")
    m = re.match(r"\s*([\d\s.]+?)\s*(?:±\s*([\d\s.]+))?\s*$", t)
    if not m:
        return None, None
    try:
        v = float(m.group(1).replace(" ", ""))
    except ValueError:
        return None, None
    sd = None
    if m.group(2):
        try:
            sd = float(m.group(2).replace(" ", ""))
        except ValueError:
            sd = None
    return v, sd


def load():
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    ws = wb["Folha1"]
    rows = list(ws.iter_rows(values_only=True))
    acid = hbd = None
    recs = []
    for r in rows[4:]:
        c = list(r)
        if len(c) < 8:
            continue
        if c[0] is not None and str(c[0]).strip():
            acid = str(c[0]).strip()
        if c[1] is not None and str(c[1]).strip():
            hbd = str(c[1]).strip()
        try:
            xt = float(c[2])
        except (TypeError, ValueError):
            continue
        if not acid or not hbd:
            continue
        D, SD = {}, {}
        for i, m in enumerate(METALS, 3):
            if i < len(c):
                D[m], SD[m] = pn(c[i])
        if sum(1 for v in D.values() if v is not None) < 3:
            continue
        recs.append(dict(acid=acid, hbd=hbd, xt=xt, D=D, SD=SD))
    return recs


def logse(v, s):
    """log10 空间的 SE"""
    if v is None or s is None or v <= 0:
        return None
    return s / (v * math.log(10))


def main():
    recs = load()
    print("=" * 88)
    print("G5-③ 用 D20 独立检验「酸度是否驱动方向」")
    print("=" * 88)
    print("固定 HBD + 固定 xTOPO，只变酸度（1 M → 6 M）。\n")

    acids = sorted({r["acid"] for r in recs})
    hbds = sorted({r["hbd"] for r in recs})
    xts = sorted({r["xt"] for r in recs})
    print(f"酸度: {acids}   HBD: {hbds}   xTOPO: {xts}\n")

    # 索引：(hbd, xt, acid) -> rec
    idx = {}
    for r in recs:
        idx[(r["hbd"], r["xt"], r["acid"])] = r

    flip = agree = unresolvable = 0
    details = []
    print(f"{'HBD':16} {'xTOPO':>5} {'对':8} {'1M 方向':>8} {'6M 方向':>8} {'翻转?':>6} {'可分辨?':>8}")
    for h in hbds:
        for xt in xts:
            r1 = idx.get((h, xt, acids[0]))
            r6 = idx.get((h, xt, acids[1]))
            if not r1 or not r6:
                continue
            for a, b in combinations(METALS, 2):
                d1a, d1b = r1["D"].get(a), r1["D"].get(b)
                d6a, d6b = r6["D"].get(a), r6["D"].get(b)
                if None in (d1a, d1b, d6a, d6b):
                    continue
                l1 = math.log10(d1a / d1b)
                l6 = math.log10(d6a / d6b)
                s1 = "-" if l1 < 0 else "+"
                s6 = "-" if l6 < 0 else "+"
                flipped = s1 != s6
                if flipped:
                    flip += 1
                    # 可分辨性：两个方向的 log 比差是否超 2σ
                    se1 = math.sqrt((logse(d1a, r1["SD"].get(a)) or 0) ** 2
                                    + (logse(d1b, r1["SD"].get(b)) or 0) ** 2)
                    se6 = math.sqrt((logse(d6a, r6["SD"].get(a)) or 0) ** 2
                                    + (logse(d6b, r6["SD"].get(b)) or 0) ** 2)
                    z = abs(l1 - l6) / max(math.sqrt(se1 ** 2 + se6 ** 2), 1e-9)
                    res = "是" if z >= 2 else "**否**"
                    if z < 2:
                        unresolvable += 1
                    details.append((h, xt, f"{AN[a]}/{AN[b]}", l1, l6, z))
                else:
                    agree += 1
                    res = "—"
                print(f"{h:16} {xt:5.1f} {AN[a]+'/'+AN[b]:8} {s1:>8} {s6:>8} "
                      f"{'**是**' if flipped else '否':>6} {res:>8}")

    tot = flip + agree
    print("\n" + "=" * 88)
    print("汇总")
    print("=" * 88)
    if tot:
        print(f"  总计可比较的 (HBD, xTOPO, 对) 组合: {tot}")
        print(f"  **方向翻转**: {flip} ({flip/tot:.0%})")
        print(f"  方向一致: {agree} ({agree/tot:.0%})")
        print(f"  其中翻转但 z<2 不可分辨: {unresolvable}/{flip}")

    # ---- 分层：按 HBD ----
    print("\n按 HBD 分层：")
    byh = collections.defaultdict(lambda: [0, 0])
    for h, xt, nm, l1, l6, z in details:
        byh[h][0] += 1
    for h in hbds:
        tot_h = 0
        flip_h = 0
        for xt in xts:
            r1 = idx.get((h, xt, acids[0]))
            r6 = idx.get((h, xt, acids[1]))
            if not r1 or not r6:
                continue
            for a, b in combinations(METALS, 2):
                d1a, d1b = r1["D"].get(a), r1["D"].get(b)
                d6a, d6b = r6["D"].get(a), r6["D"].get(b)
                if None in (d1a, d1b, d6a, d6b):
                    continue
                tot_h += 1
                if (d1a > d1b) != (d6a > d6b):
                    flip_h += 1
        if tot_h:
            print(f"  {h:16} 翻转 {flip_h}/{tot_h} = {flip_h/tot_h:.0%}")

    # ---- 分层：按金属对（跨 HBD 一致性）----
    print("\n按金属对分层（该对在多少个 (HBD,xTOPO) 组合里翻转）：")
    byp = collections.defaultdict(lambda: [0, 0])
    for h in hbds:
        for xt in xts:
            r1 = idx.get((h, xt, acids[0]))
            r6 = idx.get((h, xt, acids[1]))
            if not r1 or not r6:
                continue
            for a, b in combinations(METALS, 2):
                d1a, d1b = r1["D"].get(a), r1["D"].get(b)
                d6a, d6b = r6["D"].get(a), r6["D"].get(b)
                if None in (d1a, d1b, d6a, d6b):
                    continue
                nm = f"{AN[a]}/{AN[b]}"
                byp[nm][0] += 1
                if (d1a > d1b) != (d6a > d6b):
                    byp[nm][1] += 1
    for nm, (t, f) in sorted(byp.items(), key=lambda x: -x[1][1] / x[1][0]):
        print(f"  {nm:8} {f}/{t} = {f/t:.0%}")

    # ---- 判定 ----
    print("\n" + "=" * 88)
    print("判定")
    print("=" * 88)
    if tot:
        rate = flip / tot
        if rate > 0.5:
            print(f"  ⇒ **酸度是方向的主控因素**（翻转率 {rate:.0%}）。")
            print("     支持「条件模型有依据学酸度→方向」这一前提。")
        elif rate < 0.2:
            print(f"  ⇒ **酸度不主控方向**（翻转率仅 {rate:.0%}）。")
            print("     方向主要由配体（HBD）决定 ⇒ 「条件模型跨层」缺少物理依据。")
        else:
            print(f"  ⇒ **酸度部分驱动方向**（翻转率 {rate:.0%}）。")
            print("     既非主控也非无关 ⇒ 条件模型可能有用但不可靠。")

    print("\n⚠ 局限：")
    print("  1. D20 只有 2 个酸度点（1 M / 6 M），**无法区分「单调」与「非单调」**——")
    print("     只能回答「酸度是否改变方向」，不能回答「怎么变」。")
    print("  2. D20 只有 5 个金属（La/Nd/Eu/Tb/Lu）⇒ 10 对，且缺 Pr/Sm/Gd/Dy/Er。")
    print("  3. D20 是疏水低共熔溶剂体系，与 R06 的有机磷体系不同 ⇒ **结论不可直接搬到 R06**。")


if __name__ == "__main__":
    main()
