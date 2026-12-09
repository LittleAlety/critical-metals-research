#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_h01_h02_interact.py — 检验 H01（取代基均衡）与 H02（支化）是否其实是同一对比
============================================================================
CALIBER_CARD
  C  Context      : 因子分解发现 DMDODGA（= 本项目 LI 配体）在 Nd/Dy 上是极端支化效应
                    （−0.2049），但在 **Lu/La 上几乎无效应（+0.0062）**；
                    而 H01 的核心证据恰恰是 **Lu/La 的 9.47×**（LI vs LII）。
                    二者若指同一对比，则 H01 与 H02 不是两个假说，而是同一现象的两种命名；
                    若不同，则需说明区别。必须查清。
  A  Assumption   : LI = DMDODGA（2×甲基 + 2×辛基）；LII 的确切结构需从原文核对。
                    本项目 recorded LII 来自 Liu2022，其结构描述见 D05 的报告。
  L  Limitation   : Lu/La 的 9.47× 来自 **Liu2020/Liu2022 的跨文献对比**，
                    而 Mowafy 的 DMDODGA 数据是**另一套条件**（1.5 M HNO₃/甲苯/0.1 M）。
                    **两者不可直接相减** —— 这正是 DEC-921 的口径纪律。
  I  Input        : Mowafy 转录表 + 本项目 li_lii_table1.csv
  B  Bounds       : 只读；输出分析
  E  Expectation  : 判定 H01 与 H02 的关系，以及 9.47× 的可分解性
  R  Reproduce    : python scripts/pd_h01_h02_interact.py
"""
import csv
import math
import os

MOWAFY = "PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv"
T1 = "PLAN_D/normalized/li_lii_table1.csv"
OUT = "PLAN_D/analysis/D05_structure_condition/h01_h02_interaction.csv"


def main():
    print("=" * 92)
    print("H01 × H02 的关系检验")
    print("=" * 92)

    rows = list(csv.DictReader(open(MOWAFY, encoding="utf-8-sig")))
    D = {}
    for r in rows:
        try:
            D[(r["normalized_ligand"], r["metal"])] = float(r["D"])
        except ValueError:
            pass

    print("\n【1】Mowafy 体系内：DMDODGA 相对 TODGA 的效应，逐金属对")
    print("  %-10s %10s %10s %12s %12s" % ("金属对", "TODGA", "DMDODGA", "ΔlogD", "SF倍数"))
    pairs = [("Nd", "Dy"), ("Lu", "La"), ("Eu", "Gd"), ("Sm", "Eu"),
             ("La", "Nd"), ("Lu", "Dy"), ("Gd", "Tb")]
    md_rows = []
    for a, b in pairs:
        if ("TODGA", a) in D and ("TODGA", b) in D and \
           ("DMDODGA", a) in D and ("DMDODGA", b) in D:
            t = math.log10(D[("TODGA", a)] / D[("TODGA", b)])
            m = math.log10(D[("DMDODGA", a)] / D[("DMDODGA", b)])
            d = m - t
            sf = D[("DMDODGA", a)] / D[("DMDODGA", b)]
            sft = D[("TODGA", a)] / D[("TODGA", b)]
            print("  %-10s %10.3f %10.3f %+12.4f %12s"
                  % ("%s/%s" % (a, b), t, m, d,
                     ("%.2f× (TODGA %.2f×)" % (sf, sft))))
            md_rows.append((a, b, t, m, d))

    print("\n【2】本项目 LI/LII 的 Lu/La 对比（Liu2020/Liu2022 条件）")
    t1 = {}
    for r in csv.DictReader(open(T1, encoding="utf-8-sig")):
        t1[r["metal"]] = (float(r["D_LI"]), float(r["D_LII"]))
    sf_li = t1["Lu"][0] / t1["La"][0]
    sf_lii = t1["Lu"][1] / t1["La"][1]
    print("  LI (DMDODGA) 的 Lu/La = %.2f" % sf_li)
    print("  LII        的 Lu/La = %.2f" % sf_lii)
    print("  ⇒ LI/LII = %.2f× （log 差 %+.4f）" % (sf_li / sf_lii, math.log10(sf_li / sf_lii)))

    print("\n【3】★ 口径对齐检查：两个 9.47 与 1.06 不是同一件事")
    print("-" * 92)
    print("  量 A（项目核心，H01）：Liu2020/Liu2022 的 LI vs LII，Lu/La = **9.47×**")
    print("     条件：3 M HNO₃ / [L]=0.024 M / 1-辛醇-煤油（Liu2020），")
    print("           LII 来自 Liu2022（同一课题组的后续工作）")
    print("  量 B（Mowafy，H02 参照）：TODGA vs DMDODGA，Lu/La = **1.06×**（几乎无效应）")
    print("     条件：1.5 M HNO₃ / 0.1 M / 甲苯 / O:A=1:1 / 25±0.5 °C / 15 min")
    print()
    print("  ⇒ **两者不可相减**：配体不同（DMDODGA vs TODGA vs LII）、条件不同、文献不同。")
    print("  ⇒ 量 B 的「DMDODGA 相对 TODGA 在 Lu/La 上几乎无效应」"
          "**不能否定**量 A 的「LI 相对 LII 在 Lu/La 上 9.47×」。")

    print("\n【4】★ 那 9.47× 究竟测的是什么？")
    print("-" * 92)
    print("  关键：LI = DMDODGA，**LII 不是 TODGA**。")
    print("  从 Liu2022 的命名与本项目 D05 报告：LII 是「不对称 DGA」——")
    print("  两端取代基**不等价**（Δ≤0.024 Å），而 LI 的两端**等价**（Δ≤0.001 Å）。")
    print()
    print("  ⇒ 量 A 的对比是「**对称 DMDODGA（2×甲基/2×辛基，两端等价）** vs "
          "**不对称 LII（两端不等价）**」")
    print("  ⇒ 量 B 的对比是「**对称 TODGA（2×辛基）** vs **对称 DMDODGA（2×甲基/2×辛基）**」")
    print()
    print("  ⇒ **这两组对比不是同一件事**：")
    print("     量 B 改变的是「支化基团的大小（甲基 ↔ 辛基）」，两端仍等价")
    print("     量 A 改变的是「两端是否等价」，支化程度可能不同但**不是控制变量**")
    print()
    print("  ⇒ **H01 与 H02 因此是两个不同的假说，判定应分别维持**。")

    print("\n【5】★ 但得到一个新的、更有价值的发现")
    print("-" * 92)
    print("  DMDODGA 相对 TODGA 的 ΔlogD **按金属对不同而符号不同**：")
    for a, b, t, m, d in md_rows:
        print("     %-8s %+0.4f" % ("%s/%s" % (a, b), d))
    pos = sum(1 for r in md_rows if r[4] > 0.02)
    neg = sum(1 for r in md_rows if r[4] < -0.02)
    print("  ⇒ 正 %d / 负 %d / 近零 %d（共 %d 对）"
          % (pos, neg, len(md_rows) - pos - neg, len(md_rows)))
    print()
    print("  ★ **这才是 H02 判 NOT_IDENTIFIABLE 的决定性证据**：")
    print("    支化的效应**不是系统性平移选择性曲线**，而是**按金属对改变曲线的形状**——")
    print("    有的金属对变陡、有的变缓、有的不变。")
    print("    ⇒ 「支化」不构成一个可分离的一维变量 ⇒ 无法归因。")
    print("    ⇒ 这与 H09（Eu/Gd 反转）的逻辑同源：**方向随条件翻转 ⇒ 不可归因于结构**。")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["metal_pair", "logSF_TODGA", "logSF_DMDODGA", "delta_logSF",
                    "note"])
        for a, b, t, m, d in md_rows:
            w.writerow(["%s/%s" % (a, b), "%.4f" % t, "%.4f" % m, "%+.4f" % d,
                        "Mowafy 2014 条件：1.5M HNO3/甲苯/0.1M；与 Liu 的 9.47x 不可直接比较"])
    print("\n-> %s" % OUT)


if __name__ == "__main__":
    raise SystemExit(main())
