# -*- coding: utf-8 -*-
"""
model_family.py — U387-F：嵌套模型族 M0–M8（预测 ln D）
=====================================================================================
CALIBER_CARD
  C  Context      : U387-F 要求定义一个**嵌套**模型族 M0–M8，每个模型都从「预测 ln D」
                    出发，可算 Jacobian、Fisher 信息、profile likelihood。
                    ★ 族的分层逻辑（不是按化学直觉堆叠，而是按**可检验的机制增量**）：
                      M0/M1/M2  纯统计层：加性 / 内禀 Rank1 交互 / 内禀 Rank2 交互
                      M3        物理层：把 M1 的 lnK′ 送入**质量守恒**单物种求解器
                                （n 固定 = 3，闭式求解）—— 负载不是新增参数，
                                而是守恒律的强制后果 ⇒ **与 M1 参数个数相同**
                      M4        计量层：n 变为每个金属一个自由参数（n_i）
                      M5        物种层：n=2 与 n=3 共存，共享 Lf，外加 1 个
                                ln(K3/K2) 参数
                      M6        物种层 + 内禀 Rank2
                      M7        活度层：Debye–Hückel 型活度系数（1 参数）
                      M8        加合物层：酸加合物竞争消耗配体（+1 参数，含水的
                                情形被常数活度吸收 ⇒ 不可识别，见下）
                    ★ 关键设计：M7/M8 被写成对 (LT, C0) 的**同乘缩放**
                      s_ik = γ_ik / (1 + k_H·a_H,k)，代入守恒方程可得
                          LT_eff = s·LT,  C0_eff = s·C0
                      故 M5–M8 共用同一个求解核，差异只在 s 的取法。
                      这保证模型的**可比值性**（同一求解器、同一容差、同一残差定义）。

  A  Assumption   : ①理想混合（除 M7/M8 的活度修正）；②相比 φ 恒定；
                     ③体积不变；④初态金属全在水相；⑤温度 298.15 K；
                     ⑥无量纲/条件常数，非标准态（承接 U387-00 C-06）；
                     ⑦离子强度用 proxy I = 0.5·(C0 + LT)（本仓库无实测离子强度）。
  L. Limitation   : ①聚集（M5 之外）未建模；②水加合物被常数活度吸收，
                      与 M7 的 γ 不可分（这正是 M8 只有 ±1 参数的原因）；
                    ③M7 的 γ 依赖 proxy 离子强度，非实测；④无动力学。
  I  Input        : src/u387/equilibrium.py（参考守恒解，用于交叉验证）
  B  Bounds       : 不写文件（纯函数库）
  E  Expectation  : predict() 对全部 9 个模型给出有限 lnD；
                    **越界参数必须抛 ValueError，绝不静默截断**；
                    内部快速求解器与 equilibrium.solve_multi 一致到 1e-12。
  R  Reproduce    : python -c "from u387 import model_family as mf; mf._selftest()"
                    python tests/u387/test_model_family.py
=====================================================================================

参数化与规范（gauge）说明
--------------------------
★ 这是一个曾经出错、必须讲清楚的地方（U387-F 自查发现）。

若把 μ + a_i + b_j + T_ij 的参数全部自由，则存在**精确的规范自由度**。
对 Rank1（T = u vᵀ）共有 **5** 个：
    (1) μ 平移                                （1 维）
    (2) a_i 平移                              （1 维，吸收 μ 的冗余）
    (3) b_j 平移                              （1 维，吸收 μ 的冗余）
    (4) u_i → u_i + d·1   ⇒ d·v_j 只是列效应，可并入 b_j   （1 维）
    (5) v_j → v_j + e·1   ⇒ e·u_i 只是行效应，可并入 a_i   （1 维）
  再加标度 u→αu, v→v/α 已被 (4)(5) 一起吸收，需单独计 1 维。
  ⇒ Rank1 的有效交互参数 = I + J − 3（I=6,J=4 时为 7）。

★ 第一版实现只固定了 a_last=0, b_last=0, v_0=1，漏掉了 (4)(5)，
  于是 Jacobian 出现 2 个虚假零方向、jac_rank 比 n_params 少 2。
  **这是记账错误，不是物理不可识别。** 修正办法：改用**正交对比基**，
  从参数化上把 T 限制成「双中心化矩阵」，冗余自动消失：

      A : I×(I-1)，列张成 1⊥，AᵀA = I，1ᵀA = 0
      B : J×(J-1)，列张成 1⊥，BᵀB = I，1ᵀB = 0
      Rank1:  u = A ξ,  v = B η   ⇒ T = A (ξηᵀ) Bᵀ  （自动双中心化）
              标度规范 η_0 = 1 ⇒ 自由 (I-1) + (J-2)
      Rank2:  U = A Ξ,  V = B H   ⇒ T = A (ΞHᵀ) Bᵀ
              GL(2) 规范 H[0:2,:] = I2 ⇒ 自由 2(I-1) + 2(J-3)
      （要求 I≥2, 且 Rank2 要求 J≥3）

  这样 add 部分与交互部分线性正交，JᵀJ 不再有虚假近零方向，
  条件数反映的是**真正**的信息差异，而不是记账噪声。

因此：
  n_params()          = 规范固定后的自由参数个数（用于 Jacobian 秩判据）
  n_params_raw()      = 未固定时的朴素计数
  gauge_dim()         = raw − 自由 = 规范自由度（Rank1: 5，Rank2: 10）
"""
from __future__ import annotations

import numpy as np

__all__ = [
    'Design', 'Model', 'MODEL_IDS', 'ALL_MODELS', 'get_model',
    'numerical_jacobian', 'build_default_design', 'build_truth',
    'MODEL_LAYERS',
]

MODEL_IDS = ('M0', 'M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'M7', 'M8')

MODEL_LAYERS = {
    'M0': 'statistical: additive (no interaction)',
    'M1': 'statistical: intrinsic Rank1 multiplicative',
    'M2': 'statistical: intrinsic Rank2 multiplicative',
    'M3': 'physical: M1 + single-species loading, n fixed = 3 (closed form)',
    'M4': 'stoichiometry: M3 but n free per metal (n_i)',
    'M5': 'speciation: n=2 and n=3 coexisting, shared Lf',
    'M6': 'speciation + intrinsic Rank2',
    'M7': 'speciation + Debye-Huckel activity (1 param)',
    'M8': 'M7 + acid adduct competition (+1 param)',
}

# ---------------------------------------------------------------------------
# 参数边界（**硬边界**：越界即抛异常；这是 E. Expectation 的一部分）
# ---------------------------------------------------------------------------
BOUNDS = {
    'mu':     (-25.0, 25.0),
    'a':      (-20.0, 20.0),
    'b':      (-20.0, 20.0),
    'xi':     (-25.0, 25.0),
    'eta':    (-25.0, 25.0),
    'Xi':     (-25.0, 25.0),
    'Hf':     (-25.0, 25.0),
    'n':      (0.20, 8.0),
    'c0':     (-25.0, 25.0),
    'alpha':  (0.0, 5.0),
    'betaH':  (-40.0, 6.0),
}

_EPS_LOG = -745.0          # exp(-745) 仍在双精度正规数内


# ---------------------------------------------------------------------------
# 正交对比基（让加性部分与交互部分严格正交 ⇒ 规范自由度自动消失）
# ---------------------------------------------------------------------------
def contrast_basis(n):
    """返回 n×(n−1) 的列正交基 A，满足 AᵀA = I 且 1ᵀA = 0。

    做法：Helmert 型对比矩阵再按列归一化。A 的列在 1⊥ 里张满，
    因此 u = Aξ 与 v = Bη 的参数化**自动**双中心化，不会再出现
    「u 整体平移」「v 整体平移」那 2 个虚假零方向。
    """
    if n <= 1:
        return np.zeros((n, 0))
    H = np.zeros((n, n - 1))
    for k in range(n - 1):
        H[:k + 1, k] = 1.0
        H[k + 1, k] = -(k + 1)
    H /= np.sqrt((H ** 2).sum(axis=0, keepdims=True))
    return H


# ===========================================================================
# 设计对象
# ===========================================================================
class Design(object):
    """金属 × 条件 的设计矩阵。

    与「金属 × 配体身份」不同，这里把**条件**独立成一维：同一个配体身份可以有
    多个总配体浓度 LT（配体浓度序列）。这一点对 K_n 与 n 的可识别性是决定性的
    （见 U387_F_IDENTIFIABILITY.md §3.3）：若每个身份只有一个 LT，则 b_j 可以
    精确吸收 δ·ln LT 的位移，K 与 n 在低负载下完全退化。

    Parameters
    ----------
    metals : sequence[str], 长度 I
    ligand_names : sequence[str], 长度 J（配体**身份**数）
    cond_lig : array (K,) int，每个条件属于哪个配体身份
    C0 : array (I,) 每个金属的初始浓度 (M)
    LT : array (K,) 或标量，每个条件的总配体 (M)
    phi : array (K,) 或标量，相比 V_org/V_aq
    acid : array (K,) 或 None，水相酸浓度 (M)。M7/M8 需要。
    """

    __slots__ = ('metals', 'ligand_names', 'cond_lig', 'C0', 'LT', 'phi',
                 'acid', 'T')

    def __init__(self, metals, ligand_names, cond_lig, C0, LT, phi=1.0,
                 acid=None, T=298.15):
        metals = list(metals)
        ligand_names = list(ligand_names)
        I, J = len(metals), len(ligand_names)
        if I < 1 or J < 1:
            raise ValueError('design needs >=1 metal and >=1 ligand identity')
        cond_lig = np.asarray(cond_lig, dtype=int).ravel()
        K = cond_lig.size
        if K < 1:
            raise ValueError('design needs >=1 condition')
        if np.any(cond_lig < 0) or np.any(cond_lig >= J):
            raise ValueError('cond_lig index out of range')
        C0 = np.atleast_1d(np.asarray(C0, dtype=float)).ravel()
        if C0.size != I:
            raise ValueError('C0 must have length I=%d (got %d)' % (I, C0.size))
        LT = np.broadcast_to(np.atleast_1d(np.asarray(LT, float)),
                             (K,)).astype(float).copy()
        phi = np.broadcast_to(np.atleast_1d(np.asarray(phi, float)),
                              (K,)).astype(float).copy()
        if np.any(~np.isfinite(C0)) or np.any(C0 <= 0):
            raise ValueError('C0 must be finite and > 0')
        if np.any(~np.isfinite(LT)) or np.any(LT <= 0):
            raise ValueError('LT must be finite and > 0')
        if np.any(~np.isfinite(phi)) or np.any(phi <= 0):
            raise ValueError('phi must be finite and > 0')
        if acid is not None:
            acid = np.broadcast_to(np.atleast_1d(np.asarray(acid, float)),
                                   (K,)).astype(float).copy()
            if np.any(~np.isfinite(acid)) or np.any(acid <= 0):
                raise ValueError('acid must be finite and > 0 when given')
        self.metals = metals
        self.ligand_names = ligand_names
        self.cond_lig = cond_lig
        self.C0 = C0
        self.LT = LT
        self.phi = phi
        self.acid = acid
        self.T = float(T)

    # -- convenience -------------------------------------------------------
    @property
    def I(self):
        return len(self.metals)

    @property
    def J(self):
        return len(self.ligand_names)

    @property
    def K(self):
        return self.cond_lig.size

    def n_obs(self):
        return self.I * self.K

    def require_acid(self):
        if self.acid is None:
            raise ValueError('model M7/M8 need design.acid (acid concentration)')
        return self.acid

    def ionic_strength_proxy(self):
        """离子强度 proxy：I_ik = 0.5*(C0_i + LT_k)。

        ★ 这是**代理量**，不是实测离子强度。本仓库无离子强度数据（U386 台账）。
          在报告中必须标注；把它换成实测值会改变 M7 的 γ 与 M5 的相对证据权重。
        """
        return 0.5 * (self.C0[:, None] + self.LT[None, :])

    def subset_conditions(self, idx):
        idx = np.asarray(idx, dtype=int)
        return Design(self.metals, self.ligand_names, self.cond_lig[idx],
                      self.C0, self.LT[idx], self.phi[idx],
                      None if self.acid is None else self.acid[idx], self.T)

    def __repr__(self):
        return ('Design(I=%d metals, J=%d ligand identities, K=%d conditions, '
                'n_obs=%d)' % (self.I, self.J, self.K, self.n_obs()))


# ===========================================================================
# 内部快速守恒求解器（与 equilibrium.solve_multi 数学等价，仅更快）
# ===========================================================================
def _species_sums(lnK, n, w):
    """给定自由配体 w，返回 (D, S2, S3)，全部用 log-sum-exp 防止上溢。

    D  = Σ K_i w^{n_i}
    S2 = Σ n_i K_i w^{n_i}
    S3 = Σ n_i^2 K_i w^{n_i}
    """
    lnK = np.asarray(lnK, dtype=float).ravel()
    n = np.asarray(n, dtype=float).ravel()
    m = lnK.size
    if m == 0:
        return 0.0, 0.0, 0.0
    if w <= 0.0:
        return 0.0, 0.0, 0.0
    terms = lnK + n * np.log(w)
    terms = np.minimum(terms, 700.0)
    if not np.all(np.isfinite(terms)):
        raise ValueError('non-finite species term in equilibrium solve')
    mx = float(terms.max())
    if mx < _EPS_LOG:
        return 0.0, 0.0, 0.0
    e = np.exp(terms - mx)
    E0 = float(e.sum())
    E1 = float((n * e).sum())
    E2 = float((n * n * e).sum())
    pre = np.exp(mx)
    return pre * E0, pre * E1, pre * E2


def _solve_w(lnK, n, C0_eff, LT_eff, phi, tol=1e-15, maxiter=120):
    """解 h(w) = w + C0_eff·S2(w)/(1 + φ·D(w)) − LT_eff = 0，w ∈ (0, LT_eff]。

    h(0) = −LT_eff < 0；h(LT_eff) = LT_eff + 非负 − LT_eff ≥ 0；h 严格单调增
    （d/dw[w + C0·S2/(1+φD)] = 1 + C0·[S3(1+φD) − φS2²]/(w(1+φD)²) > 0，
     因为 S3·S1 ≥ S2² 的 Cauchy–Schwarz 形式成立且 1+φD > 0）。
    ⇒ 根存在且唯一（与 equilibrium.solve_multi 的存在性/唯一性论证一致）。
    """
    if LT_eff <= 0.0:
        raise ValueError('LT_eff must be > 0')
    lo, hi = 0.0, float(LT_eff)
    w = 0.5 * hi
    for _ in range(maxiter):
        D, S2, S3 = _species_sums(lnK, n, w)
        den = 1.0 + phi * D
        g = w + C0_eff * S2 / den - LT_eff
        if abs(g) <= tol * max(1.0, LT_eff):
            return w, D
        if g < 0.0:
            lo = w
        else:
            hi = w
        dg = 1.0
        if w > 0.0:
            dg = 1.0 + (C0_eff / w) * (S3 * den - phi * S2 * S2) / (den * den)
        if not np.isfinite(dg) or dg <= 0.0:
            dg = 1.0
        wn = w - g / dg
        if not np.isfinite(wn) or wn <= lo or wn >= hi:
            wn = 0.5 * (lo + hi)
        if wn <= 0.0:
            wn = 0.5 * (lo + hi)
        if abs(wn - w) <= 1e-17 * max(1.0, hi):
            w = wn
            break
        w = wn
    D, _, _ = _species_sums(lnK, n, w)
    return w, D


def _lnD_from_equilibrium(lnK, n, C0, LT, phi, scale):
    """在**质量守恒**下把条件常数 K_i 转为观测量 ln D（标量路径，作参照）。

    scale 与 (C0, LT) 的关系见模块头：M7/M8 的活度与加合物都被写成同乘缩放
        LT_eff = scale·LT,  C0_eff = scale·C0
    """
    if not np.isfinite(scale) or scale <= 0.0:
        raise ValueError('activity/adduct scale must be finite and > 0')
    _, D = _solve_w(np.asarray(lnK, float).ravel(), np.asarray(n, float).ravel(),
                    C0 * scale, LT * scale, phi)
    if not np.isfinite(D) or D <= 0.0:
        raise ValueError('non-physical D (<=0 or non-finite) at Lf solution')
    return float(np.log(D))


# ---------------------------------------------------------------------------
# 向量化守恒求解（一次解全部 (金属, 条件) 单元；数学与标量路径完全相同）
# ---------------------------------------------------------------------------
def _species_sums_vec(lnKarr, narr, w):
    """向量化版 _species_sums。

    lnKarr : (..., m)   诸物种的 ln K（已含活度/加合物缩放前的值）
    narr   : (..., m)   与 lnKarr 可广播的计量数
    w      : (...)      自由配体（或缩放后的 w）
    返回 (D, S2, S3)，形状 (...)
    """
    with np.errstate(divide='ignore', invalid='ignore'):
        lw = np.log(np.maximum(w, 1e-300))
    terms = lnKarr + narr * lw[..., None]
    terms = np.minimum(terms, 700.0)
    mx = terms.max(axis=-1)
    e = np.exp(terms - mx[..., None])
    E0 = e.sum(axis=-1)
    E1 = (narr * e).sum(axis=-1)
    E2 = (narr * narr * e).sum(axis=-1)
    pre = np.exp(np.minimum(mx, 700.0))
    return pre * E0, pre * E1, pre * E2


def _solve_w_vec(lnKarr, narr, C0_eff, LT_eff, phi, tol=1e-15, maxiter=200):
    """向量化牛顿求解 h(w)=0，返回 (w, D)，形状与 LT_eff 一致。"""
    lo = np.zeros_like(LT_eff)
    hi = LT_eff.astype(float).copy()
    w = 0.5 * hi
    for _ in range(maxiter):
        D, S2, S3 = _species_sums_vec(lnKarr, narr, w)
        den = 1.0 + phi * D
        g = w + C0_eff * S2 / den - LT_eff
        done = np.abs(g) <= tol * np.maximum(1.0, LT_eff)
        if np.all(done):
            break
        neg = g < 0.0
        lo = np.where(neg, w, lo)
        hi = np.where(neg, hi, w)
        dg = np.ones_like(w)
        pos = w > 0.0
        num = S3 * den - phi * S2 * S2
        dg = np.where(pos, 1.0 + (C0_eff / np.maximum(w, 1e-300))
                      * num / (den * den), 1.0)
        bad = (~np.isfinite(dg)) | (dg <= 0.0)
        dg = np.where(bad, 1.0, dg)
        wn = w - g / dg
        bad2 = (~np.isfinite(wn)) | (wn <= lo) | (wn >= hi)
        wn = np.where(bad2, 0.5 * (lo + hi), wn)
        wn = np.maximum(wn, 0.0)
        w = np.where(done, w, wn)
    D, _, _ = _species_sums_vec(lnKarr, narr, w)
    return w, D


# ===========================================================================
# 模型基类
# ===========================================================================
class Model(object):
    """单个模型。子类实现 _blocks() 与 _lnK_matrix() / _species()。"""

    mid = None
    name = ''
    description = ''
    layer = ''

    # ---- 参数布局 -------------------------------------------------------
    def _blocks(self, I, J):
        """返回 [(block_name, size), ...]，按平坦参数向量的顺序。"""
        raise NotImplementedError

    def _layout(self, I, J):
        out = []
        off = 0
        for nm, sz in self._blocks(I, J):
            out.append((nm, off, sz))
            off += sz
        return out, off

    def n_params_raw(self, I, J):
        return sum(sz for _, sz in self._blocks_raw(I, J))

    def gauge_dim(self, I, J):
        return self.n_params_raw(I, J) - self._layout(I, J)[1]

    # ---- 公共 API -------------------------------------------------------
    def n_params(self, design=None):
        if design is None:
            design = build_default_design()
        _, tot = self._layout(design.I, design.J)
        return int(tot)

    def param_names(self, design=None):
        if design is None:
            design = build_default_design()
        I, J = design.I, design.J
        lay, _ = self._layout(I, J)
        names = []
        for nm, off, sz in lay:
            if sz == 1:
                names.append(nm)
            else:
                names.extend(['%s[%d]' % (nm, k) for k in range(sz)])
        return names

    def bounds(self, design=None):
        if design is None:
            design = build_default_design()
        I, J = design.I, design.J
        lay, tot = self._layout(I, J)
        lo = np.empty(tot)
        hi = np.empty(tot)
        for nm, off, sz in lay:
            key = nm if nm in BOUNDS else nm.rstrip('0123456789')
            if key not in BOUNDS:
                raise KeyError('no bounds declared for block %r' % nm)
            l, h = BOUNDS[key]
            lo[off:off + sz] = l
            hi[off:off + sz] = h
        return lo, hi

    def param_scales(self, design=None):
        """固定的无量纲参数尺度（用于 J 白化；U062 规范要求）。

        ★ 全部参数本身已在 log / 计量单位下，数量级 O(1)–O(10)，
          故统一用 1.0 作为尺度，**不依赖真值**（避免用真值白化造成信息泄漏）。
        """
        if design is None:
            design = build_default_design()
        lay, tot = self._layout(design.I, design.J)
        s = np.empty(tot)
        for nm, off, sz in lay:
            s[off:off + sz] = 1.0
        return s

    # ---- 参数解码 -------------------------------------------------------
    def _decode(self, params, design):
        params = np.asarray(params, dtype=float).ravel()
        I, J = design.I, design.J
        lay, tot = self._layout(I, J)
        if params.size != tot:
            raise ValueError('%s: expected %d params, got %d'
                             % (self.mid, tot, params.size))
        return lay, params

    def check_params(self, params, design=None):
        """**硬边界检查**：越界/非有限即抛 ValueError（绝不静默截断）。"""
        if design is None:
            design = build_default_design()
        params = np.asarray(params, dtype=float).ravel()
        lo, hi = self.bounds(design)
        if params.size != lo.size:
            raise ValueError('%s: expected %d params, got %d'
                             % (self.mid, lo.size, params.size))
        bad = ~np.isfinite(params)
        if np.any(bad):
            k = int(np.argmax(bad))
            raise ValueError('%s: param %d is not finite' % (self.mid, k))
        low = params < lo
        high = params > hi
        if np.any(low) or np.any(high):
            k = int(np.argmax(low | high))
            raise ValueError(
                '%s: param %d (%s) = %.6g outside bounds [%.4g, %.4g]'
                % (self.mid, k, self.param_names(design)[k], params[k],
                   lo[k], hi[k]))
        return True

    # ---- 预测 -----------------------------------------------------------
    def predict(self, params, design):
        """返回 ln D 矩阵，形状 (I, K)。"""
        self.check_params(params, design)
        return self._predict(params, design)

    def _predict(self, params, design):
        raise NotImplementedError

    # ---- 参数向量的组装辅助 ---------------------------------------------
    def _get(self, lay, vec, name):
        for nm, off, sz in lay:
            if nm == name:
                return vec[off:off + sz]
        raise KeyError(name)

    def _lnK_matrix(self, lay, vec, design):
        """lnK_ij = mu + a_i + b_{lig} + Σ_r u_{r,i} V[lig, r]（含规范固定）。

        参数化（见模块头「规范」）：
          add:  mu (1) + a=(a_0..a_{I-2}, 0) (I-1) + b=(b_0..b_{J-2}, 0) (J-1)
                ⇒ 与对比基 A、B 的列空间严格正交，无虚假零方向。
          Rank1: u = A ξ (I-1)，v = B η (J-1)，η_0 = 1 固定 ⇒ 自由 (J-2)
                 交互参数 = (I-1) + (J-2)
          Rank2: U = A Ξ (I-1,2)，V = B H (J-1,2)，H[0:2,:] = I2 ⇒ 自由 2(J-3)
                 交互参数 = 2(I-1) + 2(J-3)     （要求 J ≥ 3）
        """
        I, J = design.I, design.J
        mu = float(self._get(lay, vec, 'mu')[0])
        a = np.concatenate([self._get(lay, vec, 'a'), [0.0]])       # (I,)
        b = np.concatenate([self._get(lay, vec, 'b'), [0.0]])       # (J,)
        li = design.cond_lig                                        # (K,)
        base = mu + a[:, None] + b[li][None, :]                     # (I,K)
        r = self._rank()
        if r == 0:
            return base
        if J < 2:
            raise ValueError(
                '%s: intrinsic interaction needs >= 2 ligand identities, got '
                'J=%d. With a single ligand identity la interaction is exactly '
                'absorbed by the ligand main effect b (structurally not '
                'identifiable), so this design cannot identify the model.'
                % (self.mid, J))
        A = contrast_basis(I)                                       # (I, I-1)
        B = contrast_basis(J)                                       # (J, J-1)
        if r == 1:
            xi = self._get(lay, vec, 'xi')                          # (I-1,)
            eta_f = self._get(lay, vec, 'eta')                      # (J-2,)
            eta = np.concatenate([[1.0], eta_f])                    # (J-1,)
            u = A @ xi                                             # (I,)
            v = B @ eta                                            # (J,)
            T = u[:, None] * v[li][None, :]
            return base + T
        # r == 2
        if J < 3:
            raise ValueError('intrinsic Rank2 needs >= 3 ligand identities')
        Xi = self._get(lay, vec, 'Xi').reshape(I - 1, 2)            # (I-1,2)
        nf = 2 * (J - 3)
        H = np.zeros((J - 1, 2))
        H[0, 0] = 1.0
        H[1, 1] = 1.0
        if nf > 0:
            H[2:, :] = self._get(lay, vec, 'Hf').reshape(J - 3, 2)
        U = A @ Xi                                                 # (I,2)
        V = B @ H                                                  # (J,2)
        T = (U[:, 0][:, None] * V[li, 0][None, :]
             + U[:, 1][:, None] * V[li, 1][None, :])
        return base + T

    # ---- 子类需覆盖的机制开关 -------------------------------------------
    def _has_interaction(self):
        return self._rank() > 0

    def _rank(self):
        return 0

    def _species(self, lay, vec, design):
        """返回每金属/条件的 (lnK list, n list) 之外的一切，由子类实现 predictor。"""
        raise NotImplementedError

    # ---- 便捷：平坦真值向量的名字化视图 ---------------------------------
    def to_dict(self, params, design=None):
        if design is None:
            design = build_default_design()
        lay, vec = self._decode(params, design)
        return {nm: vec[off:off + sz].copy() for nm, off, sz in lay}


# ---------------------------------------------------------------------------
# M0：加性（无交互）
# ---------------------------------------------------------------------------
class _M0(Model):
    mid = 'M0'
    name = 'additive, no interaction'
    layer = MODEL_LAYERS['M0']

    def _blocks(self, I, J):
        return [('mu', 1), ('a', I - 1), ('b', J - 1)]

    def _blocks_raw(self, I, J):
        return [('mu', 1), ('a', I), ('b', J)]

    def _predict(self, params, design):
        lay, vec = self._decode(params, design)
        return self._lnK_matrix(lay, vec, design)


# ---------------------------------------------------------------------------
# M1 / M2：内禀 Rank1 / Rank2
# ---------------------------------------------------------------------------
class _M1(Model):
    mid = 'M1'
    name = 'intrinsic Rank1 multiplicative'
    layer = MODEL_LAYERS['M1']

    def _blocks(self, I, J):
        return [('mu', 1), ('a', I - 1), ('b', J - 1),
                ('xi', I - 1), ('eta', max(J - 2, 0))]

    def _blocks_raw(self, I, J):
        return [('mu', 1), ('a', I), ('b', J), ('u1', I), ('v1', J)]

    def _rank(self):
        return 1

    def _predict(self, params, design):
        lay, vec = self._decode(params, design)
        return self._lnK_matrix(lay, vec, design)


class _M2(Model):
    mid = 'M2'
    name = 'intrinsic Rank2 multiplicative'
    layer = MODEL_LAYERS['M2']

    def _blocks(self, I, J):
        if J < 3:
            raise ValueError('M2 needs at least 3 ligand identities')
        return [('mu', 1), ('a', I - 1), ('b', J - 1),
                ('Xi', 2 * (I - 1)), ('Hf', 2 * (J - 3))]

    def _blocks_raw(self, I, J):
        return [('mu', 1), ('a', I), ('b', J), ('u1', I), ('u2', I),
                ('v1', J), ('v2', J)]

    def _rank(self):
        return 2

    def _predict(self, params, design):
        lay, vec = self._decode(params, design)
        return self._lnK_matrix(lay, vec, design)


# ---------------------------------------------------------------------------
# 物理层公共：把 lnK 矩阵送入守恒求解器
# ---------------------------------------------------------------------------
class _EquilibriumModel(Model):
    """M3–M8 的公共预测核。

    子类实现 _species_matrix(lay, vec, design) -> (lnK_spec, n_spec, scale)
      lnK_spec : (I, K, m) 各物种的条件 ln K
      n_spec   : (m,) 或可广播到 (I,K,m)
      scale    : (I,K) 或标量，活度/加合物同乘缩放
    """

    def _has_interaction(self):
        return True

    def _predict(self, params, design):
        lay, vec = self._decode(params, design)
        lnK_spec, n_spec, scale = self._species_matrix(lay, vec, design)
        I, K = design.I, design.K
        lnK_spec = np.asarray(lnK_spec, dtype=float).reshape(I, K, -1)
        m = lnK_spec.shape[2]
        n_spec = np.asarray(n_spec, dtype=float)
        if n_spec.size == m:
            narr = np.broadcast_to(n_spec, (I, K, m))
        else:
            narr = np.broadcast_to(n_spec, (I, K, m))
        scale = np.asarray(scale, dtype=float)
        if scale.ndim == 0:
            scale = np.full((I, K), float(scale))
        scale = np.broadcast_to(scale, (I, K))
        if np.any(scale <= 0.0):
            raise ValueError('%s: activity/adduct scale must be > 0' % self.mid)
        C0e = design.C0[:, None] * scale
        LTe = design.LT[None, :] * scale
        phi = np.broadcast_to(design.phi, (K,))[None, :]
        w, D = _solve_w_vec(lnK_spec, narr, C0e, LTe, phi)
        if np.any(~np.isfinite(D)) or np.any(D <= 0.0):
            raise ValueError('%s: non-physical D at equilibrium solution'
                             % self.mid)
        return np.log(D)

    def _species_matrix(self, lay, vec, design):
        raise NotImplementedError


class _M3(_EquilibriumModel):
    mid = 'M3'
    name = 'M1 + single-species loading, n = 3 fixed'
    layer = MODEL_LAYERS['M3']
    n_fixed = 3.0

    def _blocks(self, I, J):
        return [('mu', 1), ('a', I - 1), ('b', J - 1),
                ('xi', I - 1), ('eta', max(J - 2, 0))]

    def _blocks_raw(self, I, J):
        return [('mu', 1), ('a', I), ('b', J), ('u1', I), ('v1', J)]

    def _rank(self):
        return 1

    def _species_matrix(self, lay, vec, design):
        I, K = design.I, design.K
        lnK = self._lnK_matrix(lay, vec, design)
        return lnK.reshape(I, K, 1), np.array([self.n_fixed]), 1.0


class _M4(_EquilibriumModel):
    mid = 'M4'
    name = 'M1 + single-species loading, n free per metal'
    layer = MODEL_LAYERS['M4']

    def _blocks(self, I, J):
        return [('mu', 1), ('a', I - 1), ('b', J - 1),
                ('xi', I - 1), ('eta', max(J - 2, 0)), ('n', I)]

    def _blocks_raw(self, I, J):
        return [('mu', 1), ('a', I), ('b', J), ('u1', I), ('v1', J), ('n', I)]

    def _rank(self):
        return 1

    def _species_matrix(self, lay, vec, design):
        I, K = design.I, design.K
        lnK = self._lnK_matrix(lay, vec, design)
        nvec = self._get(lay, vec, 'n')
        return lnK.reshape(I, K, 1), nvec[:, None, None], 1.0


class _M5(_EquilibriumModel):
    mid = 'M5'
    name = 'two species n=2,3 sharing Lf'
    layer = MODEL_LAYERS['M5']

    def _blocks(self, I, J):
        return [('mu', 1), ('a', I - 1), ('b', J - 1),
                ('xi', I - 1), ('eta', max(J - 2, 0)), ('c0', 1)]

    def _blocks_raw(self, I, J):
        return [('mu', 1), ('a', I), ('b', J), ('u1', I), ('v1', J), ('c0', 1)]

    def _rank(self):
        return 1

    def _species_matrix(self, lay, vec, design):
        I, K = design.I, design.K
        lnK2 = self._lnK_matrix(lay, vec, design)
        c0 = float(self._get(lay, vec, 'c0')[0])
        lnK_spec = np.stack([lnK2, lnK2 + c0], axis=-1)
        return lnK_spec, np.array([2.0, 3.0]), 1.0


class _M6(_EquilibriumModel):
    mid = 'M6'
    name = 'two species n=2,3 + intrinsic Rank2'
    layer = MODEL_LAYERS['M6']

    def _blocks(self, I, J):
        if J < 3:
            raise ValueError('M6 needs at least 3 ligand identities')
        return [('mu', 1), ('a', I - 1), ('b', J - 1),
                ('Xi', 2 * (I - 1)), ('Hf', 2 * (J - 3)), ('c0', 1)]

    def _blocks_raw(self, I, J):
        return [('mu', 1), ('a', I), ('b', J), ('u1', I), ('u2', I),
                ('v1', J), ('v2', J), ('c0', 1)]

    def _rank(self):
        return 2

    def _species_matrix(self, lay, vec, design):
        I, K = design.I, design.K
        lnK2 = self._lnK_matrix(lay, vec, design)
        c0 = float(self._get(lay, vec, 'c0')[0])
        return np.stack([lnK2, lnK2 + c0], axis=-1), np.array([2.0, 3.0]), 1.0


class _M7(_EquilibriumModel):
    mid = 'M7'
    name = 'two species + Debye-Huckel activity (1 param)'
    layer = MODEL_LAYERS['M7']

    def _blocks(self, I, J):
        return [('mu', 1), ('a', I - 1), ('b', J - 1),
                ('xi', I - 1), ('eta', max(J - 2, 0)), ('c0', 1), ('alpha', 1)]

    def _blocks_raw(self, I, J):
        return [('mu', 1), ('a', I), ('b', J), ('u1', I), ('v1', J),
                ('c0', 1), ('alpha', 1)]

    def _rank(self):
        return 1

    @staticmethod
    def _gamma(alpha, ionic):
        """ln γ = −α·√I/(1+√I) 的 Debye–Hückel 型（把 A·z² 并入 α）。

        α=0 ⇒ γ=1 ⇒ 严格退化为 M5（自检 [4] 验证）。
        """
        s = np.sqrt(np.maximum(np.asarray(ionic, dtype=float), 0.0))
        return np.exp(-alpha * s / (1.0 + s))

    def _species_matrix(self, lay, vec, design):
        I, K = design.I, design.K
        lnK2 = self._lnK_matrix(lay, vec, design)
        c0 = float(self._get(lay, vec, 'c0')[0])
        alpha = float(self._get(lay, vec, 'alpha')[0])
        g = self._gamma(alpha, design.ionic_strength_proxy())
        return np.stack([lnK2, lnK2 + c0], axis=-1), np.array([2.0, 3.0]), g


class _M8(_M7):
    mid = 'M8'
    name = 'M7 + acid/water adduct competition (+1 param)'
    layer = MODEL_LAYERS['M8']

    def _blocks(self, I, J):
        return [('mu', 1), ('a', I - 1), ('b', J - 1),
                ('xi', I - 1), ('eta', max(J - 2, 0)), ('c0', 1),
                ('alpha', 1), ('betaH', 1)]

    def _blocks_raw(self, I, J):
        return [('mu', 1), ('a', I), ('b', J), ('u1', I), ('v1', J),
                ('c0', 1), ('alpha', 1), ('betaH', 1)]

    def _species_matrix(self, lay, vec, design):
        I, K = design.I, design.K
        lnK2 = self._lnK_matrix(lay, vec, design)
        c0 = float(self._get(lay, vec, 'c0')[0])
        alpha = float(self._get(lay, vec, 'alpha')[0])
        betaH = float(self._get(lay, vec, 'betaH')[0])
        acid = design.require_acid()
        g = self._gamma(alpha, design.ionic_strength_proxy())
        # 酸加合物 HL：LT = Lf(1 + k_H a_H) + Σ n_i C_i,org ⇒ 同乘缩放
        # s = γ / (1 + k_H a_H)。β_H → −∞ 时 k_H → 0 ⇒ 退化为 M7（严格嵌套）。
        kH = float(np.exp(min(betaH, 700.0)))
        adm = 1.0 + kH * np.asarray(acid, dtype=float)[None, :]
        return (np.stack([lnK2, lnK2 + c0], axis=-1), np.array([2.0, 3.0]),
                g / adm)


ALL_MODELS = {
    'M0': _M0(), 'M1': _M1(), 'M2': _M2(), 'M3': _M3(), 'M4': _M4(),
    'M5': _M5(), 'M6': _M6(), 'M7': _M7(), 'M8': _M8(),
}


def get_model(mid):
    try:
        return ALL_MODELS[mid]
    except KeyError:
        raise KeyError('unknown model id %r (choose from %s)'
                       % (mid, ', '.join(MODEL_IDS)))


# ===========================================================================
# 默认设计 / 真值
# ===========================================================================
DEFAULT_METALS = ['Nd', 'Sm', 'Eu', 'Gd', 'Dy', 'Lu']
DEFAULT_LIGANDS = ['D2EHPA', 'PC88A', 'C272', 'C923']
DEFAULT_LT_LEVELS = (0.02, 0.05, 0.10, 0.20, 0.50)


def build_default_design(metals=None, ligands=None, lt_levels=None,
                         C0=5.0e-4, phi=1.0, acid=1.0):
    """默认设计：6 金属 × 4 配体身份 × 5 个总配体浓度 = 20 条件 = 120 观测。

    ★ 每个配体身份内**有 5 个 LT 水平**——这是 n 可识别的必要条件
      （若每个身份只有一个 LT，b_j 可精确吸收 δ·ln LT，见 §3.3）。
    """
    metals = list(DEFAULT_METALS if metals is None else metals)
    ligands = list(DEFAULT_LIGANDS if ligands is None else ligands)
    lt_levels = tuple(DEFAULT_LT_LEVELS if lt_levels is None else lt_levels)
    cond_lig = []
    LT = []
    for j in range(len(ligands)):
        for lt in lt_levels:
            cond_lig.append(j)
            LT.append(lt)
    I = len(metals)
    C0arr = np.full(I, float(C0)) if np.ndim(C0) == 0 else np.asarray(C0, float)
    return Design(metals, ligands, cond_lig, C0arr, np.asarray(LT, float),
                  phi=phi, acid=acid)


def build_truth(mid, design=None, seed=20261209, loading='moderate'):
    """构造一个**确定性的合成真值**参数向量（供 Jacobian / recovery 共用）。

    loading 只影响 M3–M8 的中心量级（通过 μ），不改变模型结构：
      'low'      μ 使 ξ ≪ 1（λ→0 本质等价区）
      'moderate' 中等萃取（文献量级：D ~ 1–100）
      'high'     强萃取（D ~ 1e3–1e6，负载最强）
    """
    rng = np.random.RandomState(seed + 17 * MODEL_IDS.index(mid))
    if design is None:
        design = build_default_design()
    I, J = design.I, design.J
    m = ALL_MODELS[mid]
    lay, tot = m._layout(I, J)
    v = np.zeros(tot)
    mu_level = {'low': -6.0, 'moderate': 2.0, 'high': 9.0}[loading]
    # 金属效应：轻稀土 → 重稀土 递减（Nd 最高，Lu 最低），幅度 ~3 ln 单位
    a = np.linspace(1.2, -1.8, I)[:-1]
    b = rng.uniform(-0.6, 0.6, J - 1) if J > 1 else np.zeros(0)
    A = contrast_basis(I)
    Bm = contrast_basis(J)
    # 交互强度：在对比基坐标下给 O(1) 量级的系数
    xi = rng.uniform(0.5, 1.5, max(I - 1, 0))
    eta = rng.uniform(-0.8, 0.8, max(J - 2, 0)) if J > 2 else np.zeros(0)
    if eta.size:
        eta = eta * 0.9
    Xi = rng.uniform(-0.9, 0.9, (max(I - 1, 0), 2)) * 0.75
    Hf = rng.uniform(-0.8, 0.8, (max(J - 3, 0), 2)) * 0.75
    for nm, off, sz in lay:
        if nm == 'mu':
            v[off] = mu_level
        elif nm == 'a':
            v[off:off + sz] = a
        elif nm == 'b':
            v[off:off + sz] = b
        elif nm == 'xi':
            v[off:off + sz] = xi
        elif nm == 'eta':
            v[off:off + sz] = eta
        elif nm == 'Xi':
            v[off:off + sz] = Xi.ravel()
        elif nm == 'Hf':
            v[off:off + sz] = Hf.ravel()
        elif nm == 'n':
            v[off:off + sz] = rng.uniform(1.8, 3.6, sz)
        elif nm == 'c0':
            # ln(K3/K2)：在 LT~0.1 M 处让 ML3 份额 ~ 30%
            v[off] = 1.6
        elif nm == 'alpha':
            v[off] = 0.35
        elif nm == 'betaH':
            v[off] = -2.2
        else:
            raise KeyError('no truth rule for block %r' % nm)
    m.check_params(v, design)
    return v


# ===========================================================================
# 数值 Jacobian（中心差分）
# ===========================================================================
def numerical_jacobian(model, params, design, step=1e-6, rel=True):
    """∂ lnD / ∂θ 的**中心差分**数值 Jacobian，形状 (n_obs, n_params)。

    步长：h_k = step·max(|θ_k|, 1.0)（相对步长，兼顾 O(1) 与 O(10) 参数）。
    中心差分使截断误差为 O(h²)，在光滑的平衡解上可把噪声地板压到 ~1e-11
    相对量级，从而让 σ_i/σ_0 > 1e-8 的秩判据有足够安全裕度。
    """
    params = np.asarray(params, dtype=float).ravel()
    model.check_params(params, design)
    y0 = model.predict(params, design).ravel()
    n = params.size
    Jm = np.empty((y0.size, n))
    for k in range(n):
        h = step * max(abs(params[k]), 1.0) if rel else step
        if h == 0.0:
            h = step
        pp = params.copy()
        pm = params.copy()
        pp[k] += h
        pm[k] -= h
        lo, hi = model.bounds(design)
        # 边界处退化为单侧差分，但**不改变参数值**（保证不越界）
        if pp[k] > hi[k]:
            y = model.predict(pm, design).ravel()
            Jm[:, k] = (y0 - y) / h
        elif pm[k] < lo[k]:
            y = model.predict(pp, design).ravel()
            Jm[:, k] = (y - y0) / h
        else:
            yp = model.predict(pp, design).ravel()
            ym = model.predict(pm, design).ravel()
            Jm[:, k] = (yp - ym) / (2.0 * h)
    return Jm


# ===========================================================================
# 自检
# ===========================================================================
def _selftest():
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))))
    from u387 import equilibrium as eq

    print('=' * 90)
    print('model_family self-test')
    print('=' * 90)
    design = build_default_design()
    print('design:', design)

    # 1) 快速求解器 vs 参考求解器
    print('\n[1] fast solver vs equilibrium.solve_multi')
    rng = np.random.RandomState(20261209)
    worst = 0.0
    ncase = 400
    for _ in range(ncase):
        m = rng.randint(1, 3)
        lnK = rng.uniform(-8, 8, m)
        ns = np.sort(rng.choice([1.0, 2.0, 3.0, 4.0], m, replace=False))
        LT = 10 ** rng.uniform(-2, 0.3)
        C0 = 10 ** rng.uniform(-6, -1.5)
        phi = 10 ** rng.uniform(-0.5, 0.5)
        ref = eq.solve_multi(np.exp(lnK), ns, LT, C0, phi=phi)['D']
        mine = np.exp(_lnD_from_equilibrium(lnK, ns, C0, LT, phi, 1.0))
        rel = abs(mine - ref) / max(ref, 1e-300)
        worst = max(worst, rel)
    print('    %d random cases, worst relative |D_fast-D_ref|/D_ref = %.3e'
          % (ncase, worst))
    assert worst < 1e-10, 'fast solver disagrees with reference'

    # 2) 参数个数阶梯
    print('\n[2] parameter ladder (I=%d, J=%d)' % (design.I, design.J))
    for mid in MODEL_IDS:
        mdl = get_model(mid)
        print('    %-3s n_params=%-3d raw=%-3d gauge=%d  %s'
              % (mid, mdl.n_params(design), mdl.n_params_raw(design.I, design.J),
                 mdl.gauge_dim(design.I, design.J), mdl.name))

    # 3) predict 有限性 + 边界拒绝
    print('\n[3] predict finiteness and bound rejection')
    for mid in MODEL_IDS:
        mdl = get_model(mid)
        th = build_truth(mid, design)
        Y = mdl.predict(th, design)
        assert Y.shape == (design.I, design.K)
        assert np.all(np.isfinite(Y)), mid
        print('    %-3s lnD range [%8.3f, %8.3f]' % (mid, Y.min(), Y.max()))
        # 越界必须抛异常
        bad = th.copy()
        lo, hi = mdl.bounds(design)
        bad[0] = hi[0] + 1.0
        try:
            mdl.predict(bad, design)
        except ValueError:
            pass
        else:
            raise AssertionError('%s did not reject out-of-bounds param' % mid)
    print('    all 9 models: finite predict + OOB rejected')

    # 4) 嵌套性：M7 alpha=0 == M5, M8 betaH=-inf == M7
    print('\n[4] nesting checks')
    d5, d7 = get_model('M5'), get_model('M7')
    t5 = build_truth('M5', design)
    lay5, _ = d5._layout(design.I, design.J)
    # 构造 M7 参数：mu,a,b,u1,v1,c0 相同，alpha=0
    lay7, tot7 = d7._layout(design.I, design.J)
    t7 = np.zeros(tot7)
    for nm, off, sz in lay7:
        if nm == 'alpha':
            t7[off:off + sz] = 0.0
        else:
            for nm2, off2, sz2 in lay5:
                if nm2 == nm:
                    t7[off:off + sz] = t5[off2:off2 + sz2]
    diff = np.max(np.abs(d7.predict(t7, design) - d5.predict(t5, design)))
    print('    M7(alpha=0) vs M5: max|Δ lnD| = %.3e' % diff)
    assert diff < 1e-12
    d8 = get_model('M8')
    lay8, tot8 = d8._layout(design.I, design.J)
    t8 = np.zeros(tot8)
    for nm, off, sz in lay8:
        if nm == 'betaH':
            t8[off:off + sz] = -40.0
        else:
            for nm2, off2, sz2 in lay7:
                if nm2 == nm:
                    t8[off:off + sz] = t7[off2:off2 + sz2]
    diff2 = np.max(np.abs(d8.predict(t8, design) - d7.predict(t7, design)))
    print('    M8(betaH=-40 => k_H=4.2e-18) vs M7: max|Δ lnD| = %.3e' % diff2)
    assert diff2 < 1e-12

    # 5) 稀释极限：M3 的 lnD -> lnK' + n ln L_T
    print('\n[5] dilution limit: M3 lnD -> lnK + n*ln(L_T)')
    d3 = get_model('M3')
    t3 = build_truth('M3', design)
    lay3, _ = d3._layout(design.I, design.J)
    for C0 in (1e-13, 1e-11, 1e-9):
        ds = build_default_design(C0=C0)
        y3 = d3.predict(t3, ds)
        lnK = d3._lnK_matrix(lay3, t3, ds)
        pred = lnK + 3.0 * np.log(ds.LT)[None, :]
        print('    C0=%-8.1e  max|lnD - (lnK+3lnL_T)| = %.3e'
              % (C0, np.max(np.abs(y3 - pred))))
        if C0 <= 1e-11:
            assert np.max(np.abs(y3 - pred)) < 1e-6

    # 6) ★ 核心退化：单一 L_T / 身份 时，M3(低负载) 可被 M1 *精确* 复现
    print('\n[6] core degeneracy: M3(low load) == M1 when one L_T per identity')
    d1 = get_model('M1')
    t1 = build_truth('M1', design)
    lay1, _ = d1._layout(design.I, design.J)
    for nlev, label in ((1, 'single L_T per identity'), (5, 'L_T series')):
        ds = build_default_design(
            lt_levels=(0.10,) if nlev == 1 else DEFAULT_LT_LEVELS, C0=1e-11)
        d3s = get_model('M3')
        y3 = d3s.predict(t3, ds)
        # 用 M1 精确复现：lnK'_M1 := lnK'_M3 + 3 ln L_T（逐条件）
        t1x = t3.copy()
        # M1 的 b 只有 J-1 维，只能吸收「每个身份一个」偏移
        add = 3.0 * np.log(ds.LT)                     # (K,)
        bshift = np.array([add[ds.cond_lig == j][0] for j in range(ds.J)])
        b3 = np.concatenate([t3[[off for nm, off, sz in lay3
                                 if nm == 'b'][0]:
                                [off for nm, off, sz in lay3
                                 if nm == 'b'][0] + ds.J - 1], [0.0]])
        mu3 = float(t3[[off for nm, off, sz in lay3 if nm == 'mu'][0]])
        t1x_blocks = dict()
        for nm, off, sz in lay1:
            if nm == 'mu':
                # mu + b_j 必须等于 mu3 + b3_j + bshift_j（末位 b=0 吸收水平）
                t1x_blocks[nm] = np.array([mu3 + b3[-1] + bshift[-1]])
            elif nm == 'b':
                t1x_blocks[nm] = (b3[:-1] + bshift[:-1]
                                  - b3[-1] - bshift[-1])
            else:
                for nm2, off2, sz2 in lay3:
                    if nm2 == nm:
                        t1x_blocks[nm] = t3[off2:off2 + sz2].copy()
        y1 = d1.predict(np.concatenate(
            [t1x_blocks[nm] for nm, _, _ in lay1]), ds)
        gap = float(np.max(np.abs(y3 - y1)))
        print('    %-24s max|lnD_M3 - lnD_M1*| = %.3e  %s'
              % (label, gap, '<-- EQUIVALENT' if gap < 1e-9 else '<-- separable'))
        if nlev == 1:
            assert gap < 1e-9, 'single-LT equivalence should be exact'
        else:
            assert gap > 1e-2, 'L_T series must break the equivalence'
    return 0


if __name__ == '__main__':
    raise SystemExit(_selftest())
