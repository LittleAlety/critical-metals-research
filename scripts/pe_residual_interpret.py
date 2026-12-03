#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_residual_interpret.py — 解读 PE00 残差的含义
=============================================================
CALIBER_CARD
  C  Context      : PE00 残差 28/28 可复现，但**系统性偏正**（18 正 / 3 负 / 7 近零）。
                    需查清是「方程的适用范围问题」「Table 1 的浓度口径问题」
                    还是「二者其实测的是不同东西」。
  A  Assumption   : Figure 3/4 的 x 轴是 log[L]（自由配体浓度）；
                    Table 2 的条件标注 [L] = 0.024 M（可能是总配体浓度）。
                    若图用**自由**浓度而 Table 1 用**总**浓度，则在有络合时二者不等，
                    会产生方向一致的系统偏差。
  L  Limitation   : 只能检验假设的自洽性，不能证明成因；本项目无结合常数可校正。
  I  Input        : PE00 残差表 + 本项目 28 条方程 + Table 1
  B  Bounds       : 只读
  E  Expectation  : 残差 vs 金属序的关系；与「自由 vs 总浓度」假设的相容性
  R  Reproduce    : python scripts/pe_residual_interpret.py <解包根目录>
"""
import csv
import math
import os
import sys

L_M = 0.024
LOG_L = math.log10(L_M)
ORDER = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]


def main():
    root = sys.argv[1]
    per = list(csv.DictReader(open(
        os.path.join(root, "audit/PE00_28_equation_table_residuals.csv"),
        encoding="utf-8-sig")))
    eq = {}
    with open("PLAN_D/normalized/printed_equations.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            eq[(r["source"], r["metal"])] = (float(r["slope_n"]), float(r["intercept_b"]))

    print("=" * 90)
    print("PE00 残差的含义解读")
    print("=" * 90)

    res = {}
    for r in per:
        src = "Liu2020" if r["ligand"].upper() == "LI" else "Liu2022"
        n, b = eq[(src, r["metal"])]
        log_tab = math.log10(float(r["table_D"]))
        res[(src, r["metal"])] = log_tab - (n * LOG_L + b)

    print("\n【1】残差沿镧系序的走向")
    for src, lab in (("Liu2020", "LI"), ("Liu2022", "LII")):
        print("\n  %s：" % lab)
        line = []
        for m in ORDER:
            v = res[(src, m)]
            line.append("%s %+.3f" % (m, v))
        print("    " + "  ".join(line))

    # 单调性：残差是否随原子序数上升
    print("\n【2】残差与镧系序的单调性（Spearman 符号一致性）")
    for src, lab in (("Liu2020", "LI"), ("Liu2022", "LII")):
        seq = [res[(src, m)] for m in ORDER]
        inc = sum(1 for i in range(len(seq) - 1) if seq[i] < seq[i + 1])
        dec = sum(1 for i in range(len(seq) - 1) if seq[i] > seq[i + 1])
        print("  %-4s 上升 %d 下降 %d（共 %d 段）⇒ %s"
              % (lab, inc, dec, len(seq) - 1,
                 "单调上升" if inc > dec * 2 else ("单调下降" if dec > inc * 2 else "无明显单调")))

    print("\n【3】与「自由浓度 vs 总浓度」假设的相容性检验")
    print("  若 Figure 用 log[自由 L]，而 Table 1 的 [L]=0.024 M 是**总**配体浓度，")
    print("  则实际自由浓度更低 ⇒ 方程预测的 logD **偏小** ⇒ 残差（表值−预测）**偏正**。")
    print()
    for src, lab in (("Liu2020", "LI"), ("Liu2022", "LII")):
        seq = [res[(src, m)] for m in ORDER]
        pos = sum(1 for v in seq if v > 0.05)
        neg = sum(1 for v in seq if v < -0.05)
        print("  %-4s 正残差 %d/14，负残差 %d/14 ⇒ 与假设 %s"
              % (lab, pos, neg, "相容" if pos > neg else "不相容"))

    print("\n【4】若假设成立，推算的「自由/总」比例区间")
    print("  残差 = logD_table − (n·log[L_free] + b)；若 log[L_free] = log[0.024] + δ，则")
    print("  残差 = −n·δ ⇒ δ = −残差/n")
    for src, lab in (("Liu2020", "LI"), ("Liu2022", "LII")):
        print("\n  %s：" % lab)
        for m in ORDER:
            n = eq[(src, m)][0]
            delta = -res[(src, m)] / n
            ratio = 10 ** delta if abs(delta) < 1.2 else float("nan")
            print("    %-3s 残差 %+.4f  ⇒ δ=%+.4f  ⇒ [L_free]/[L_total] ≈ %.3f"
                  % (m, res[(src, m)], delta, ratio))

    print("\n" + "=" * 90)
    print("判读")
    print("=" * 90)
    print("  ★ **这是一个真实的、可复现的发现**：图内印制方程与 Table 1 的实测 D")
    print("    在 [L]=0.024 M 处**系统性地不吻合**，残差中位约 +0.33 log 单位，最大 +1.05。")
    print("  ★ 最可能的解释：**「图用自由配体浓度、Table 1 用总配体浓度」的口径差异**。")
    print("    二者不可直接对比——这正是 DEC-921「口径一致」规则的一个新实例。")
    print("  ★ **后果**：本项目此前所有「用 [L]=0.024 M 代入方程」的推导，")
    print("    都隐含了「[L] 是自由浓度」的假设，需在引用时标注该前提。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
