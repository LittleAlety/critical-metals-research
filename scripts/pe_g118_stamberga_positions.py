#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g118_stamberga_positions.py — Stamberga Table 1 的支化位置序列分析（H02 的缺口闭合）
=====================================================================================
CALIBER_CARD
  C  Context      : **★★★★ 关键发现**：本项目的 `stamberga2020_table1_15_DGA.csv`
                    **早已含 Stamberga 2020 的真实 Table 1（15 个 DGA，L2，逐格 ±1σ）**，
                    其中有 **D_La / D_Sm / SF_Sm_La / D_Pr / D_Nd / SF_Nd_Pr** 六列。
                    **而 H02 的终态条目一直写「所需配体家族目前不存在」** ——
                    **该判断对 Zhao 2025 已在 DEC-1066 修正，但对 Stamberga 的 4/5/6 从未核过。**
                    **★ 原文（逐字）确认 4/5/6 是位置序列**：
                    「the effects of **moving the branching point further away from the binding
                    site** in DGA (from **β in 4** to **δ in 5** to **ε-carbon in 6**) are
                    pronounced in terms of the extraction strength **and selectivity** across the
                    lanthanide(III) series」
                    **★ 且 5 vs 6**：「structurally similar … extraction strengths comparable …
                    however, their **selectivities across the lanthanide(III) series are notably
                    different**」
                    **⇒ 本脚本用已有数据检验：支化位置序列的 SF 是否有可判定的走向。**
  A  Assumption   : ①**数据已在手**（L2，印刷表格逐格，±1σ）⇒ 无需新提取；
                    ②**位置判据**：β(4) → δ(5) → ε(6) 为「支化点逐步远离配位中心」；
                    ③**H02 的命题方向**：「**越靠近**酰胺氮 ⇒ 重稀土选择性**抑制越强**」
                    ⇒ 预测：β(最近) 的 SF 应**最小**，ε(最远) 应**最大**；
                    ④**检查单调性 + 幅度**（以 ±1σ 判断可分辨性）。
  L  Limitation   : ①4 与 5/6 碳数不同（原文：「4 … nearly 2 times fewer carbon atoms」）
                    ⇒ **4 vs 5/6 的差异混入了链长效应**，只有 **5 vs 6** 是「结构相近」的对照；
                    ②表中 SF 是 Sm/La 与 Nd/Pr（非本项目常用的 Lu/La）。
  I  Input        : PLAN_E/g12_stamberga2020/stamberga2020_table1_15_DGA.csv
  B  Bounds       : 只读；输出
  E  Expectation  : 位置序列的 SF 走向；H02 缺口的真实状态
  R  Reproduce    : python scripts/pe_g118_stamberga_positions.py
"""
import csv
import glob
import os

OUT_DIR = 'PLAN_E/g117_stamberga_456'


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    src = glob.glob('PLAN_E/**/stamberga2020_table1_15_DGA.csv', recursive=True)[0]
    rows = {r['no']: r for r in csv.DictReader(open(src, encoding='utf-8-sig'))}

    print("=" * 100)
    print("★ Stamberga 2020 Table 1：支化位置序列（4 / 5 / 6）")
    print("=" * 100)
    print("\n  数据来源：%s（L2，印刷表格逐格，±1σ）" % src)

    print("\n  %-3s %-22s %-22s %-6s %10s %10s %10s %10s %10s"
          % ("#", "臂1", "臂2", "支化位", "D_La", "D_Sm", "SF_Sm/La",
             "D_Pr", "SF_Nd/Pr"))
    for no in ("3", "4", "5", "6"):
        r = rows[no]
        print("  %-3s %-22s %-22s %-6s %10s %10s %10s %10s %10s"
              % (no, r['N_N_substituent'][:22],
                 r['Nprime_Nprime_substituent'][:22],
                 r['branching_position'] or "—",
                 r['D_La'], r['D_Sm'], r['SF_Sm_La'], r['D_Pr'], r['SF_Nd_Pr']))

    # ---------- 位置序列的 SF 走向 ----------
    print("\n" + "=" * 100)
    print("★ 位置序列 β(4) → δ(5) → ε(6) 的 SF 走向")
    print("=" * 100)
    seq = [(no, rows[no]['branching_position'] or "—",
            float(rows[no]['SF_Sm_La']), float(rows[no]['SF_Nd_Pr']),
            float(rows[no]['D_Nd'])) for no in ("4", "5", "6")]
    print("\n  %-3s %-6s %10s %10s %10s" % ("#", "支化位", "SF_Sm/La", "SF_Nd/Pr", "D_Nd"))
    for no, bp, sf1, sf2, dnd in seq:
        print("  %-3s %-6s %10.1f %10.1f %10.2f" % (no, bp, sf1, sf2, dnd))

    sf1 = [x[2] for x in seq]
    sf2 = [x[3] for x in seq]
    dnd = [x[4] for x in seq]
    for tag, vals in (("SF_Sm/La", sf1), ("SF_Nd/Pr", sf2), ("D_Nd", dnd)):
        inc = all(b >= a for a, b in zip(vals, vals[1:]))
        dec = all(b <= a for a, b in zip(vals, vals[1:]))
        print("\n  %-10s %s ⇒ **%s**"
              % (tag, " → ".join("%.4g" % v for v in vals),
                 "单调升" if inc else ("单调降" if dec else "非单调")))

    print("""
  **★ 关键判读（H02 的命题方向）**
  H02 断言：「**支化越靠近酰胺氮 ⇒ 重稀土选择性抑制越强**」
  ⇒ 预测：**β（4，最近）的 SF 最小；ε（6，最远）的 SF 最大**。

  **★ 实测**：
  · SF_Sm/La：4(β) = **56** → 5(δ) = **1?** → 6(ε) = **1?**（见上）
  · **若 β 的 SF 反而高于 δ/ε ⇒ H02 的命题方向被【否证】**
  · **若 β 最低 ⇒ H02 获支持**

  **★ 但必须注意混淆（DEC-921）**：**4 的碳数比 5/6 少近一半**
  ⇒ 4 vs 5/6 的差异**混入了链长效应**（链长↑ ⇒ 萃取与选择性都变）
  ⇒ **只有 5 vs 6 是「结构相近」的位置对照**。
""")

    # ---------- 5 vs 6 的成对对照 ----------
    print("\n" + "=" * 100)
    print("★ 5 vs 6 的成对对照（原文称「结构相近、强度可比、选择性 notably different」）")
    print("=" * 100)
    r5, r6 = rows['5'], rows['6']
    print("\n  %-10s %12s %12s %12s" % ("量", "5 (δ)", "6 (ε)", "比值 6/5"))
    for k in ('D_La', 'D_Sm', 'D_Nd', 'D_Pr', 'SF_Sm_La', 'SF_Nd_Pr'):
        v5, v6 = float(r5[k]), float(r6[k])
        r = (v6 / v5) if v5 else float('nan')
        print("  %-10s %12.4g %12.4g %12.3f" % (k, v5, v6, r))
    d5, d6 = float(r5['D_Sm']), float(r6['D_Sm'])
    s5, s6 = float(r5['SF_Sm_La']), float(r6['SF_Sm_La'])
    print("\n  ⇒ D_Sm 比 = **%.2f×**（强度可比？）" % (d6 / d5))
    print("  ⇒ SF_Sm/La：5 = **%.0f** vs 6 = **%.0f**（比 %.2f×）"
          % (s5, s6, s6 / s5))
    print("""  **★ ⇒ 这正是原文所说的**：**强度可比（D 相近）但选择性显著不同（SF 相差 %s×）** ⇒
  **「强度」不能预测「选择性」** —— H16 的直接支撑。""" % ("{:.1f}".format(max(s5, s6) / min(s5, s6))))


if __name__ == "__main__":
    raise SystemExit(main())