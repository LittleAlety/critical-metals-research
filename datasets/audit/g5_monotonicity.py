#!/usr/bin/env python3
# G5-② 检验「方向随酸度单调/平滑变化」假设
#
# 为什么这一步是决定性的：
#   G5-① 发现「跨层时条件模型最优」（高→中 +6.5%、高→低 +8.2%）。
#   但这个优越性依赖一个**未检验的假设**：
#       方向（ΔlogD 的符号）随酸度单调/平滑变化，所以「边界外推」能成立。
#   若方向随酸度**非单调**（来回翻转），则条件模型的跨层成功只是偶然。
#
# 三个检验：
#   T1 全体观测：Spearman ρ(酸度, ΔlogD)，按对报告（附 n 与键集口径）
#   T2 分箱单调性：低/中/高三个酸箱的中位 ΔlogD 是否单调
#   T3 配体内：同一配体跨不同酸度时，ΔlogD 是否单调变化
#
# 判定：
#   若 T1 |ρ| 大 且 T2 单调 且 T3 单调 ⇒ 假设成立，条件模型跨层有依据
#   若方向在酸箱间翻转 ⇒ 非单调，条件模型跨层不可靠
#
# 依赖：numpy + openpyxl + stdlib

import os
import collections
import statistics

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

AN = {57: "La", 58: "Ce", 59: "Pr", 60: "Nd", 62: "Sm", 63: "Eu", 64: "Gd",
      65: "Tb", 66: "Dy", 67: "Ho", 68: "Er", 69: "Tm", 70: "Yb", 71: "Lu"}
PAIRS = [(60, 66, "Nd/Dy"), (57, 58, "La/Ce"), (60, 65, "Nd/Tb"),
         (64, 65, "Gd/Tb"), (68, 67, "Er/Ho"), (59, 60, "Pr/Nd")]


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


def rank(v):
    o = np.argsort(v, kind="mergesort")
    r = np.empty(len(v), dtype=float)
    i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[o[j + 1]] == v[o[i]]:
            j += 1
        r[o[i:j + 1]] = (i + j) / 2.0 + 1
        i = j + 1
    return r


def spear(x, y):
    if len(x) < 3:
        return float("nan")
    rx, ry = rank(np.asarray(x, dtype=float)), rank(np.asarray(y, dtype=float))
    if rx.std() == 0 or ry.std() == 0:
        return float("nan")
    return float(np.corrcoef(rx, ry)[0, 1])


def main():
    rows = load()
    print("=" * 96)
    print("G5-② 检验「方向随酸度单调/平滑变化」假设")
    print("=" * 96)
    print("G5-① 的「跨层条件模型最优」依赖这个假设。若方向非单调，该结论需下调。\n")

    # 每配体每键的 ΔlogD + 该键的酸度
    def key_obs(a, b):
        """返回 [(acid, delta, ligfp, keyid), ...]"""
        out = []
        byfp = collections.defaultdict(list)
        for r in rows:
            byfp[r["fp"]].append(r)
        for fp, rs in byfp.items():
            pk = collections.defaultdict(lambda: collections.defaultdict(list))
            kv = {}
            for r in rs:
                k = (r["ref"], r["lig"], r["acid"], r["T"], r["ra"], r["rb"])
                pk[k][r["el"]].append(r["logD"])
                kv[k] = r["acid"]
            for k, p in pk.items():
                if a in p and b in p:
                    out.append((kv[k], statistics.mean(p[a]) - statistics.mean(p[b]), fp))
        return out

    results = {}
    print(f"{'对':8} {'n键':>4} {'ρ(酸,Δ)':>9} {'|ρ|>0.3?':>9}  低/中/高箱中位 ΔlogD        单调?")
    for a, b, nm in PAIRS:
        obs = key_obs(a, b)
        if len(obs) < 10:
            print(f"{nm:8} 观测不足 {len(obs)}")
            continue
        acids = [o[0] for o in obs]
        deltas = [o[1] for o in obs]
        rho = spear(acids, deltas)

        # T2 分箱
        bins = {"低(<1M)": [], "中(1-3M)": [], "高(≥3M)": []}
        for ac, d, _ in obs:
            if ac < 1.0:
                bins["低(<1M)"].append(d)
            elif ac < 3.0:
                bins["中(1-3M)"].append(d)
            else:
                bins["高(≥3M)"].append(d)
        meds = {k: (statistics.median(v) if len(v) >= 3 else None) for k, v in bins.items()}
        # 单调性：低→中→高 的中位数是否单调（同号递进或反向递进）
        vals = [meds[k] for k in ("低(<1M)", "中(1-3M)", "高(≥3M)")]
        mono = "n/a"
        if all(v is not None for v in vals):
            d1, d2 = vals[1] - vals[0], vals[2] - vals[1]
            if d1 * d2 > 0:
                mono = "单调"
            elif d1 == 0 or d2 == 0:
                mono = "近单调"
            else:
                mono = "**非单调**"
        # 符号翻转检查
        signs = [("+" if v > 0 else "-") for v in vals if v is not None]
        flip = len(set(signs)) > 1

        box = " / ".join(
            (f"{meds[k]:+.3f}(n{len(bins[k])})" if meds[k] is not None else f"n/a(n{len(bins[k])})")
            for k in ("低(<1M)", "中(1-3M)", "高(≥3M)"))
        results[nm] = dict(rho=rho, meds=meds, mono=mono, flip=flip, n=len(obs), bins=bins)
        print(f"{nm:8} {len(obs):4} {rho:+9.3f} {'YES' if abs(rho)>0.3 else 'no':>9}  "
              f"{box:38} {mono}{' (符号翻转)' if flip else ''}")

    # T3 配体内
    print("\n" + "=" * 96)
    print("T3 配体内检验：同一配体在不同酸度下的 ΔlogD 变化方向")
    print("=" * 96)
    print(f"{'对':8} {'可用配体':>8} {'配体内 ρ 中位':>13} {'同向配体占比':>12}")
    for a, b, nm in PAIRS:
        obs = key_obs(a, b)
        byfp = collections.defaultdict(list)
        for ac, d, fp in obs:
            byfp[fp].append((ac, d))
        rhos = []
        same = tot = 0
        for fp, lst in byfp.items():
            if len(lst) < 3:
                continue
            # 酸度需有差异
            acs = [x[0] for x in lst]
            if max(acs) - min(acs) < 0.1:
                continue
            r = spear(acs, [x[1] for x in lst])
            if not np.isnan(r):
                rhos.append(r)
                tot += 1
                if r > 0:
                    same += 1
        if rhos:
            print(f"{nm:8} {len(rhos):8} {statistics.median(rhos):+13.3f} "
                  f"{same}/{tot} ({same/tot:.0%})")
        else:
            print(f"{nm:8} {0:8} {'n/a':>13}  配体内酸度变异不足")

    # 汇总判定
    print("\n" + "=" * 96)
    print("判定")
    print("=" * 96)
    # 关键修正：**「符号翻转」≠「非单调」**。
    # 单调函数穿过零点当然会翻转符号，那恰恰是「可边界外推」的情形。
    # 真正破坏外推的是「来回翻转」（单调方向改变），即 T2 的「非单调」。
    mono_cnt = sum(1 for v in results.values() if v["mono"] in ("单调", "近单调"))
    nonmono_cnt = sum(1 for v in results.values() if v["mono"] == "**非单调**")
    flip_cnt = sum(1 for v in results.values() if v["flip"])
    strong = sum(1 for v in results.values() if abs(v["rho"]) > 0.3)
    print(f"  可评对数: {len(results)}")
    print(f"  |ρ(酸,Δ)| > 0.3: {strong}/{len(results)}")
    print(f"  **单调或近单调**（可边界外推）: {mono_cnt}/{len(results)}")
    print(f"  **非单调**（来回翻转，不可外推）: {nonmono_cnt}/{len(results)}")
    print(f"  酸箱间符号翻转: {flip_cnt}/{len(results)}  ← 注意：这不等于非单调")

    print()
    if nonmono_cnt == 0:
        print("  ⇒ **假设成立**：所有对方向随酸度单调 ⇒ 条件模型跨层外推有依据。")
    elif nonmono_cnt <= len(results) * 0.4:
        print(f"  ⇒ **假设大部分成立**：{mono_cnt}/{len(results)} 对单调，{nonmono_cnt} 对非单调。")
        print("     条件模型跨层**在单调的对上可靠**，在非单调的对上不可靠 ⇒ 需按对分情况。")
    else:
        print(f"  ⇒ **假设不成立**：{nonmono_cnt}/{len(results)} 对非单调 ⇒ 条件模型跨层成功多为偶然。")
        print("     **G5-① 的「跨层用条件模型」结论必须下调。**")

    # 与 G5-① 的跨层胜出对对照
    print("\n" + "=" * 96)
    print("与 G5-① 跨层结果对照")
    print("=" * 96)
    g5 = {"La/Ce": "条件胜(+9.1/+9.1)",
          "Nd/Tb": "条件胜(+11.1/+6.7)",
          "Nd/Dy": "条件边际(0.0/+6.7)",
          "Gd/Tb": "条件边际(0.0/-6.7)",
          "Er/Ho": "条件败(-14.3/0.0)",
          "Pr/Nd": "见 G5-①"}
    print(f"{'对':8} {'G5-① 跨层':26} {'T1 ρ':>8} {'T2':>10} {'一致?':>8}")
    for nm, tag in g5.items():
        if nm not in results:
            continue
        r = results[nm]
        wins = "胜" in tag or "边际" in tag
        consistent = (wins and r["mono"] in ("单调", "近单调")) or \
                     ((not wins) and r["mono"] == "**非单调**")
        print(f"{nm:8} {tag:26} {r['rho']:+8.3f} {r['mono']:>10} "
              f"{'一致' if consistent else '**不一致**':>8}")

    print("\n⚠ 局限：")
    print("  1. 酸度是「配体条件中位数」，同一配体跨酸的键被归到其整体中位数附近。")
    print("  2. 分箱阈值 1M/3M 是 G4 沿用的约定，非化学边界。")
    print("  3. ρ 用全部键（含同一配体多键），这些键不独立 —— 按 DEC-021 报 n 与键集。")


if __name__ == "__main__":
    main()
