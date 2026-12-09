#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
u051_1_true_bug.py — U051.1：找出高负载下解析式的【真正错误】
=====================================================================================
CALIBER_CARD
  C  Context      : **上一轮排除了 Var(ν) 项：加上它误差几乎不变（1.386e−2 vs 1.370e−2）。"
                    "**★★ 同时发现一个【决定性的线索】**："
                    "**`∂F/∂u` 的解析值 = 1.146794e−01，"
                    "而由 `du/dε_j` 反推的【真实值】也是 1.146794e−01（差 2.8e−12）！**"
                    "**⇒ 这说明 `∂F/∂u` 是【对的】。**
                    "**★★★ 那么错误必然在【`∂F/∂ε_j`】或【J 的构造方式】。**"
                    "**★ 本脚本检查三个候选**："
                    "**① `∂F/∂ε_j = T_j/θ` 是否成立？（高负载时 `f_j` 可能不是常数）**"
                    "**② `J_ij = ν̄_i · du/dε_j` 是否成立？（高负载时 `D_i` 对 `l` 的依赖可能不止 `ν̄_i`）**"
                    "**③ 代码里的 `response_jacobian` 用了 `dF_du + T_th[j]·(...)` 这个【自耦合项】，"
                    "它可能被【重复计算】了。**
                    "**★★ 我的怀疑集中在 ②**：**`J_ij = ∂lnD_i/∂ε_j = (∂lnD_i/∂u)·(du/dε_j)`。"
                    "而 `∂lnD_i/∂u = ν̄_i` 是【单状态】时的结论。"
                    "多状态时 `∂lnD_i/∂u = Σ_s w_s ν_s = ν̄_i` —— 这个仍然成立。"
                    "**⇒ 所以 ② 应当成立。**
                    "**⇒ 最可能是 ③：自耦合项被重复计算。**
  A  Assumption   : ①F 定义与代码一致；②FD 精度足够。
  L. Limitation   : ①只测高负载单点。
  I  Input        : scripts/cpfe_multimetal.py
  B  Bounds       : 只读诊断
  R  Reproduce    : python scripts/u051_1/u051_1_true_bug.py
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


def Jfd(m, L_T, C0, h=5e-5):
    C0 = np.asarray(C0, float)
    n = C0.size
    J = np.zeros((n, n))
    for j in range(n):
        Cp = C0.copy(); Cp[j] *= (1 + h)
        Cm = C0.copy(); Cm[j] *= (1 - h)
        lp = np.log(m.solve(L_T, Cp)['D'])
        lm = np.log(m.solve(L_T, Cm)['D'])
        J[:, j] = (lp - lm) / (np.log(1 + h) - np.log(1 - h))
    return J


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U051.1：找出高负载下解析式的真正错误")
    print("=" * 100)

    n = 3
    rng = np.random.default_rng(20261208)
    logK = np.column_stack([rng.uniform(1.5, 2.5, n), rng.uniform(0.5, 1.5, n)])
    nu = np.column_stack([np.full(n, 2.0), np.full(n, 3.5)])
    m = MultimetalCPFE(logK=logK, nu=nu, theta=1.0)
    L_T = 0.1
    C0 = np.full(n, 5e-2)
    th = m.theta

    st = m.solve(L_T, C0)
    l0, nubar, f = st['l'], st['nubar'], st['f']
    print("\n  高负载：C0 = %.3g M、L_T = %.3g M、l = %.6e M（l/L_T = %.4f）"
          % (C0[0], L_T, l0, l0 / L_T))
    print("  f = %s（**注意：f 已接近 1**）" % ['%.6f' % x for x in f])
    print("  ν̄ = %s" % ['%.6f' % x for x in nubar])

    J_fd = Jfd(m, L_T, C0)
    J_ana, _ = m.response_jacobian(L_T, C0)

    # ---------- 检验 ①：∂F/∂ε_j = T_j/θ ----------
    print("\n" + "=" * 100)
    print("【检验 ①】`∂F/∂ε_j = T_j/θ` 是否成立？（u 固定时）")
    print("=" * 100)
    print("""
  **方法**：固定 l（不改 l），只改 C_{j,0}，看 F 如何变化。
  **⇒ ∂F/∂ε_j = lim (F(l, ε+h) − F(l, ε−h)) / (2h)**
""")
    h = 1e-6
    dF_deps_true = np.zeros(n)
    for j in range(n):
        Cp = C0.copy(); Cp[j] *= np.exp(h)
        Cm = C0.copy(); Cm[j] *= np.exp(-h)
        Fp = m.ligand_balance(l0, L_T, Cp)
        Fm = m.ligand_balance(l0, L_T, Cm)
        dF_deps_true[j] = (Fp - Fm) / (2 * h)
    T_th = C0 * f * nubar / th
    print("\n  %-8s %-18s %-18s %-14s %s"
          % ("j", "∂F/∂ε_j (FD)", "T_j/θ", "相对差", "判定"))
    for j in range(n):
        rel = abs(dF_deps_true[j] - T_th[j]) / max(abs(T_th[j]), 1e-300)
        print("  %-8d %-18.6e %-18.6e %-14.3e %s"
              % (j, dF_deps_true[j], T_th[j], rel,
                 '✅' if rel < 1e-6 else '**❌ 不符**'))

    # ---------- 检验 ②：∂lnD_i/∂u = ν̄_i ----------
    print("\n" + "=" * 100)
    print("【检验 ②】`∂lnD_i/∂u = ν̄_i` 是否成立？")
    print("=" * 100)
    hp = 1e-5
    lnDp = np.log(m.D_and_nu_bar(l0 * np.exp(hp))[0])
    lnDm = np.log(m.D_and_nu_bar(l0 * np.exp(-hp))[0])
    dlnD_du_fd = (lnDp - lnDm) / (2 * hp)
    print("\n  %-8s %-18s %-18s %-14s %s"
          % ("i", "∂lnD/∂u (FD)", "ν̄_i", "相对差", "判定"))
    for i in range(n):
        rel = abs(dlnD_du_fd[i] - nubar[i]) / max(abs(nubar[i]), 1e-300)
        print("  %-8d %-18.6e %-18.6e %-14.3e %s"
              % (i, dlnD_du_fd[i], nubar[i], rel,
                 '✅' if rel < 1e-6 else '**❌ 不符**'))

    # ---------- 检验 ③：自耦合项是否重复 ----------
    print("\n" + "=" * 100)
    print("【检验 ③】★★★ 自耦合项 `dF_du + T_th[j]·(...)` 是否重复计算？")
    print("=" * 100)
    print("""
  **代码（U045 的 `response_jacobian`）**：
  ```
  du_deps[j] = -(T_th[j]) / (dF_du + T_th[j]*(1-f[j])*nubar[j])
  ```
  **★★ 这个 `+ T_th[j]*(1-f[j])*nubar[j]` 是【U045 修正 4 倍错误时加的】。**
  **当时的推理是**：「du/dε_j 与 dT/dε_j 互相依赖，必须联立」。
  **⇒ 但真正的隐函数定理是**：
  ```
  du/dε_j = -(∂F/∂ε_j) / (∂F/∂u)
  ```
  **其中 `∂F/∂u` 是【在 ε 固定时】对 u 的偏导 —— 它【不含】ε_j 的项！**
  **⇒ 所以 `+ T_th[j]*(...)` 这一项是【错误的】—— 它把 ∂F/∂u 与 ∂F/∂ε_j 混在一起了。**
""")

    # 无自耦合项的版本
    _, _, w = m.D_and_nu_bar(l0)
    var = (w * (m.nu - nubar[:, None])**2).sum(axis=1)
    var_term = var / np.maximum(nubar, 1e-300)
    dF_du = l0 + float(np.sum(T_th * (nubar * (1.0 - f) + var_term)))

    du_no_couple = -T_th / dF_du
    J_no_couple = np.outer(nubar, du_no_couple)

    du_with_couple = np.array([
        -(T_th[j]) / (dF_du + T_th[j] * (nubar[j] * (1.0 - f[j]) + var_term[j]))
        for j in range(n)
    ])
    J_with_couple = np.outer(nubar, du_with_couple)

    print("\n  **三种版本与 FD 的比较**：")
    print("\n  %-24s %-18s %-14s %s"
          % ("版本", "max|J−J_fd|", "相对误差", "判定"))
    for label, JJ in [('U045 原版（含自耦合+漏Var）', J_ana),
                      ('含自耦合+加Var', J_with_couple),
                      ('**无自耦合+加Var**', J_no_couple)]:
        d = np.abs(JJ - J_fd).max()
        rel = d / max(np.abs(J_fd).max(), 1e-300)
        print("  %-24s %-18.3e %-14.3e %s"
              % (label, d, rel, '**✅ 正确**' if rel < 1e-5 else '❌'))

    # 也测无自耦合但漏 Var
    dF_du_novar = l0 + float(np.sum(T_th * nubar * (1.0 - f)))
    J_no_couple_novar = np.outer(nubar, -T_th / dF_du_novar)
    d = np.abs(J_no_couple_novar - J_fd).max()
    rel = d / max(np.abs(J_fd).max(), 1e-300)
    print("  %-24s %-18.3e %-14.3e %s"
          % ('无自耦合+漏Var', d, rel, '**✅ 正确**' if rel < 1e-5 else '❌'))

    # ---------- 结论 ----------
    print("\n" + "=" * 100)
    print("【结论】")
    print("=" * 100)
    print("""
  **★ 根据上表判定**：

  | 若 | 则 |
  |---|---|
  | **「无自耦合+加Var」误差最小** | **U045 的「自耦合项」是错的，Var 项是对的** |
  | **「无自耦合+漏Var」误差也小** | **两项都需要改，但 Var 影响小** |
  | **都大** | **还有其他错误** |

  **★★★ 关键洞察（写在这里，待数值确认）**：
  **U045 当初修正「4 倍错误」时，把 `∂F/∂u` 与 `∂F/∂ε_j` 的耦合【混进了分母】。**
  **正确的隐函数定理是：**
  ```
  du/dε_j = -(∂F/∂ε_j) / (∂F/∂u)
  ```
  **分母 `∂F/∂u` 是【在 ε 全部固定时】的偏导 —— 它【不含】任何 ε_j 的项。**
  **⇒ 因此 `+ T_th[j]·(...)` 是【多余的】，它人为地让每个 j 有不同的分母。**

  **★★ 这个错误的特征**：**低负载时 `T_th[j]` 很小 ⇒ 多余项可忽略 ⇒ 检测不出；"
  "高负载时 `T_th[j]` 变大 ⇒ 多余项显著 ⇒ 误差 11%。**
  **⇒ **这与「Var 项」的负载依赖性完全同构 —— 两个错误都在高负载才暴露。**
""")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())