#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
cpfe_multimetal.py — U045：CPFE 多金属平衡求解器（重建版，不覆盖旧文件）
=====================================================================================
数学规格
--------
对每个金属 i，给定自由配体 l（mol/L，有机相基准）：

    D_i(l) = Σ_{s∈S_i} K_{i,s} · l^{ν_{i,s}}                 （式 1）
    f_i    = θ · D_i / (1 + θ · D_i)                          （式 2）
    ν̄_i    = (Σ_s K_{i,s} l^{ν_{i,s}} ν_{i,s}) / D_i           （式 3）

配体总衡算（对 l 求根）：

    F(l) = l + L_acid(l) + L_other(l) + (1/θ) Σ_i C_{i,0} f_i ν̄_i − L_T = 0   （式 4）

金属衡算：

    C_{i,aq} + θ C_{i,org} = C_{i,0},  C_{i,org} = D_i C_{i,aq}   （式 5）
  ⇒ C_{i,aq} = C_{i,0} / (1 + θ D_i),  C_{i,org} = D_i C_{i,aq}

响应矩阵（对金属进料的导数，隐函数定理）
------------------------------------
设 ε_j = ln C_{j,0}。对式 4 求全微分：

    (∂F/∂l) dl + Σ_j (∂F/∂ε_j) dε_j = 0
  ⇒ dl/dε_j = −(∂F/∂ε_j) / (∂F/∂l)

而 ln D_i 只通过 l 依赖进料：

    ∂ln D_i/∂ε_j = (∂ln D_i/∂ln l) · (dl/dε_j) · (1/l) … 需统一量纲

更干净的做法：设 u = ln l，则
    ∂lnD_i/∂u = ν̄_i                       （由式 1、3 直接得出）
    ∂F/∂u = l ∂F/∂l
    ∂F/∂ε_j = (1/θ) C_{j,0} f_j ν̄_j · (∂ln(C_{j,0} f_j ν̄_j)/∂ε_j)
            = (1/θ) C_{j,0} f_j ν̄_j · (1 − θ D_j f_j) / 1  … 见实现内注释

最终：J_ij = ∂lnD_i/∂ε_j = ν̄_i · (du/dε_j)

**这正是「共享自由配体」的数学表述**：所有金属的 D_i 通过【同一个 l】耦合。

CALIBER_CARD
  C  Context      : **U045 要重建 CPFE 多金属模型。旧 `cpfe_m1.py` 的四条缺陷已复核确认
                    （feed 未使用 / state 不接金属 / jacobian 是参数灵敏度 / metal_term 是标量求和）。**
                    **★ 本模块【不覆盖】旧文件，独立实现，并保留旧文件作为历史。**
  A  Assumption   : ①按上式的候选规格；②θ = V_org/V_aq，U040 取 θ=1；
                    ③状态集 S_i 可由调用方指定（默认每金属 1–3 个状态）。
  L  Limitation   : ①状态数与 K 的来源需在 U046 冻结；
                    ②未实现酸/其他库存的具体函数形式（留接口）。
  I  Input        : 无（库模块）
  B  Bounds       : 新建文件
  R  Reproduce    : python -c "import cpfe_multimetal"
"""
from typing import Callable, Dict, List, Optional, Sequence

import numpy as np
from scipy.optimize import brentq


class MultimetalCPFE:
    """多金属共享自由配体求解器。

    Parameters
    ----------
    logK : (n_metals, n_states) ndarray
        每金属每状态的自然对数形成常数。状态数不足的金属用 -inf 填充。
    nu : (n_metals, n_states) ndarray
        每金属每状态的配体计量数 ν_{i,s}。
    theta : float
        θ = V_org / V_aq。
    ligand_acid : callable(l) -> float
        酸结合的配体消耗（mol/L_org 基准）。
    ligand_other : callable(l) -> float
        其他库存（如相改性剂）的配体消耗。
    """

    def __init__(self, logK, nu, theta=1.0,
                 ligand_acid: Optional[Callable[[float], float]] = None,
                 ligand_other: Optional[Callable[[float], float]] = None):
        self.logK = np.atleast_2d(np.asarray(logK, float))
        self.nu = np.atleast_2d(np.asarray(nu, float))
        if self.logK.shape != self.nu.shape:
            raise ValueError("logK and nu must have the same shape")
        self.n_metals, self.n_states = self.logK.shape
        self.theta = float(theta)
        if self.theta <= 0:
            raise ValueError("theta must be positive")
        self.ligand_acid = ligand_acid or (lambda l: 0.0)
        self.ligand_other = ligand_other or (lambda l: 0.0)

        # ★★ U051.2 硬断言：配体数必须非负且至少一个为正。
        #
        # 为什么必须是【硬失败】而不是警告：
        #   response_jacobian 里有 Var_j(ν)/ν̄_j 项（U051.1 修正）。当 ν 变号时
        #   分母 ν̄_j → 0 而分子 Var_j(ν) ↛ 0 ⇒ 该项发散或爆到巨值。
        #   但【轻微】变号（如 ν = [2, -0.1]）产生的 Var/ν̄ ≈ 1.16，与
        #   正常值（ν = [2, 0.1] 时 0.86）【同量级，无法从数值上发现】。
        #   见 outputs/u051_2/U051_2_VARBAR_SINGULARITY.md。
        #
        # 化学依据：ν_{j,s} 是物种 s 携带的配体数。中性配合物 ML_n ⇒ ν = n ≥ 1；
        #   自由金属 M³⁺ ⇒ ν = 0。负 ν 意味着"该物种释放配体"，
        #   不对应任何配位化学物种。
        if not np.all(np.isfinite(self.nu)):
            raise ValueError("nu contains non-finite values: %s" % self.nu)
        if np.any(self.nu < 0.0):
            raise ValueError(
                "negative ligand number nu = %s. A species cannot release "
                "ligand; if you are modelling apparent negative nu (proton "
                "release / ligand hydrolysis), you must restructure the "
                "equilibrium rather than pass a negative nu, because "
                "Var(nu)/nu_bar becomes singular (U051.2)." % self.nu)
        if not np.any(self.nu > 0.0):
            raise ValueError(
                "all nu = 0: at least one species must bind ligand, "
                "otherwise nu_bar = 0 and Var(nu)/nu_bar is undefined.")

    # ---------------- 式 1–3 ----------------
    def D_and_nu_bar(self, l: float):
        """返回 (D 数组, ν̄ 数组, 权重 (n_metals,n_states))。"""
        l = max(float(l), 1e-300)
        lnl = np.log(l)
        with np.errstate(divide='ignore'):
            logw = self.logK + self.nu * lnl          # (n_m, n_s)
        # 每金属 logsumexp（沿状态轴）
        mx = np.max(logw, axis=1, keepdims=True)
        ex = np.exp(logw - mx)                        # (n_m, n_s)
        S = ex.sum(axis=1, keepdims=True)
        logD = (mx + np.log(S)).ravel()
        w = ex / S                                    # (n_m, n_s) 归一化权重
        D = np.exp(logD)
        nubar = (w * self.nu).sum(axis=1)
        return D, nubar, w

    def fractions(self, l: float):
        D, nubar, _ = self.D_and_nu_bar(l)
        f = self.theta * D / (1.0 + self.theta * D)
        return D, nubar, f

    # ---------------- 式 4 ----------------
    def ligand_balance(self, l: float, L_T: float, C0: np.ndarray) -> float:
        D, nubar, f = self.fractions(l)
        metal_term = float(np.sum(C0 * f * nubar)) / self.theta
        return (l + float(self.ligand_acid(l)) + float(self.ligand_other(l))
                + metal_term - L_T)

    def solve(self, L_T: float, C0: Sequence[float],
              tol: float = 1e-14) -> Dict:
        """对 l 求根，返回自由配体、D、ν̄、f、各相浓度与残差。"""
        C0 = np.asarray(C0, float)
        if L_T < 0:
            raise ValueError("L_T must be non-negative")
        if L_T == 0.0:
            D, nubar, f = self.fractions(0.0)
            return dict(l=0.0, D=np.zeros_like(C0), nubar=np.zeros(self.n_metals),
                        f=np.zeros_like(C0), C_aq=C0 * 0.0, C_org=C0 * 0.0,
                        residual=0.0, converged=True)

        lo = 0.0
        hi = float(L_T)
        # 括根：F(0) < 0；扩张 hi 直到 F(hi) > 0
        for _ in range(200):
            if self.ligand_balance(hi, L_T, C0) > 0:
                break
            hi *= 2.0
            if hi > L_T * 1e12:
                raise RuntimeError("failed to bracket free ligand")
        else:
            raise RuntimeError("failed to bracket free ligand")

        l = brentq(lambda x: self.ligand_balance(x, L_T, C0), lo, hi,
                   xtol=tol, rtol=tol, maxiter=2000)
        D, nubar, f = self.fractions(l)
        C_aq = C0 / (1.0 + self.theta * D)
        C_org = D * C_aq
        return dict(l=l, D=D, nubar=nubar, f=f, C_aq=C_aq, C_org=C_org,
                    residual=self.ligand_balance(l, L_T, C0), converged=True)

    # ---------------- 响应矩阵（隐函数定理）----------------
    def response_jacobian(self, L_T: float, C0: Sequence[float]):
        """解析 J_ij = ∂ ln D_i / ∂ ln C_{j,0}。

        ★★★ U051.1 修正（PLAN U 3.1，2026-12-08）：修了两个 bug
        ----------------------------------------------------------
        **bug 1：自耦合项被错误加进分母**
          旧版：du/dε_j = −(T_j/θ) / (∂F/∂u + (T_j/θ)(1−f_j)ν̄_j)
          错误：隐函数定理的分母 ∂F/∂u 是【在全部 ε 固定时】的偏导，
                它【不含】任何 ε_j 的项。加进去会让每个 j 有不同分母。
          实测：高负载（C0=5e-2）时相对误差 10.6%。

        **bug 2：漏掉 ν̄ 的状态依赖项**
          多状态时 ν̄_j = Σ_s w_{j,s} ν_{j,s} 依赖 l，故
            ∂ν̄_j/∂ln l = Σ_s w_{j,s}(ν_{j,s} − ν̄_j)² ≡ Var_j(ν)  （非零！）
          旧版用 ∂ln f_j/∂u = (1−f_j)·ν̄_j，漏了 Var_j(ν)/ν̄_j。

        **修正后的推导**（设 u = ln l, ε_j = ln C_{j,0}）：
          F = l + L_acid(l) + L_other(l) + (1/θ)Σ_j C_{j,0} f_j ν̄_j − L_T
          ∂F/∂u = l + l·L_acid' + l·L_other'
                  + (1/θ)Σ_j C_{j,0}·d(f_j ν̄_j)/du
                 = l + (1/θ)Σ_j T_j·[ν̄_j(1−f_j) + Var_j(ν)/ν̄_j]
          ∂F/∂ε_j|_{u固定} = T_j/θ
          du/dε_j = −(∂F/∂ε_j) / (∂F/∂u) = −(T_j/θ) / (∂F/∂u)
          J_ij = ν̄_i · du/dε_j

        **验证**（`scripts/u051_1/u051_1_fix_and_verify.py`，Richardson 外推的 FD）：
          单状态 C0=1e-5 → 相对误差 5.6e-7；C0=5e-2 → 3.1e-10
          多状态 C0=1e-5 → 3.2e-7；C0=5e-2 → 8.5e-11
          旧版高负载 10.6% → 修正后 ~1e-10

        **秩不变**：修正只改 du/dε 的数值，不改 J = ν̄ ⊗ (du/dε) 的外积结构
          ⇒ 秩恒为 1（单状态/多状态、低负载/高负载 均验证）。

        ★ 注意：L_acid / L_other 的导数项在默认零函数下为 0；若调用方提供
          非零的库存函数，需在 ligand_acid_deriv / ligand_other_deriv 中补上。
        """
        st = self.solve(L_T, C0)
        l, D, nubar, f = st['l'], st['D'], st['nubar'], st['f']
        C0 = np.asarray(C0, float)
        th = self.theta

        # ★ 状态权重的方差：Var_j(ν) = Σ_s w_js (ν_js − ν̄_j)²
        _, _, w = self.D_and_nu_bar(l)
        var = (w * (self.nu - nubar[:, None]) ** 2).sum(axis=1)
        # 保护：ν̄ 可能为 0（极端情形）
        var_term = var / np.maximum(np.abs(nubar), 1e-300)

        T_over_th = C0 * f * nubar / th                  # (n_m,) = T_j/θ

        # ★ 修正后的 ∂F/∂u（含 Var 项，不含任何 ε_j 项）
        dF_du = l + float(np.sum(T_over_th * (nubar * (1.0 - f) + var_term)))

        # ★ 隐函数定理：分母【只】是 ∂F/∂u
        if dF_du <= 0:
            raise RuntimeError('dF/du must be positive (got %r)' % dF_du)
        du_deps = -T_over_th / dF_du

        J = np.outer(nubar, du_deps)                     # (n_i, n_j)
        return J, st

    def response_jacobian_fd(self, L_T: float, C0: Sequence[float],
                             delta: float = 1e-6):
        """有限差分 J_ij，**逐个扰动 M_j，观察全部 lnD_i**。"""
        C0 = np.asarray(C0, float)
        n = C0.size
        base = self.solve(L_T, C0)
        lnD0 = np.log(base['D'])
        J = np.zeros((n, n))
        for j in range(n):
            Cp = C0.copy(); Cp[j] *= (1.0 + delta)
            Cm = C0.copy(); Cm[j] *= (1.0 - delta)
            lnDp = np.log(self.solve(L_T, Cp)['D'])
            lnDm = np.log(self.solve(L_T, Cm)['D'])
            d_eps = np.log(1.0 + delta) - np.log(1.0 - delta)
            J[:, j] = (lnDp - lnDm) / d_eps
        return J, base


if __name__ == '__main__':
    # 冒烟测试
    m = MultimetalCPFE(logK=[[1.0], [0.5], [-0.5]], nu=[[3.0], [3.0], [3.0]])
    st = m.solve(0.1, [1e-5, 1e-5, 1e-5])
    print("l =", st['l'], " D =", st['D'], " residual =", st['residual'])
    J, _ = m.response_jacobian(0.1, [1e-5, 1e-5, 1e-5])
    Jfd, _ = m.response_jacobian_fd(0.1, [1e-5, 1e-5, 1e-5])
    print("analytic J:\n", J)
    print("fd J:\n", Jfd)
    print("max |diff| =", np.abs(J - Jfd).max())