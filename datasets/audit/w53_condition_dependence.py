#!/usr/bin/env python3
# W53 条件依赖性：有醚/无醚 规则在每个酸度下是否都成立？
#
# ## 口径卡
# 1. 量      ：方向（ΔlogD 符号）
# 2. 比较方向：ΔlogD > +0.02 轻；< −0.02 重
# 3. 符号约定：无反向
# 4. 统计    ：按酸度分层的描述统计（每层 n 小，不做显著性检验）
# 5. 来源    ：R06（D16），**纯 O 酰胺**（fr_amide≥1 且 fr_Ar_N=0）
# 6. 独立 n  ：配体 / 键（按酸度分层）
# 7. 阈值    ：ΔlogD 阈值 0.02
#
# 动机（REV-18 §7.2 未完成项 5）：
#   「条件依赖性（只在 4 M HNO3 下验证）」
#
#   W25 做过「4 个共同酸度下 4/4 相反」，但那是**三类分组**
#   （DGA型 vs 丙二酰胺型），不是**纯 O 酰胺的有醚/无醚二分**。
#
#   本文件：在**每个酸度**下，独立检验「有醚 vs 无醚」的方向分裂。
#
# 依赖：openpyxl + stdlib

import os
import collections
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")
THRESH = 0.02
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
            for k in ["fr_amide", "fr_ether", "fr_Ar_N"]:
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

    pk = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
        pk[k][r["el"]].append(r["logD"])

    print("=" * 96)
    print("W53 条件依赖性：有醚/无醚 规则在每个酸度下是否成立？（纯 O 酰胺）")
    print("=" * 96)

    for a, b, nm in PAIRS:
        # 每个观测：(acid, class, delta)
        obs = []
        for k, p in pk.items():
            d0 = fpd.get(k[1])
            if d0 is None or d0["fr_amide"] < 1 or d0["fr_Ar_N"] > 0:
                continue
            if a in p and b in p:
                obs.append((k[2], "ether" if d0["fr_ether"] > 0 else "noether",
                            statistics.mean(p[a]) - statistics.mean(p[b])))
        if not obs:
            continue

        acids = sorted(set(ac for ac, _, _ in obs if ac is not None))
        print()
        print("=" * 96)
        print("### %s" % nm)
        print("=" * 96)
        print("%-10s%8s%12s%8s%8s%12s%8s%8s" % (
            "酸度(M)", "有醚n", "有醚Δ中位", "负向%", "无醚n", "无醚Δ中位", "负向%", "相反?"))
        print("-" * 82)
        both = opp = 0
        for ac in acids:
            e = [d for a2, c, d in obs if a2 == ac and c == "ether"]
            n = [d for a2, c, d in obs if a2 == ac and c == "noether"]
            if len(e) < 2 or len(n) < 2:
                print("%-10s%8d%12s%8s%8d%12s%8s%8s" % (
                    ("%.2f" % ac) if ac is not None else "?", len(e), "—", "—",
                    len(n), "—", "—", "（样本不足）"))
                continue
            me = statistics.median(e)
            mn = statistics.median(n)
            ne = 100 * sum(1 for x in e if x < -THRESH) / len(e)
            nn = 100 * sum(1 for x in n if x < -THRESH) / len(n)
            ok = (me < -THRESH and mn > THRESH)
            both += 1
            opp += ok
            print("%-10s%8d%+12.3f%7.0f%%%8d%+12.3f%7.0f%%%8s" % (
                ("%.2f" % ac) if ac is not None else "?", len(e), me, ne,
                len(n), mn, nn, "✓" if ok else ""))
        print()
        print("  ⇒ 可比较的酸度层: %d，其中方向相反: %d" % (both, opp))

    # 汇总
    print()
    print("=" * 96)
    print("汇总：各金属对在多少个酸度层上「有醚负、无醚正」")
    print("=" * 96)
    print("%-10s%10s%10s%10s" % ("金属对", "可比较层", "相反层", "比例"))
    print("-" * 44)
    for a, b, nm in PAIRS:
        obs = []
        for k, p in pk.items():
            d0 = fpd.get(k[1])
            if d0 is None or d0["fr_amide"] < 1 or d0["fr_Ar_N"] > 0:
                continue
            if a in p and b in p:
                obs.append((k[2], "ether" if d0["fr_ether"] > 0 else "noether",
                            statistics.mean(p[a]) - statistics.mean(p[b])))
        acids = sorted(set(ac for ac, _, _ in obs if ac is not None))
        tot = ok = 0
        for ac in acids:
            e = [d for a2, c, d in obs if a2 == ac and c == "ether"]
            n = [d for a2, c, d in obs if a2 == ac and c == "noether"]
            if len(e) < 2 or len(n) < 2:
                continue
            tot += 1
            if statistics.median(e) < -THRESH and statistics.median(n) > THRESH:
                ok += 1
        if tot:
            print("%-10s%10d%10d%9.0f%%" % (nm, tot, ok, 100 * ok / tot))

    print()
    print("⚠ 局限：")
    print("  1. 每个酸度层的样本很小（多为 2–8 个观测），不能做显著性检验。")
    print("  2. 酸度与文献强混杂（某篇文献只在一个酸度下测）。")
    print("  3. 只测了酸度，没测温度/溶剂（温度几乎都是 298 K）。")
    print("  4. 「相反」用的是中位 Δ 符号，不是统计显著性。")


if __name__ == "__main__":
    main()
