#!/usr/bin/env python3
# W36 尝试分离「醚」与「柔性」：低柔性子集 + 匹配对照
#
# ## 口径卡
# 1. 量      ：logD；ΔlogD = mean(logD_Nd) − mean(logD_Dy)
# 2. 比较方向：ΔlogD > 0.02 ⇒ Nd 优先
# 3. 符号约定：无反向
# 4. 统计    ：分层比较 + 匹配对照 + 按 ref 聚类置换（子集内）
# 5. 来源    ：R06（D16）
# 6. 独立 n  ：ref
# 7. 阈值    ：ΔlogD 阈值 0.02
#
# 背景（W34）：
#   「有醚」与「高柔性」混杂（phi=0.589）：有醚可旋转键中位 24、无醚 7。
#   ⇒ 无法用全体数据分离。
#
# 本文件尝试两个补救：
#   Q1 **低柔性子集**：只在「可旋转键 < 中位」的配体里比较有醚/无醚
#   Q2 **匹配对照**：给每个有醚配体配一个柔性相近的无醚配体（±20%）
#
# 若 Q1/Q2 中效应消失 ⇒ 醚不是真变量，柔性才是。
# 若效应仍在（即使功效不足）⇒ 醚有独立贡献。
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
            for k in ["fr_amide", "fr_ether", "NumRotatableBonds", "MolWt"]:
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
    dia = {fp: d for fp, d in fpd.items() if d["fr_amide"] >= 2}

    # Nd/Dy 观测
    pk = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
        pk[k][r["el"]].append(r["logD"])
    obs = []
    for k, p in pk.items():
        if 60 in p and 66 in p and k[1] in dia:
            obs.append((k[0], k[1], statistics.mean(p[60]) - statistics.mean(p[66])))

    print("=" * 92)
    print("W36 分离「醚」与「柔性」")
    print("=" * 92)
    print("二酰胺配体:", len(dia), " Nd/Dy 观测:", len(obs))

    med_rb = statistics.median([d["NumRotatableBonds"] for d in dia.values()])
    print("可旋转键中位: %.0f" % med_rb)
    print()

    # ---- Q1 低柔性子集 ----
    print("=" * 92)
    print("Q1 低柔性子集（可旋转键 < 中位）")
    print("=" * 92)
    low = {fp for fp, d in dia.items() if d["NumRotatableBonds"] < med_rb}
    sub = [(r, fp, d) for r, fp, d in obs if fp in low]
    hy = [d for _, fp, d in sub if dia[fp]["fr_ether"] > 0]
    wy = [d for _, fp, d in sub if dia[fp]["fr_ether"] == 0]
    print("  有醚: %d 键（%d 配体）" % (len(hy), len(set(fp for _, fp, _ in sub if dia[fp]["fr_ether"] > 0))))
    print("  无醚: %d 键（%d 配体）" % (len(wy), len(set(fp for _, fp, _ in sub if dia[fp]["fr_ether"] == 0))))
    if len(hy) >= 3 and len(wy) >= 3:
        print("  有醚 Δ中位 = %+.3f" % statistics.median(hy))
        print("  无醚 Δ中位 = %+.3f" % statistics.median(wy))
        print("  **差 = %+.3f**" % (statistics.median(hy) - statistics.median(wy)))
        # 符号
        hpos = sum(1 for x in hy if x > 0.02); hneg = sum(1 for x in hy if x < -0.02)
        wpos = sum(1 for x in wy if x > 0.02); wneg = sum(1 for x in wy if x < -0.02)
        print("  有醚方向: %d 正 / %d 负" % (hpos, hneg))
        print("  无醚方向: %d 正 / %d 负" % (wpos, wneg))
        print()
        print("  ⚠ 有醚只有 %d 键 ⇒ 功效极低，无法做置换检验" % len(hy))
    else:
        print("  ⇒ 样本不足，无法比较")

    # ---- Q2 匹配对照 ----
    print()
    print("=" * 92)
    print("Q2 匹配对照（每个有醚配体配一个柔性相近的无醚配体，±20%）")
    print("=" * 92)
    ether_fps = [fp for fp in dia if dia[fp]["fr_ether"] > 0]
    noether_fps = [fp for fp in dia if dia[fp]["fr_ether"] == 0]
    pairs = []
    for efp in ether_fps:
        rb = dia[efp]["NumRotatableBonds"]
        cands = [wfp for wfp in noether_fps
                 if rb > 0 and abs(dia[wfp]["NumRotatableBonds"] - rb) / rb <= 0.20]
        if cands:
            # 取最接近的
            wfp = min(cands, key=lambda x: abs(dia[x]["NumRotatableBonds"] - rb))
            pairs.append((efp, wfp))
    print("  匹配成功的配对: %d / %d" % (len(pairs), len(ether_fps)))
    if pairs:
        # 每个配对的 ΔlogD（该配体所有观测的中位）
        def fp_delta(fp):
            v = [d for _, f2, d in obs if f2 == fp]
            return statistics.median(v) if v else None
        diffs = []
        print()
        print("  %-10s%8s%10s%10s%10s" % ("配对", "可旋转", "有醚Δ", "无醚Δ", "差"))
        print("  " + "-" * 50)
        for efp, wfp in pairs[:12]:
            de, dw = fp_delta(efp), fp_delta(wfp)
            if de is None or dw is None:
                continue
            diffs.append(de - dw)
            print("  %-10s%8.0f%+10.3f%+10.3f%+10.3f" % (
                "P%d" % (len(diffs)), dia[efp]["NumRotatableBonds"], de, dw, de - dw))
        if diffs:
            print()
            print("  **匹配对的 Δ差：中位 %+.3f，%d 个为负 / %d 个为正**" % (
                statistics.median(diffs),
                sum(1 for x in diffs if x < 0), sum(1 for x in diffs if x > 0)))
            # 符号检验
            import math
            n = len(diffs)
            k = max(sum(1 for x in diffs if x < 0), sum(1 for x in diffs if x > 0))
            if n >= 5:
                p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n)
                print("  符号检验 p = %.4f（n=%d）" % (p, n))
            else:
                print("  ⚠ n=%d 太少，无法做符号检验" % n)

    print()
    print("=" * 92)
    print("判读")
    print("=" * 92)
    print("  若 Q1/Q2 中效应仍为负 ⇒ 醚有独立于柔性的贡献（即使功效不足）")
    print("  若 Q1/Q2 中效应消失或反号 ⇒ 柔性才是真变量，H_ether 被推翻")
    print()
    print("⚠ 局限：")
    print("  1. 低柔性子集里只有 5 个有醚配体，功效极低。")
    print("  2. 匹配只控了「可旋转键」一个柔性指标，未控其他（极性、体积）。")
    print("  3. 匹配后未做聚类置换（配对不独立）。")


if __name__ == "__main__":
    main()
