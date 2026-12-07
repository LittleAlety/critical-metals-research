#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
u051_1_find_missing_term.py — U051.1：定位高负载下解析式的【真实错误项】
=====================================================================================
CALIBER_CARD
  C  Context      : **裁决确认：高负载（C0=5e−2，负载率 1.5）时解析式误差 **11.86%**，"
                    "且 **不随 h 变化**、**Richardson 外推也不收敛** ⇒ **这是解析式的真实错误，不是数值误差。**"
                    "**★★★ 本脚本用【逐项排查法】找出漏掉的是哪一项**："
                    "**方法**：把 ∂F/∂u 与 ∂F/∂ε_j 的【每一项】都列出来，"
                    "**逐个与「数值反推的真实值」比较**。"
                    "**具体做法**："
                    "**1. 用 FD 求 du/dε_j 的【真实值】；**
                    "**2. 由 `F(l, ε) = 0` 的隐函数定理，真实 `du/dε_j = −(∂F/∂ε_j)/(∂F/∂u)`；**
                    "**3. 用真实 du/dε_j 反推 `∂F/∂u`，与解析式的 `∂F/∂u` 比较；**
                    "**4. 差值就是漏掉的项。**
                    "**★ 我的怀疑**：**高负载时 `l` 不再是「配体大量过剩」的近似，"
                    "`L_acid(l)` 或 `l` 项本身的导数可能被漏掉。**
  A  Assumption   : ①F 的定义与代码一致；②FD 求 du/dε 精度足够（用 Richardson）。
  L. Limitation   : ①只测一种高负载配置；②不排除多处错误。
  I  Input        : scripts/cpfe_multimetal.py
  B  Bounds       : 只读诊断
  R  Reproduce    : python scripts/u051_1/u051_1_find_missing_term.py
"""
import io
import os
import sys

import numpy as np
from scipy.optimize import brentq

sys.path.insert(0, 'scripts')
from cpfe_multimetal import MultimetalCPFE  # noqa: E402

OUT = 'outputs/u051_1'


def solve_l(m, L_T, C0, xtol=1e-15):
    C0 = np.asarray(C0, float)
    lo, hi = 1e-300, float(L_T)
    for _ in range(300):
        if m.ligand_balance(hi, L_T, C0) > 0:
            break
        hi *= 2.0
    return brentq(lambda x: m.ligand_balance(x, L_T, C0), lo, hi,
                  xtol=xtol, rtol=8.9e-16, maxiter=5000)


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U051.1：定位高负载下解析式的真实错误项")
    print("=" * 100)

    n = 3
    rng = np.random.default_rng(20261208)
    logK = np.column_stack([rng.uniform(1.5, 2.5, n), rng.uniform(0.5, 1.5, n)])
    nu = np.column_stack([np.full(n, 2.0), np.full(n, 3.5)])
    m = MultimetalCPFE(logK=logK, nu=nu, theta=1.0)

    L_T = 0.1
    C0 = np.full(n, 5e-2)          # 高负载
    th = m.theta

    st = m.solve(L_T, C0)
    l0 = st['l']
    print("\n  条件：C0 = %.3g M（每金属），L_T = %.3g M，θ = %.1f"
          % (C0[0], L_T, th))
    print("  负载率 n·C0/L_T = **%.2f**" % (n * C0[0] / L_T))
    print("  **自由配体 l = %.10g M**（l/L_T = %.6f）" % (l0, l0 / L_T))

    # ---------- 1. 用 FD 求真实的 du/dε_j ----------
    print("\n" + "=" * 100)
    print("【1】用 FD（Richardson）求真实的 du/dε_j")
    print("=" * 100)

    def l_of(C):
        return solve_l(m, L_T, C)

    u0 = np.log(l0)
    du_true = np.zeros(n)
    for j in range(n):
        h1, h2 = 1e-4, 5e-5
        Cp1 = C0.copy(); Cp1[j] *= (1 + h1)
        Cm1 = C0.copy(); Cm1[j] *= (1 - h1)
        Cp2 = C0.copy(); Cp2[j] *= (1 + h2)
        Cm2 = C0.copy(); Cm2[j] *= (1 - h2)
        d1 = (np.log(l_of(Cp1)) - np.log(l_of(Cm1))) / (np.log(1 + h1) - np.log(1 - h1))
        d2 = (np.log(l_of(Cp2)) - np.log(l_of(Cm2))) / (np.log(1 + h2) - np.log(1 - h2))
        du_true[j] = (4.0 * d2 - d1) / 3.0

    print("\n  **du/dε_j（真实，Richardson）**：%s"
          % ['%.6e' % x for x in du_true])

    # ---------- 2. 解析式的 du/dε_j ----------
    J_ana, _ = m.response_jacobian(L_T, C0)
    nubar = st['nubar']
    du_ana = J_ana[0, :] / nubar[0]   # J_ij = ν̄_i · du/dε_j ⇒ 用第 0 行反推
    print("  **du/dε_j（解析）**：%s" % ['%.6e' % x for x in du_ana])
    print("\n  **比值 真实/解析**：%s"
          % ['%.6f' % (t / a if abs(a) > 0 else np.nan)
             for t, a in zip(du_true, du_ana)])

    # ---------- 3. 反推 ∂F/∂u ----------
    print("\n" + "=" * 100)
    print("【2】★★★ 反推 ∂F/∂u 的真实值，与解析式比较")
    print("=" * 100)
    print("""
  **隐函数定理**：`du/dε_j = −(∂F/∂ε_j) / (∂F/∂u)`
  **其中 `∂F/∂ε_j`（u 固定）= `T_j/θ`，`T_j = C_{j,0} f_j ν̄_j`（因为 C_{j,0} ∝ e^{ε_j}）**
  **⇒ `∂F/∂u = −(T_j/θ) / (du/dε_j)`  —— 对每个 j 应给出【同一个值】**
""")
    f = st['f']
    T_th = C0 * f * nubar / th
    dF_du_true = np.array([-(T_th[j]) / du_true[j] if abs(du_true[j]) > 0 else np.nan
                           for j in range(n)])
    print("\n  T_j/θ = %s" % ['%.6e' % x for x in T_th])
    print("  **∂F/∂u（真实，由每个 j 反推）**：%s" % ['%.6e' % x for x in dF_du_true])
    print("     ⇒ 若三者一致，说明 `∂F/∂ε_j = T_j/θ` 是对的")

    # 解析式的 ∂F/∂u
    _, _, w = m.D_and_nu_bar(l0)
    var = (w * (m.nu - nubar[:, None])**2).sum(axis=1)
    dF_du_ana = l0 + float(np.sum(T_th * (nubar * (1.0 - f) + var / np.maximum(nubar, 1e-300))))
    print("\n  **∂F/∂u（解析）**：**%.6e**" % dF_du_ana)
    print("     = l + Σ(T/θ)[ν̄(1−f) + Var/ν̄]")
    print("     = %.6e + %.6e" % (l0, dF_du_ana - l0))

    print("\n  **★★★ 差异**：真实 %.6e vs 解析 %.6e ⇒ **差 %.6e（相对 %.4f%%）**"
          % (np.nanmean(dF_du_true), dF_du_ana,
             np.nanmean(dF_du_true) - dF_du_ana,
             100 * (np.nanmean(dF_du_true) - dF_du_ana) / dF_du_ana))

    # ---------- 4. 逐项分解 ----------
    print("\n" + "=" * 100)
    print("【3】★★★ 逐项分解：解析式的 ∂F/∂u 由哪些项组成，哪一项错了？")
    print("=" * 100)
    print("""
  **F = l + L_acid(l) + L_other(l) + (1/θ)Σ_j C_{j,0} f_j ν̄_j − L_T**

  **对 u = ln l 求导：**
  **  ∂F/∂u = l + l·L_acid'(l) + l·L_other'(l) + (1/θ)Σ_j C_{j,0} · d(f_j ν̄_j)/du**

  **★★ 代码里 `ligand_acid` 与 `ligand_other` 默认是【零函数】** ⇒ 它们的导数是 0。
  **⇒ 若真实 F 中没有酸结合项，则 ∂F/∂u = l + (1/θ)Σ_j C_{j,0}·d(f_j ν̄_j)/du。**

  **★ 而 `d(f_j ν̄_j)/du` 的解析式是什么？**
  **  f_j = θD_j/(1+θD_j)  ⇒  dln f_j/du = (1−f_j)·ν̄_j**
  **  ν̄_j 本身依赖 u  ⇒  dν̄_j/du = Var_j(ν)/ν̄_j**
  **  ⇒  d(f_j ν̄_j)/du = f_j ν̄_j · [ (1−f_j)ν̄_j + Var_j(ν)/ν̄_j ]**
  **  = T_j/C_{j,0} · [...]**

  **★★★ 这【正是】我上一轮加的那一项。但为什么还是差 11.86%？**
  **⇒ 说明【还有别的项】被漏掉，或者 `Var/ν̄` 的推导本身有误。**
""")

    # 数值验证 dν̄/du
    print("\n" + "=" * 100)
    print("【4】★★★ 数值验证 `dν̄_j/du` 是否等于 `Var_j(ν)/ν̄_j`")
    print("=" * 100)
    h = 1e-5
    lp = l0 * np.exp(h)
    lm = l0 * np.exp(-h)
    _, nb_p, _ = m.D_and_nu_bar(lp)
    _, nb_m, _ = m.D_and_nu_bar(lm)
    dnbar_fd = (nb_p - nb_m) / (2 * h)
    dnbar_ana = var / np.maximum(nubar, 1e-300)
    print("\n  %-10s %-16s %-16s %-14s %s"
          % ("j", "dν̄/du (FD)", "Var/ν̄ (解析)", "相对差", "判定"))
    for j in range(n):
        rel = abs(dnbar_fd[j] - dnbar_ana[j]) / max(abs(dnbar_ana[j]), 1e-300)
        print("  %-10d %-16.6e %-16.6e %-14.3e %s"
              % (j, dnbar_fd[j], dnbar_ana[j], rel,
                 '✅' if rel < 1e-6 else '**❌ 不符**'))

    # 数值验证 d(f ν̄)/du
    print("\n" + "=" * 100)
    print("【5】★★★ 数值验证 `d(f_j ν̄_j)/du`")
    print("=" * 100)

    def fv(l):
        D, nb, _ = m.D_and_nu_bar(l)
        ff = m.theta * D / (1.0 + m.theta * D)
        return ff * nb

    fv_p = fv(lp)
    fv_m = fv(lm)
    dfv_fd = (fv_p - fv_m) / (2 * h)
    # 解析：f ν̄ [(1−f)ν̄ + Var/ν̄]
    dfv_ana = f * nubar * ((1 - f) * nubar + var / np.maximum(nubar, 1e-300))
    print("\n  %-10s %-16s %-16s %-14s %s"
          % ("j", "d(fν̄)/du (FD)", "解析", "相对差", "判定"))
    for j in range(n):
        rel = abs(dfv_fd[j] - dfv_ana[j]) / max(abs(dfv_ana[j]), 1e-300)
        print("  %-10d %-16.6e %-16.6e %-14.3e %s"
              % (j, dfv_fd[j], dfv_ana[j], rel,
                 '✅' if rel < 1e-6 else '**❌ 不符**'))

    # ---------- 6. 结论 ----------
    print("\n" + "=" * 100)
    print("【6】★★★ 结论")
    print("=" * 100)
    print("""
  **根据上表**：

  **· 若 `dν̄/du` 的 FD 与解析【一致】** ⇒ 方差项推导正确；
  **· 若 `d(fν̄)/du` 的 FD 与解析【不一致】** ⇒ 解析式仍有漏项；
  **· 若两者都一致，但 `∂F/∂u` 仍差** ⇒ 问题在 `∂F/∂ε_j = T_j/θ` 这个假设。

  **★★ 最后一条最可能**：**`∂F/∂ε_j|_{u 固定} = T_j/θ` 假设了「u 固定时，改变 C_{j,0} 只影响 T_j」。"
  "但若 `f_j` 依赖 `D_j`，而 `D_j` 依赖 l（固定），则确实只影响 T_j。"
  "⇒ 这个假设应当成立。**

  **★ 所以最可能是 `d(fν̄)/du` 的解析式有误。**
""")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())