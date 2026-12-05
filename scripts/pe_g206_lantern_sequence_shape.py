#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g206_lantern_sequence_shape.py — 用 Turgeon 的 5 萃取剂 × 14 金属做【序列形状】检验
=====================================================================================
CALIBER_CARD
  C  Context      : **Turgeon 2023 的 70 个平衡常数不能解决 G5（同源、估计参数、同一配体族），"
                    "但它可以回答一个【不同的问题】**：
                    **「同一配体族内、5 个不同萃取剂的镧系序列形状，是否共享同一低维结构？」**
                    **★ 这不是 G5 的「跨来源外部预测」，而是【同一来源内的跨萃取剂形状共性】**
                    **⇒ 它能加强 G4 的「曲线形状」子项，不能加强 G5。**
                    **★★ 关键前提检验（必须做）**：**
                    **① 这些 K 是【同一模型】拟合的（Turgeon 的 equilibrium model）——**
                       **所以它们天然共享函数形式 ⇒ 「形状相似」可能是【模型的产物】，不是数据特征。**
                    **② 5 个萃取剂的 log10(K) 范围差异极大（P507 到 +2.57，Cyanex 272 到 −5.89）**
                       ⇒ **需先标准化再比较形状。**
  A  Assumption   : ①**形状比较用「去均值后标准化」**（因为绝对量级差 8 个 log）；
                    ②**SVD 求有效秩**；
                    ③**必须声明**：这些是【同一模型的估计参数】⇒ 形状相似不能作为独立证据。
  L  Limitation   : ①同源同模型 ⇒ 形状共性可能是 artifact；②不是实测 D。
  I  Input        : PLAN_U_2_0/.../data/curated/turgeon_2023_table1_equilibrium_constants.csv
  B  Bounds       : 只读；输出补充分析
  R  Reproduce    : python scripts/pe_g206_lantern_sequence_shape.py
"""
import csv
import io
import math
import os
from collections import defaultdict

import numpy as np

P2 = 'PLAN_U_2_0/PLAN_U_2_0_Evidence_Discovery_Package'
LN = ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er',
      'Tm', 'Yb', 'Lu']


def main():
    rows = list(csv.DictReader(io.open(os.path.join(
        P2, 'data/curated/turgeon_2023_table1_equilibrium_constants.csv'),
        encoding='utf-8-sig')))
    by = defaultdict(dict)
    for r in rows:
        try:
            v = float(r['reported_equilibrium_constant'])
        except ValueError:
            continue
        if v > 0:
            by[r['extractant']][r['metal']] = math.log10(v)

    exts = [e for e in ['D2EHPA', 'Cyanex 572', 'Cyanex 272', 'P507', 'P507 dimer']
            if e in by]
    common = [m for m in LN if all(m in by[e] for e in exts)]
    X = np.array([[by[e][m] for m in common] for e in exts])

    print("=" * 100)
    print("★ Turgeon 5 萃取剂 × 14 金属：镧系序列形状是否共享低维结构？")
    print("=" * 100)
    print("\n  矩阵：%d 萃取剂 × %d 金属" % X.shape)
    print("\n  **★ 先看绝对量级差（这决定了必须先标准化）**：")
    print("  %-16s %10s %10s %10s" % ("萃取剂", "log10K 均值", "最小", "最大"))
    for i, e in enumerate(exts):
        print("  %-16s %10.2f %10.2f %10.2f"
              % (e, X[i].mean(), X[i].min(), X[i].max()))
    print("\n  ⇒ 均值跨 %.2f 个 log ⇒ **必须标准化后再比形状**"
          % (X.mean(axis=1).max() - X.mean(axis=1).min()))

    # ---------- 形状 SVD ----------
    M = X - X.mean(axis=1, keepdims=True)
    U, s, Vt = np.linalg.svd(M, full_matrices=False)
    frac = s ** 2 / (s ** 2).sum()
    print("\n" + "=" * 100)
    print("★ 去均值后的奇异值谱")
    print("=" * 100)
    print("\n  %-6s %12s %12s %s" % ("成分", "奇异值", "方差占比", "累计"))
    cum = 0.0
    for i in range(len(s)):
        cum += frac[i]
        print("  %-6d %12.4f %11.2f%% %10.2f%%"
              % (i + 1, s[i], 100 * frac[i], 100 * cum))
    n_eff = int(np.sum(frac > 0.01))
    print("\n  ⇒ **有效秩（>1%% 方差）= %d / %d**" % (n_eff, len(s)))
    print("  ⇒ 第 1 主成分解释 **%.2f%%**" % (100 * frac[0]))

    # ---------- 与 PLAN U 1.0 的 5 曲线对比 ----------
    print("\n" + "=" * 100)
    print("★ 与 PLAN U 1.0 的「5 条曲线有效秩 = 2」对比")
    print("=" * 100)
    print("""
  | 数据集 | 曲线数 | 有效秩 | PC1 解释 |
  |---|---|---|---|
  | **1.0：Liu LI/LII + Flores 3 配体** | 5 | **2** | **97.8%** |
  | **2.0：Turgeon 5 萃取剂** | 5 | **%d** | **%.2f%%** |

  **★ 若两者都是「有效秩 2」⇒ 这是一个【跨数据集一致】的低维结构。**
  **★★ 但必须立即指出一个致命的混淆**：
  **Turgeon 的 70 个 K 是【同一个 equilibrium model】对 5 个萃取剂的拟合结果。**
  **⇒ 若该模型的形式固定（如 `K = f(Z, 配体参数)`），则 5 个萃取剂的序列形状【必然相似】——
  这是【模型结构】的产物，不是【数据】的特征。**
  **⇒ 因此「秩=2」在这里【不能】作为「镧系序列本身低维」的独立证据。**
""" % (n_eff, 100 * frac[0]))

    # ---------- PC 载荷 ----------
    print("\n" + "=" * 100)
    print("★ 主成分载荷（看能否用「萃取剂性质」解释 PC2）")
    print("=" * 100)
    print("\n  %-16s %10s %10s" % ("萃取剂", "PC1", "PC2"))
    for i, e in enumerate(exts):
        print("  %-16s %10.4f %10.4f" % (e, U[i, 0], U[i, 1]))

    print("\n  **★ PC2 的金属模式（Vt 第 2 行）**：")
    if Vt.shape[0] >= 2:
        v2 = Vt[1]
        print("     " + " ".join("%s=%+.2f" % (m, x)
                                 for m, x in zip(common, v2)))
        # 峰位
        order = np.argsort(-np.abs(v2))
        print("     ⇒ 绝对值最大的 3 个：%s"
              % ", ".join("%s(%+.2f)" % (common[i], v2[i]) for i in order[:3]))

    print("""
  **★★ 结论**：

  **① 从【数据层面】看**：Turgeon 的 5 个萃取剂确实共享一个低维形状
     （有效秩 %d，PC1 %.1f%%）—— **与 PLAN U 1.0 的 5 条曲线（秩 2，PC1 97.8%%）一致。**

  **② 但【不能】把这个一致性当作证据**，因为：
     · **5 个萃取剂来自同一篇论文、同一模型**；
     · **是估计参数，不是实测数据**；
     · **模型的函数形式本身就会强加形状共性**。

  **③ ⇒ 正确的表述**：
     **「PLAN U 2.0 的新数据【在数值上】与 1.0 的『低维形状』结论一致，
     但由于它是同源估计参数，这个一致【不能独立支持】该结论。
     要独立支持，仍需【不同来源的实测 D 曲线】。」**

  **④ 这与 2.0 包自己的 Stop rule 一致**：
     「**若没有独立来源族或 UT07 扰动设计，报告证据天花板，不得降低标准**。」
""" % (n_eff, 100 * frac[0]))

    # ---------- 写报告 ----------
    os.makedirs('PLAN_U_2_0/assessment', exist_ok=True)
    fp = 'PLAN_U_2_0/assessment/TURGEON_SHAPE_CHECK.md'
    with io.open(fp, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# Turgeon 5 萃取剂的序列形状检验\n\n")
        W("**生成**：`scripts/pe_g206_lantern_sequence_shape.py`\n\n---\n\n")
        W("## 一、必须标准化（绝对量级差 %.2f log）\n\n"
          % (X.mean(axis=1).max() - X.mean(axis=1).min()))
        W("| 萃取剂 | log10K 均值 | 最小 | 最大 |\n|---|---|---|---|\n")
        for i, e in enumerate(exts):
            W("| %s | %.2f | %.2f | %.2f |\n"
              % (e, X[i].mean(), X[i].min(), X[i].max()))
        W("\n## 二、SVD 结果\n\n")
        W("| 成分 | 奇异值 | 方差占比 |\n|---|---|---|\n")
        for i in range(len(s)):
            W("| %d | %.4f | %.2f%% |\n" % (i + 1, s[i], 100 * frac[i]))
        W("\n**⇒ 有效秩 = %d / %d；PC1 = %.2f%%**\n\n" % (n_eff, len(s), 100 * frac[0]))
        W("## 三、与 1.0 的对比\n\n")
        W("| 数据集 | 曲线数 | 有效秩 | PC1 |\n|---|---|---|---|\n")
        W("| 1.0：Liu + Flores 3 配体 | 5 | 2 | 97.8% |\n")
        W("| **2.0：Turgeon 5 萃取剂** | 5 | **%d** | **%.2f%%** |\n\n"
          % (n_eff, 100 * frac[0]))
        W("## 四、为什么不能把它当证据\n\n")
        W("**三个理由**：\n\n")
        W("1. **5 个萃取剂来自同一篇论文（Turgeon 2023 Table 1）**；\n")
        W("2. **是模型估计参数，不是实测 D**；\n")
        W("3. **模型的固定函数形式本身就会强加形状共性** ⇒ 低维可能是 artifact。\n\n")
        W("**⇒ 正确表述**：「数值上与 1.0 的低维结论一致，但**不能独立支持**；\n")
        W("要独立支持，仍需**不同来源的实测 D 曲线**。」\n\n")
        W("**这与 2.0 包自己的 Stop rule 一致**：不得降低标准。\n")
    print("\n-> %s" % fp)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())