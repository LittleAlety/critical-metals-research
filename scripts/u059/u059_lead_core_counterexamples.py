#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
u059_lead_core_counterexamples.py — Lead 独立推导 M01–M12 的关键反例
=====================================================================================
CALIBER_CARD
  C  Context      : PLAN U 3.2 要求 U059 逐条处理 M01–M12，且协议强调
                    「先独立推导再读取生产导数」「拒绝错误充要条件」。
                    本脚本是 **Lead 自己的独立推导**，与 Agent A 平行进行，
                    用于后续交叉核对（避免只信 Agent 一家之言）。
  A  Assumption   : ①数值例子用 double 精度；②矩阵反例为构造性证明。
  L. Limitation   : ①只覆盖可在小矩阵上验证的部分；②M10/M12 是文献/证据问题，
                    不在本脚本范围（由 Agent A 与 U061 处理）。
  I  Input        : 无（自包含）
  B  Bounds       : 只读计算
  E  Expectation  : M01/M02/M03/M04/M06/M08 各有可执行反例或证明。
  R  Reproduce    : python scripts/u059/u059_lead_core_counterexamples.py
"""
import io
import os

import numpy as np

OUT = os.path.join('outputs', 'u059')
RES = []


def record(mid, claim, verdict, detail):
    RES.append(dict(id=mid, claim=claim, verdict=verdict, detail=detail))
    print("\n[%s] %s" % (mid, claim))
    print("  => %s" % verdict)
    print("  %s" % detail)


def main():
    os.makedirs(OUT, exist_ok=True)
    np.random.seed(0)   # 仅为可复现的构造性反例；非统计抽样

    print("=" * 100)
    print("★ U059 Lead 独立推导：M01–M12 关键反例")
    print("=" * 100)

    # ================= M01 =================
    print("\n" + "=" * 100)
    print("M01：rank(J) > q 当且仅当存在直接项？")
    print("=" * 100)
    m, q, p = 5, 2, 4
    A = np.random.randn(m, q)
    B = np.random.randn(q, p)
    J_mediated = A @ B
    r_med = np.linalg.matrix_rank(J_mediated, tol=1e-10)
    print("  完全中介 J = A B，A=%dx%d, B=%dx%d" % (m, q, q, p))
    print("  rank(J) = %d  (<= q = %d)  %s" % (r_med, q, "OK" if r_med <= q else "VIOLATION"))

    # 反例：C = AB（也是外积结构），则 J = AB + C = 2AB，rank 仍 <= q
    C = A @ B
    J_with_C = A @ B + C
    r_c = np.linalg.matrix_rank(J_with_C, tol=1e-10)
    print("\n  ★ 反例：取 C = A B（C 非零，但仍是外积结构）")
    print("    J = A B + C = 2 A B ⇒ rank = %d  (<= q = %d)" % (r_c, q))
    print("    ⇒ C ≠ 0 但 rank 仍 ≤ q ⇒ **「rank>q ⟺ 直接项存在」的反向不成立**")

    # 正例：C 一般（满秩方向）
    C_gen = np.random.randn(m, p)
    J_gen = A @ B + C_gen
    r_gen = np.linalg.matrix_rank(J_gen, tol=1e-10)
    print("\n  ★ 正例：取 C 为一般随机矩阵")
    print("    rank(J) = %d  (> q = %d)  %s"
          % (r_gen, q, "OK" if r_gen > q else "not exceeded here"))

    record('M01',
           'rank(J)>q 当且仅当存在直接项',
           'FORWARD_TRUE_BACKWARD_FALSE',
           '完全中介 C=0 ⇒ rank≤q 成立；rank>q ⇒ 完全中介不成立（逆否，成立）。'
           '但反向不成立：构造 C=AB（非零但仍为外积）时 J=2AB，rank 仍≤q。'
           '⇒ 正确命题是「rank>q ⇒ 存在非中介成分」，而非「直接项非零 ⟺ rank>q」。')

    # ================= M02 =================
    print("\n" + "=" * 100)
    print("M02：秩 1 是否意味着各向同性 / 所有金属响应相同？")
    print("=" * 100)
    nu = np.array([2.0, 2.5, 3.0, 3.4, 3.9])
    du = np.array([-0.5, -0.3, 0.1, 0.4])
    J = np.outer(nu, du)
    r = np.linalg.matrix_rank(J, tol=1e-10)
    print("  J = ν ⊗ du，ν = %s" % nu)
    print("  rank(J) = %d" % r)
    print("  各行（各金属）的响应向量：")
    for i in range(len(nu)):
        print("    金属 %d: J[i,:] = %s  (范数 %.4f)"
              % (i, np.array2string(J[i], precision=4), np.linalg.norm(J[i])))
    norms = np.linalg.norm(J, axis=1)
    ratio = norms.max() / norms.min()
    print("  响应幅度比 max/min = %.3f ⇒ %s"
          % (ratio, "各金属响应幅度【不同】" if ratio > 1.01 else "相同"))
    print("  ⇒ rank 1 只表示【单一输出方向】，不表示各向同性或等幅")

    # 零响应 ⇒ rank 0
    J0 = np.outer(np.array([0.0, 0.0, 0.0]), du)
    print("\n  若 ν 全零（或 du 全零）⇒ J = 0 ⇒ rank = %d（不是 1）"
          % np.linalg.matrix_rank(J0, tol=1e-10))

    record('M02',
           '秩1意味着各向同性/所有金属响应相同',
           'REFUTED',
           'rank 1 仅表示所有金属的响应落在【同一条直线方向】上；'
           '各金属的响应【幅度】由 ν_i 决定，可差数倍（本例 max/min=%.2f）。'
           '零响应时 rank=0 而非 1。⇒ 不能从低秩反演物理状态数。' % ratio)

    # ================= M03 =================
    print("\n" + "=" * 100)
    print("M03：crossover 是否 M1/M2 独有？")
    print("=" * 100)
    # 单态 M1：lnD_i = lnK_i + nu_i ln l
    # 两金属交点：lnK1 + nu1 ln l = lnK2 + nu2 ln l
    lnK1, nu1 = 2.0, 3.0
    lnK2, nu2 = 1.2, 2.4
    if abs(nu1 - nu2) > 1e-12:
        ln_l_star = -(lnK1 - lnK2) / (nu1 - nu2)
        l_star = np.exp(ln_l_star)
        print("  M1 两金属（ν 不同）：lnK1=%.1f,ν1=%.1f ; lnK2=%.1f,ν2=%.1f"
              % (lnK1, nu1, lnK2, nu2))
        print("  交点 l* = exp[−(lnK1−lnK2)/(ν1−ν2)] = %.6e" % l_star)
        print("  ⇒ **单态 M1 也有唯一正交点 ⇒ crossover 不是 M2 独有**")
    # ν 相等 ⇒ 无交点（除非 K 相等）
    print("\n  若 ν1 = ν2（计量数相同）：")
    nu_eq = 3.0
    if abs(lnK1 - lnK2) > 1e-12:
        print("    Δ = lnK1 − lnK2 = %.3f ≠ 0 ⇒ 无交点（两线平行）" % (lnK1 - lnK2))
    else:
        print("    Δ = 0 ⇒ 两线重合（恒相等）")
    print("  ⇒ 计量数相等时无交点或恒相等")

    record('M03',
           'crossover 是 M1/M2 独有',
           'REFUTED',
           '单态 M1 且 ν1≠ν2 时有唯一正交点 l*=exp[−(ΔlnK)/(Δν)]（本例 %.4e）；'
           'ν1=ν2 时无交点（ΔlnK≠0）或恒相等（ΔlnK=0）。'
           '⇒ crossover 不能区分 M1/M2，还必须检查可达域。' % l_star)

    # ================= M04 =================
    print("\n" + "=" * 100)
    print("M04：比值判据相同 ⇒ M1 成立？")
    print("=" * 100)
    # 构造一个 rank-1 但来自 M2 退化的情况
    # M2: J = ν⊗a + m⊗b ；若 m = c·ν 且 b = (1/c)·a 则退化为 2ν⊗a（rank 1）
    nu_v = np.array([2.0, 2.5, 3.0])
    a_v = np.array([-0.5, 0.1, 0.4])
    c = 0.7
    m_v = c * nu_v
    b_v = a_v / c
    J_m2_degen = np.outer(nu_v, a_v) + np.outer(m_v, b_v)
    r_degen = np.linalg.matrix_rank(J_m2_degen, tol=1e-10)
    print("  M2 退化：J = ν⊗a + m⊗b，取 m = c·ν 且 b = a/c")
    print("  ⇒ J = 2 ν⊗a ⇒ rank = %d" % r_degen)
    print("  ⇒ **M2 可以退化为 rank 1** ⇒ 看到 rank 1 不能断定「就是 M1」")

    record('M04',
           '比值判据相同即 M1 成立',
           'REFUTED_AS_SUFFICIENT',
           'rank-1 只说明【不能拒绝】单状态完全中介，不证明 M1。'
           '构造性反例：M2 在 m=cν、b=a/c 时退化为 2ν⊗a，rank 仍为 1。'
           '⇒ 需要非零且独立的二阶子式才能拒绝；拒绝 H0 也不唯一指向 M2。')

    # ================= M06 =================
    print("\n" + "=" * 100)
    print("M06：ν=[0,3] 时 Var/mean → 0 还是 → 3？")
    print("=" * 100)
    print("  U3.1 曾声称 Var/mean → 0。**独立验算：**")
    print("  设两物种 ν=[0,3]，权重 w1（ν=0）与 w2=1−w1（ν=3）。")
    print("  ν̄ = 3 w2")
    print("  Var = w1(0−3w2)² + w2(3−3w2)² = 9 w1 w2² + 9 w2 w1² = 9 w1 w2 (w2+w1) = 9 w1 w2")
    print("  ⇒ Var/ν̄ = 9 w1 w2 / (3 w2) = 3 w1")
    print("\n  %-12s %-14s %-14s %-16s %s"
          % ("w1", "ν̄", "Var", "Var/ν̄", "3·w1 (解析)"))
    for w1 in (0.9, 0.5, 0.1, 1e-2, 1e-4, 1e-8):
        w2 = 1.0 - w1
        nubar = 3.0 * w2
        var = 9.0 * w1 * w2
        ratio = var / nubar if nubar > 0 else np.inf
        print("  %-12.0e %-14.6e %-14.6e %-16.6e %.6e"
              % (w1, nubar, var, ratio, 3 * w1))
    print("\n  ⇒ w1 → 1 时 Var/ν̄ → 3（**不是 0**）")
    print("  ⇒ w2 → 0（ν=3 物种消失）时，Var/ν̄ = 3(1−w2) → 3")
    print("  ⇒ Var 是 O(ν̄)，**不是** O(ν̄²)")

    # 上界证明
    print("\n  一般上界（有界非负 ν）：")
    print("    E[ν²] ≤ ν_max E[ν]  ⇒  Var = E[ν²] − (Eν)² ≤ ν_max·ν̄ − ν̄²")
    print("    ⇒ Var/ν̄ ≤ ν_max − ν̄")
    for vmax in (3.0,):
        for w1 in (0.1, 0.9):
            w2 = 1 - w1
            nubar = 3 * w2
            ratio = 3 * w1
            bound = vmax - nubar
            print("    ν_max=%.0f, w1=%.1f: Var/ν̄=%.4f ≤ %.4f  %s"
                  % (vmax, w1, ratio, bound, "OK" if ratio <= bound + 1e-12 else "FAIL"))

    record('M06',
           'ν=[0,3] 时 Var/mean → 0',
           'REFUTED',
           '解析：ν̄=3w2，Var=9w1w2 ⇒ Var/ν̄ = 3w1 → 3（w1→1），不是 0。'
           '一般上界 Var/ν̄ ≤ ν_max − ν̄（由 E[ν²] ≤ ν_max E[ν]）。'
           '⇒ Var 是 O(ν̄) 而非 O(ν̄²)。U3.1 的「→0」是错误断言。')

    # ================= M08 =================
    print("\n" + "=" * 100)
    print("M08：秩不同时伪行列式可否直接比较？")
    print("=" * 100)
    rng = np.random.RandomState(42)
    n = 6
    X = rng.randn(n, 3)
    FIM_A = X @ X.T                      # rank 3
    X2 = rng.randn(n, 2)
    FIM_B = X @ X.T + X2 @ X2.T          # rank 5
    print("  FIM_A: rank=%d, 特征值=%s"
          % (np.linalg.matrix_rank(FIM_A, tol=1e-9),
             np.array2string(np.linalg.eigvalsh(FIM_A), precision=3)))
    print("  FIM_B: rank=%d, 特征值=%s"
          % (np.linalg.matrix_rank(FIM_B, tol=1e-9),
             np.array2string(np.linalg.eigvalsh(FIM_B), precision=3)))

    def logdet_rel(F, tol=1e-9):
        s = np.linalg.svd(F, compute_uv=False)
        keep = s / s[0] > tol
        return float(np.sum(np.log(s[keep]))), int(keep.sum())

    ldA, kA = logdet_rel(FIM_A)
    ldB, kB = logdet_rel(FIM_B)
    print("\n  相对阈值 logdet：A=%.4f (%d 项)，B=%.4f (%d 项)" % (ldA, kA, ldB, kB))
    print("  Δ = B − A = %.4f" % (ldB - ldA))
    print("  ⇒ 两者【项数不同】（%d vs %d）⇒ 相减是「不同维度的和」" % (kA, kB))
    print("  ⇒ **不可直接比较**")

    # 正确做法：固定正定先验，嵌套新增
    print("\n  ★ 正确做法：固定正定先验 P0 = εI，比较嵌套新增 ΔF 的增益")
    for eps in (1e-3, 1e-2, 1e-1):
        P0 = eps * np.eye(n)
        lA = np.linalg.slogdet(P0 + FIM_A)[1]
        lB = np.linalg.slogdet(P0 + FIM_B)[1]
        gain = 0.5 * (lB - lA)
        print("    ε=%.0e: logdet(P0+A)=%.4f, logdet(P0+B)=%.4f, 0.5·Δ=%.4f  %s"
              % (eps, lA, lB, gain, "≥0 OK" if gain >= -1e-12 else "NEGATIVE!"))

    # 非嵌套反例：可以较差
    print("\n  ★ 非嵌套情形：B 与 A 探测不同方向（不嵌套）")
    Y = rng.randn(n, 3)
    FIM_C = Y @ Y.T
    P0 = 1e-2 * np.eye(n)
    lA2 = np.linalg.slogdet(P0 + FIM_A)[1]
    lC2 = np.linalg.slogdet(P0 + FIM_C)[1]
    gain_nc = 0.5 * (lC2 - lA2)
    print("    0.5·[logdet(P0+C) − logdet(P0+A)] = %.4f" % gain_nc)
    print("    单次抽样可能为正或负；关键是【没有非负保证】。")

    # 用多次抽样展示符号可变
    print("\n  ★ 关键：非嵌套增益的【符号不稳定】（20 次独立抽样）")
    signs = []
    for trial in range(20):
        r2 = np.random.RandomState(1000 + trial)
        Yt = r2.randn(n, 3)
        Ft = Yt @ Yt.T
        g = 0.5 * (np.linalg.slogdet(P0 + Ft)[1]
                   - np.linalg.slogdet(P0 + FIM_A)[1])
        signs.append(g)
    signs = np.array(signs)
    n_neg = int((signs < 0).sum())
    print("    增益范围 [%.4f, %.4f]；其中负值 %d/20"
          % (signs.min(), signs.max(), n_neg))
    print("    ⇒ 非嵌套设计【确实可以较差】（出现负增益）⇒ 不能要求非负")

    record('M08',
           '秩不同伪行列式可直接比较',
           'REFUTED',
           '秩不同时 logdet 的「项数」不同（本例 3 vs 5），相减无意义。'
           '仅在「固定正定先验 P0 + 嵌套新增独立信息」时，'
           'ΔF = 0.5[logdet(P0+F+ΔF) − logdet(P0+F)] ≥ 0 才有保证'
           '（本例三种 ε 下均 ≥0）。非嵌套设计无此保证：20 次独立抽样中'
           '%d 次为负增益（范围 [%.4f, %.4f]）。⇒ 必须报告先验敏感性与共同坐标。'
           % (n_neg, signs.min(), signs.max()))

    # ================= M07 部分：零配体守恒 =================
    print("\n" + "=" * 100)
    print("M07 附：零配体极限 L_T=0 的物料守恒")
    print("=" * 100)
    print("  守恒：C_aq + θ C_org = C0")
    print("  若 L_T = 0 且无其他萃取通道 ⇒ 无配体可结合 ⇒ C_org = 0")
    print("  ⇒ C_aq = C0  (金属【不得】凭空清零)")
    print("  数值：C0=1e-5, θ=1.0 ⇒ C_aq=1e-5, C_org=0 ⇒ D=0/1e-5=0")

    record('M07_zero_ligand',
           'L_T=0 时金属可能被清零',
           'REFUTED',
           '物料守恒 C_aq+θC_org=C0；L_T=0 且无其他通道 ⇒ C_org=0 ⇒ C_aq=C0。'
           '金属不得凭空清零；D=0。若存在 ν=0 有机物种则需另定义极限。')

    # ================= 汇总 =================
    print("\n" + "=" * 100)
    print("【汇总】")
    print("=" * 100)
    print("  %-8s %-46s %s" % ("ID", "主张", "裁决"))
    for r in RES:
        print("  %-8s %-46s %s" % (r['id'], r['claim'][:44], r['verdict']))

    # 写 CSV
    import csv
    p = os.path.join(OUT, 'LEAD_CORE_COUNTEREXAMPLES.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['id', 'claim_under_test', 'lead_verdict', 'detail'])
        for r in RES:
            w.writerow([r['id'], r['claim'], r['verdict'], r['detail']])
    print("\n-> %s" % p)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
