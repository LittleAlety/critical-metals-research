#!/usr/bin/env python3
# G5-④ 在 R06 体系上测量「方向对酸度的敏感性」
#
# 目的：G5-③ 在 D20 上发现「敏感性因对而异（0%–67%）」，但那不能搬到 R06。
#       本文件在 R06 上用同样口径测一次，看能否给出 R06 自己的敏感性排序。
#
# 方法（与 D20 口径对齐）：
#   固定配体（同一 ECFP）、只变酸度，比较 ΔlogD 的方向
#   对每个配体：取其所有「≥2 个不同酸度且两酸度下该对都有值」的酸度对，
#   统计方向翻转次数 / 总比较次数
#
# 判定：
#   每对可用配体 <5 ⇒ INSUFFICIENT（不构成证据）
#   否则报翻转率，并标注 n 小
#
# 这是 G5-② 缺失的判据在 R06 体系上的直接测量。
#
# 依赖：openpyxl + stdlib

import os
import collections
import statistics
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

AN = {57: "La", 58: "Ce", 59: "Pr", 60: "Nd", 62: "Sm", 63: "Eu", 64: "Gd",
      65: "Tb", 66: "Dy", 67: "Ho", 68: "Er", 69: "Tm", 70: "Yb", 71: "Lu"}
PAIRS = [(60, 66, "Nd/Dy"), (57, 58, "La/Ce"), (60, 65, "Nd/Tb"),
         (64, 65, "Gd/Tb"), (68, 67, "Er/Ho"), (59, 60, "Pr/Nd")]
MIN_LIG = 5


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
                fp=tuple(r[0:2048]), lig=r[I["ligand c.c./mM"]],
                acid=r[I["acid c.c./M"]], T=r[I["temperature"]],
                ra=r[I["volume ratio of solvent a"]], rb=r[I["volume ratio of solvent b"]],
                logD=float(r[I["log_D"]]), ref=r[I["reference"]],
                el=r[I["Atomic Number_metal "]]))
    return rows


def main():
    rows = load()
    fp2 = collections.defaultdict(list)
    for r in rows:
        fp2[r["fp"]].append(r)
    print("=" * 88)
    print("G5-④ R06 体系上的「方向对酸度敏感性」测量")
    print("=" * 88)
    print("口径与 D20 对齐：固定配体、只变酸度、看 ΔlogD 方向是否翻转。\n")
    print("⚠ 这是**描述性**测量：每对可用配体仅 5–6 个，不构成统计证据。\n")

    print(f"{'对':8} {'可用配体':>8} {'酸度对比较':>10} {'翻转':>5} {'翻转率':>7}  判定")
    results = {}
    for a, b, nm in PAIRS:
        n_lig = 0
        flips = tot = 0
        per_lig = []
        for fp, rs in fp2.items():
            byacid = collections.defaultdict(lambda: collections.defaultdict(list))
            for r in rs:
                byacid[round(r["acid"], 3)][r["el"]].append(r["logD"])
            obs = {}
            for ac, p in byacid.items():
                if a in p and b in p:
                    obs[ac] = statistics.mean(p[a]) - statistics.mean(p[b])
            if len(obs) < 2:
                continue
            n_lig += 1
            acs = sorted(obs)
            lig_flips = lig_tot = 0
            for x, y in combinations(acs, 2):
                dx, dy = obs[x], obs[y]
                if abs(dx) <= 0.02 or abs(dy) <= 0.02:
                    continue
                lig_tot += 1
                if (dx > 0) != (dy > 0):
                    lig_flips += 1
            if lig_tot:
                flips += lig_flips
                tot += lig_tot
                per_lig.append(lig_flips / lig_tot)
        if n_lig < MIN_LIG:
            print(f"{nm:8} {n_lig:8} {tot:10} {flips:5} {'n/a':>7}  **INSUFFICIENT**（<5 配体）")
            results[nm] = None
            continue
        rate = flips / tot if tot else float("nan")
        verdict = "敏感" if rate > 0.5 else ("中等" if rate > 0.2 else "不敏感")
        print(f"{nm:8} {n_lig:8} {tot:10} {flips:5} {rate:7.0%}  {verdict}")
        results[nm] = dict(n_lig=n_lig, tot=tot, flips=flips, rate=rate,
                           per_lig=per_lig, verdict=verdict)

    print("\n" + "=" * 88)
    print("逐配体明细（翻转率 = 该配体内酸度对中方向翻转的比例）")
    print("=" * 88)
    for nm, r in results.items():
        if not r:
            continue
        pl = " ".join(f"{x:.2f}" for x in r["per_lig"])
        print(f"  {nm:8} {len(r['per_lig'])} 个配体: {pl}")

    print("\n" + "=" * 88)
    print("判定与对照")
    print("=" * 88)
    valid = {k: v for k, v in results.items() if v}
    if not valid:
        print("  ⇒ **R06 无法做该测量**（所有对可用配体 <5）")
    else:
        print(f"  可测对数: {len(valid)}/6")
        for nm, r in sorted(valid.items(), key=lambda x: -x[1]["rate"]):
            print(f"    {nm:8} 翻转率 {r['rate']:.0%}  (n配体={r['n_lig']}, 比较={r['tot']})")
        print()
        print("  ⚠ 关键限制：n 配体 5–6，比较数 5–30，且同一配体的多个酸度对**不独立**。")
        print("     ⇒ 只能当「方向性指标」，不能当统计结论。")
        print("     ⇒ 与 D20 的 37% 不能直接比（体系不同、n 不同、比较方式不同）。")

    print("\n" + "=" * 88)
    print("对研究路线的含义")
    print("=" * 88)
    if len(valid) >= 4:
        print("  R06 勉强能给出敏感性排序（5–6 配体/对）⇒ 可作为**探索性**判据。")
        print("  但若要把它当预测器的准入规则，必须：")
        print("    (a) 每对 ≥10 个多酸度配体；或 (b) 用 D20 类「固定配体变条件」的专门实验。")
        print("  **两条都需要新数据。**")
    else:
        print("  R06 不足以给出敏感性排序 ⇒ 必须新数据。")


if __name__ == "__main__":
    main()
