#!/usr/bin/env python3
# W32 按 ref 聚类的置换检验（REV-13 §6.2 的建议）
#
# ## 口径卡
# 1. 量      ：logD；ΔlogD = mean(logD_Nd) − mean(logD_Dy)
# 2. 比较方向：ΔlogD > 0.02 ⇒ Nd 优先
# 3. 符号约定：无反向
# 4. 统计    ：**按 ref 聚类的置换检验**（cluster-robust）——置换「类标签」而不是「观测」
# 5. 来源    ：R06（D16）
# 6. 独立 n  ：ref（每个 ref 一个类标签）
# 7. 阈值    ：ΔlogD 阈值 0.02
#
# 动机：
#   REV-13 指出：符号检验按 ref 计只部分缓解不独立性——
#   同一论文内的多个配体/条件仍相关（同实验室、同方法、同批次试剂）。
#
#   正确做法：**置换检验时按 ref 聚类**——把每个 ref 的所有观测的「类标签」整体置换。
#
#   本文件：
#     Q1 三类（DGA / 菲罗啉二酰胺 / 丙二酰胺）的 Nd/Dy 差异是否超过「按 ref 置换」的零分布？
#     Q2 效应量（各类 Δ 中位）与零分布比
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


def cls(d):
    a, e, n = d["fr_amide"], d["fr_ether"], d["fr_Ar_N"]
    if a >= 2 and e > 0 and n == 0:
        return "DGA"
    if a >= 2 and e == 0 and n > 0:
        return "菲罗啉二酰胺"
    if a >= 2 and e == 0 and n == 0:
        return "丙二酰胺"
    return None


def main():
    rows = load()
    fpd = {}
    for r in rows:
        fpd.setdefault(r["fp"], r)
    fpcls = {fp: cls(d) for fp, d in fpd.items()}

    # 每个观测：ΔlogD + 它的 ref + 它的类
    pk = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
        pk[k][r["el"]].append(r["logD"])
    obs = []
    for k, p in pk.items():
        if 60 in p and 66 in p:
            d = statistics.mean(p[60]) - statistics.mean(p[66])
            c = fpcls.get(k[1])
            if c:
                obs.append((k[0], c, d))
    print("=" * 92)
    print("W32 按 ref 聚类的置换检验")
    print("=" * 92)
    print("观测数: %d（三类之一）" % len(obs))
    byc = collections.Counter(c for _, c, _ in obs)
    byr = collections.Counter(r for r, _, _ in obs)
    print("类别分布:", dict(byc))
    print("ref 数: %d" % len(byr))
    print()

    # 实际统计量：DGA 与 丙二酰胺 的 Δ 中位差
    def stat(data):
        dga = [d for _, c, d in data if c == "DGA"]
        mal = [d for _, c, d in data if c == "丙二酰胺"]
        if len(dga) < 3 or len(mal) < 3:
            return float("nan")
        return statistics.median(dga) - statistics.median(mal)

    actual = stat(obs)
    print("实际统计量（DGA Δ中位 − 丙二酰胺 Δ中位）= %+.3f" % actual)
    print()

    # 置换：把「每个 ref 的类标签」整体重排（cluster-robust）
    # 即：保持每个 ref 内的观测数不变，随机把 ref 的类标签重新分配
    refrows = collections.defaultdict(list)
    for r, c, d in obs:
        refrows[r].append((r, c, d))
    # 每个 ref 的类（多数类）
    refcls = {}
    for r, v in refrows.items():
        refcls[r] = collections.Counter(c for _, c, _ in v).most_common(1)[0][0]
    refs = list(refcls)
    labels = [refcls[r] for r in refs]

    rng = np.random.default_rng(SEED)
    null = []
    for _ in range(N_PERM):
        perm = rng.permutation(labels)
        newmap = dict(zip(refs, perm))
        data = []
        for r, v in refrows.items():
            for rr, _, d in v:
                data.append((rr, newmap[r], d))
        v = stat(data)
        if not np.isnan(v):
            null.append(v)
    null = np.array(null)
    print("零分布（按 ref 置换 2000 次）:")
    print("  均值 %+.3f  标准差 %.3f" % (null.mean(), null.std()))
    print("  95%% 分位（左）%+.3f  （右）%+.3f" % (
        np.percentile(null, 2.5), np.percentile(null, 97.5)))
    p = float((null <= actual).mean())
    print()
    print("**p（单侧，H1: DGA < 丙二酰胺）= %.4f**" % p)
    print()
    if p < 0.05:
        print("  ⇒ **按 ref 聚类后仍显著** ⇒ 类间差异不是论文效应。")
    elif p < 0.10:
        print("  ⇒ 按 ref 聚类后边缘显著（p<0.10）。")
    else:
        print("  ⇒ **按 ref 聚类后不显著** ⇒ 类间差异无法与论文效应区分。")

    # 附：各类的 Δ 中位与 ref 数
    print()
    print("=== 各类汇总 ===")
    for c in ["DGA", "菲罗啉二酰胺", "丙二酰胺"]:
        v = [d for _, cc, d in obs if cc == c]
        rs = set(r for r, cc, _ in obs if cc == c)
        if v:
            print("  %-14s n键=%2d  ref=%2d  Δ中位=%+.3f" % (
                c, len(v), len(rs), statistics.median(v)))

    print()
    print("⚠ 局限：")
    print("  1. 每个 ref 用「多数类」标签，若一个 ref 含多类会丢失信息。")
    print("  2. 置换打破了「类」与「ref」的对应，但保留了 ref 内的样本量。")
    print("  3. 2000 次置换的 p 分辨率约 0.0005。")
    print("  4. 未处理「同一 ref 内不同条件」的相关。")


if __name__ == "__main__":
    main()
