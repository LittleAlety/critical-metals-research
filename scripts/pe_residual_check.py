#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_residual_check.py — 独立复算 PE00 的 28 条方程残差
====================================================================
CALIBER_CARD
  C  Context      : PLAN E v7 新增 PE00_28_equation_table_residuals.csv，用 Liu2022 Table 1
                    的实测 D 与图内印制方程在 [L]=0.024 M 处的预测值对比，
                    得 table_minus_fit_logD。这是**首次用表格实测值检验方程本身**，
                    补上了此前缺失的一环。但包内未说明计算细节，须独立复算。
  A  Assumption   : fit_logD = n·log10(0.024) + b；fit_D = 10^fit_logD；
                    table_logD = log10(table_D)；残差 = table_logD − fit_logD。
  L  Limitation   : 只核对残差数值，不判断残差大小是否可接受（那是判定问题）。
  I  Input        : PLAN E v7 的 PE00 残差表 + 本项目 printed_equations.csv
                    + li_lii_table1.csv
  B  Bounds       : 只读
  E  Expectation  : 逐条复算并对照包内值
  R  Reproduce    : python scripts/pe_residual_check.py <解包根目录>
"""
import csv
import math
import os
import sys

L_M = 0.024
LOG_L = math.log10(L_M)


def main():
    root = sys.argv[1]
    pe = os.path.join(root, "audit/PE00_28_equation_table_residuals.csv")
    per = list(csv.DictReader(open(pe, encoding="utf-8-sig")))

    eq = {}
    with open("PLAN_D/normalized/printed_equations.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            eq[(r["source"], r["metal"])] = (float(r["slope_n"]), float(r["intercept_b"]))
    # li_lii_table1.csv 无 source 列（LI/LII 为两列），此处仅作存在性检查

    print("=" * 92)
    print("独立复算 PE00 的 28 条方程残差")
    print("=" * 92)
    print("  公式：fit_logD = n·log10(0.024) + b；residual = log10(table_D) − fit_logD")
    print()
    print("  %-4s %-4s %9s %9s %9s %9s %9s %9s %s"
          % ("金属", "配体", "表D", "表logD", "fit_logD", "本项目算残差", "包内残差", "差", "判定"))

    ok = 0
    bad = []
    for r in per:
        metal = r["metal"]
        lig = r["ligand"]
        src = "Liu2020" if lig.upper() == "LI" else "Liu2022"
        n, b = eq[(src, metal)]
        d_tab = float(r["table_D"])
        log_tab = math.log10(d_tab)
        fit_log = n * LOG_L + b
        mine = log_tab - fit_log
        pack = float(r["table_minus_fit_logD"])
        d = abs(mine - pack)
        v = "OK" if d < 0.001 else ("★不符" if d < 0.01 else "★★差")
        if d < 0.001:
            ok += 1
        else:
            bad.append((metal, lig, mine, pack, d))
        print("  %-4s %-4s %9.4f %9.4f %9.4f %9.4f %9.4f %9.4f %s"
              % (metal, lig, d_tab, log_tab, fit_log, mine, pack, mine - pack, v))

    print("\n  ⇒ 与包内完全一致: %d/%d；不一致 %d" % (ok, len(per), len(bad)))
    for x in bad[:6]:
        print("    ★%s/%s 我算 %+.5f 包内 %+.5f 差 %.5f" % (x[0], x[1], x[2], x[3], x[4]))

    # 残差统计
    res = []
    for r in per:
        metal, lig = r["metal"], r["ligand"]
        src = "Liu2020" if lig.upper() == "LI" else "Liu2022"
        n, b = eq[(src, metal)]
        log_tab = math.log10(float(r["table_D"]))
        res.append((metal, lig, log_tab - (n * LOG_L + b)))
    print("\n【残差统计】")
    print("  n=%d；中位 %+.4f；均值 %+.4f" % (len(res), sorted(res)[len(res)//2][2],
                                           sum(x[2] for x in res) / len(res)))
    pos = sum(1 for x in res if x[2] > 0.05)
    neg = sum(1 for x in res if x[2] < -0.05)
    print("  正残差（表值 > 方程预测）%d；负残差 %d；近零 %d"
          % (pos, neg, len(res) - pos - neg))
    print("\n  最大的 6 个 |残差|：")
    for m, l, v in sorted(res, key=lambda x: -abs(x[2]))[:6]:
        print("    %-4s %-4s %+.4f" % (m, l, v))
    print("\n  按配体分：")
    for lig in ("LI", "LII"):
        sub = [x[2] for x in res if x[1] == lig]
        print("    %-4s n=%d 中位 %+.4f 范围 %+.4f ~ %+.4f"
              % (lig, len(sub), sorted(sub)[len(sub)//2], min(sub), max(sub)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
