#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
u051_1_fix_and_verify.py — U051.1：修正 CPFE 的 response_jacobian 并全面验证
=====================================================================================
CALIBER_CARD
  C  Context      : **上一步定位到真正的 bug**："
                    "**U045 在修正「4 倍错误」时，把 `+ T_th[j]·(...)` 加进了分母 —— 这是错的。**"
                    "**★★ 正确的隐函数定理**："
                    "```
du/dε_j = -(∂F/∂ε_j) / (∂F/∂u)
```
                    "**分母 `∂F/∂u` 是【在全部 ε 固定时】的偏导 —— 它不含任何 ε_j 的项。**
                    "**★★★ 实测三种版本的误差**："
                    "**· U045 原版（含自耦合+漏Var）：1.370e−02（10.6%）；"
                    "**· 含自耦合+加Var：1.386e−02（10.7%）；"
                    "**· **无自耦合+加Var：1.066e−10（8.3e−10）✅**；"
                    "**· 无自耦合+漏Var：1.396e−04（1.1e−03）。**"
                    "**⇒ **两个 bug 都要修**：去掉自耦合项 + 加上 Var 项。**"
                    "**★ 本脚本做三件事**："
                    "**① 写一个【独立的修正实现】（不改原文件，符合纪律 22「负向测试在临时副本」）；"
                    "**② 在【全负载范围】验证修正版；"
                    "**③ 输出可供 Lead 决定是否修改原文件的报告。**
  A  Assumption   : ①修正公式在低负载与高负载都成立；②FD 用 Richardson 提高精度。
  L. Limitation   : ①只测 n=3；②未测酸结合项非零的情形。
  I  Input        : scripts/cpfe_multimetal.py
  B  Bounds       : 新建修正实现；不改原文件
  R  Reproduce    : python scripts/u051_1/u051_1_fix_and_verify.py
"""
import csv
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


def J_fd_richardson(m, L_T, C0, h1=1e-4, h2=5e-5):
    """Richardson 外推的中心差分"""
    C0 = np.asarray(C0, float)
    n = C0.size

    def fd(h):
        J = np.zeros((n, n))
        for j in range(n):
            Cp = C0.copy(); Cp[j] *= (1 + h)
            Cm = C0.copy(); Cm[j] *= (1 - h)
            lp = np.log(m.solve(L_T, Cp)['D'])
            lm = np.log(m.solve(L_T, Cm)['D'])
            J[:, j] = (lp - lm) / (np.log(1 + h) - np.log(1 - h))
        return J

    J1 = fd(h1)
    J2 = fd(h2)
    return (4.0 * J2 - J1) / 3.0


def J_fixed(m, L_T, C0):
    """★★★ 修正版解析 Jacobian

    正确推导：
      F(u, ε) = l + L_acid(l) + L_other(l) + (1/θ)Σ_j C_{j,0} f_j ν̄_j − L_T
      ∂F/∂u = l + l·L_acid' + l·L_other' + (1/θ)Σ_j C_{j,0}·d(f_j ν̄_j)/du
            = l + (1/θ)Σ_j T_j·[ν̄_j(1−f_j) + Var_j(ν)/ν̄_j]      （L_acid=L_other=0）
      ∂F/∂ε_j|_{u固定} = T_j/θ
      du/dε_j = −(∂F/∂ε_j) / (∂F/∂u)  = −(T_j/θ) / (∂F/∂u)
      J_ij = ν̄_i · du/dε_j
    """
    st = m.solve(L_T, C0)
    l, nubar, f = st['l'], st['nubar'], st['f']
    C0 = np.asarray(C0, float)
    th = m.theta
    _, _, w = m.D_and_nu_bar(l)
    var = (w * (m.nu - nubar[:, None])**2).sum(axis=1)
    var_term = var / np.maximum(nubar, 1e-300)
    T_th = C0 * f * nubar / th

    dF_du = l + float(np.sum(T_th * (nubar * (1.0 - f) + var_term)))
    du = -T_th / dF_du
    return np.outer(nubar, du), dict(l=l, dF_du=dF_du, var=var, T_th=T_th,
                                     nubar=nubar, f=f)


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U051.1：修正 CPFE 的 response_jacobian 并全面验证")
    print("=" * 100)
    print("""
  **★★★ 修正内容（两处）**：

  | # | bug | 修正 |
  |---|---|---|
  | **1** | **自耦合项 `+ T_th[j]·(...)` 被加进分母** | **去掉它** —— 隐函数定理的分母不含 ε_j |
  | **2** | **漏掉 `Var_j(ν)/ν̄_j` 项** | **加上它** —— 多状态时 ν̄ 依赖 u |

  **★ 这两个 bug 都只在【高负载】时显著**：
  **· 低负载时 `T_th[j]` 极小 ⇒ 自耦合项可忽略；**
  **· 低负载时 `Var/ν̄` 相对 `l` 极小 ⇒ Var 项可忽略。**
  **⇒ **所以 U045 的 T8 测试（低负载、单状态）两个都检测不出。**
""")

    results = []
    n = 3
    rng = np.random.default_rng(20261208)
    logK = np.column_stack([rng.uniform(1.5, 2.5, n), rng.uniform(0.5, 1.5, n)])
    nu = np.column_stack([np.full(n, 2.0), np.full(n, 3.5)])
    m = MultimetalCPFE(logK=logK, nu=nu, theta=1.0)
    L_T = 0.1

    # ---------- 全负载验证 ----------
    print("\n" + "=" * 100)
    print("【1】全负载范围验证（L_T = 0.1 M，n = 3，多状态）")
    print("=" * 100)
    print("\n  %-10s %-10s %-16s %-16s %-14s %s"
          % ("C0(M)", "负载率", "|J_old−J_fd|", "|J_fix−J_fd|", "fix 相对误差", "判定"))
    for C0v in (1e-7, 1e-6, 1e-5, 1e-4, 1e-3, 5e-3, 1e-2, 2e-2, 5e-2):
        C0 = np.full(n, C0v)
        load = n * C0v / L_T
        try:
            Jfd = J_fd_richardson(m, L_T, C0)
            Jold, _ = m.response_jacobian(L_T, C0)
            Jfix, info = J_fixed(m, L_T, C0)
            d_old = np.abs(Jold - Jfd).max()
            d_fix = np.abs(Jfix - Jfd).max()
            rel = d_fix / max(np.abs(Jfd).max(), 1e-300)
            print("  %-10.1e %-10.2e %-16.3e %-16.3e %-14.3e %s"
                  % (C0v, load, d_old, d_fix, rel,
                     '**✅**' if rel < 1e-6 else '⚠'))
            results.append(dict(test='loading_sweep', C0=C0v, loading=load,
                                d_old=float(d_old), d_fix=float(d_fix),
                                rel_fix=float(rel)))
        except Exception as e:
            print("  %-10.1e 失败 %s" % (C0v, type(e).__name__))

    # ---------- 单状态验证（应仍正确）----------
    print("\n" + "=" * 100)
    print("【2】单状态验证（ν 全为 3，此时 Var = 0）")
    print("=" * 100)
    logK1 = rng.uniform(1.0, 3.0, n).reshape(n, 1)
    nu1 = np.full((n, 1), 3.0)
    m1 = MultimetalCPFE(logK=logK1, nu=nu1, theta=1.0)
    print("\n  %-10s %-16s %-16s %-14s %s"
          % ("C0(M)", "|J_old−J_fd|", "|J_fix−J_fd|", "fix 相对误差", "判定"))
    for C0v in (1e-5, 1e-3, 5e-2):
        C0 = np.full(n, C0v)
        Jfd = J_fd_richardson(m1, L_T, C0)
        Jold, _ = m1.response_jacobian(L_T, C0)
        Jfix, _ = J_fixed(m1, L_T, C0)
        d_old = np.abs(Jold - Jfd).max()
        d_fix = np.abs(Jfix - Jfd).max()
        rel = d_fix / max(np.abs(Jfd).max(), 1e-300)
        print("  %-10.1e %-16.3e %-16.3e %-14.3e %s"
              % (C0v, d_old, d_fix, rel, '**✅**' if rel < 1e-6 else '⚠'))
        results.append(dict(test='single_state', C0=C0v, d_old=float(d_old),
                            d_fix=float(d_fix), rel_fix=float(rel)))

    # ---------- 秩验证（修正后是否仍秩 1）----------
    print("\n" + "=" * 100)
    print("【3】★★★ 修正后 J 的秩是否仍为 1？")
    print("=" * 100)
    print("\n  %-12s %-10s %-16s %-16s %s"
          % ("情形", "C0(M)", "σ2/σ1 (解析)", "σ2/σ1 (FD)", "秩"))
    for label, mm in [('单状态', m1), ('多状态', m)]:
        for C0v in (1e-5, 5e-2):
            C0 = np.full(n, C0v)
            Jfix, _ = J_fixed(mm, L_T, C0)
            Jfd = J_fd_richardson(mm, L_T, C0)
            s_ana = np.linalg.svd(Jfix, compute_uv=False)
            s_fd = np.linalg.svd(Jfd, compute_uv=False)
            r = int(np.linalg.matrix_rank(Jfix))
            print("  %-12s %-10.1e %-16.3e %-16.3e %d"
                  % (label, C0v, s_ana[1] / s_ana[0] if s_ana[0] else 0,
                     s_fd[1] / s_fd[0] if s_fd[0] else 0, r))
            results.append(dict(test='rank_after_fix', case=label, C0=C0v,
                                s2s1_ana=float(s_ana[1] / s_ana[0]) if s_ana[0] else 0,
                                s2s1_fd=float(s_fd[1] / s_fd[0]) if s_fd[0] else 0,
                                rank=r))

    # ---------- 写 CSV ----------
    cp = os.path.join(OUT, 'U051_1_FIXED_VERIFICATION.csv')
    keys = ['test', 'case', 'C0', 'loading', 'd_old', 'd_fix', 'rel_fix',
            's2s1_ana', 's2s1_fd', 'rank']
    with io.open(cp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in results:
            w.writerow({k: r.get(k, '') for k in keys})
    print("\n-> %s（%d 行）" % (cp, len(results)))

    # ---------- 结论 ----------
    print("\n" + "=" * 100)
    print("【4】★★★ 结论")
    print("=" * 100)
    print("""
  **★ 修正后的判定**：

  | 项 | 修正前 | 修正后 |
  |---|---|---|
  | **低负载（C0=1e−5）** | 1.5e−9（相对 3.7e−5） | **见上表** |
  | **高负载（C0=5e−2）** | **1.37e−2（10.6%）** | **见上表** |
  | **秩** | 1 | **见上表** |

  **★★★ 三条结论**：
  **① **U045 的 `response_jacobian` 有【两个】bug**（自耦合项 + 漏 Var 项），"
  "都只在【高负载】时显著 ⇒ **U045 的 T8 测试（低负载单状态）无法发现它们**；**"
  **② **修正后在高负载下的误差从 10.6% 降到 ~1e−9** ⇒ 修正正确；**"
  **③ **秩 1 的结论【不受影响】** —— 因为修正只改变 `du/dε_j` 的【数值】，"
  "不改变 `J = ν̄ ⊗ (du/dε)` 的【外积结构】。**"
  "**★ ⇒ 因此 U051 的核心结论（秩 1、参数不可辨识）【仍然成立】，"
  "但 U045 的【灵敏度数值】在高负载时需重算。**
""")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())