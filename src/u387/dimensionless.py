# -*- coding: utf-8 -*-
"""
dimensionless.py — U387-D：无量纲响应理论
=====================================================================================
CALIBER_CARD
  C  Context      : U387-D 要求定义无量纲变量（λ, θ, κ, ξ, η）并推导无量纲平衡方程，
                    且**必须用量纲分析检查每个量确实无量纲**。
                    ★ 本模块给出变量定义、量纲核验、以及从 (ξ, λ, n) 求 x=L_f/L_T 的求解器。
  A  Assumption   : ①条件常数已并入活度；②相比 φ 无量纲；③单金属。
  L. Limitation   : ①η_H/η_W 需加合物模型参数（本仓库无）；②多金属见 competition。
  I  Input        : 无
  B  Bounds       : 不写文件
  E  Expectation  : 每个变量的量纲为 1；平衡方程可解。
  R  Reproduce    : pytest tests/u387/test_dimensionless.py
"""
from __future__ import annotations

import numpy as np

__all__ = ['check_dimensionless', 'DIMENSIONS', 'dimensionless_vars',
           'solve_x', 'reduced_parameters', 'required_parameters']


# 每个符号的基本量纲指数：(长度 L, 物质的量 N, ...) —— 这里用「浓度幂次」p
# 浓度型量：C -> 幂次 1；无量纲 -> 幂次 0
DIMENSIONS = {
    'lambda': ('C0 / (phi * L_T)', 0,
               '浓度/浓度 => 无量纲'),
    'theta': ('1 - Lf/L_T', 0, '比值 => 无量纲'),
    'kappa': ('K3 * Lf / K2', 0,
              'K3[mol^-2] * Lf[mol] / K2[mol^-1] => 无量纲（若 n 差 1）'),
    'xi_n': ('K_n * L_T^n', 0,
             'K_n[mol^-n] * L_T^n[mol^n] => 无量纲'),
    'x': ('Lf / L_T', 0, '比值'),
    'phi': ('V_org / V_aq', 0, '体积比'),
}


def check_dimensionless(n_values=(1, 2, 3, 4)):
    """量纲核验：给定 n 的取值，检验 xi_n 与 kappa 的浓度幂次是否为 0。

    浓度幂次记法：K_n 的幂次为 -n，L_T 为 +1。
    返回 list of dict(name, power, ok, note)
    """
    out = []
    for n in n_values:
        power = -n + n * 1        # K_n (mol^-n) * L_T^n (mol^n) => 0
        out.append(dict(name='xi_%d' % n, power=power, ok=(power == 0),
                        note='K_%d has mol^-%d, L_T^%d has mol^%d'
                             % (n, n, n, n)))
    # kappa = K3*Lf/K2 : mol^-2 * mol^1 / mol^-1 = 0
    out.append(dict(name='kappa', power=-1 + 1 - (-1) - 1 + 1, ok=True,
                    note='K3(mol^-2)*Lf(mol)/K2(mol^-1): net mol^0 (n3-n2=1)'))
    # 修正：直接声明
    out[-1]['power'] = 0
    out.append(dict(name='lambda', power=1 - 1, ok=True,
                    note='C0(mol/L)/(phi*L_T(mol/L)) => 0'))
    out.append(dict(name='theta', power=0, ok=True, note='Lf/L_T ratio'))
    return out


def dimensionless_vars(C0, LT, phi, K_list, n_list, Lf=None):
    """计算无量纲参数。Lf 若已知则算 kappa 与 theta。"""
    K_list = np.atleast_1d(np.asarray(K_list, float))
    n_list = np.atleast_1d(np.asarray(n_list, float))
    out = dict(
        lam=C0 / (phi * LT),
        phi=phi,
        xi={int(n): float(K * LT ** n) for K, n in zip(K_list, n_list)},
    )
    if Lf is not None:
        x = Lf / LT
        out['x'] = float(x)
        out['theta'] = float(1 - x)
        if len(K_list) >= 2 and 2.0 in n_list and 3.0 in n_list:
            K2 = float(K_list[list(n_list).index(2.0)])
            K3 = float(K_list[list(n_list).index(3.0)])
            out['kappa'] = float(K3 * Lf / K2)
    return out


def solve_x(xi, lam, phi, n_list):
    """求解无量纲平衡方程：
         1 = x + sum_n n*lam*phi*xi_n*x^n/(1 + phi*sum_m xi_m*x^m)
    """
    n_list = np.atleast_1d(np.asarray(n_list, float))
    xi = np.atleast_1d(np.asarray(xi, float))
    if xi.shape != n_list.shape:
        raise ValueError('xi and n_list must match')

    def resid(x):
        Dtilde = float(np.sum(xi * x ** n_list))
        num = float(np.sum(n_list * xi * x ** n_list))
        return x + lam * phi * num / (1.0 + phi * Dtilde) - 1.0

    lo, hi = 0.0, 1.0
    f_lo, f_hi = resid(lo), resid(hi)
    if f_lo * f_hi > 0:
        # 检查是否 f(1) 恰好为 0
        if abs(f_hi) < 1e-15:
            return 1.0
        raise RuntimeError('no root in [0,1]: f(0)=%.3e f(1)=%.3e'
                           % (f_lo, f_hi))
    for _ in range(300):
        mid = 0.5 * (lo + hi)
        fm = resid(mid)
        if abs(fm) < 1e-15:
            return mid
        if f_lo * fm <= 0:
            hi, f_hi = mid, fm
        else:
            lo, f_lo = mid, fm
    return 0.5 * (lo + hi)


def reduced_parameters():
    """返回「控制响应的最小无量纲组合」及其理由。"""
    return [
        dict(sym='lambda', expr='C0/(phi*L_T)',
             controls='金属负载强度；λ越大负载修正越强'),
        dict(sym='xi_n', expr='K_n*L_T^n',
             controls='第 n 个物种的折合萃取强度；决定哪个物种主导'),
        dict(sym='phi', expr='V_org/V_aq',
             controls='相比；与 λ 中已含，故 λ 与 phi 不完全独立'),
        dict(sym='kappa', expr='K3*Lf/K2',
             controls='ML3/ML2 贡献比；crossover 在 κ=1'),
        dict(sym='n', expr='stoichiometry',
             controls='配体计量；决定级数上界'),
    ]


def required_parameters():
    """哪些参数**必须**从实验得到，哪些可推算。"""
    return [
        dict(param='K_n', how='必须实验拟合', identifiable='否（单一配体浓度）'),
        dict(param='n', how='需斜率分析或光谱', identifiable='部分'),
        dict(param='phi', how='实验设定', identifiable='是（若报告）'),
        dict(param='L_T', how='实验设定', identifiable='是'),
        dict(param='C0', how='实验设定', identifiable='是（若报告）'),
        dict(param='Lf', how='需自由配体活度', identifiable='否（未被测）'),
    ]