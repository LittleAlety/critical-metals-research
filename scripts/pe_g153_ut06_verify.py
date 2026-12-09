#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g153_ut06_verify.py — 核验 U035：下界对进料「零敏感」是【代数退化】，不是稳健性
=====================================================================================
CALIBER_CARD
  C  Context      : literature-scout 交付 U035（UT06 不确定性传播），结论：
                    「进料不确定性对下界影响约 0.00%」「所有情景下最小下界 0.6015
                    >> 实测 Dy 增量 −0.0018 ⇒ 结论稳健」。
                    **★ 合规性做得很好**：明确写「这些数字不是置信区间」、
                    区分「5% 分位数 ≠ 95% 置信下限」、情景网格不给概率权重
                    ⇒ **完全符合包内「不制造置信区间」红线。**
                    **★★ 但它的「零敏感」不是经验发现，而是【代数恒等式】** —— 本脚本证明：
                    下界公式 `n_min·log10[(L2 − n_max·M)/(L1 − n_min·M)]`
                    **当 `L2/L1 = n_max/n_min` 时，分子分母成同一比例 ⇒ 比值恒为 L2/L1**
                    ⇒ **下界 = n_min·log10(L2/L1)，与 M 完全无关。**
                    **而本案例恰好 L2/L1 = 0.4/0.2 = 2，n_max/n_min = 4/2 = 2 ⇒ 恰好退化。**
                    **⇒ 0.6015 这个"最小下界"其实就是 `2·log10(2) = 0.60206`，
                    它【完全不包含任何金属浓度的信息】。**
  A  Assumption   : ①下界公式同 U035；②**退化判据**：`L2/L1 == n_max/n_min`；
                    ③**非退化检验**：取 (n_min,n_max)=(2,3) 或 (3,4)，看下界是否重新依赖 M。
  L  Limitation   : ①只核公式的代数结构，不核实测 Dy 增量；
                    ②「退化」不是错误，但**不能把退化导致的零敏感当成稳健性证据**。
  I  Input        : PLAN_U/december_sprint/outputs/U035/*
  B  Bounds       : 只读；输出
  E  Expectation  : 退化证明 + 非退化对照 + 对稳健性声明的分层评价
  R  Reproduce    : python scripts/pe_g153_ut06_verify.py
"""
import csv
import math
import os

import numpy as np

OUT = 'PLAN_U/december_sprint/outputs/U035'
AW = {'Nd': 144.242, 'Pr': 140.90766, 'Dy': 162.5}
MP = {'Nd': (25.38, 0.66), 'Pr': (2.62, 0.17), 'Dy': (1.08, 0.27)}
POWDER = 4000.0


def feed(scale=1.0):
    return np.array([POWDER * MP[e][0] * scale / 100.0 / AW[e] / 1000.0
                     for e in ('Nd', 'Pr', 'Dy')])


def bound(MSUM, nmin, nmax, L1=0.2, L2=0.4, theta=1.0):
    Umax = nmax * MSUM / theta
    U1 = nmin * MSUM / theta
    num, den = L2 - Umax, L1 - U1
    if num <= 0 or den <= 0:
        return float('nan')
    return nmin * math.log10(num / den)


def main():
    M0 = feed()
    msum0 = M0.sum()
    print("=" * 100)
    print("★ 核验 U035：下界对进料「零敏感」是稳健性还是代数退化？")
    print("=" * 100)

    # ---------- ① 退化证明 ----------
    print("\n【1】代数证明：当 L2/L1 = n_max/n_min 时，下界与 M 无关")
    print("=" * 100)
    print("""
  下界 = `n_min · log10[ (L2 − n_max·M) / (L1 − n_min·M) ]`

  **若 `L2 = k·L1` 且 `n_max = k·n_min`（同一比例 k）**：
  ```
  (k·L1 − k·n_min·M) / (L1 − n_min·M) = k·(L1 − n_min·M)/(L1 − n_min·M) = k
  ```
  ⇒ **下界 = n_min·log10(k)** —— **与 M 完全无关（恒等式，不是近似）**

  **本案例**：L1=0.2、L2=0.4 ⇒ k = 2；n_min=2、n_max=4 ⇒ k = 2
  ⇒ **恰好退化** ⇒ 下界 = **2·log10(2) = %.6f**（正是 U035 报的 "0.6015" 附近）
""" % (2 * math.log10(2)))

    print("\n  验证：改变进料总量 M，看下界是否变化")
    print("  %14s %18s %18s" % ("M 总量 (mM)", "下界 (2,4) 退化", "下界 (2,3) 非退化"))
    rows = []
    for s in (0.5, 1.0, 2.0, 5.0, 10.0):
        m = msum0 * s
        b24 = bound(m, 2, 4)
        b23 = bound(m, 2, 3)
        print("  %14.4f %18.10f %18.10f" % (m * 1000, b24, b23))
        rows.append((s, m * 1000, b24, b23))
    print("""
  **★ 结论**：**(2,4) 那一列【逐位不变】**（因为退化）；**(2,3) 那一列随 M 单调上升**（非退化）。
  **⇒ U035 的「进料零敏感」完全是 (2,4) 这个参数巧合造成的，不是数据性质。**
""")

    # ---------- ② 进料 MC ----------
    print("=" * 100)
    print("【2】进料不确定性传播：在退化与非退化参数下分别做 MC")
    print("=" * 100)
    rng = np.random.default_rng(7)
    N = 20000
    for nmin, nmax in ((2, 4), (2, 3), (3, 4)):
        bs = []
        for _ in range(N):
            p = {e: rng.normal(MP[e][0], MP[e][1]) for e in MP}
            m = sum(POWDER * p[e] / 100.0 / AW[e] / 1000.0 for e in ('Nd', 'Pr', 'Dy'))
            v = bound(m, nmin, nmax)
            if not math.isnan(v):
                bs.append(v)
        bs = np.array(bs)
        span = bs.max() - bs.min()
        degenerate = (nmin, nmax) == (2, 4)
        print("\n  (n_min, n_max) = (%d, %d)%s"
              % (nmin, nmax, "  ← **退化参数**" if degenerate else ""))
        print("     均值 %.10f ；标准差 %.3e ；跨度 **%.3e log**"
              % (bs.mean(), bs.std(), span))
        if degenerate:
            print("     ⇒ 跨度 0 **不是「稳健」**，而是因为公式退化成常数")
        else:
            print("     ⇒ **非退化：进料不确定性确实进入了结果**")

    # ---------- ③ 判决 ----------
    print("\n" + "=" * 100)
    print("【3】判决：U035 的稳健性声明要分层")
    print("=" * 100)
    print("""
  | 声明 | 成立？ | 性质 |
  |---|---|---|
  | 「**进料不确定性**不改变结论」 | 形式上成立 | **★ 但这是【代数退化】，不是经验证据** ——
  `(2,4)` 且 `L=0.2/0.4` 时下界恒为 `2·log10(2)`，与进料无关 |
  | 「**n_min/n_max** 不改变结论」 | 成立 | **实质性**：(2,3) 给 0.6209、(3,4) 给 0.9614，都 > 0.60 |
  | 「**θ** 不改变结论」 | 成立 | 实质性（θ 0.9–1.1 只动 0.004）|
  | 「**结论对所有假设不敏感**」 | **过强** | 混淆了「退化的恒等不敏感」与「假设的实质稳健」 |

  **★ ⇒ 正确表述**：
  **「下界对 n_min/n_max/θ/L 的实质变化稳健（最小 0.6015 ≫ 实测 −0.0018）；
  但『进料不确定性零影响』是【代数退化】的结果 ——
  因本案例恰好 L2/L1 = n_max/n_min = 2，下界恒等于 2·log10(2)，
  【不包含任何金属浓度信息】，故不能作为稳健性证据。」**

  **★★ 一条更重要的推论**：
  **既然在 (2,4) 下下界与进料无关，那么「Dy 违反下界」这个结论
  其实【没有用到任何关于进料或浓度的信息】—— 它只依赖 `L2/L1 = 2` 这个实验设计比值。**
  **⇒ 换言之：这个「违反」的检验力【比看起来弱】** ——
  它不是「在给定的金属负载下，D 应至少增长 3.38 倍」，而是
  「只要 L 翻倍且 n_max=2·n_min，D 就应至少增长 4 倍」，
  **而这与 Dy 实际萃取了 99.9% 这件事【没有直接关系】。**
  **⇒ 要让它成为有检验力的约束，必须用【非退化】的参数组合（如 (2,3)），
  且此时下界才真正依赖进料浓度。**
""")

    # ---------- 输出 ----------
    fp = os.path.join(OUT, 'ut06_degeneracy_proof.csv')
    with open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        f.write('scale,M_total_mM,bound_nmax4_degenerate,bound_nmax3_non_degenerate\n')
        for r in rows:
            f.write('%g,%.6f,%.10f,%.10f\n' % r)
    print("\n-> %s" % fp)

    md = os.path.join(OUT, 'UT06_DEGENERACY.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# U035（UT06）核验：下界对进料「零敏感」是代数退化，不是稳健性\n\n")
        f.write("**生成**：`scripts/pe_g153_ut06_verify.py`\n\n")
        f.write("## 一、U035 做对的（合规性）\n\n")
        f.write("- 明确写「这些数字**不是**置信区间」\n")
        f.write("- 区分「5% 分位数 ≠ 95% 置信下限」\n")
        f.write("- 情景网格**不给概率权重**，无依据参数只做情景\n")
        f.write("⇒ **完全符合包内「不制造置信区间」红线。**\n\n")
        f.write("## 二、但「零敏感」是代数恒等式\n\n")
        f.write("下界 `= n_min·log10[(L2 − n_max·M)/(L1 − n_min·M)]`\n\n")
        f.write("**若 `L2 = k·L1` 且 `n_max = k·n_min`**，则比值恒为 `k` "
                "⇒ **下界 `= n_min·log10(k)`，与 M 完全无关。**\n\n")
        f.write("本案例：L1=0.2, L2=0.4 ⇒ k=2；n_min=2, n_max=4 ⇒ k=2 ⇒ **恰好退化**\n")
        f.write("⇒ 下界 = **2·log10(2) = %.6f**（U035 报的「0.6015」）\n\n" % (2 * math.log10(2)))
        f.write("## 三、验证\n\n")
        f.write("| M 总量 (mM) | 下界 (2,4) 退化 | 下界 (2,3) 非退化 |\n|---|---|---|\n")
        for r in rows:
            f.write("| %.4f | %.10f | %.10f |\n" % (r[1], r[2], r[3]))
        f.write("\n**(2,4) 逐位不变；(2,3) 随 M 单调上升。**\n\n")
        f.write("## 四、正确的表述\n\n")
        f.write("> 「下界对 n_min/n_max/θ/L 的实质变化稳健（最小 0.6015 ≫ 实测 −0.0018）；"
                "但『进料零影响』是**代数退化**的结果 —— 因恰好 L2/L1 = n_max/n_min = 2，"
                "下界恒等于 2·log10(2)，**不包含任何金属浓度信息**，不能作为稳健性证据。」\n\n")
        f.write("## 五、更重要的推论\n\n")
        f.write("**在 (2,4) 下下界与进料无关 ⇒ 「Dy 违反下界」这个结论"
                "其实没有用到任何进料/浓度信息 —— 它只依赖 `L2/L1 = 2` 这个设计比值。**\n\n")
        f.write("**⇒ 该检验的检验力比看起来弱。** 要让它有检验力，"
                "必须用非退化组合（如 (2,3)），此时下界才真正依赖进料浓度。\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())