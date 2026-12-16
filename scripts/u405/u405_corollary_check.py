# -*- coding: utf-8 -*-
"""
u405_corollary_check.py — T-U405-1（可分解性 ⇒ 双比值恒等消去）的数值核验
=====================================================================================
★ 定理 T-U405-1
  设 D_{M,L} > 0，定义交互选择性双比值
      F = (D_{A,I} · D_{B,II}) / (D_{B,I} · D_{A,II})
  则：
   (i)  若 D_{M,L} = a_M · b_L（纯金属因子 × 纯配体因子），则 F = 1 严格成立；
   (ii) 一般地，写 D_{M,L} = a_M b_L h_{M,L}，则
           F = (h_{A,I} h_{B,II}) / (h_{B,I} h_{A,II})
        即 F **只**依赖不可分解的交互部分 h；
   (iii) ln F 与 U387 的双差 Ω 是同一个量（符号按 (M,N)=(A,B)、(L2,L1)=(I,II) 对应）；
   (iv) F 对行/列尺度变换 D_{M,L} → r_M c_L D_{M,L} 不变
        ⇒ 定理不依赖 a、b 的规范（gauge）选取。

★ 边界条件
   · 在**条件常数** K′ 框架下成立（活度系数并入 K′）；
   · 若活度系数不按金属×配体可分解，则出现额外项，定理需加修正项；
   · 定理是**纯代数**结论，不依赖任何热力学模型、构象方法或计算精度。

★ 为什么重要
  它把"某个因素是否是选择性来源"变成一个可判定的问题：
  任何能写成 a_M·b_L 的贡献（含纯配体预组织、纯金属本征、任意可分离介质项）
  在 F 中恒等消去 ⇒ 对选择性的贡献**恰为零**，与计算精度无关。

CALIBER_CARD
  C  Context      : U405 的理论基础；把 P6 复核第 5 节的抵消论证形式化
  A  Assumption   : D>0；条件常数框架；双比值如定义
  L  Limitation   : 代数恒等式，不涉及 h 的物理来源；不保证 h 可算
  I  Input        : 无（自洽数值构造）+ U387 的 Ω 锚点
  B  Bounds       : outputs/u405/U405_COROLLARY_CHECK.csv
  E  Expectation  : 可分解 ⇒ F=1（机器精度）；一般 h ⇒ F=h 交叉比
  R Reproduce     : python scripts/u405/u405_corollary_check.py
"""
import csv
import io
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TAB = os.path.join(ROOT, 'outputs', 'u405')

A, B, I, II = 'A', 'B', 'I', 'II'


def F_of(D):
    """双比值 F = (D_A,I * D_B,II) / (D_B,I * D_A,II)"""
    num = D[(A, I)] * D[(B, II)]
    den = D[(B, I)] * D[(A, II)]
    return num / den


def omega_of(D):
    """U387 的 Ω = lnD(M,L2) - lnD(M,L1) - lnD(N,L2) + lnD(N,L1)，取 (M,N)=(A,B), (L2,L1)=(I,II)"""
    return (np.log(D[(A, I)]) - np.log(D[(A, II)])
            - np.log(D[(B, I)]) + np.log(D[(B, II)]))


def main():
    os.makedirs(TAB, exist_ok=True)
    rows = []
    print("=" * 90)
    print("T-U405-1 数值核验")
    print("=" * 90)

    # ---------- (i) 可分解 ⇒ F = 1 ----------
    print("\n【(i) 可分解 D = a_M·b_L ⇒ F = 1】")
    a = {A: 3.7, B: 0.41}
    b = {I: 12.0, II: 0.86}
    D1 = {(m, l): a[m] * b[l] for m in (A, B) for l in (I, II)}
    f1 = F_of(D1)
    print("  a = %s ; b = %s" % (a, b))
    for k, v in sorted(D1.items()):
        print("    D%-10s = %.6f" % (str(k), v))
    print("  F = %.17f   (|F-1| = %.3e)" % (f1, abs(f1 - 1)))
    rows.append(('i_factorable', 'F_minus_1', abs(f1 - 1.0), 'should be ~1e-16'))

    # ---------- (ii) 一般 h ⇒ F = h 的交叉比 ----------
    print("\n【(ii) 一般 h ⇒ F = h 的交叉比】")
    h = {(A, I): 2.0, (B, II): 1.5, (B, I): 1.0, (A, II): 1.0}
    D2 = {(m, l): a[m] * b[l] * h[(m, l)] for m in (A, B) for l in (I, II)}
    f2 = F_of(D2)
    pred = h[(A, I)] * h[(B, II)] / (h[(B, I)] * h[(A, II)])
    print("  h = %s" % {str(k): v for k, v in h.items()})
    print("  F = %.12f ;  解析 h_AI·h_BII/(h_BI·h_AII) = %.12f ;  差 = %.2e"
          % (f2, pred, abs(f2 - pred)))
    rows.append(('ii_general_h', 'abs(F - crossratio)', abs(f2 - pred),
                 'should be ~1e-16'))

    # 单项扰动：只改一个格点 ⇒ F 恰等于该因子
    D3 = dict(D1)
    D3[(A, I)] *= 4.0
    f3 = F_of(D3)
    print("  仅把 D(A,I) 乘 4 ⇒ F = %.12f （应恰为 4）" % f3)
    rows.append(('ii_single_cell_x4', 'F', f3, 'should be exactly 4'))

    # ---------- (iii) ln F = Ω ----------
    print("\n【(iii) ln F 与 U387 的 Ω 是同一个量】")
    for tag, DD in (('factorable', D1), ('with_h', D2)):
        lf = np.log(F_of(DD))
        om = omega_of(DD)
        print("  %-12s lnF = %+.12f ; Ω = %+.12f ; 差 = %.2e"
              % (tag, lf, om, abs(lf - om)))
        rows.append(('iii_lnF_eq_Omega_' + tag, 'abs(lnF - Omega)',
                     abs(lf - om), 'should be ~1e-16'))

    # ---------- (iv) 规范不变性 ----------
    print("\n【(iv) 行/列尺度变换下 F 不变（定理不依赖 a、b 的取法）】")
    r = {A: 7.3, B: 0.11}
    c = {I: 5.5, II: 43.0}
    D4 = {(m, l): r[m] * c[l] * D2[(m, l)] for m in (A, B) for l in (I, II)}
    f4 = F_of(D4)
    print("  缩放 r=%s, c=%s" % (r, c))
    print("  F(原) = %.12f ; F(缩放后) = %.12f ; 相对差 = %.2e"
          % (f2, f4, abs(f4 - f2) / f2))
    rows.append(('iv_gauge_invariance', 'rel_diff', abs(f4 - f2) / f2,
                 'should be ~1e-16'))

    # ---------- (v) 与可加性/秩 1 的等价 ----------
    print("\n【(v) F=1 等价于 lnD 的 2×2 子矩阵可加（秩 1）】")
    # 3x3 可加 log 矩阵：所有 2x2 双比值应为 1
    M3 = 3
    la = np.array([0.3, -1.2, 2.0])      # 金属
    lb = np.array([1.5, 0.0, -0.7])      # 配体
    Ladd = la[:, None] + lb[None, :]     # 可加 = 秩 1（乘性可分解）
    Dadd = np.exp(Ladd)
    worst = 0.0
    for i in range(M3):
        for j in range(M3):
            for k in range(M3):
                for m in range(M3):
                    if i == k or j == m:
                        continue
                    f = (Dadd[i, j] * Dadd[k, m]) / (Dadd[k, j] * Dadd[i, m])
                    worst = max(worst, abs(f - 1))
    print("  可加矩阵 3×3，全部 2×2 双比值 |F-1| 最大 = %.3e" % worst)
    rows.append(('v_additive_all_minors', 'max|F-1|', worst, 'should be ~1e-15'))

    # 非可加（加入交互项）后应出现 F≠1
    Lint = Ladd + np.array([[0.0, 0.0, 0.0],
                            [0.0, 0.9, 0.0],
                            [0.0, 0.0, 0.0]])
    Dint = np.exp(Lint)
    f5 = (Dint[1, 1] * Dint[0, 0]) / (Dint[0, 1] * Dint[1, 0])
    print("  加入一格交互 +0.9 （⇒ 秩 2）后，F(0,1;1,0) = %.6f （= exp(0.9) = %.6f）"
          % (f5, np.exp(0.9)))
    rows.append(('v_nonadditive_one_minor', 'F', f5, 'should be exp(0.9)=2.4596'))

    # ---------- (vi) 真实数据锚点 ----------
    print("\n【(vi) 现有 Stamberga 数据：h 并不小】")
    print("  %-8s %-12s %-12s %s" % ('金属对', 'Ω(U387)', 'F=exp(Ω)', '|lnF|'))
    omegas = [('Nd-Gd', 1.554245), ('Sm-Gd', 1.303263), ('Eu-Gd', -1.227278),
              ('La-Lu', 1.890422), ('Nd-Dy', 2.210482)]
    for name, om in omegas:
        print("  %-8s %-12.4f %-12.3f %.4f" % (name, om, np.exp(om), abs(om)))
        rows.append(('vi_anchor_' + name, 'F', np.exp(om), 'Omega=%.6f' % om))
    fs = [np.exp(o) for _, o in omegas]
    print("  ⇒ F 范围 %.3f – %.3f ⇒ 交互部分**不是微扰**，与 9.47× 同量级"
          % (min(fs), max(fs)))

    # ---------- (vii) 与 U387 的 SVD 直接对应 ----------
    print("")
    print("【(vii) 2×2 子块的双中心化奇异值 σ1 = |lnF|/2】")
    print("  %-28s %-12s %-12s %s" % ('构造', '|lnF|', 'σ1(实测)', 'σ1/(|lnF|/2)'))
    cases = [('factorable(F=1)', D1), ('single x4', D3), ('with_h(F=3)', D2)]
    for tag, DD in cases:
        lf = abs(np.log(F_of(DD)))
        X = np.array([[np.log(DD[(A, I)]), np.log(DD[(A, II)])],
                      [np.log(DD[(B, I)]), np.log(DD[(B, II)])]])
        Xc = X - X.mean(axis=0, keepdims=True) - X.mean(axis=1, keepdims=True) + X.mean()
        s1 = float(np.linalg.svd(Xc, compute_uv=False)[0])
        pred = lf / 2.0
        ratio = s1 / pred if pred > 1e-12 else float('nan')
        print("  %-28s %-12.6f %-12.6f %s"
              % (tag, lf, s1, ('%.6f' % ratio) if pred > 1e-12 else 'n/a (F=1)'))
        rows.append(('vii_sigma1_vs_lnF_' + tag, 'sigma1', s1,
                     '|lnF|/2=%.9g' % pred))
    print("  ⇒ 2×2 块的双中心化矩阵秩 ≤1，唯一非零奇异值 = |lnF|/2")
    print("    即 U387 的交互矩阵在该块上的**唯一**自由度就是 lnF 本身。")

    # ---------- 保存 ----------
    p = os.path.join(TAB, 'U405_COROLLARY_CHECK.csv')
    with io.open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['check', 'metric', 'value', 'note'])
        for r in rows:
            w.writerow([r[0], r[1], '%.12g' % r[2], r[3]])
    print("\n-> %s  (%d 行)" % (p, len(rows)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
