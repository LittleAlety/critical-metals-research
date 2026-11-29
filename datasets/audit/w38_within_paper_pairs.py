#!/usr/bin/env python3
# W38 系统化：R06 里所有「同论文同条件、配体只差醚」的对
#
# ## 口径卡
# 1. 量      ：logD；ΔlogD = mean(logD_A) − mean(logD_B)（同一严格条件键内）
# 2. 比较方向：ΔlogD > 0.02 ⇒ A 优先
# 3. 符号约定：无反向
# 4. 统计    ：同论文同条件的配体对；符号检验
# 5. 来源    ：R06（D16）
# 6. 独立 n  ：配体对（同 ref 同条件）
# 7. 阈值    ：ΔlogD 阈值 0.02
#
# 动机（W37 的教训）：
#   W37 发现 ref=5 里有「丙二酰胺 vs DOODA」的完美对照（只换连接基）。
#   但那是偶然找到的。**系统化：找出 R06 里所有「同 ref、同条件、配体一个有醚一个无醚」的对。**
#
#   这些对是「控制最严」的——同论文、同实验条件、同实验室、同批次，
#   只差配体结构。若醚效应在这些对里一致，H_ether 就有了多个受控实例。
#
# 依赖：openpyxl + stdlib

import os
import collections
import statistics
import itertools

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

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

    # 每个 (ref, condition, fp) 的 ΔlogD
    # 先建 (ref,fp,cond) → {el: [logD]}
    cell = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
        cell[k][r["el"]].append(r["logD"])

    # 按 (ref, condition) 分组，组内列出配体及其 Δ
    grp = collections.defaultdict(dict)   # (ref,cond) → {fp: {pairname: delta}}
    for k, p in cell.items():
        ref, fp, acid, T, ra, rb = k
        d = {}
        for a, b, nm in PAIRS:
            if a in p and b in p:
                d[nm] = statistics.mean(p[a]) - statistics.mean(p[b])
        if d:
            grp[(ref, acid, T, ra, rb)][fp] = d

    print("=" * 92)
    print("W38 R06 里所有「同论文同条件」的配体对")
    print("=" * 92)
    multi = {k: v for k, v in grp.items() if len(v) >= 2}
    print("同 ref 同条件下有 ≥2 个配体的组数: %d" % len(multi))
    print("涉及的配体总数:", sum(len(v) for v in multi.values()))
    print()

    # 找「一个醚、一个无醚」的对
    controlled = []   # (ref, cond, fp_ether, fp_noether, deltas)
    for cond, ligmap in multi.items():
        et = [fp for fp in ligmap if fpd[fp]["fr_ether"] > 0 and fpd[fp]["fr_amide"] >= 2]
        ne = [fp for fp in ligmap if fpd[fp]["fr_ether"] == 0 and fpd[fp]["fr_amide"] >= 2]
        for e in et:
            for n in ne:
                controlled.append((cond[0], cond, e, n, ligmap[e], ligmap[n]))

    print("=== 「有醚 vs 无醚」同论文同条件的对 ===")
    print("对数:", len(controlled))
    print()

    if not controlled:
        print("  ⇒ 没有。")
        return

    print("%-4s%-26s%-22s%-22s%10s" % ("ref", "条件", "有醚(ΔNd/Dy)", "无醚(ΔNd/Dy)", "差"))
    print("-" * 88)
    diffs = []
    for i, (ref, cond, e, n, de, dn) in enumerate(controlled, 1):
        if "Nd/Dy" in de and "Nd/Dy" in dn:
            diff = de["Nd/Dy"] - dn["Nd/Dy"]
            diffs.append(diff)
            print("%-4d%-26s%+10.2f(MW%4.0f)      %+10.2f(MW%4.0f)      %+10.2f" % (
                ref, str(cond)[:26], de["Nd/Dy"], fpd[e]["mw"], dn["Nd/Dy"], fpd[n]["mw"], diff))
        else:
            print("%-4d%-26s   缺 Nd/Dy" % (ref, str(cond)[:26]))

    print()
    if diffs:
        neg = sum(1 for x in diffs if x < -0.02)
        pos = sum(1 for x in diffs if x > 0.02)
        print("=== 汇总（Nd/Dy）===")
        print("  有醚更负（H_ether 预测）: %d" % neg)
        print("  有醚更正（反例）:         %d" % pos)
        print("  中位差: %+.3f" % statistics.median(diffs))
        import math
        n = neg + pos
        if n >= 5:
            k = max(neg, pos)
            p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n)
            print("  符号检验 p = %.4f（n=%d，按对计但同 ref 内不独立）" % (p, n))

    # 多金属对汇总
    print()
    print("=== 各金属对的方向一致数（同论文同条件对）===")
    print("%-10s%6s%10s%10s%10s" % ("对", "对数", "有醚更负", "有醚更正", "中位差"))
    print("-" * 48)
    for _, _, nm in PAIRS:
        ds = []
        for ref, cond, e, n, de, dn in controlled:
            if nm in de and nm in dn:
                ds.append(de[nm] - dn[nm])
        if not ds:
            continue
        neg = sum(1 for x in ds if x < -0.02)
        pos = sum(1 for x in ds if x > 0.02)
        print("%-10s%6d%10d%10d%+10.3f" % (nm, len(ds), neg, pos, statistics.median(ds)))

    print()
    print("⚠ 局限：")
    print("  1. 同 ref 内多配体可能共享方法/批次，不是独立实验。")
    print("  2. 同 ref 同条件对可能只有 1–2 个，功效低。")
    print("  3. 配体除醚外可能还有其他结构差异（未控）。")
    print("  4. 未做多重比较校正。")


if __name__ == "__main__":
    main()
