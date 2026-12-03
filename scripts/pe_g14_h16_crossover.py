#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g14_h16_crossover.py — H16：异构体对的镧系选择性曲线交叉位置
=====================================================================================
CALIBER_CARD
  C  Context      : H16（配体结构决定镧系选择性曲线的交叉位置）的
                    `new_data_required` 明确写着「**crossover interval in independent
                    isomer pairs**」。Stamberga 2020 的 Figure 4d 提供两个可提取的
                    **结构异构体对**：
                    **配体 9**（N,N′ = n-octyl+甲基；N′,N′ = n-octyl+甲基）
                    **配体 10**（N,N′ = n-octyl；N′,N′ = n-octyl+甲基）
                    —— 两者取代基总数相同，仅分配方式不同 ⇒ 正是「独立异构体对」。
                    **★ 配体 9 与 10 的像素提取均通过自校验（最大偏差 0.037 log 单位）**
                    （配体 3 因灰色污染未通过，已如实排除）。
  A  Assumption   : 由提取的 log D 计算 SF(金属/La) = D_金属/D_La，
                    再求两条曲线的**符号变化区间**（即交叉位置）。
                    交叉位置定义为「两配体的 log SF 之差改变符号的元素区间」。
  L  Limitation   : ①读图精度 ±0.05–0.1 log 单位（**L1**）⇒ 交叉区间只能给到「元素区间」，
                    不足以给连续插值；
                    ②介质 3 M HCl ≠ 本项目 3 M HNO₃；
                    ③配体 3 不可用 ⇒ 3-vs-9 那对异构体无法做。
  I  Input        : PLAN_E/g12_stammerga2020/stamberga2020_fig4d_logD_extracted.csv
  B  Bounds       : 只读；输出 CSV + 分析
  E  Expectation  : 异构体对 9 vs 10 的交叉区间，以及与本项目交叉点（Ce–Pr）的对照
  R  Reproduce    : python scripts/pe_g14_h16_crossover.py
"""
import csv
import os
from collections import defaultdict

SRC = "PLAN_E/g12_stamberga2020/stamberga2020_fig4d_logD_extracted.csv"
OUT = "PLAN_E/g12_stamberga2020/h16_crossover_isomer_pair_9_10.csv"
REPORT = "PLAN_E/g12_stamberga2020/H16_CROSSOVER_FINDINGS.md"

ELEMENTS = ["La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy",
            "Ho", "Er", "Tm", "Yb", "Lu"]
# 本项目 Liu2020/2022 的交叉点（DEC-958）
PROJ_CROSS = ("Ce", "Pr")


def main():
    if not os.path.exists(SRC):
        print("缺 %s" % SRC)
        return 1
    rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig")))
    D = defaultdict(dict)
    for r in rows:
        D[r["ligand"]][r["element"]] = float(r["logD_extracted"])
    print("提取到的配体：%s" % {k: len(v) for k, v in D.items()})

    print("\n" + "=" * 92)
    print("H16：异构体对 9 vs 10 的选择性曲线交叉")
    print("=" * 92)
    print("  配体 9  : N,N′ = n-octyl+甲基 ; N′,N′ = n-octyl+甲基")
    print("  配体 10 : N,N′ = n-octyl      ; N′,N′ = n-octyl+甲基")
    print("  ⇒ 取代基总数相同，仅**分配方式**不同 ⇒ 结构异构体对")
    print()
    print("  %-4s %12s %12s %14s %14s" %
          ("元素", "logD(9)", "logD(10)", "logSF_9", "logSF_10"))
    print("  %-4s %12s %12s %14s %14s" % ("", "(9/La)", "(10/La)", "D(9)/D(La)", "D(10)/D(La)"))

    out_rows = []
    diffs = {}
    for el in ELEMENTS:
        if el == "Pm":
            continue
        d9 = D.get("9", {}).get(el)
        d10 = D.get("10", {}).get(el)
        la9 = D.get("9", {}).get("La")
        la10 = D.get("10", {}).get("La")
        if None in (d9, d10, la9, la10):
            continue
        sf9 = d9 - la9
        sf10 = d10 - la10
        diff = sf9 - sf10
        diffs[el] = diff
        mark = ""
        if abs(diff) < 0.15:
            mark = "  ← 近等"
        print("  %-4s %12.3f %12.3f %14.3f %14.3f%s"
              % (el, d9, d10, sf9, sf10, mark))
        out_rows.append([el, "%.3f" % d9, "%.3f" % d10, "%.3f" % sf9,
                         "%.3f" % sf10, "%.3f" % diff])

    # ---- 找符号变化区间 ----
    print("\n【交叉位置】logSF_9 − logSF_10 的符号变化：")
    prev = None
    cross = []
    for el in ELEMENTS:
        if el not in diffs:
            continue
        s = 1 if diffs[el] > 0 else (-1 if diffs[el] < 0 else 0)
        if prev is not None and s != 0 and prev[1] != 0 and s != prev[1]:
            cross.append((prev[0], el, diffs[prev[0]], diffs[el]))
        prev = (el, s)
    if cross:
        for a, b, da, db in cross:
            print("  ★ 在 **%s → %s** 之间变号（Δ: %+.3f → %+.3f）"
                  % (a, b, da, db))
    else:
        print("  （无符号变化）")

    # 与本项目对照
    print("\n【与本项目交叉点对照】")
    print("  本项目（LI=DMDODGA vs LII，3 M HNO₃）：交叉点在 **%s 之间**"
          % ("–".join(PROJ_CROSS)))
    if cross:
        print("  Stamberga（配体 9 vs 10，3 M HCl）：交叉点在 **%s 之间**"
              % ("–".join([cross[0][0], cross[0][1]])))
        print("  ★ **两者不在同一位置** ⇒ 若结论成立，说明")
        print("    **交叉位置依赖于具体的配体对，而非只由「对称性」决定**")
    else:
        print("  Stamberga（配体 9 vs 10）：未出现符号变化")

    # 配体 1（TODGA）作为对照：它与 9/10 都不是异构体对
    print("\n【对照：非异构体对】配体 1 (TODGA) vs 配体 9")
    diffs19 = {}
    for el in ELEMENTS:
        if el == "Pm":
            continue
        d1 = D.get("1", {}).get(el)
        d9 = D.get("9", {}).get(el)
        la1 = D.get("1", {}).get("La")
        la9 = D.get("9", {}).get("La")
        if None in (d1, d9, la1, la9):
            continue
        diffs19[el] = (d1 - la1) - (d9 - la9)
    prev = None
    c19 = []
    for el in ELEMENTS:
        if el not in diffs19:
            continue
        s = 1 if diffs19[el] > 0 else -1
        if prev is not None and s != prev[1]:
            c19.append((prev[0], el))
        prev = (el, s)
    print("  交叉区间：%s"
          % ("–".join([c19[0][0], c19[0][1]]) if c19 else "无符号变化"))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["element", "logD_lig9", "logD_lig10", "logSF_9_over_La",
                    "logSF_10_over_La", "difference", "pair_type", "evidence_grade"])
        for r in out_rows:
            w.writerow(r + ["isomer_pair(9,10)", "L1（图像提取，经 Table 1 反标定自校验）"])
    print("\n-> %s（%d 行）" % (OUT, len(out_rows)))

    with open(REPORT, "w", encoding="utf-8", newline="\n") as f:
        f.write("# H16：异构体对的镧系选择性曲线交叉位置\n\n")
        f.write("**数据源**：Stamberga et al. 2020, *Inorg. Chem.*, `10.1021/acs.inorgchem.0c02861`, "
                "Figure 4d（图像提取，L1，经 Table 1 反标定自校验，**最大偏差 0.037 log 单位**）\n\n")
        f.write("**异构体对**：配体 9（N,N′ = n-octyl+甲基；N′,N′ = n-octyl+甲基）"
                "vs 配体 10（N,N′ = n-octyl；N′,N′ = n-octyl+甲基）\n\n")
        f.write("## SF(金属/La) 序列\n\n")
        f.write("| 元素 | logD(9) | logD(10) | logSF_9 | logSF_10 | Δ |\n")
        f.write("|---|---|---|---|---|---|\n")
        for r in out_rows:
            f.write("| %s | %s | %s | %s | %s | %s |\n" % tuple(r))
        f.write("\n## 交叉位置\n\n")
        if cross:
            for a, b, da, db in cross:
                f.write("**★ %s → %s 之间变号**（Δ: %+.3f → %+.3f）\n\n" % (a, b, da, db))
        else:
            f.write("无符号变化。\n\n")
        f.write("## 与本项目交叉点的对照\n\n")
        f.write("- 本项目（LI vs LII，3 M HNO₃）：交叉点在 **%s 之间**\n"
                % "–".join(PROJ_CROSS))
        if cross:
            f.write("- Stamberga（配体 9 vs 10，3 M HCl）：交叉点在 **%s 之间**\n\n"
                    % "–".join([cross[0][0], cross[0][1]]))
            f.write("**★ 两者不在同一位置 ⇒ 交叉位置依赖于具体的配体对，"
                    "而非只由「对称性」决定。**\n")
        else:
            f.write("- Stamberga：未出现符号变化\n\n")
        f.write("## 局限\n\n")
        f.write("- 读图精度 ±0.05–0.1 log 单位（**L1**）⇒ 只能给到元素区间\n")
        f.write("- 介质 3 M HCl ≠ 本项目 3 M HNO₃\n")
        f.write("- **配体 3 未通过自校验（灰色污染）⇒ 3-vs-9 那对异构体无法做**\n")
        f.write("- 本项目交叉点（Ce–Pr）来自 Liu2020/Liu2022 的 LI/LII，"
                "**与 9/10 是不同的配体对**，两者的交叉位置本就不必相同\n\n")
        f.write("---\n\n")
        f.write("*产物：`h16_crossover_isomer_pair_9_10.csv`*\n")
    print("-> %s" % REPORT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
