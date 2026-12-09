# -*- coding: utf-8 -*-
"""
competition.py — U387-A (A4)：多金属共享自由配体竞争求解器
=====================================================================================
CALIBER_CARD
  C  Context      : U387-A 的 A4 子项要求把单金属自洽求解器（equilibrium.py）推广到
                    **多金属共享同一自由配体池**的竞争体系。给定各金属的条件常数
                    K_{M,n}（n = 1..4）、初始水相总浓度 C0_M、总配体 L_T、相比 φ：
                        D_M   = Σ_n K_{M,n} L_f^n
                        C_{M,aq} = C0_M / (1 + φ D_M)
                        C_{M,n}  = K_{M,n} L_f^n C_{M,aq}
                        L_T   = L_f + Σ_M Σ_n n C_{M,n}
                    ★ 本模块在归一化变量 y = L_f/L_T 上做一维二分求根，
                      并**证明并实测**根的存在性与唯一性（g 严格单调增）。
                    ★ 无解 / 不收敛 / 残差超判据时**抛异常**，绝不静默截断。
  A  Assumption   : ①理想混合，活度系数并入条件常数 K′（故 K′ 非标准态 K°，见 C-06）；
                    ②相比 φ = V_org/V_aq 恒定，体积不随萃取改变；
                    ③初始金属全部在水相，且各金属互不形成混合配合物（无 M–N 异核物种）；
                    ④同一配体、同一 L_f（配体池完全共享，无区隔）；
                    ⑤单相内温度恒定 T = 298.15 K（本模块不含温度依赖）。
  L. Limitation   : ①K′ 为条件常数，含未分离活度系数项，**不得**当作 K° 使用；
                    ②无活度系数模型（γ± 在 3 M 介质显著偏离 1）；
                    ③忽略离子对、聚集、第三相；
                    ④不支持异核（M–N）混合配合物；
                    ⑤不支持 n > 4 或金属数 > 5（超出预注册范围，直接拒绝而非外推）；
                    ⑥"竞争"只经**配体池**发生；不含酸/稀释剂的竞争。
  I  Input        : 纯函数库，无外部文件、无网络、无随机数。
  B  Bounds       : 不写文件（CSV 由 scripts/u387/u387_a_competition_validate.py 产出）。
  E  Expectation  : 合法参数下归一化总配体守恒残差 |g(L_f)|/L_T ≤ 1e-10；
                    逐金属质量守恒 C0_M = C_aq + φ C_org 相对误差 ≤ 1e-14；
                    非法参数（K<0、n∉{1,2,3,4}、L_T≤0、φ≤0、C0<0、金属数∉[1,5]、
                    每金属物种数∉[1,4]、长度不匹配、非有限值）一律 ValueError；
                    不可解 / 不收敛一律 RuntimeError。
  R  Reproduce    : python tests/u387/test_competition.py
                    python scripts/u387/u387_a_competition_validate.py
=====================================================================================
"""
from __future__ import annotations

import numpy as np

__all__ = ['RESIDUAL_ACCEPT', 'MAX_METALS', 'MAX_SPECIES', 'ALLOWED_N',
           'species_distribution', 'total_ligand_residual', 'solve_competition',
           'solve_single_metal', 'ligand_dilution_factors', 'per_metal_balance',
           'validate_inputs']

#: 归一化守恒残差验收判据（预注册 U387 PREREGISTRATION.md 冻结值，**不得放宽**）
RESIDUAL_ACCEPT = 1e-10
#: 预注册支持范围：1–5 个金属，每个金属 1–4 个物种
MAX_METALS = 5
MAX_SPECIES = 4
#: 预注册允许的化学计量数（mol 配体 / mol 金属）
ALLOWED_N = (1.0, 2.0, 3.0, 4.0)


# ----------------------------------------------------------------------------
# 输入校验（对抗性：非法参数必须被拒绝，而不是被钳制或外推）
# ----------------------------------------------------------------------------
def _as_species(K, n, label):
    """把单个金属的 (K, n) 规整为等长一维数组并校验。"""
    K = np.atleast_1d(np.asarray(K, dtype=float)).ravel()
    n = np.atleast_1d(np.asarray(n, dtype=float)).ravel()
    if K.size != n.size:
        raise ValueError('%s: K and n must have the same length (got %d vs %d)'
                         % (label, K.size, n.size))
    if K.size < 1 or K.size > MAX_SPECIES:
        raise ValueError('%s: 1..%d species required, got %d'
                         % (label, MAX_SPECIES, K.size))
    if not np.all(np.isfinite(K)) or not np.all(np.isfinite(n)):
        raise ValueError('%s: K and n must be finite (got K=%r, n=%r)'
                         % (label, K.tolist(), n.tolist()))
    if np.any(K < 0.0):
        raise ValueError('%s: K must be >= 0 (got %r)' % (label, K.tolist()))
    for ni in n:
        if not any(abs(float(ni) - a) <= 1e-12 for a in ALLOWED_N):
            raise ValueError('%s: n must be one of 1,2,3,4 (got %r)'
                             % (label, float(ni)))
    return K, n


def validate_inputs(Ks, ns, C0s, LT, phi):
    """校验并规整全部输入；非法参数一律 ValueError。

    参数
    ----
    Ks, ns : 长度 = 金属数的序列，每项是该金属各物种的 K / n
    C0s    : 长度 = 金属数的序列，各金属初始水相总浓度
    LT     : 总配体浓度（>0）
    phi    : 相比 V_org/V_aq（>0）

    返回
    ----
    (K_list, n_list, C0, LT, phi) —— K_list/n_list 为 list[ndarray]，C0 为 ndarray
    """
    if Ks is None or ns is None or C0s is None:
        raise ValueError('Ks, ns, C0s must all be provided')
    Ks, ns, C0s = list(Ks), list(ns), list(C0s)
    m = len(Ks)
    if m != len(ns) or m != len(C0s):
        raise ValueError('Ks/ns/C0s must have equal length (one entry per metal): '
                         'got %d/%d/%d' % (m, len(ns), len(C0s)))
    if m < 1 or m > MAX_METALS:
        raise ValueError('1..%d metals required, got %d' % (MAX_METALS, m))

    K_list, n_list = [], []
    for i, (K, n) in enumerate(zip(Ks, ns)):
        Ki, ni = _as_species(K, n, 'metal[%d]' % i)
        K_list.append(Ki)
        n_list.append(ni)

    C0 = np.atleast_1d(np.asarray(C0s, dtype=float)).ravel()
    if C0.size != m:
        raise ValueError('C0s must have one scalar per metal (got %d vs %d)'
                         % (C0.size, m))
    if not np.all(np.isfinite(C0)):
        raise ValueError('C0s must be finite (got %r)' % C0.tolist())
    if np.any(C0 < 0.0):
        raise ValueError('C0_M must be >= 0 (got %r)' % C0.tolist())

    LT = float(LT)
    if not np.isfinite(LT) or LT <= 0.0:
        raise ValueError('LT > 0 required (got %r)' % (LT,))
    phi = float(phi)
    if not np.isfinite(phi) or phi <= 0.0:
        raise ValueError('phi > 0 required (got %r)' % (phi,))
    return K_list, n_list, C0, LT, phi


# ----------------------------------------------------------------------------
# 基本量
# ----------------------------------------------------------------------------
def species_distribution(Lf, K, n):
    """D_M = Σ_n K_{M,n} L_f^n（对自由配体 L_f 的多项式）。

    对 L_f 单调不减（K≥0, n>0）；L_f<0 视为 0（不产生负浓度）。
    """
    Lf = max(float(Lf), 0.0)
    D = 0.0
    for Ki, ni in zip(np.atleast_1d(np.asarray(K, dtype=float)),
                      np.atleast_1d(np.asarray(n, dtype=float))):
        D += float(Ki) * Lf ** float(ni)
    return D


def _metal_state(Lf, K, n, C0, phi):
    """给定 L_f，返回该金属的 (D, C_aq, C_org, 配体消耗, 各物种浓度)。"""
    Lf = max(float(Lf), 0.0)
    D = 0.0
    for Ki, ni in zip(K, n):
        D += float(Ki) * Lf ** float(ni)
    Caq = float(C0) / (1.0 + phi * D)
    Corg = D * Caq
    lig = 0.0
    species = []
    for Ki, ni in zip(K, n):
        # ★ 正是任务书给出的 C_{M,n} = K_{M,n} L_f^n C_{M,aq}
        C = float(Ki) * Lf ** float(ni) * Caq
        species.append(dict(n=float(ni), K=float(Ki), C=C))
        lig += float(ni) * C
    return D, Caq, Corg, lig, species


def _residual_raw(Lf, LT, C0, phi, K_list, n_list):
    """归一化总配体守恒残差 g(L_f)/L_T（**假定输入已校验**，供二分内循环用）。"""
    Lf = float(Lf)
    if Lf < 0.0:
        return float('inf')
    lig = 0.0
    for K, n, c0 in zip(K_list, n_list, C0):
        if c0 == 0.0:
            continue
        D = 0.0
        for Ki, ni in zip(K, n):
            D += float(Ki) * Lf ** float(ni)
        Caq = float(c0) / (1.0 + phi * D)
        for Ki, ni in zip(K, n):
            lig += float(ni) * float(Ki) * Lf ** float(ni) * Caq
    return (Lf + lig - LT) / LT


def total_ligand_residual(Lf, LT, C0s, phi, Ks, ns):
    """对外暴露的归一化总配体守恒残差（含输入校验）。

        g(L_f)/L_T = [ L_f + Σ_M Σ_n n K_{M,n} L_f^n C0_M/(1+φ D_M) − L_T ] / L_T

    L_f < 0 时返回 +inf（残差定义域只含 L_f ≥ 0）。
    """
    K_list, n_list, C0, LT, phi = validate_inputs(Ks, ns, C0s, LT, phi)
    return _residual_raw(Lf, LT, C0, phi, K_list, n_list)


# ----------------------------------------------------------------------------
# 求解器
# ----------------------------------------------------------------------------
def solve_competition(Ks, ns, C0s, LT, phi=1.0, tol=1e-14, maxiter=400):
    """多金属共享自由配体的自洽竞争解。

    存在性与唯一性（论证 + 数值证据）
    ---------------------------------
    记 g(L_f) = L_f + Σ_M ncons_M(L_f) − L_T，其中
        ncons_M(L_f) = Σ_n n K_{M,n} L_f^n · C0_M/(1+φ D_M(L_f))。
    ① g(0) = −L_T < 0（L_f=0 时全部 L_f^n = 0，故 ncons ≡ 0）；
    ② g(L_T) = Σ_M ncons_M(L_T) ≥ 0；
    ③ g 连续且**严格单调递增**：对单个金属，
         ncons_M = C0_M · u/(1+φD)，u = Σ n K L_f^n，D = Σ K L_f^n，
         d(ncons_M)/dL_f = C0_M [u'(1+φD) − φ u D'] / (1+φD)²，
       而 (Σ n²a_i)(Σ a_j) ≥ (Σ n_i a_i)²（Cauchy–Schwarz，a_i = K_i L_f^{n_i−1}）
       保证分子 ≥ 0；每个金属的贡献都 ≥ 0 ⇒ g' ≥ 1 > 0。
    ⇒ 在 [0, L_T] 上根存在且唯一，二分法必收敛。

    ★ 数值细节：二分在**归一化变量** y = L_f/L_T ∈ [0,1] 上进行，
      使停止判据是相对量，与 L_T 的绝对量级无关（U387-G 审查发现的坑：
      直接在 L_f 上二分时 L_f ~ 1e-15、L_T ~ 1e-3 的情形相对分辨率仅 ~10%，
      守恒残差可达 1.5e-2 并被静默接受）。

    异常
    ----
    ValueError   : 输入非法（见 validate_inputs）
    RuntimeError : g(L_T) < 0（无物理解）；或收敛后残差仍 > RESIDUAL_ACCEPT

    返回
    ----
    dict(Lf, D, Caq, Corg, metals, ligand_consumed_total, residual_normalized,
         iterations, method, LT, phi, C0, Lf_over_LT, saturated)
    """
    K_list, n_list, C0, LT, phi = validate_inputs(Ks, ns, C0s, LT, phi)
    m = len(K_list)

    # 平凡解：所有金属浓度为零 ⇒ 无金属消耗配体 ⇒ L_f = L_T
    if not np.any(C0 > 0.0):
        metals = [dict(index=i, K=K_list[i].tolist(), n=n_list[i].tolist(),
                       D=0.0, Caq=0.0, Corg=0.0, ligand_consumed=0.0,
                       species=[])
                  for i in range(m)]
        return dict(Lf=float(LT), D=[0.0] * m, Caq=[0.0] * m, Corg=[0.0] * m,
                    metals=metals, ligand_consumed_total=0.0,
                    residual_normalized=0.0, iterations=0, method='trivial',
                    LT=float(LT), phi=float(phi), C0=C0.tolist(),
                    Lf_over_LT=1.0, saturated=False)

    def _f_y(y):
        return _residual_raw(y * LT, LT, C0, phi, K_list, n_list)

    f_hi = _f_y(1.0)
    if f_hi < 0.0:
        # 数学上在合法参数下不可达（ncons ≥ 0）；保留为显式失败通道
        raise RuntimeError('no physical root: g(LT) < 0 (check parameters)')

    lo, hi = 0.0, 1.0
    it = 0
    for it in range(1, maxiter + 1):
        mid = 0.5 * (lo + hi)
        fm = _f_y(mid)
        if abs(fm) <= tol:
            lo = hi = mid
            break
        if fm < 0.0:
            lo = mid
        else:
            hi = mid
        if (hi - lo) <= 1e-16 * max(hi, 1e-300):
            break

    Lf = 0.5 * (lo + hi) * LT
    res = _residual_raw(Lf, LT, C0, phi, K_list, n_list)
    if not np.isfinite(res) or abs(res) > RESIDUAL_ACCEPT:
        # ★ 绝不静默截断：残差超判据必须显式失败
        raise RuntimeError(
            'conservation residual %.3e exceeds acceptance %.1e after %d '
            'iterations (LT=%r, phi=%r, C0=%r)'
            % (abs(res), RESIDUAL_ACCEPT, it, LT, phi, C0.tolist()))

    metals = []
    D_list, Caq_list, Corg_list = [], [], []
    lig_total = 0.0
    for i in range(m):
        D, Caq, Corg, lig, species = _metal_state(Lf, K_list[i], n_list[i],
                                                  C0[i], phi)
        D_list.append(D)
        Caq_list.append(Caq)
        Corg_list.append(Corg)
        lig_total += lig
        metals.append(dict(index=i, K=K_list[i].tolist(), n=n_list[i].tolist(),
                           D=D, Caq=Caq, Corg=Corg, ligand_consumed=lig,
                           species=species))

    return dict(Lf=float(Lf), D=D_list, Caq=Caq_list, Corg=Corg_list,
                metals=metals, ligand_consumed_total=float(lig_total),
                residual_normalized=float(abs(res)), iterations=int(it),
                method='bisection', LT=float(LT), phi=float(phi),
                C0=C0.tolist(), Lf_over_LT=float(Lf / LT),
                saturated=bool(Lf / LT < 1e-12))


def solve_single_metal(K, n, C0, LT, phi=1.0, **kwargs):
    """单金属特例（用于"单独存在"基准，与 equilibrium.solve_multi 应一致）。"""
    return solve_competition([K], [n], [C0], LT, phi=phi, **kwargs)


# ----------------------------------------------------------------------------
# 配体稀释（竞争的核心物理预言）
# ----------------------------------------------------------------------------
def ligand_dilution_factors(Ks, ns, C0s, LT, phi=1.0):
    """每个金属"共存 vs 单独"的 D 与 L_f 对比。

    物理断言（本模块的**关键可证伪预言**）：
        共存时 D_M 必须**低于**该金属单独存在时，
        因为其余金属消耗配体使 L_f 下降，而 D_M 对 L_f 单调不减。
    若实测出现 D_multi > D_alone，则是代码 bug（不是物理效应）。

    返回 list[dict(index, D_multi, D_alone, ratio, Lf_multi, Lf_alone)]
    """
    multi = solve_competition(Ks, ns, C0s, LT, phi=phi)
    Ks, ns, C0s = list(Ks), list(ns), list(C0s)
    out = []
    for i in range(len(Ks)):
        alone = solve_single_metal(Ks[i], ns[i], C0s[i], LT, phi=phi)
        # ★ 返回字典的 D 恒为 list（长度 = 金属数），单金属时取 [0]
        Dm, Da = multi['D'][i], alone['D'][0]
        out.append(dict(index=i, D_multi=Dm, D_alone=Da,
                        ratio=(Dm / Da if Da > 0 else float('nan')),
                        Lf_multi=multi['Lf'], Lf_alone=alone['Lf']))
    return out


def per_metal_balance(res):
    """逐金属质量守恒诊断：C0_M 应等于 C_aq + φ C_org。

    返回 list[dict(index, C0, total, rel_error)]
    """
    phi = res['phi']
    out = []
    for i, mt in enumerate(res['metals']):
        total = mt['Caq'] + phi * mt['Corg']
        c0 = res['C0'][i]
        rel = abs(total - c0) / c0 if c0 > 0 else abs(total)
        out.append(dict(index=i, C0=c0, total=total, rel_error=rel))
    return out
