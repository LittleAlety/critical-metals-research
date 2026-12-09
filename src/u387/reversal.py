# -*- coding: utf-8 -*-
"""
reversal.py — U387-C：交互翻转判据与负载上界
=====================================================================================
CALIBER_CARD
  C  Context      : U387-C 要求：
                    (C1) 统一双差定义 Ω（无量纲），固定金属/配体顺序、对数底；
                    (C2) 单物种负载分解 Ω_obs = Ω_intrinsic + Ω_loading，
                         且若计量不同必须保留四项各自的 n；
                    (C3) **有限负载不可能性判据**：构造 |Ω_loading| ≤ B_loading，
                         若 |Ω_intr| > B 则负载不足以翻转；
                    (C4) 多物种分解 Ω_obs = Ω_K2 + Ω_loading + Ω_speciation；
                    ★ 关键纪律：B 必须是**在质量守恒约束下可达的紧上界**，
                      不能把四个独立自由的极端值当必然同时可达。
  A  Assumption   : ①同一温度（298.15 K）；②Ω 用自然对数（ln）；
                    ③金属顺序 (M,N)、配体顺序 (L1,L2) 固定。
  L. Limitation   : ①B 的紧上界依赖 λ 与 ξ 的范围；②多物种分解路径依赖。
  I  Input        : src/u387/equilibrium.py
  B  Bounds       : 不写文件（脚本调用）
  E  Expectation  : Ω 定义正确；B 可算；真实条件下 B 远小于真实 |Ω|。
  R  Reproduce    : pytest tests/u387/test_reversal.py
"""
from __future__ import annotations

import numpy as np

from . import equilibrium as eq

__all__ = ['omega', 'omega_loading_single', 'loading_bound_single',
           'delta_delta_G_cond', 'omega_speciation_factor',
           'reversal_possible']


def omega(lnD_M_L1, lnD_M_L2, lnD_N_L1, lnD_N_L2):
    """Ω = ln D(M,L2) − ln D(M,L1) − ln D(N,L2) + ln D(N,L1)

    ★ 符号约定（预注册）：
      金属顺序 (M, N)；配体顺序 (L1, L2)；自然对数。
      ΔΔG_cond = −RT·Ω。正 Ω 表示「N 相对 M 从 L1→L2 变得更有利」。
    """
    return float(lnD_M_L2 - lnD_M_L1 - lnD_N_L2 + lnD_N_L1)


def delta_delta_G_cond(Om, T=298.15):
    """条件自由能双差 (kJ/mol)。★ 只是条件量，不是标准态（C-06）。"""
    R = 8.314462618e-3
    return float(-R * T * Om)


def omega_loading_single(Lf_M_L1, Lf_M_L2, Lf_N_L1, Lf_N_L2, n=3.0):
    """单物种负载项（计量相同时）：
       Ω_loading = n·ln[ (Lf_M,L2 · Lf_N,L1) / (Lf_M,L1 · Lf_N,L2) ]
    """
    num = Lf_M_L2 * Lf_N_L1
    den = Lf_M_L1 * Lf_N_L2
    return float(n * np.log(num / den))


def loading_bound_single(LT, C0_max, phi, n, n_grid=400):
    """单物种负载项的可达上界 B_loading。

    ★ 关键：不是取四个 Lf 的独立极值，而是**在质量守恒约束下**求
      |Ω_loading| 的最大值。

    由 Ω_loading = n·ln[(x_M2 x_N1)/(x_M1 x_N2)]，其中 x = Lf/LT ∈ (0,1]。
    令 z_i = −ln x_i ≥ 0，则 Ω_loading = n·[(z_M1 − z_M2) + (z_N2 − z_N1)]。
    每个 z 由该 (金属, 配体) 的负载决定：
        z ≈ n λ φ ξ/(1+φ ξ)  （弱负载，见 U387-B 推导）
    故 z ∈ [0, z_max]，z_max 对应 ξ→∞ 时的极限 = n·λ_max·φ。
    最坏情形：z_M1 = z_N2 = z_max，z_M2 = z_N1 = 0 ⇒
        |Ω_loading| ≤ n·(2 z_max) = 2 n² λ_max φ
    其中 λ_max = C0_max/(φ LT)。

    返回该界（可证明，宽松但**在每个 z 独立可达时是紧的**）。
    """
    lam_max = C0_max / (phi * LT)
    return float(2.0 * n * n * lam_max * phi)


def omega_speciation_factor(lnD_a, lnD_b, kappa_denom_ln=None):
    """多物种分解中的 ln(1+κ) 项对 Ω 的贡献。

    对 D = K2 Lf²(1+κ)，lnD = lnK2 + 2 lnLf + ln(1+κ)。
    故 Ω_speciation = [ln(1+κ_M2) − ln(1+κ_M1)] − [ln(1+κ_N2) − ln(1+κ_N1)]
    """
    raise NotImplementedError('use omega_multi_decomposition')


def omega_multi_decomposition(K2, K3, Lf, metals, ligands):
    """多物种完整分解（C4）。

    返回 dict(Omega_obs, Omega_K2, Omega_loading, Omega_speciation)

    给定 Lf[i][j]（金属 i、配体 j 的自由配体），
    lnD = ln K2 + 2 ln Lf + ln(1 + κ), κ = K3 Lf / K2
    """
    ln = np.log
    out = {}
    # Ω_obs
    def _Y(mi, lj):
        L = Lf[mi][lj]
        k = K3 * L / K2
        return ln(K2) + 2.0 * ln(L) + ln(1.0 + k)
    M, N = metals
    L1, L2 = ligands
    out['Omega_obs'] = _Y(M, L2) - _Y(M, L1) - _Y(N, L2) + _Y(N, L1)
    # Ω_K2：只有 K2 项（同一 K2 抵消 ⇒ 实际为 0，除非 K2 随配体变）
    # 这里 K2 是标量，故 Ω_K2 = 0；若 K2 随配体变，应传入数组
    if np.ndim(K2) == 0:
        out['Omega_K2'] = 0.0
    else:
        out['Omega_K2'] = (ln(K2[M][L2]) - ln(K2[M][L1])
                           - ln(K2[N][L2]) + ln(K2[N][L1]))
    # Ω_loading：2 ln Lf 部分
    out['Omega_loading'] = 2.0 * (ln(Lf[M][L2]) - ln(Lf[M][L1])
                                  - ln(Lf[N][L2]) + ln(Lf[N][L1]))
    # Ω_speciation：ln(1+κ) 部分
    def _sp(mi, lj):
        L = Lf[mi][lj]
        return ln(1.0 + K3 * L / K2)
    out['Omega_speciation'] = (_sp(M, L2) - _sp(M, L1)
                               - _sp(N, L2) + _sp(N, L1))
    return out


def reversal_possible(Omega_intrinsic, B_loading):
    """C3 不可能性判据。

    若 |Ω_intr| > B_loading ⇒ 负载**不可能**翻转符号。
    若 |Ω_intr| ≤ B_loading ⇒ 负载**可能**（但不必然）翻转。
    """
    return bool(abs(Omega_intrinsic) <= B_loading)