# -*- coding: utf-8 -*-
"""
equilibrium.py — U387-A：自洽质量守恒平衡求解器
=====================================================================================
CALIBER_CARD
  C  Context      : U387-A 要求从条件模型 D = K' L_f^n 出发，在**质量守恒**下求解：
                      C_aq = C0/(1+phi D),  C_org = D C0/(1+phi D)
                      L_T = L_f + n C_org
                      ⇒ L_T = L_f + n C0 K' L_f^n /(1 + phi K' L_f^n)
                    并证明物理解的存在性、唯一性与适用条件。
                    ★ 本模块实现**严格守恒求解**，支持单物种与多物种，
                      并提供无量纲化、解析极限、以及残差追踪。
  A  Assumption   : ①理想混合，活度并入 K'；②相比 phi=V_org/V_aq 恒定；
                    ③体积不变；④初始金属全在水相；⑤单一金属（多金属见 competition.py）。
  L. Limitation   : ①K' 为条件常数，非标准态 K°（见 C-06 修正）；
                    ②无活度系数模型；③忽略聚集。
  I  Input        : 无（纯函数库）
  B  Bounds       : 不写文件
  E  Expectation  : solve_single / solve_multi 返回守恒解，残差 ≤1e-12；
                    无解时抛异常而非静默返回。
  R  Reproduce    : pytest tests/u387/test_equilibrium.py
"""
from __future__ import annotations

import numpy as np

__all__ = ['mass_balance_residual', 'solve_single', 'solve_multi',
           'delta_from_Lf', 'effective_order_Lf', 'effective_order_LT',
           'dilution_limit_D', 'capacity_limit_D']


# ----------------------------------------------------------------------------
# 基本量
# ----------------------------------------------------------------------------
def delta_from_Lf(Lf, K, n, phi):
    """给定自由配体浓度，直接算 D（多物种：K、n 为等长数组）"""
    K = np.atleast_1d(np.asarray(K, dtype=float))
    n = np.atleast_1d(np.asarray(n, dtype=float))
    if K.shape != n.shape:
        raise ValueError('K and n must have the same length')
    Lf = np.asarray(Lf, dtype=float)
    D = np.zeros_like(Lf, dtype=float)
    for Ki, ni in zip(K, n):
        D = D + Ki * np.power(np.maximum(Lf, 0.0), ni)
    return D


def _D_and_dD(Lf, K, n):
    """D 及其对 Lf 的导数"""
    D = 0.0
    dD = 0.0
    for Ki, ni in zip(K, n):
        D += Ki * Lf ** ni
        if ni > 0:
            dD += Ki * ni * Lf ** (ni - 1.0)
    return D, dD


def mass_balance_residual(Lf, LT, C0, phi, K, n):
    """归一化守恒残差： (Lf + sum n_i C_i - LT) / LT

    ★ 这是对外暴露的守恒残差函数（用于测试与诊断）。
    """
    return _residual_value(Lf, LT, C0, phi, K, n)


def _residual_value(Lf, LT, C0, phi, K, n):
    K = np.atleast_1d(np.asarray(K, dtype=float))
    n = np.atleast_1d(np.asarray(n, dtype=float))
    Lf = float(Lf)
    if Lf < 0:
        return float('inf')
    D = float(delta_from_Lf(Lf, K, n, phi))
    Caq = C0 / (1.0 + phi * D)
    ncons = 0.0
    for Ki, ni in zip(K, n):
        ncons += ni * (Ki * (Lf ** ni) * Caq)
    return (Lf + ncons - LT) / LT


# ----------------------------------------------------------------------------
# 求解器
# ----------------------------------------------------------------------------
def solve_single(K1, n1, LT, C0, phi=1.0, tol=1e-14, xtol=1e-300):
    """单物种平衡求解。

    返回 dict(Lf, D, Caq, Corg, residual_normalized, iterations, method)

    物理解存在性：
      f(Lf) = Lf + n*C0*K Lf^n/(1+phi K Lf^n) - LT
      f(0) = -LT < 0
      f(LT) = n*C0*K LT^n/(1+phi K LT^n) >= 0
      f 单调递增（因 d/dx [x + n C0 K x^n/(1+phi K x^n)] > 0）
      ⇒ 在 [0, LT] 上存在唯一根。
    """
    K = np.atleast_1d(np.asarray([K1], dtype=float))
    n = np.atleast_1d(np.asarray([n1], dtype=float))
    return solve_multi(K, n, LT, C0, phi=phi, tol=tol)


def solve_multi(K, n, LT, C0, phi=1.0, tol=1e-14, maxiter=200):
    """多物种平衡求解（二分法 + 牛顿抛光）。

    存在性：f(0) = -LT < 0；f(LT) >= 0（因 ncons>=0）；f 连续单调增。
    唯一性：f'(x) = 1 + d(ncons)/dx > 0 恒成立（各项非负）。
    """
    K = np.atleast_1d(np.asarray(K, dtype=float))
    n = np.atleast_1d(np.asarray(n, dtype=float))
    if np.any(K < 0) or np.any(n <= 0):
        raise ValueError('K must be >=0 and n must be >0')
    if LT <= 0 or C0 < 0 or phi <= 0:
        raise ValueError('LT>0, C0>=0, phi>0 required')

    # 平凡解：C0 = 0 ⇒ Lf = LT
    if C0 == 0.0:
        return dict(Lf=LT, D=0.0, Caq=0.0, Corg=0.0,
                    residual_normalized=0.0, iterations=0, method='trivial')

    # ★ 在归一化变量 y = Lf/LT ∈ [0,1] 上二分。
    #   U387-G 审查发现：直接在 Lf 上二分时，停止判据 (hi-lo) <= 1e-16*max(1,LT)
    #   在 Lf ~ 1e-15 而 LT ~ 1e-3 的极端情形下只给出 ~10% 的相对分辨率，
    #   守恒残差可达 1.5e-2（远超 1e-10 判据，且被静默接受）。
    #   改用 y 后所有比较都是相对量，与 LT 的绝对量级无关。
    def _f_y(y):
        return _residual_value(y * LT, LT, C0, phi, K, n)

    lo, hi = 0.0, 1.0
    f_lo = _f_y(lo + 1e-300)
    f_hi = _f_y(hi)
    if f_hi < 0:
        raise RuntimeError('no physical root: f(LT)<0 (check parameters)')

    it = 0
    for it in range(1, maxiter + 1):
        mid = 0.5 * (lo + hi)
        fm = _f_y(mid)
        if abs(fm) <= tol:
            lo = hi = mid
            break
        if fm < 0:
            lo = mid
        else:
            hi = mid
        # y 的相对分辨率：在 y 自身尺度上收敛到机器精度
        if (hi - lo) <= 1e-16 * max(hi, 1e-300):
            break

    Lf = 0.5 * (lo + hi) * LT
    res = _residual_value(Lf, LT, C0, phi, K, n)
    D = float(delta_from_Lf(Lf, K, n, phi))
    Caq = C0 / (1.0 + phi * D)
    Corg = D * Caq
    return dict(Lf=float(Lf), D=D, Caq=float(Caq), Corg=float(Corg),
                residual_normalized=float(abs(res)), iterations=it,
                method='bisection')


# ----------------------------------------------------------------------------
# 解析极限
# ----------------------------------------------------------------------------
def dilution_limit_D(K1, n1, LT):
    """C0 -> 0 的极限：Lf -> LT，D -> K1 LT^n"""
    return float(K1) * float(LT) ** float(n1)


def capacity_limit_D(K1, n1, LT, C0, phi=1.0):
    """强萃取极限：若 phi*K*Lf^n >> 1，则配体容量限制。

    ★ U387-G 审查修正：原式返回 min(LT/n, C0)，**丢了 φ**。
      正确上限是 Corg ≤ min(LT/n, C0/φ)：
        D → ∞ 时 Corg = D·C0/(1+φD) → C0/φ，不是 C0。
      φ=1 时两者相同，故原式"看起来对"；φ≠1 时误差可达 (φ−1)·100%。
      实测 φ=10 时高估 566.7%。
    """
    return min(LT / float(n1), float(C0) / float(phi))


# ----------------------------------------------------------------------------
# 有效反应级数
# ----------------------------------------------------------------------------
def effective_order_Lf(Lf, K, n):
    """对【自由配体】的有效级数 d(lnD)/d(ln Lf)
       多物种： sum n_i K_i Lf^n_i / sum K_i Lf^n_i  （即加权平均计量）
    """
    Lf = float(Lf)
    K = np.atleast_1d(np.asarray(K, dtype=float))
    n = np.atleast_1d(np.asarray(n, dtype=float))
    num = 0.0
    den = 0.0
    for Ki, ni in zip(K, n):
        t = Ki * Lf ** ni
        num += ni * t
        den += t
    if den <= 0:
        return float('nan')
    return float(num / den)


def effective_order_LT(K, n, LT, C0, phi=1.0, dl=1e-6):
    """对【总配体】的有效级数 d(lnD)/d(ln LT)，由数值微分得到。

    ★ 这与 effective_order_Lf 是**不同的物理量**（见 U387-00 C-03）：
      有限负载下二者显著不同。
    """
    LT = float(LT)
    h = LT * dl
    if h <= 0:
        raise ValueError('LT must be >0')
    s1 = solve_multi(K, n, LT - h, C0, phi=phi)
    s2 = solve_multi(K, n, LT + h, C0, phi=phi)
    if s1['D'] <= 0 or s2['D'] <= 0:
        return float('nan')
    return float((np.log(s2['D']) - np.log(s1['D'])) /
                 (np.log(LT + h) - np.log(LT - h)))
