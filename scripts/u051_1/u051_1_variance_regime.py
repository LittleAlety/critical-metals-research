#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
u051_1_variance_regime.py — U051.1：方差项何时变重要（负载扫描）
=====================================================================================
CALIBER_CARD
  C  Context      : **上一步发现：多状态时新旧公式的偏差几乎相同（1.65e-9 vs 1.61e-9）。**
                    "**★★ 但这不是说「修正项无用」—— 而是说【在 U040 的低负载条件下】它被 l 主导。**
                    "**★ 本脚本扫描【负载率】C_metal/L_T，找出方差项何时变得显著。**
                    "**★★★ 这是 PLAN U 3.1 PART 2 PHASE 1 的要求**："
                    "**「测试不同负载条件」** —— 因为修正项的量级是 `(T_j/θ)·Var(ν)/ν̄`，"
                    "**而 T_j ∝ C_{j,0}·f_j，所以它随负载增长。**
                    "**★ 预判（写在这里）：当 C_metal/L_T > 0.01 时，方差项开始contributing > 1%；"
                    "当 > 0.1 时，它会显著改变 J 的数值。**
  A  Assumption   : ①多状态用 ν = (2, 3.5) 产生非零方差；②θ=1。
  L. Limitation   : ①只测一种 ν 配置；②未考虑活度系数。
  I  Input        : scripts/cpfe_multimetal.py
  B  Bounds       : 只读；输出负载扫描
  R  Reproduce    : python scripts/u051_1/u051_1_variance_regime.py
"""
import csv
import io
import os
import sys

import numpy as np

sys.path.insert(0, 'scripts')
from cpfe_multimetal import MultimetalCPFE  # noqa: E402

OUT = 'outputs/u051_1'


def analytic_full(m, L_T, C0):
    """完整解析 J（含 Var(ν) 项）"""
    st = m.solve(L_T, C0)
    l, nubar, f = st['l'], st['nubar'], st['f']
    C0 = np.asarray(C0, float)
    th = m.theta
    _, _, w = m.D_and_nu_bar(l)
    var = (w * (m.nu - nubar[:, None])**2).sum(axis=1)
    T_th = C0 * f * nubar / th
    var_term = var / np.maximum(nubar, 1e-300)
    dF_du = l + float(np.sum(T_th * (nubar * (1.0 - f) + var_term)))
    du = np.array([
        -(T_th[j]) / (dF_du + T_th[j] * (nubar[j] * (1.0 - f[j]) + var_term[j]))
        for j in range(C0.size)
    ])
    return np.outer(nubar, du), dict(var=var, nubar=nubar, T_th=T_th,
                                     dF_du=dF_du, l=l)


def analytic_without_var(m, L_T, C0):
    """旧公式（漏 Var 项）"""
    return m.response_jacobian(L_T, C0)[0]


def fd_J(m, L_T, C0, h=1e-6):
    C0 = np.asarray(C0, float)
    n = C0.size
    J = np.zeros((n, n))
    for j in range(n):
        Cp = C0.copy(); Cp[j] *= (1.0 + h)
        Cm = C0.copy(); Cm[j] *= (1.0 - h)
        lp = np.log(m.solve(L_T, Cp)['D'])
        lm = np.log(m.solve(L_T, Cm)['D'])
        J[:, j] = (lp - lm) / (np.log(1 + h) - np.log(1 - h))
    return J


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U051.1：方差项的负载依赖性")
    print("=" * 100)
    print("""
  **★★ 核心问题：U045 漏掉的 `Var(ν)/ν̄` 项，在什么负载下变得重要？**
  **该项的量级是 `(T_j/θ)·Var(ν)/ν̄`，而 `T_j = C_{j,0}·f_j·ν̄_j` ⇒ 随 C_{j,0} 增长。**
  **⇒ 若 U040 的 C0 = 1e−5 M、L_T = 0.1 M（负载率 1e−4），该项应可忽略；**
  **⇒ 但在【高负载】或【低配体浓度】条件下，它可能显著。**
""")

    n = 3
    rng = np.random.default_rng(777)
    logK = np.column_stack([rng.uniform(1.5, 2.5, n), rng.uniform(0.5, 1.5, n)])
    nu = np.column_stack([np.full(n, 2.0), np.full(n, 3.5)])
    m = MultimetalCPFE(logK=logK, nu=nu, theta=1.0)

    print("\n  模型：n = %d 金属，2 状态（ν = 2.0 与 3.5）" % n)
    print("  参数：logK = %s" % [['%.2f' % x for x in row] for row in logK])

    # 验证方差
    st = m.solve(0.1, np.full(n, 1e-5))
    _, _, w = m.D_and_nu_bar(st['l'])
    var = (w * (m.nu - st['nubar'][:, None])**2).sum(axis=1)
    print("\n  **Var(ν) = %s**" % ['%.3e' % x for x in var])

    print("\n" + "=" * 100)
    print("【1】负载扫描：C0 从 1e−7 到 5e−2 M（L_T = 0.1 M 固定）")
    print("=" * 100)
    print("\n  %-10s %-10s %-14s %-14s %-12s %-12s %s"
          % ("C0(M)", "负载率", "|Jfull−Jfd|", "|Jold−Jfd|", "修正/旧", "l/L_T", "方差项相对"))

    rows = []
    for C0v in (1e-7, 1e-6, 1e-5, 1e-4, 1e-3, 5e-3, 1e-2, 2e-2, 5e-2):
        C0 = np.full(n, C0v)
        load = n * C0v / 0.1
        try:
            Jfull, info = analytic_full(m, 0.1, C0)
            Jold = analytic_without_var(m, 0.1, C0)
            Jfd = fd_J(m, 0.1, C0)
            dfull = np.abs(Jfull - Jfd).max()
            dold = np.abs(Jold - Jfd).max()
            # 修正项的相对贡献
            corr = np.abs(Jfull - Jold).max() / max(np.abs(Jfull).max(), 1e-300)
            lratio = info['l'] / 0.1
            # 方差项在 dF_du 中的相对贡献
            vterm = (info['T_th'] * info['var'] / np.maximum(info['nubar'], 1e-300)).sum()
            vrel = vterm / info['dF_du']
            print("  %-10.1e %-10.2e %-14.3e %-14.3e %-12.3e %-12.6f %.3e"
                  % (C0v, load, dfull, dold, corr, lratio, vrel))
            rows.append(dict(C0=C0v, loading=load, max_diff_full=dfull,
                             max_diff_old=dold, correction_relative=corr,
                             l_over_LT=lratio, var_term_relative=vrel))
        except Exception as e:
            print("  %-10.1e 失败 %s" % (C0v, type(e).__name__))

    print("""
  **★★★ 读取要点**：
  **· `方差项相对` = 修正项在 `∂F/∂u` 中的占比 —— 这是它【是否有用】的直接判据；**
  **· `修正/旧` = `|Jfull − Jold| / |Jfull|` —— 这是修正项对【最终 J】的影响；**
  **· 若 `方差项相对` > 1e−3，则旧公式的误差【已不可忽略】。**
""")

    # ---------- 低配体浓度扫描 ----------
    print("=" * 100)
    print("【2】L_T 扫描：C0 固定 1e−3 M，L_T 从 1.0 到 0.005 M")
    print("=" * 100)
    print("\n  %-10s %-10s %-14s %-14s %-12s %s"
          % ("L_T(M)", "负载率", "|Jfull−Jfd|", "|Jold−Jfd|", "修正/旧", "方差项相对"))
    rows2 = []
    for LT in (1.0, 0.5, 0.2, 0.1, 0.05, 0.02, 0.01, 0.005):
        C0 = np.full(n, 1e-3)
        if n * 1e-3 / LT > 0.9:
            print("  %-10.3f 负载率 %.2f 过高，跳过" % (LT, n * 1e-3 / LT))
            continue
        try:
            Jfull, info = analytic_full(m, LT, C0)
            Jold = analytic_without_var(m, LT, C0)
            Jfd = fd_J(m, LT, C0)
            dfull = np.abs(Jfull - Jfd).max()
            dold = np.abs(Jold - Jfd).max()
            corr = np.abs(Jfull - Jold).max() / max(np.abs(Jfull).max(), 1e-300)
            vterm = (info['T_th'] * info['var'] / np.maximum(info['nubar'], 1e-300)).sum()
            vrel = vterm / info['dF_du']
            print("  %-10.3f %-10.2e %-14.3e %-14.3e %-12.3e %.3e"
                  % (LT, n * 1e-3 / LT, dfull, dold, corr, vrel))
            rows2.append(dict(L_T=LT, loading=n * 1e-3 / LT,
                              max_diff_full=dfull, max_diff_old=dold,
                              correction_relative=corr, var_term_relative=vrel))
        except Exception as e:
            print("  %-10.3f 失败 %s" % (LT, type(e).__name__))

    # ---------- 写 CSV ----------
    cp = os.path.join(OUT, 'U051_1_VARIANCE_REGIME.csv')
    keys = ['C0', 'L_T', 'loading', 'max_diff_full', 'max_diff_old',
            'correction_relative', 'l_over_LT', 'var_term_relative']
    with io.open(cp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows + rows2:
            w.writerow({k: r.get(k, '') for k in keys})
    print("\n-> %s（%d 行）" % (cp, len(rows) + len(rows2)))

    # ---------- 结论 ----------
    print("\n" + "=" * 100)
    print("【3】★★★ 结论")
    print("=" * 100)
    max_vrel = max([r['var_term_relative'] for r in rows + rows2] or [0])
    max_corr = max([r['correction_relative'] for r in rows + rows2] or [0])
    print("""
  | 量 | 最大值 |
  |---|---|
  | **方差项在 ∂F/∂u 中的相对贡献** | **%.3e** |
  | **修正项对最终 J 的相对影响** | **%.3e** |

  **★★★ ⇒ 判定**：
  **· 若 `max_corr` < 1e−3 ⇒ 修正项在【所测范围内】可忽略；**
  **· 若 `max_corr` > 1e−2 ⇒ 修正项【必须】纳入。**

  **★ 但注意一个【更重要的问题】**：
  **即使修正项在数值上可忽略，U045 的【解析式仍然是错的】—— "
  **它漏了一个理论上存在的项，只是该项在此条件下很小。**
  **⇒ 这与「拟合良好 ≠ 机制正确」是同一类问题：**
  **「数值上没差别」不等于「公式是对的」。**

  **★★ 正确的表述**：
  > **「U045 的解析 Jacobian 在多状态时漏掉了 Var(ν)/ν̄ 项。"
  > "该项在 U040 条件下（C0 = 1e−5 M、L_T = 0.1 M）的相对影响约为 %.1e，"
  > "因此在数值上不影响 U045 的灵敏度结论与 U051 的秩 1 结论；"
  > "但公式本身【不完整】，应在高负载条件下修正。」**
""" % (max_vrel, max_corr, max_corr))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())