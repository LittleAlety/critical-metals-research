#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g02_chain_crosscheck.py — 把 Swami 2020 的「链长→聚集尺寸」与本项目 H02 数据对照
============================================================================
CALIBER_CARD
  C  Context      : 本项目 H02 的核心实测是：正构系列（TBDGA C4 → THDGA C6 → TODGA C8 →
                    TDDGA C12，支化恒 0）下 Nd/Dy 严格单调 0.510 → 0.295（1.73×）。
                    Swami 2020 给出另一条独立链：稀释剂链长 → 聚集尺寸（4.5 → 13 nm，2.9×）。
                    两者都涉及「链长」，但一个是配体链长、一个是稀释剂链长，
                    **必须严格区分口径**（DEC-921）后才能对照。
  A  Assumption   : 比较的不是同一变量，而是「两个独立链长维度是否可能指向同一机制」：
                    若配体链长与稀释剂链长都通过「聚集尺寸」影响选择性，
                    则本项目的 H02 结果与 Swami 的结果在机制层相通。
  L  Limitation   : 配体链长 ≠ 稀释剂链长；Swami 用 TODGA，本项目用 DMDODGA/不对称 DGA；
                    Swami 测的是聚集尺寸，本项目测的是 SF。二者**不可直接数值比较**，
                    只能做「机制是否相容」的定性判断。
  I  Input        : swami2020_chainlength_aggregation.csv + 本项目 PC04 数据
  B  Bounds       : 只读；输出对照分析
  E  Expectation  : 口径对齐检查 + 机制相容性判断
  R  Reproduce    : python scripts/pe_g02_chain_crosscheck.py
"""
import csv
import os

SWAMI = "PLAN_E/g02_papers/swami2020_chainlength_aggregation.csv"

# 本项目 H02/PC04 数据（来自 PLAN_C/analysis/PC04）
# 正构系列（支化恒 0）：配体 C 数 → Nd/Dy 分离因子
PROJECT_CHAIN = [
    # (ligand, carbon_no, SF_Nd_Dy)
    ("TBDGA", 4, 0.510),
    ("THDGA", 6, 0.411),
    ("TODGA", 8, 0.361),
    ("TDDGA", 12, 0.295),
]


def main():
    print("=" * 88)
    print("链长维度对照：Swami 2020（稀释剂链长）vs 本项目（配体链长）")
    print("=" * 88)

    if not os.path.exists(SWAMI):
        print("缺少 %s" % SWAMI)
        return 1
    sw = list(csv.DictReader(open(SWAMI, encoding="utf-8-sig")))

    print("\n【1】★ 口径检查：这是两个不同的变量")
    print("  Swami 2020：稀释剂（n-烷烃）链长 → 聚集尺寸（SAXS 峰位）")
    print("  本项目 H02：**配体**（DGA）链长 → Nd/Dy 分离因子（分配比之比）")
    print("  ⇒ **变量不同、响应量不同、体系不同** ⇒ 数值不可直接比较（DEC-921）")

    print("\n【2】各自的定量关系")
    print("\n  Swami 2020（稀释剂链长 → 聚集尺寸）:")
    prev = None
    for r in sw:
        c = int(r["carbon_no"]); nm = float(r["saxs_peak_nm"])
        d = "" if prev is None else "  ΔC=%+d → Δ峰位 %+.1f nm" % (c - prev[0], nm - prev[1])
        print("    %-16s C%-3d 峰位 %5.1f nm%s" % (r["diluent"], c, nm, d))
        prev = (c, nm)
    r_sw = float(sw[-1]["saxs_peak_nm"]) / float(sw[0]["saxs_peak_nm"])
    print("    ⇒ C8→C16 聚集尺寸比 **%.2f**（单调增大）" % r_sw)

    print("\n  本项目（配体链长 → Nd/Dy SF）:")
    prev = None
    for lig, c, sf in PROJECT_CHAIN:
        d = "" if prev is None else "  ΔC=%+d → ΔSF %+.3f" % (c - prev[0], sf - prev[1])
        print("    %-8s C%-3d SF(Nd/Dy) %.3f%s" % (lig, c, sf, d))
        prev = (c, sf)
    r_pr = PROJECT_CHAIN[0][2] / PROJECT_CHAIN[-1][2]
    print("    ⇒ C4→C12 SF 比 **%.2f**（严格单调下降）" % r_pr)

    print("\n【3】机制相容性判断")
    print("-" * 88)
    print("  相容之处：")
    print("    · 两条链都显示**链长是强变量**，且方向相反但**同源**：")
    print("      - 稀释剂链长↑ ⇒ 聚集体变大 ⇒ 萃取界面/反胶束结构改变")
    print("      - 配体链长↑ ⇒ 分配比下降（SF↓）")
    print("    · 二者可由**同一机制**解释：链长改变聚集/界面结构，进而改变选择性")
    print("  不相容/需注意之处：")
    print("    · Swami 测的是 TODGA（对称）+ 锕系；本项目是 DMDODGA/不对称 DGA + 镧系")
    print("    · Swami 的「非单调」未被测（只测了单调增大），"
          "故 **H12『聚集非单调』仍无直接证据**")
    print("    · 聚集尺寸与 SF 之间**没有定量映射关系**，不能反推")

    print("\n【4】对判定的影响")
    print("-" * 88)
    print("  H02（支化/链长，NOT_IDENTIFIABLE）：**维持不变**")
    print("      本文献提供的是机制解释，不是本项目数据的直接检验。")
    print("      本项目 H02 之所以 NOT_IDENTIFIABLE，是因为「支化」与「链长」无法分离")
    print("      （C4 支化掉 43%、C8 只掉 9%），这需要**更多链长的数据点**，")
    print("      不是机制文献能解决的。")
    print()
    print("  H12（聚集非单调，NOT_IDENTIFIABLE）：**维持不变，但获得方法学参照**")
    print("      ⇒ 若要推进 H12，应走「SAXS 测聚集尺寸 + 同一体系测 SF」的路线，")
    print("      而非再从已有图里读点。")
    print()
    print("  H14（三相，PENDING）：**获得判据但无数值**")
    print("      ⇒ 「短链 DGA + 长链烷烃 ⇒ 更早三相」是可用的定性判据；")
    print("      本项目 H14 缺的仍是「本文来源的三相数据」，本文献不提供。")
    print()
    print("  H17（溶解度，NOT_IDENTIFIABLE）：**获得可量化指标定义（LOC/CAC）**")
    print("      ⇒ 今后若要检验 H17，应报告 LOC/CAC 而非笼统的「溶解度」。")

    print("\n" + "=" * 88)
    print("结论：两条链长维度在机制层相容，但**没有一条能改变本项目现有判定**。")
    print("      本文献的价值是**给出方法学路线**（SAXS + LOC/CAC），不是提供判定证据。")
    print("=" * 88)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
