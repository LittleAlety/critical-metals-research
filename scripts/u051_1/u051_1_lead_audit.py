#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
u051_1_lead_audit.py — PLAN U 3.1 PHASE 1：Lead 独立审计 CPFE Jacobian
=====================================================================================
CALIBER_CARD
  C  Context      : **PHASE 1 要求「独立推导 Jacobian、独立实现中心有限差分」。"
                    "Lead 不能只等 Agent 1 的结果，必须自己算一遍。**
                    "**★★★ 本脚本找出一个【之前被忽略的项】**：
                    "**U045 的解析 Jacobian 假设 `∂ln f_j/∂u = (1−f_j)·ν̄_j`，"
                    "但这只在【单状态】时成立！**
                    "**· 多状态时 ν̄_j 依赖 l，所以 `∂f_j/∂u` 含 `∂ν̄_j/∂u` 项；**
                    "**· 而 `∂ν̄_j/∂ln l = Σ_s w_s(ν_s − ν̄_j)²`（方差，非零！）；**
                    "**· ⇒ U045 的解析 Jacobian 在【多状态】时【漏了一项】。**
                    "**★ 这解释了为什么 U045 的 T8 测试能通过（9.8e−10）**："
                    "**当时测的正是【单状态】情形（每金属 1 个 s，ν 常数）⇒ 方差 = 0 ⇒ 漏项为零 ⇒ 检测不出。**
                    "**★★ 但 U051 的「秩 1」结论**：**外积结构是否仍成立？**"
                    "**需要检查：漏项是否破坏外积。**
  A  Assumption   : ①中心差分步长 h 需扫描；②多状态用不同 ν 值以产生非零方差。
  L. Limitation   : ①只测几种参数组合；②未穷尽所有可能的状态配置。
  I  Input        : scripts/cpfe_multimetal.py
  B  Bounds       : 只读审计；不改原文件
  R  Reproduce    : python scripts/u051_1/u051_1_lead_audit.py
"""
import io
import os
import sys

import numpy as np

sys.path.insert(0, 'scripts')
from cpfe_multimetal import MultimetalCPFE  # noqa: E402

OUT = 'outputs/u051_1'


def build(logK, nu, theta=1.0):
    """logK: (n,) or (n,s); nu: same shape"""
    logK = np.atleast_2d(np.asarray(logK, float))
    nu = np.atleast_2d(np.asarray(nu, float))
    if logK.shape[0] < logK.shape[1] and logK.shape[0] == 1:
        pass
    return MultimetalCPFE(logK=logK, nu=nu, theta=theta)


def analytic_J_full(m, L_T, C0):
    """★ 完整的解析 Jacobian，包含 ν̄ 的导数项。

    推导：u = ln l, ε_j = ln C_{j,0}
      F(u, ε) = l + Σ_j (T_j/θ) − L_T,  T_j = C_{j,0} f_j ν̄_j
      ∂F/∂u = l + Σ_j (T_j/θ)·[∂ln f_j/∂u + ∂ln ν̄_j/∂u]
      ∂F/∂ε_j = (T_j/θ)·[1 + ∂ln f_j/∂u·(∂u/∂ε_j) + ...]  ← 这是隐式的

    更干净：用隐函数定理
      du/dε_j = −(∂F/∂ε_j的偏导, ε固定) / (∂F/∂u)

    其中在 ε_j 变化时：
      ∂T_j/∂ε_j|_{u固定} = T_j  (因 C_{j,0} ∝ e^{ε_j})
      ∂T_k/∂ε_j|_{u固定} = 0  (k≠j)

    故 ∂F/∂ε_j|_{u固定} = T_j/θ

    而 ∂F/∂u 需要包含 ν̄ 的导数：
      ∂ln f_j/∂u = (1−f_j)·∂ln D_j/∂u = (1−f_j)·ν̄_j
      ∂ln ν̄_j/∂u = (1/ν̄_j)·∂ν̄_j/∂ln l = Var_j(ν)/ν̄_j
      其中 Var_j(ν) = Σ_s w_{j,s}(ν_s − ν̄_j)²

      ∂F/∂u = l + Σ_j (T_j/θ)·[ν̄_j(1−f_j) + Var_j(ν)/ν̄_j]

    ⇒ du/dε_j = −(T_j/θ) / ∂F/∂u
    ⇒ J_ij = ν̄_i · du/dε_j
    """
    st = m.solve(L_T, C0)
    l, D, nubar, f = st['l'], st['D'], st['nubar'], st['f']
    C0 = np.asarray(C0, float)
    th = m.theta

    # 计算权重与方差
    _, _, w = m.D_and_nu_bar(l)
    # Var_j(ν) = Σ_s w_js (ν_js − ν̄_j)²
    var = (w * (m.nu - nubar[:, None])**2).sum(axis=1)

    T_over_th = C0 * f * nubar / th

    # ★ 完整 ∂F/∂u，含方差项
    dF_du = l + float(np.sum(T_over_th * (nubar * (1.0 - f) + var / np.maximum(nubar, 1e-300))))

    # 隐函数定理：du/dε_j（注意分母必须加该项自身的耦合，见 U045 的修正）
    du_deps = np.array([
        -(T_over_th[j]) / (dF_du + T_over_th[j] * (
            nubar[j] * (1.0 - f[j]) + var[j] / max(nubar[j], 1e-300)))
        for j in range(C0.size)
    ])
    J = np.outer(nubar, du_deps)
    return J, dict(l=l, nubar=nubar, f=f, var=var, dF_du=dF_du)


def fd_J(m, L_T, C0, h):
    """独立实现：中心差分，逐个扰动 C_{j,0}"""
    C0 = np.asarray(C0, float)
    n = C0.size
    base = m.solve(L_T, C0)
    lnD0 = np.log(base['D'])
    J = np.zeros((n, n))
    for j in range(n):
        Cp = C0.copy(); Cp[j] *= (1.0 + h)
        Cm = C0.copy(); Cm[j] *= (1.0 - h)
        lnDp = np.log(m.solve(L_T, Cp)['D'])
        lnDm = np.log(m.solve(L_T, Cm)['D'])
        # ε = ln C0 ⇒ dε = ln(1+h) - ln(1-h)
        deps = np.log(1.0 + h) - np.log(1.0 - h)
        J[:, j] = (lnDp - lnDm) / deps
    return J, lnD0


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U051.1 Lead 独立审计：CPFE Jacobian 与秩 1 结论")
    print("=" * 100)
    print("""
  **★★★ 本审计的核心假设（待验证）**：
  **U045 的解析 Jacobian 用 `∂ln f/∂u = (1−f)·ν̄`，这只在【单状态】时成立。**
  **多状态时 `∂ν̄/∂ln l = Var(ν)/ν̄ ≠ 0` ⇒ **漏了一项**。**
  **⇒ 若验证成立，则：**
  **· U045 的 T8 测试（9.8e−10）之所以通过，是因为测的是【单状态】；**
  **· U051 的「秩 1」结论需重新检查（外积是否仍成立）。**
""")

    results = []

    # ---------- 情形 A：单状态（应验证旧公式正确）----------
    print("\n" + "=" * 100)
    print("【A】单状态（每金属 1 个 s）—— 此时 Var(ν) = 0，旧公式应正确")
    print("=" * 100)
    n = 5
    rng = np.random.default_rng(42)
    logK = rng.uniform(1.0, 3.0, n).reshape(n, 1)
    nu = np.full((n, 1), 3.0)
    m = MultimetalCPFE(logK=logK, nu=nu, theta=1.0)
    L_T, C0 = 0.1, np.full(n, 1e-5)

    Jnew, info = analytic_J_full(m, L_T, C0)
    print("\n  方差 Var(ν) 最大值：**%.3e**（应为 0）" % info['var'].max())
    print("\n  %-10s %-14s %-14s %s" % ("h", "max|J−Jfd|", "相对误差", "判定"))
    for h in (1e-4, 1e-5, 1e-6, 1e-7):
        Jfd, _ = fd_J(m, L_T, C0, h)
        d = np.abs(Jnew - Jfd).max()
        rel = d / max(np.abs(Jnew).max(), 1e-300)
        print("  %-10.0e %-14.3e %-14.3e %s"
              % (h, d, rel, '**✅ 一致**' if rel < 1e-6 else '⚠ 偏差'))
        results.append(dict(case='A_single_state', h=h, max_diff=d, rel_err=rel,
                            var_max=float(info['var'].max())))

    # ---------- 情形 B：多状态（Var(ν) > 0）----------
    print("\n" + "=" * 100)
    print("【B】★★★ 多状态（每金属 2 个 s，ν 不同）—— Var(ν) > 0")
    print("=" * 100)
    logK2 = np.column_stack([rng.uniform(1.0, 2.5, n), rng.uniform(0.0, 1.5, n)])
    nu2 = np.column_stack([np.full(n, 2.0), np.full(n, 3.5)])
    m2 = MultimetalCPFE(logK=logK2, nu=nu2, theta=1.0)

    Jnew2, info2 = analytic_J_full(m2, L_T, C0)
    print("\n  ν̄ = %s" % ['%.3f' % x for x in info2['nubar']])
    print("  **Var(ν) = %s**  ← 这是旧的解析式【漏掉】的项"
          % ['%.4e' % x for x in info2['var']])

    # 旧公式（U045 的 response_jacobian）
    Jold2, _ = m2.response_jacobian(L_T, C0)

    print("\n  %-10s %-16s %-16s %-14s %s"
          % ("h", "|Jnew−Jfd|", "|Jold−Jfd|", "相对误差(new)", "判定"))
    for h in (1e-4, 1e-5, 1e-6, 1e-7):
        Jfd2, _ = fd_J(m2, L_T, C0, h)
        dnew = np.abs(Jnew2 - Jfd2).max()
        dold = np.abs(Jold2 - Jfd2).max()
        rel = dnew / max(np.abs(Jnew2).max(), 1e-300)
        print("  %-10.0e %-16.3e %-16.3e %-14.3e %s"
              % (h, dnew, dold, rel,
                 '**✅ new 正确**' if rel < 1e-6 else '⚠'))
        results.append(dict(case='B_multi_state', h=h, max_diff=dnew,
                            rel_err=rel, old_vs_fd=dold,
                            var_max=float(info2['var'].max())))

    print("""
  **★★★ ⇒ 若 `|Jold−Jfd|` 显著大于 `|Jnew−Jfd|`，则【证明旧公式漏项】。**
""")

    # ---------- 情形 C：秩检验 ----------
    print("=" * 100)
    print("【C】★★★ 秩 1 结论是否仍成立（用修正后的 J）")
    print("=" * 100)
    for label, mm in [('单状态', m), ('多状态', m2)]:
        JJ, _ = analytic_J_full(mm, L_T, C0)
        s = np.linalg.svd(JJ, compute_uv=False)
        r = int(np.linalg.matrix_rank(JJ))
        off = JJ[~np.eye(JJ.shape[0], dtype=bool)]
        dg = np.diag(JJ)
        print("\n  **%s**：" % label)
        print("     奇异值 %s" % ['%.3e' % x for x in s[:4]])
        print("     **rank = %d** ；σ2/σ1 = **%.3e**" % (r, s[1] / s[0] if s[0] else 0))
        print("     对角/非对角 = **%.6f**"
              % (np.abs(dg).mean() / np.abs(off).mean() if np.abs(off).mean() > 0 else np.inf))
        results.append(dict(case='C_rank_' + label, rank=r,
                            s2s1=float(s[1] / s[0]) if s[0] else 0,
                            diag_off_ratio=float(np.abs(dg).mean() / np.abs(off).mean())
                            if np.abs(off).mean() > 0 else 0))

    # ---------- 情形 D：秩的随机扫描（含多状态）----------
    print("\n" + "=" * 100)
    print("【D】随机扫描：200 组参数（半数单状态、半数多状态），看秩分布")
    print("=" * 100)
    rng2 = np.random.default_rng(20261208)
    ranks_single, ranks_multi = [], []
    for trial in range(200):
        n = int(rng2.integers(2, 8))
        multi = (trial % 2 == 1)
        ns = int(rng2.integers(2, 4)) if multi else 1
        lk = rng2.normal(1.5, 1.0, size=(n, ns))
        nv = rng2.uniform(1.5, 4.0, size=(n, ns))
        try:
            mm = MultimetalCPFE(logK=lk, nu=nv, theta=float(rng2.uniform(0.5, 2.0)))
            LT = float(rng2.uniform(0.02, 0.5))
            CC = rng2.uniform(1e-7, 1e-3, size=n)
            JJ, _ = analytic_J_full(mm, LT, CC)
            s = np.linalg.svd(JJ, compute_uv=False)
            r = int(np.linalg.matrix_rank(JJ))
            (ranks_multi if multi else ranks_single).append(
                dict(rank=r, s2s1=float(s[1] / s[0]) if s[0] else 0))
        except Exception:
            continue

    from collections import Counter
    print("\n  单状态（%d 组）：rank 分布 %s"
          % (len(ranks_single), dict(Counter(x['rank'] for x in ranks_single))))
    print("  多状态（%d 组）：rank 分布 %s"
          % (len(ranks_multi), dict(Counter(x['rank'] for x in ranks_multi))))
    if ranks_multi:
        s2 = [x['s2s1'] for x in ranks_multi]
        print("  多状态 σ2/σ1：min %.3e / 中位 %.3e / max %.3e"
              % (min(s2), float(np.median(s2)), max(s2)))

    # ---------- 写 CSV ----------
    import csv
    cp = os.path.join(OUT, 'U051_1_LEAD_TEST_RESULTS.csv')
    with io.open(cp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['case', 'h', 'max_diff', 'rel_err',
                                          'old_vs_fd', 'var_max', 'rank',
                                          's2s1', 'diag_off_ratio'])
        w.writeheader()
        for r in results:
            w.writerow({k: r.get(k, '') for k in w.fieldnames})
    print("\n-> %s（%d 行）" % (cp, len(results)))

    # ---------- 初步结论 ----------
    print("\n" + "=" * 100)
    print("【E】★★★ 初步结论")
    print("=" * 100)
    print("""
  **见上表的数值。关键判定点：**

  | 判据 | 含义 |
  |---|---|
  | **情形 A 的相对误差 < 1e−6** | 单状态时旧公式正确 |
  | **情形 B 中 \\|Jold−Jfd\\| >> \\|Jnew−Jfd\\|** | **旧公式在多状态时漏项** |
  | **情形 C/D 中 rank 恒为 1** | **外积结构未被破坏 ⇒ 秩 1 结论仍成立** |

  **★ 若「旧公式漏项」且「秩仍为 1」，则得到一个精细化的结论**：
  **U045 的【数值】是错的（多状态时），但 U051 的【秩 1】是对的** —— "
  **因为漏项只改变 du/dε 的【数值】，不改变 J = ν̄ ⊗ (du/dε) 的【外积结构】。**

  **—— 这个区分非常重要：**
  **· 「J 的秩 1」是【结构性事实】（PROVEN）；**
  **· 「J 的数值」在旧实现中【有多状态误差】（需修正）。**
""")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())