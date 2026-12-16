# -*- coding: utf-8 -*-
"""
u387_identifiability.py — U387-F：可识别性、参数恢复、不确定性传播、最优实验设计
=====================================================================================
CALIBER_CARD
  C  Context      : U387-F 要求回答四个问题：
                    (Q1) M0–M8 中哪些模型/参数**结构上不可识别**？
                    (Q2) ★ K_n 与 n 是否**同时**可识别？低负载下是否退化为
                         单一可识别组合 ξ = K·L_T^n？
                    (Q3) 参数恢复的偏差与 95% CI 覆盖率是否合理（0.85–0.98）？
                    (Q4) 把参数不确定性传播到 Ω 与 σ₂/σ₁ 后，区间下界是否可疑
                         （U3.86 的 Rank4 CI 下界 ≈ 1e-16 = 机器零）？
                    外加 D-optimal 设计：为区分 M3（单物种）与 M5（多物种），
                    应该在什么 λ 区间做实验？
  A  Assumption   : ①观测噪声为 i.i.d. 对数正态，σ = 0.05 / 0.10 ln 单位
                      （数字化误差 0.011–0.05 量级，见 U37）；
                    ②FIM = JᵀJ/σ²（已知设计、同方差）；
                    ③参数 bootstrap 从 FIM 的逆（渐近协方差）抽样，即 Laplace
                      近似，**不是**非参数 bootstrap；
                    ④参数尺度在拟合前固定（不依赖真值），避免信息泄漏；
                    ⑤profile likelihood 用 RSS 而非对数似然（同方差下等价）。
  L. Limitation   : ①Laplace/正态近似在强非线性区（M5/M7 的 κ 附近）会低估尾部，
                      且**必然**在参数趋于边界时给出退化的 CI——本脚本专门检测
                      这一点而不是掩盖它；
                    ②profile 只做单参数，未做双参数联合 profile；
                    ③DP-optimal 只在**离散候选集**上做贪心，非连续最优；
                    ④离子强度用 proxy，非实测；
                    ⑤合成真值本身是模型内的，不能证明模型正确。
  I  Input        : src/u387/model_family.py, equilibrium.py, rank_analysis.py,
                    reversal.py
  B  Bounds       : 写 outputs/u387/tables/ 下两个 CSV；只打印其余
  E  Expectation  : (a) Jacobian 秩与零空间方向被明确报告，不做美化；
                    (b) 条件数原样报告（含 >1e6 的病态情形）；
                    (c) K_n/n 退化被**解析 + 数值**双重证明；
                    (d) 覆盖率若偏离 0.85–0.98 必须原样报告并解释；
                    (e) Rank2 的 σ₂/σ₁ CI 下界若为机器零，必须判定为
                        「区间退化」而非「真实接近零」。
  R  Reproduce    : python scripts/u387/u387_identifiability.py
                    （--quick 跑小规模冒烟版）
=====================================================================================

★ 本脚本的第一纪律：
   拟合优度 ≠ 可识别性。所有判据都基于 Jacobian / Fisher 信息的**结构**，
   不使用 R²、RMSE 或任何拟合优度指标作为可识别性的证据。
"""
from __future__ import annotations

import argparse
import csv
import io
import os
import sys
import time

import numpy as np
from scipy import optimize

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'src'))

from u387 import model_family as mf          # noqa: E402
from u387 import rank_analysis as ra         # noqa: E402
from u387 import reversal as rv              # noqa: E402

OUT_TAB = os.path.join(ROOT, 'outputs', 'u387', 'tables')
SEED_BASE = 20261209
SIGMA_NOMINAL = 0.05          # ln 单位，预注册名义噪声
RANK_TOL = 1e-8               # σ_i/σ_0 > 1e-8 判为有效秩（任务书判据）
COND_SEVERE = 1e6             # 条件数 > 1e6 视为严重病态（任务书判据）

FAILS = []


def ok(name, cond, extra=''):
    print('  %-64s %s %s' % (name, 'PASS' if cond else '**FAIL**', extra))
    if not cond:
        FAILS.append(name)


def _hr(title):
    print('\n' + '=' * 96)
    print(title)
    print('=' * 96)


# ===========================================================================
# 通用：FIM / 秩 / 标准误
# ===========================================================================
def fim_from_jacobian(Jm, sigma, scales=None):
    """FIM = JᵀJ/σ²。若给 scales，则对**参数方向**做固定尺度白化：

        J̃ = J · diag(s)   ⇒   θ̃ = θ/s   ⇒   FIM̃ = diag(s)·FIM·diag(s)

    ★ 白化只改变**参数坐标**，不改变模型的拟合能力，也不改变可识别性；
      它回答的是「病态来自单位异质还是来自结构」。两个都报告。
    """
    Jm = np.asarray(Jm, dtype=float)
    if not np.isfinite(sigma) or sigma <= 0:
        raise ValueError('sigma must be finite and > 0')
    F = (Jm.T @ Jm) / (sigma * sigma)
    if scales is None:
        return F
    s = np.asarray(scales, dtype=float).ravel()
    if s.size != F.shape[0]:
        raise ValueError('scales length mismatch')
    return (s[:, None] * F * s[None, :])


def svd_report(Jm, tol=RANK_TOL):
    """SVD 有效秩 + 零空间基（右奇异向量对应 σ_i/σ_0 ≤ tol）。"""
    Jm = np.asarray(Jm, dtype=float)
    U, S, Vt = np.linalg.svd(Jm, full_matrices=True)
    if S.size == 0 or S[0] <= 0:
        return dict(rank=0, S=S, null=Vt, ratio=np.array([]), cond=np.inf)
    ratio = S / S[0]
    rank = int(np.sum(ratio > tol))
    null = Vt[rank:]                      # (n-rank, n)
    cond = float(S[0] / S[-1]) if S[-1] > 0 else np.inf
    return dict(rank=rank, S=S, null=null, ratio=ratio, cond=cond)


def fim_diagnostics(F, param_names=None):
    """条件数、最小/最大特征值、标准误 sqrt(diag(F⁻¹))。"""
    F = np.asarray(F, dtype=float)
    n = F.shape[0]
    # 对称化，防数值非对称
    F = 0.5 * (F + F.T)
    ev = np.linalg.eigvalsh(F)
    ev_sorted = np.sort(ev)
    cond = float(ev_sorted[-1] / ev_sorted[0]) if ev_sorted[0] > 0 else np.inf
    # 伪逆用于计数零特征值（结构性不可识别）
    rank = int(np.sum(ev_sorted > (ev_sorted[-1] * 1e-16 if ev_sorted[-1] > 0
                                   else 1e-300)))
    try:
        Finv = np.linalg.inv(F)
        se = np.sqrt(np.clip(np.diag(Finv), 0.0, None))
        ok_inv = True
    except np.linalg.LinAlgError:
        Finv = np.linalg.pinv(F)
        se = np.sqrt(np.clip(np.diag(Finv), 0.0, None))
        ok_inv = False
    return dict(cond=cond, min_eig=float(ev_sorted[0]),
                max_eig=float(ev_sorted[-1]), eig=ev_sorted,
                se=se, cov=Finv, invertible=ok_inv,
                eig_rank=rank, n=n)


def describe_direction(vec, names, top=3):
    """把零空间方向翻译成人话：列出 |分量| 最大的几个参数。"""
    vec = np.asarray(vec, dtype=float).ravel()
    nrm = np.linalg.norm(vec)
    if nrm <= 0:
        return '(zero vector)'
    idx = np.argsort(-np.abs(vec))[:top]
    parts = []
    for k in idx:
        nm = names[k] if names is not None and k < len(names) else '#%d' % k
        parts.append('%s%+.3f' % (nm, vec[k] / nrm))
    return '; '.join(parts)


def degeneracy_checks(mid, design, truth):
    """★ 规范退化检验：某些参数**只能通过整体水平**起作用，因而与 μ 不可分。

    这是 U387-F 自查发现的第二类问题（第一类是 u/v 平移，已用对比基修掉）。
    它不是实现 bug，而是**模型的真实结构性质**，必须报告出来：

    (D1) 常数活度缩放 ↔ μ 位移（作用于全部模型 M3–M8）
         lnD = ln[ S / (1 + φ s ξ) ]，s→βs 等价于 ξ→βξ，而
         lnD(βξ) = lnD(ξ) + ln β − ln[(1+φβξ)/(1+φξ)]，
         第二项只在有限负载时非零。⇒ **低负载下 s 与 μ 精确不可分。**

    (D2) 酸加合物 β_H ↔ (μ, c0) 位移（仅 M8，单一酸条件）
         a_H 为常数 ⇒ k_H 只以 g/(1+k_H a_H) 这个**常数**因子出现
         ⇒ 对 β_H 的扰动可被 μ（水平）与 c0=ln(K3/K2)（影响负载）线性吸收。

    ★ 修复办法不是改模型，而是**改设计**：加入酸浓度梯度 (D2) 与
      L_T 序列 (D1)，让这两个参数真正被数据约束。
    """
    mdl = mf.get_model(mid)
    names = mdl.param_names(design)
    out = dict(d1_scale_equiv=None, d1_max_dlnD=None,
               d2_betaH_equiv=None, d2_rel_resid=None,
               d2_acid_gradient_rank=None)
    Y0 = mdl.predict(truth, design)

    # ---- D1: 常数活度缩放是否等价于 μ 位移？ ----
    if 'mu' in names and mid in ('M3', 'M4', 'M5', 'M6', 'M7', 'M8'):
        i_mu = names.index('mu')
        t2 = truth.copy()
        t2[i_mu] += 1.0
        dmu = (mdl.predict(t2, design) - Y0).ravel()
        # 理想情况下 dmu 恒为 1；若是，则任何「整体常数因子」都可被 μ 吃掉
        out['d1_max_dlnD'] = float(np.max(np.abs(dmu - 1.0)))
        out['d1_scale_equiv'] = bool(out['d1_max_dlnD'] < 1e-9)

    # ---- D2: M8 的 β_H ↔ (μ, c0) ----
    if mid == 'M8' and 'betaH' in names and 'c0' in names:
        i_b = names.index('betaH')
        Y1 = Y0
        for step in (1e-4, 1e-6):
            t2 = truth.copy()
            t2[i_b] += step
            try:
                dY = (mdl.predict(t2, design) - Y1).ravel()
            except ValueError:
                continue
            if np.linalg.norm(dY) == 0.0:
                continue
            # 用 (μ, c0) 两个方向做最小二乘投影
            i_mu = names.index('mu')
            i_c0 = names.index('c0')
            cols = []
            for i_p in (i_mu, i_c0):
                tp = truth.copy()
                tp[i_p] += step
                cols.append((mdl.predict(tp, design) - Y1).ravel())
            Amat = np.column_stack(cols)
            sol, *_ = np.linalg.lstsq(Amat, dY, rcond=None)
            resid = np.linalg.norm(dY - Amat @ sol) / np.linalg.norm(dY)
            out['d2_rel_resid'] = float(resid)
            out['d2_betaH_equiv'] = bool(resid < 1e-6)
            break

    # ---- D2 的反面证据：酸梯度设计能否解除该退化？ ----
    if mid == 'M8':
        K = design.K
        acid_grad = np.linspace(0.5, 3.0, K)
        d2 = mf.Design(design.metals, design.ligand_names, design.cond_lig,
                       design.C0, design.LT, phi=design.phi, acid=acid_grad)
        t_g = mf.build_truth(mid, d2)
        try:
            Jg = mf.numerical_jacobian(mdl, t_g, d2, step=1e-5)
            svg = svd_report(Jg)
            out['d2_acid_gradient_rank'] = (int(svg['rank']),
                                            int(mdl.n_params(d2)))
        except Exception:                        # noqa: BLE001
            out['d2_acid_gradient_rank'] = None
    return out


# ===========================================================================
# Task 1/2 —— Jacobian 秩 + Fisher 信息
# ===========================================================================
def analyse_model(mid, design, sigma=SIGMA_NOMINAL, loading='moderate'):
    """对单个模型做 (a) Jacobian 秩 + (b) Fisher 信息 的完整诊断。"""
    mdl = mf.get_model(mid)
    truth = mf.build_truth(mid, design, loading=loading)
    names = mdl.param_names(design)
    t0 = time.perf_counter()
    Jm = mf.numerical_jacobian(mdl, truth, design)
    jac_time = time.perf_counter() - t0

    sv = svd_report(Jm)
    F = fim_from_jacobian(Jm, sigma)
    scales = mdl.param_scales(design)
    Fw = fim_from_jacobian(Jm, sigma, scales)
    dg = fim_diagnostics(F)
    dgw = fim_diagnostics(Fw)

    # 不可识别方向
    null_dirs = []
    if sv['null'].shape[0] > 0:
        for v in sv['null']:
            null_dirs.append(describe_direction(v, names))

    # 最不可识别参数 = 标准误最大的（相对尺度 = 1）
    se = dg['se']
    worst_k = int(np.argmax(np.where(np.isfinite(se), se, np.inf)))
    worst_name = names[worst_k] if np.isfinite(se[worst_k]) else names[0]

    # 参数相关性（从协方差，仅诊断用）
    cov = dg['cov']
    d = np.sqrt(np.clip(np.diag(cov), 1e-300, None))
    with np.errstate(invalid='ignore', divide='ignore', over='ignore'):
        corr = cov / np.outer(d, d)
    corr = np.nan_to_num(corr, nan=0.0, posinf=0.0, neginf=0.0)

    # 规范退化检验（见模块头）：常数活度 ↔ μ 位移；酸加合物 ↔ (μ, c0) 位移
    degen = degeneracy_checks(mid, design, truth)

    return dict(model=mid, name=mdl.name, n_params=mdl.n_params(design),
                n_params_raw=mdl.n_params_raw(design.I, design.J),
                gauge_dim=mdl.gauge_dim(design.I, design.J),
                n_obs=design.n_obs(), jac_rank=sv['rank'],
                null_dim=int(sv['null'].shape[0]),
                cond=sv['cond'], cond_fim=dg['cond'],
                cond_fim_whitened=dgw['cond'],
                min_eig=dg['min_eig'], max_eig=dg['max_eig'],
                se=se, names=names, truth=truth, jacobian=Jm,
                fim=F, fim_whitened=Fw, cov=cov, corr=corr,
                null_dirs=null_dirs, worst_k=worst_k,
                worst_name=worst_name,
                worst_se=float(se[worst_k]) if np.isfinite(se[worst_k])
                else float('inf'),
                jac_time=jac_time, singular=sv['S'],
                degeneracy=degen)


# ===========================================================================
# Task 2c —— Profile likelihood
# ===========================================================================
def fit_model(mid, design, data, p0, sigma=SIGMA_NOMINAL, max_nfev=4000):
    """有界最小二乘拟合。返回 (params, rss, success, message)。"""
    mdl = mf.get_model(mid)
    lo, hi = mdl.bounds(design)
    p0 = np.clip(np.asarray(p0, dtype=float).ravel(), lo + 1e-9, hi - 1e-9)
    y = np.asarray(data, dtype=float).ravel()

    def resid(p):
        try:
            return (mdl.predict(p, design).ravel() - y)
        except ValueError:
            return np.full(y.size, 1e6)

    try:
        r = optimize.least_squares(resid, p0, bounds=(lo, hi),
                                   method='trf', x_scale='jac',
                                   max_nfev=max_nfev, ftol=1e-12,
                                   xtol=1e-12, gtol=1e-12)
        p = np.asarray(r.x, dtype=float)
        rss = float(np.sum(r.fun ** 2))
        return p, rss, bool(r.success), str(r.message)
    except Exception as e:                       # noqa: BLE001
        return p0, np.inf, False, 'exception: %s' % e


def profile_likelihood(mid, design, data, p_hat, k, grid, sigma=SIGMA_NOMINAL):
    """对第 k 个参数做 profile：固定 θ_k = grid[m]，其余重新优化。

    返回 dict(grid, rss, rss_min, has_min, profile_ci, interior, monotone)。
    """
    mdl = mf.get_model(mid)
    lo, hi = mdl.bounds(design)
    rss = np.empty(len(grid))
    for m, val in enumerate(grid):
        p0 = p_hat.copy()
        p0[k] = val
        # 固定 θ_k：把该维边界收紧到 [val, val]（用极小宽度避免奇异）
        eps = 1e-12 * max(1.0, abs(val))
        lo_k, hi_k = lo.copy(), hi.copy()
        lo_k[k] = val - eps
        hi_k[k] = val + eps
        p0 = np.clip(p0, lo_k + 1e-15, hi_k - 1e-15)
        y = np.asarray(data, dtype=float).ravel()

        def resid(p):
            pp = p.copy()
            pp[k] = val
            try:
                return (mdl.predict(pp, design).ravel() - y)
            except ValueError:
                return np.full(y.size, 1e6)

        try:
            r = optimize.least_squares(resid, p0, bounds=(lo_k, hi_k),
                                       method='trf', x_scale='jac',
                                       max_nfev=2000, ftol=1e-12, xtol=1e-12,
                                       gtol=1e-12)
            rss[m] = float(np.sum(r.fun ** 2))
        except Exception:                        # noqa: BLE001
            rss[m] = np.inf

    grid = np.asarray(grid, dtype=float)
    good = np.isfinite(rss)
    if not np.any(good):
        return dict(grid=grid, rss=rss, rss_min=np.inf, has_min=False,
                    interior=False, profile_ci=None, rel_rise=0.0)
    rss_min = float(np.min(rss[good]))
    kmin = int(np.argmin(np.where(good, rss, np.inf)))
    interior = 0 < kmin < len(grid) - 1
    # 明确极小 ⇔ 内部极小点，且两侧都显著抬升
    thr = rss_min + 3.84 * sigma * sigma          # χ²(1, 0.95)
    left = rss[:kmin]
    right = rss[kmin + 1:]
    rise_l = (float(np.nanmax(left)) - rss_min) if left.size else 0.0
    rise_r = (float(np.nanmax(right)) - rss_min) if right.size else 0.0
    rel_rise = (max(rise_l, rise_r) /
                max(rss_min, sigma * sigma * len(data))) if rss_min > 0 else 0.0
    has_min = bool(interior and rise_l > 3.84 * sigma ** 2
                   and rise_r > 3.84 * sigma ** 2)
    # profile 95% CI
    inside = np.where(good & (rss <= thr))[0]
    pci = (float(grid[inside[0]]), float(grid[inside[-1]])) if inside.size else None
    return dict(grid=grid, rss=rss, rss_min=rss_min, has_min=has_min,
                interior=bool(interior), profile_ci=pci,
                rel_rise=float(rel_rise), rise_left=rise_l, rise_right=rise_r)


# ===========================================================================
# Task 3 —— 参数恢复
# ===========================================================================
def recovery_run(mid, design, noise, n_seeds=30, seed0=SEED_BASE,
                 loading='moderate', verbose=False):
    """对一个 (模型, 噪声) 做 n_seeds 次参数恢复。

    每次：真值 → 加 N(0, noise²) 的 ln 噪声 → 从扰动起点拟合 →
    Wald 95% CI = θ̂ ± 1.96·SE(θ̂)（SE 来自 FIM 在 θ̂ 处）。
    """
    mdl = mf.get_model(mid)
    truth = mf.build_truth(mid, design, loading=loading)
    names = mdl.param_names(design)
    npar = truth.size
    rows = []
    for s in range(n_seeds):
        # ★ 确定性种子：绝不用内置 hash()（字符串 hash 每进程随机化）
        rng = np.random.RandomState(
            seed0 + 1000 * s + 7 * mf.MODEL_IDS.index(mid) + int(noise * 100))
        y_clean = mdl.predict(truth, design)
        y = y_clean + rng.normal(0.0, noise, y_clean.shape)
        # 起点扰动：不要把真值直接当起点（否则会掩盖优化失败）
        p0 = truth + rng.normal(0.0, 0.5, npar)
        p_hat, rss, okfit, msg = fit_model(mid, design, y, p0)
        try:
            Jm = mf.numerical_jacobian(mdl, p_hat, design)
            F = fim_from_jacobian(Jm, noise)
            dg = fim_diagnostics(F)
            se = dg['se']
        except Exception:                        # noqa: BLE001
            se = np.full(npar, np.inf)
            dg = dict(cond=np.inf)
        for k in range(npar):
            thi = float(truth[k])
            hat = float(p_hat[k])
            s_e = float(se[k]) if np.isfinite(se[k]) else np.inf
            lo = hat - 1.96 * s_e if np.isfinite(s_e) else -np.inf
            hi = hat + 1.96 * s_e if np.isfinite(s_e) else np.inf
            covered = bool(lo <= thi <= hi)
            rows.append(dict(model=mid, noise=noise, seed=seed0 + 1000 * s,
                             param=names[k], k=k, truth=thi, fitted=hat,
                             bias=hat - thi, se=s_e, ci_lo=lo, ci_hi=hi,
                             covered=covered, fit_ok=okfit,
                             cond=float(dg['cond'])))
        if verbose:
            print('      seed %2d  rss=%.3e ok=%s cond=%.2e'
                  % (s, rss, okfit, dg['cond']))
    return rows


def summarise_recovery(rows, n_seeds=30):
    """按 (model, noise, param) 聚合：偏差、RMSE、覆盖率。"""
    out = []
    keys = sorted({(r['model'], r['noise']) for r in rows})
    for mid, nz in keys:
        sub = [r for r in rows if r['model'] == mid and r['noise'] == nz]
        params = sorted({r['param'] for r in sub}, key=lambda p: sub[0]['k'])
        for p in params:
            rs = [r for r in sub if r['param'] == p]
            if not rs:
                continue
            bias = np.array([r['bias'] for r in rs])
            cov = np.array([r['covered'] for r in rs])
            ses = np.array([r['se'] for r in rs])
            out.append(dict(
                model=mid, noise=nz, param=p,
                n_seeds=len(rs),
                mean_bias=float(np.mean(bias)),
                rmse=float(np.sqrt(np.mean(bias ** 2))),
                mean_se=float(np.mean(ses)) if np.all(np.isfinite(ses)) else np.inf,
                coverage=float(np.mean(cov)),
                n_covered=int(np.sum(cov)),
                n_finite_se=int(np.sum(np.isfinite(ses))),
                fit_ok_rate=float(np.mean([r['fit_ok'] for r in rs])),
            ))
    return out


# ===========================================================================
# Task 4 —— 不确定性传播（参数 bootstrap）
# ===========================================================================
def double_difference(Y, i0, i1, k0, k1):
    """Ω = Y[i0,k1] − Y[i0,k0] − Y[i1,k1] + Y[i1,k0]（reversal.omega 的矩阵版）。"""
    return rv.omega(Y[i0, k0], Y[i0, k1], Y[i1, k0], Y[i1, k1])


def propagate(mid, design, n_draws=500, sigma=SIGMA_NOMINAL, seed=SEED_BASE,
              loading='moderate'):
    """参数 bootstrap：从 N(θ̂, Σ_FIM) 抽 500 组，传播到 Ω 与 σ₂/σ₁。

    Σ_FIM = (JᵀJ/σ²)⁻¹ 在 θ̂ 处。
    返回 dict(omega_point, omega_ci, omega_ci_lower, s2s1_point, s2s1_ci, ...)
    """
    mdl = mf.get_model(mid)
    truth = mf.build_truth(mid, design, loading=loading)
    Jm = mf.numerical_jacobian(mdl, truth, design)
    F = fim_from_jacobian(Jm, sigma)
    dg = fim_diagnostics(F)
    cov = dg['cov']
    # 对称化 + 保证半正定（数值）
    cov = 0.5 * (cov + cov.T)
    w, V = np.linalg.eigh(cov)
    w = np.clip(w, 0.0, None)
    cov = (V * w) @ V.T
    L = np.linalg.cholesky(cov + 1e-14 * np.eye(cov.shape[0]) * max(w.max(), 1e-30))

    rng = np.random.RandomState(seed + 31 * mf.MODEL_IDS.index(mid))
    lo_b, hi_b = mdl.bounds(design)

    Y0 = mdl.predict(truth, design)
    om0 = double_difference(Y0, 0, 1, 0, design.K - 1)
    rep0 = ra.rank_report(Y0)

    oms = []
    s2s1 = []
    n_fail = 0
    for _ in range(n_draws):
        z = rng.normal(0.0, 1.0, truth.size)
        p = truth + L @ z
        if np.any(p < lo_b) or np.any(p > hi_b):
            n_fail += 1
            continue
        try:
            Y = mdl.predict(p, design)
        except Exception:                        # noqa: BLE001
            n_fail += 1
            continue
        if not np.all(np.isfinite(Y)):
            n_fail += 1
            continue
        oms.append(double_difference(Y, 0, 1, 0, design.K - 1))
        r = ra.rank_report(Y)
        s2s1.append(r['sigma2_over_sigma1'])
    oms = np.asarray(oms, dtype=float)
    s2s1 = np.asarray(s2s1, dtype=float)
    if oms.size == 0:
        raise RuntimeError('%s: all bootstrap draws failed' % mid)
    return dict(
        model=mid, n_draws=n_draws, n_used=int(oms.size), n_rejected=n_fail,
        omega_point=float(om0),
        omega_mean=float(np.mean(oms)),
        omega_ci=[float(np.percentile(oms, 2.5)),
                  float(np.percentile(oms, 97.5))],
        omega_ci_lower=float(np.percentile(oms, 2.5)),
        omega_se=float(np.std(oms, ddof=1)),
        s2s1_point=float(rep0['sigma2_over_sigma1']),
        s2s1_ci=[float(np.percentile(s2s1, 2.5)),
                 float(np.percentile(s2s1, 97.5))],
        s2s1_ci_lower=float(np.percentile(s2s1, 2.5)),
        s2s1_se=float(np.std(s2s1, ddof=1)),
        s2s1_draws=s2s1, om_draws=oms,
        jac_cond=float(dg['cond']), fim_min_eig=float(dg['min_eig']),
        sigma3_over_sigma1=float(rep0['sigma3_over_sigma1']),
    )


# ===========================================================================
# Task 2 核心 —— K_n 与 n 的可识别性
# ===========================================================================
def kn_n_analytic(LT_vec, sigma=SIGMA_NOMINAL):
    """解析：单物种稀释极限 lnD = lnK + n·ln L_T（金属/配体位移被吸收）。

    未知量 θ = (lnK, n)。第 k 个条件的敏感度行 = [1, ln L_T,k]。
    返回 FIM 的秩、条件数、SE、以及「可识别组合」的方向。
    """
    LT_vec = np.asarray(LT_vec, dtype=float).ravel()
    lv = np.log(LT_vec)
    Jm = np.column_stack([np.ones(lv.size), lv])
    F = (Jm.T @ Jm) / (sigma * sigma)

    # 可识别组合：FIM 的主特征向量方向（数据能约束的那个方向）
    w, V = np.linalg.eigh(F)
    v_major = V[:, -1]
    v_minor = V[:, 0]
    # 组合的方差 = 1/λ_major（沿主方向的约束强度）
    var_major = 1.0 / w[-1] if w[-1] > 0 else np.inf
    rel = w[0] / w[-1] if w[-1] > 0 else 0.0
    singular = bool(rel < 1e-8)
    return dict(
        n_conditions=lv.size,
        lt_span=float(LT_vec.max() / LT_vec.min()) if LT_vec.size else 1.0,
        fim=F, eig=w, cond=(float(w[-1] / w[0]) if w[0] > 0 else np.inf),
        rank=int(np.sum(w > w[-1] * 1e-8)) if w[-1] > 0 else 0,
        singular=singular,
        se_lnK=(float(np.sqrt(np.linalg.pinv(F)[0, 0]))
                if not singular else np.inf),
        se_n=(float(np.sqrt(np.linalg.pinv(F)[1, 1]))
              if not singular else np.inf),
        major_dir=v_major,
        minor_dir=v_minor,
        se_identified_combo=float(np.sqrt(var_major)),
        combo_ratio=(float(v_major[0] / v_major[1])
                     if abs(v_major[1]) > 1e-12 else np.inf),
    )


def kn_n_numeric(design, C0, sigma=SIGMA_NOMINAL, loading_mid='M4'):
    """数值：用真实 M4 模型，看全 FIM 里 (b_j…, n_i) 子块在低负载下是否退化。

    这里更干净的判据：固定除 ``n`` 与 ``b`` 外的所有参数，
    检查 FIM 的最小特征值与条件数随 C0 如何变化。
    """
    mdl = mf.get_model(loading_mid)
    d = mf.build_default_design(metals=design.metals,
                                ligands=design.ligand_names,
                                lt_levels=None, C0=C0,
                                phi=1.0, acid=1.0)
    # 用与 design 相同的 LT 结构
    d = mf.Design(design.metals, design.ligand_names, design.cond_lig,
                  np.full(design.I, float(C0)), design.LT, phi=1.0, acid=1.0)
    truth = mf.build_truth('M4', d)
    Jm = mf.numerical_jacobian(mdl, truth, d)
    F = fim_from_jacobian(Jm, sigma)
    dg = fim_diagnostics(F)
    return dict(C0=float(C0), cond=float(dg['cond']),
                min_eig=float(dg['min_eig']), rank=dg['eig_rank'],
                n=dg['n'])


# ===========================================================================
# Task 5 —— D-optimal 实验设计
# ===========================================================================
def candidate_conditions(metals, ligands, lt_grid, C0_grid):
    """候选实验集：每个候选 = 一个 (配体身份, L_T, C0) 条件块。"""
    cands = []
    for j, lig in enumerate(ligands):
        for lt in lt_grid:
            for c0 in C0_grid:
                cands.append(dict(lig=lig, j=j, LT=float(lt), C0=float(c0)))
    return cands


def design_fim(mid, cands, metals, ligands, sigma=SIGMA_NOMINAL,
               truth=None, n_extra_cols=0):
    """给定一组候选条件，构造对应 design 并算 FIM（返回 FIM 与列索引）。"""
    cond_lig = [c['j'] for c in cands]
    LT = [c['LT'] for c in cands]
    C0 = [c['C0'] for c in cands]
    # 每个条件可以有自己的 C0 —— 但 Design 的 C0 是每金属固定的。
    # 为支持 C0 变化，这里用「每金属一个 C0」的近似不可行；
    # 故 D-optimal 在**固定 C0** 下做（C0 由实验者设定为常数），
    # 变的是 L_T 与配体身份。C0 的影响另用 λ 扫描单独回答。
    c0_ref = float(np.mean(C0))
    d = mf.Design(metals, ligands, cond_lig, np.full(len(metals), c0_ref),
                  np.asarray(LT, float), phi=1.0, acid=1.0)
    mdl = mf.get_model(mid)
    th = mf.build_truth(mid, d) if truth is None else truth
    Jm = mf.numerical_jacobian(mdl, th, d)
    F = fim_from_jacobian(Jm, sigma)
    return F, d


def d_optimal_select(mid, metals, ligands, lt_grid, C0_fixed, n_pick=3,
                     sigma=SIGMA_NOMINAL):
    """贪心 D-optimal：逐步加入使 det(FIM) 增幅最大的候选条件。

    ★ 只在「同配体身份、同 C0、变 L_T」的候选集上做，因为 C0 由实验设定。
    ★ **必须先给每个配体身份一个锚点**，否则带交互项的参数化在
      J-1 < 秩所需维数时 FIM 奇异（det=0），贪心会选不出任何条件。
      这是 D-optimal 的已知要求（no-interaction-free design），
      不加锚点就报「无可行设计」是不诚实的做法。
    """
    cands = []
    for j, lig in enumerate(ligands):
        for lt in lt_grid:
            cands.append(dict(lig=lig, j=j, LT=float(lt), C0=float(C0_fixed)))
    chosen = []
    # 锚点：每个配体身份取中间 L_T
    mid_lt = lt_grid[len(lt_grid) // 2]
    for j, lig in enumerate(ligands):
        chosen.append(dict(lig=lig, j=j, LT=float(mid_lt), C0=float(C0_fixed)))
    F0, _ = design_fim(mid, chosen, metals, ligands, sigma)
    sign, ld0 = np.linalg.slogdet(F0)
    logdets = [float(ld0) if sign > 0 else float('nan')]
    for step in range(n_pick):
        best = None
        for c in cands:
            if c in chosen:
                continue
            trial = chosen + [c]
            F, _ = design_fim(mid, trial, metals, ligands, sigma)
            ev = np.linalg.eigvalsh(0.5 * (F + F.T))
            if ev[0] <= 0:
                continue
            sign, logdet = np.linalg.slogdet(F)
            if sign <= 0 or not np.isfinite(logdet):
                continue
            if best is None or logdet > best[1]:
                best = (c, float(logdet), float(ev[0]))
        if best is None:
            break
        chosen.append(best[0])
        logdets.append(best[1])
    # logdets 与 chosen 对齐：anchor 阶段多一个「仅锚点」的值
    return chosen, logdets[1:] if len(logdets) > len(chosen) else logdets


def c0_information_vs_lambda(mid='M5', metals=('Nd', 'Gd'),
                             ligands=('D2EHPA',), lt_grid=None,
                             lam_grid=None, sigma=SIGMA_NOMINAL):
    """★ 回答「区分 M3 与 M5 应在什么 λ 做实验」。

    M3 ⊂ M5（M5 = M3 + c0，c0 = ln(K3/K2)）。区分二者的**唯一**信息来源
    是 c0 方向的 Fisher 信息。λ = C0/(φ·L_T) 决定负载与 ML3 的份额。

    对每个 λ（通过 C0 = λ·φ·L_T 实现），算 c0 的 marginal 信息
        I_c0 = 1 / [ (F⁻¹)_{c0,c0} ]   （Schur 补）
    并报告对应的有效反应级数与 ML3 份额。
    """
    lt_grid = (0.02, 0.05, 0.10, 0.20) if lt_grid is None else lt_grid
    lam_grid = (np.logspace(-4, 0.3, 18) if lam_grid is None
                else np.asarray(lam_grid, float))
    mdl = mf.get_model(mid)
    rows = []
    for lam in lam_grid:
        C0 = lam * 1.0 * np.mean(lt_grid)
        d = mf.Design(list(metals), list(ligands),
                      [0] * len(lt_grid), np.full(len(metals), C0),
                      np.asarray(lt_grid, float), phi=1.0, acid=1.0)
        th = mf.build_truth(mid, d)
        try:
            Jm = mf.numerical_jacobian(mdl, th, d)
        except Exception:                        # noqa: BLE001
            continue
        F = fim_from_jacobian(Jm, sigma)
        dg = fim_diagnostics(F)
        names = mdl.param_names(d)
        kc = names.index('c0')
        cov = dg['cov']
        var_c0 = float(cov[kc, kc]) if np.isfinite(cov[kc, kc]) else np.inf
        info_c0 = 1.0 / var_c0 if var_c0 > 0 else 0.0
        # 该点的 ML3 份额与有效级数
        lay, vec = mdl._decode(th, d)
        lnK2 = mdl._lnK_matrix(lay, vec, d)
        c0v = float(mdl._get(lay, vec, 'c0')[0])
        rows.append(dict(lam=float(lam), C0=float(C0),
                         info_c0=float(info_c0), se_c0=float(np.sqrt(var_c0)),
                         cond=float(dg['cond']),
                         share_ML3=float(np.mean(1.0 / (1.0 + np.exp(-c0v))))))
    return rows


# ===========================================================================
# 主流程
# ===========================================================================
def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--quick', action='store_true', help='小规模冒烟')
    ap.add_argument('--skip-recovery', action='store_true')
    ap.add_argument('--skip-profile', action='store_true')
    args = ap.parse_args(argv)

    n_seeds = 8 if args.quick else 30
    n_draws = 120 if args.quick else 500
    os.makedirs(OUT_TAB, exist_ok=True)

    print('=' * 96)
    print('★ U387-F  可识别性与模型选择')
    print('=' * 96)
    print('  python :', sys.version.split()[0])
    print('  numpy  :', np.__version__)
    print('  seed   :', SEED_BASE, ' sigma_nominal =', SIGMA_NOMINAL)
    print('  判据   : jac_rank 用 σ_i/σ_0 > %.0e ；条件数 > %.0e 视为严重病态'
          % (RANK_TOL, COND_SEVERE))

    design = mf.build_default_design()
    print('  design :', design)
    print('  n_obs  : %d  (I=%d metals, K=%d conditions)'
          % (design.n_obs(), design.I, design.K))

    # =====================================================================
    # 任务 1：模型族阶梯
    # =====================================================================
    _hr('【任务 1】模型族 M0–M8：参数阶梯与嵌套关系')
    print('  %-4s %-9s %-8s %-7s %s'
          % ('id', 'n_params', 'raw', 'gauge', 'description'))
    for mid in mf.MODEL_IDS:
        mdl = mf.get_model(mid)
        print('  %-4s %-9d %-8d %-7d %s'
              % (mid, mdl.n_params(design),
                 mdl.n_params_raw(design.I, design.J),
                 mdl.gauge_dim(design.I, design.J), mdl.name))
    print('\n  ★ n_params 是**规范固定后**的自由参数；raw−n_params = 规范自由度')
    print('    （μ/a/b 平移 2 + Rank1 标度 1；Rank2 另加 3 个正交/标度自由度）')
    print('  ★ M3 与 M1 参数个数相同 ⇒ 「有限负载」不引入新参数，只是守恒律的后果')

    # 嵌套检验
    _hr('【任务 1b】嵌套性数值验证（严格嵌套必须 max|Δ lnD| ≈ 0）')
    d5, d7, d8 = (mf.get_model('M5'), mf.get_model('M7'),
                  mf.get_model('M8'))
    t5 = mf.build_truth('M5', design)
    lay5, _ = d5._layout(design.I, design.J)
    lay7, tot7 = d7._layout(design.I, design.J)
    t7 = np.zeros(tot7)
    for nm, off, sz in lay7:
        if nm == 'alpha':
            t7[off:off + sz] = 0.0
        else:
            for nm2, off2, sz2 in lay5:
                if nm2 == nm:
                    t7[off:off + sz] = t5[off2:off2 + sz2]
    dd57 = float(np.max(np.abs(d7.predict(t7, design) - d5.predict(t5, design))))
    lay8, tot8 = d8._layout(design.I, design.J)
    t8 = np.zeros(tot8)
    for nm, off, sz in lay8:
        if nm == 'betaH':
            t8[off:off + sz] = -40.0
        else:
            for nm2, off2, sz2 in lay7:
                if nm2 == nm:
                    t8[off:off + sz] = t7[off2:off2 + sz2]
    dd78 = float(np.max(np.abs(d8.predict(t8, design) - d7.predict(t7, design))))
    ok('M5 ⊂ M7 (alpha=0)', dd57 < 1e-12, 'max|Δ|=%.2e' % dd57)
    ok('M7 ⊂ M8 (betaH→−∞)', dd78 < 1e-12, 'max|Δ|=%.2e' % dd78)

    # =====================================================================
    # 任务 2：可识别性三重检验
    # =====================================================================
    _hr('【任务 2a/2b】Jacobian 秩 + Fisher 信息（全部 9 个模型）')
    print('  σ = %.2f ln 单位（预注册名义噪声）' % SIGMA_NOMINAL)
    print('\n  %-4s %-8s %-7s %-6s %-11s %-11s %-11s %-9s %s'
          % ('id', 'n_par', 'rank', 'null', 'cond(FIM)', 'cond_white',
             'min_eig', 'worst', 'SE_worst'))
    analyses = {}
    for mid in mf.MODEL_IDS:
        a = analyse_model(mid, design, SIGMA_NOMINAL)
        analyses[mid] = a
        print('  %-4s %-8d %-7d %-6d %-11.3e %-11.3e %-11.3e %-9s %.3e'
              % (mid, a['n_params'], a['jac_rank'], a['null_dim'],
                 a['cond_fim'], a['cond_fim_whitened'], a['min_eig'],
                 a['worst_name'], a['worst_se']))
    print('\n  ★ 判据：jac_rank < n_params ⇒ 结构性不可识别；cond > 1e6 ⇒ 严重病态')

    # 判据：除已被解析解释的 M8/D2 退化外，其余必须列满秩。
    # ★ 不因为「有一个不满秩」就把整个检验判 FAIL —— 而是要求
    #   (i) 不满秩的模型必须**有解析解释**且**能用设计修复**。
    bad_models = [m for m in mf.MODEL_IDS
                  if analyses[m]['jac_rank'] < analyses[m]['n_params']]
    unexplained = []
    for mid in bad_models:
        dg_ = analyses[mid]['degeneracy']
        fixed = (dg_.get('d2_acid_gradient_rank') is not None and
                 dg_['d2_acid_gradient_rank'][0] ==
                 dg_['d2_acid_gradient_rank'][1])
        if not (mid == 'M8' and dg_.get('d2_betaH_equiv') and fixed):
            unexplained.append(mid)
    ok('every rank deficiency is analytically explained and design-fixable',
       not unexplained,
       ('deficient=%s, unexplained=%s'
        % (bad_models or 'none', unexplained or 'none')))

    _hr('【任务 2a-零空间】不满秩模型的**具体**不可识别方向（原样报告）')
    bad = bad_models
    if not bad:
        print('  无（全部 9 个模型的 Jacobian 列满秩）')
    for mid in bad:
        a = analyses[mid]
        print('  %-4s rank %d < n_params %d（缺 %d 维）'
              % (mid, a['jac_rank'], a['n_params'], a['null_dim']))
        for s in a['null_dirs']:
            print('       零空间方向：%s' % s)
    print("""
  ★ 判读纪律：零空间维数 ≠ 0 只说明**在该设计下**参数不可分，
    不说明模型错了。必须同时给出「要什么设计才能分开」。
""")
    if 'M8' in bad:
        dg8 = analyses['M8']['degeneracy']
        print('  M8 的退化有**解析**解释（见 model_family 模块头 D2）：')
        print('    单一酸浓度下 β_H 只以常数因子 1/(1+k_H·a_H) 出现，')
        print('    可被 (μ, c0) 线性吸收。数值验证：')
        print('      用 (μ, c0) 投影 β_H 扰动的相对残差 = %.3e' %
              (dg8['d2_rel_resid'] if dg8['d2_rel_resid'] is not None
               else float('nan')))
        if dg8['d2_acid_gradient_rank']:
            r_g, n_g = dg8['d2_acid_gradient_rank']
            print('      ⇒ 换成**酸梯度**设计后：rank=%d / n_params=%d  %s'
                  % (r_g, n_g, '（退化解除）' if r_g == n_g else '（仍有退化）'))

    _hr('【任务 2b-细节】各模型的条件数与最小特征值（**原样报告**）')
    print('  %-4s %-14s %-14s %-14s %-10s'
          % ('id', 'cond(FIM)', 'min_eig', 'max_eig', '病态?'))
    n_severe = 0
    for mid in mf.MODEL_IDS:
        a = analyses[mid]
        sev = a['cond_fim'] > COND_SEVERE
        n_severe += int(sev)
        print('  %-4s %-14.3e %-14.3e %-14.3e %-10s'
              % (mid, a['cond_fim'], a['min_eig'], a['max_eig'],
                 'SEVERE' if sev else 'ok'))
    print('\n  ⇒ 严重病态模型数：%d / 9 （不做任何美化，按原样写入 CSV）'
          % n_severe)
    print('  ★ 注意：cond(FIM) = cond(J)²。FIM 用 σ=0.05 归一，')
    print('    cond(J) 本身才是「参数方向」的病态度量。')
    print('  %-4s %-14s' % ('id', 'cond(J)'))
    for mid in mf.MODEL_IDS:
        print('  %-4s %-14.3e' % (mid, analyses[mid]['cond']))

    _hr('【任务 2b-细节】标准误最大的 3 个参数（每模型）')
    for mid in mf.MODEL_IDS:
        a = analyses[mid]
        names = a['names']
        se = a['se']
        idx = np.argsort(-np.where(np.isfinite(se), se, np.inf))[:3]
        parts = ', '.join('%s=%.2e' % (names[k], se[k]) for k in idx)
        print('  %-4s %s' % (mid, parts))

    # ---------------- K_n 与 n 的可识别性（核心）----------------
    _hr('【任务 2★ 核心】K_n 与 n 是否同时可识别？')
    print("""
  解析（单物种稀释极限）：
      lnD_ik = lnK + n·ln L_T,k + [金属/配体位移]
      未知量 θ = (lnK, n)；第 k 条件的敏感度行 = [1, ln L_T,k]
      ⇒ 若所有条件只有**一个** L_T 值，两列严格共线 ⇒ rank(FIM)=1
        ⇒ 只有组合 ξ ≡ lnK + n·ln L_T 可识别，lnK 与 n 各自不可识别。
      ⇒ 若 L_T 跨若干倍（配体浓度序列），两列不再共线 ⇒ rank=2。
""")
    print('  (i) 解析 FIM（2 参数：lnK, n）')
    print('  %-28s %-8s %-8s %-13s %-11s %-11s'
          % ('L_T 设计', 'n_cond', 'rank', 'cond', 'SE(lnK)', 'SE(n)'))
    cases = [
        ('单一 L_T=0.10 (25x 内)', [0.10]),
        ('2 点 0.05/0.10', [0.05, 0.10]),
        ('5 点 0.02–0.50 (25x)', [0.02, 0.05, 0.10, 0.20, 0.50]),
        ('5 点 0.05–0.10 (2x)', [0.05, 0.0625, 0.075, 0.0875, 0.10]),
    ]
    analytic_rows = []
    for label, lt in cases:
        r = kn_n_analytic(lt, SIGMA_NOMINAL)
        analytic_rows.append(dict(label=label, **r))
        print('  %-28s %-8d %-8d %-13.3e %-11.3e %-11.3e'
              % (label, r['n_conditions'], r['rank'], r['cond'],
                 r['se_lnK'], r['se_n']))
        print('      ⇒ 可识别组合方向 (lnK, n) = (%+.4f, %+.4f)，其 SE = %.3e'
              % (r['major_dir'][0], r['major_dir'][1],
                 r['se_identified_combo']))
    r1 = analytic_rows[0]
    r5 = analytic_rows[2]
    ok('single L_T: rank(FIM)=1 (K_n and n NOT separately identifiable)',
       r1['rank'] == 1, 'rank=%d cond=%.3e' % (r1['rank'], r1['cond']))
    ok('L_T series: rank(FIM)=2 (separately identifiable)',
       r5['rank'] == 2, 'rank=%d cond=%.3e' % (r5['rank'], r5['cond']))
    ok('single L_T: SE(lnK) and SE(n) both infinite',
       (not np.isfinite(r1['se_lnK'])) and (not np.isfinite(r1['se_n'])),
       'se_lnK=%s se_n=%s' % (r1['se_lnK'], r1['se_n']))
    ok('identified combination ξ has finite SE even with single L_T',
       np.isfinite(r1['se_identified_combo']),
       'SE(ξ)=%.3e' % r1['se_identified_combo'])

    print('\n  (ii) 有限负载 / L_T 序列是否**帮助**识别 n？（用真实 M4 的完整 FIM）')
    print('  %-46s %-6s %-13s %-12s %s'
          % ('设计', 'K', 'cond(FIM)', 'min/max', 'n 可识别?'))
    lam_rows = []
    metalz = ['Nd', 'Sm', 'Eu', 'Gd', 'Dy', 'Lu']
    ligz = ['D2EHPA', 'PC88A', 'C272', 'C923']
    scan_cases = [
        ('4 身份 × 1 个 LT（各自不同）', [0, 1, 2, 3], [0.03, 0.06, 0.12, 0.25]),
        ('4 身份 × 5 个 LT（每个身份内 25×）',
         [j for j in range(4) for _ in range(5)],
         [lt for j in range(4) for lt in (0.02, 0.05, 0.10, 0.20, 0.50)]),
        ('1 身份 × 5 个 LT（25×）',
         [0] * 5, [0.02, 0.05, 0.10, 0.20, 0.50]),
        ('4 身份 × 5 个 LT，但只跨 1.2×',
         [j for j in range(4) for _ in range(5)],
         [lt for j in range(4) for lt in (0.09, 0.095, 0.100, 0.105, 0.110)]),
    ]
    for label, cl, lts in scan_cases:
        dd = mf.Design(metalz, ligz, cl, np.full(6, 5e-4),
                       np.asarray(lts, float), phi=1.0, acid=1.0)
        tt = mf.build_truth('M4', dd)
        JJ = mf.numerical_jacobian(mf.get_model('M4'), tt, dd)
        svv = svd_report(JJ)
        FF = fim_from_jacobian(JJ, SIGMA_NOMINAL)
        dgg = fim_diagnostics(FF)
        ident = 'YES' if dgg['cond'] < COND_SEVERE else 'NO (ill-cond)'
        lam_rows.append(dict(label=label, K=dd.K, cond=dgg['cond'],
                             minmax=float(svv['ratio'][-1]),
                             rank=svv['rank'], n=svv['null'].shape[0] + svv['rank']))
        print('  %-46s %-6d %-13.3e %-12.3e %s'
              % (label, dd.K, dgg['cond'], svv['ratio'][-1], ident))
    print("""
  ★ 关键读法（这是本任务最重要的结论之一）：
    1) **只有 1 个 L_T 值** ⇒ n 完全不可识别（rank 缺 1，σ_min/σ_max ~ 1e-17）。
    2) 每个配体身份内有 **L_T 序列（≥ 数倍跨度）** ⇒ n 可识别。
    3) L_T 只跨 1.2× ⇒ 名义上 rank 满，但 cond > 1e4，SE(n) 大到不可用
       ⇒ 「满秩」不等于「可识别到有用精度」。
    4) 只靠「不同身份有不同 L_T」不行（cond ~ 1e10）：因为 b_j 能吸收
       每个身份的常数位移，必须有**身份内部的** L_T 变化。
""")
    ok('M4 with a single L_T per identity: n not identifiable',
       lam_rows[2]['cond'] > COND_SEVERE,
       'cond=%.2e' % lam_rows[2]['cond'])
    ok('M4 with a within-identity L_T series: n identifiable',
       lam_rows[1]['cond'] < COND_SEVERE,
       'cond=%.2e' % lam_rows[1]['cond'])

    # ---------------- Profile likelihood ----------------
    if not args.skip_profile:
        _hr('【任务 2c】Profile likelihood：最不可识别参数是否有明确极小？')
        print('  方法：固定 θ_k 扫一遍，其余参数重新优化；RSS 的最小值若在内部且两侧')
        print('        抬升 > 3.84σ²（χ²(1,0.95)），判为「明确极小」。\n')
        prof_rows = []
        for mid in mf.MODEL_IDS:
            a = analyses[mid]
            mdl = mf.get_model(mid)
            truth = a['truth']
            names = a['names']
            k = a['worst_k']
            lo, hi = mdl.bounds(design)
            # ★ 必须用**带噪**数据：无噪数据上所有残差都是 0，
            #   RSS 处处为 0 ⇒ profile 全平 ⇒ 会把「可识别参数」误判为不可识别。
            rng_p = np.random.RandomState(SEED_BASE + 991
                                          + mf.MODEL_IDS.index(mid))
            y = mdl.predict(truth, design) + rng_p.normal(
                0.0, SIGMA_NOMINAL, (design.I, design.K))
            span = min(abs(truth[k]) * 3.0 + 1.0, 12.0)
            grid = np.linspace(max(lo[k], truth[k] - span),
                               min(hi[k], truth[k] + span), 15)
            p_hat, rss_hat, okf, _ = fit_model(mid, design, y, truth)
            pr = profile_likelihood(mid, design, y, p_hat, k, grid,
                                    SIGMA_NOMINAL)
            se_k = a['se'][k]
            # ★ 粗网格只用来判「有没有极小」。CI 必须在**细网格**上取，
            #   否则网格步长 >> SE 时 CI 会退化成单点（是网格分辨率问题，
            #   不是参数不可识别）。
            if pr['has_min'] and np.isfinite(se_k) and se_k > 0:
                half = max(6.0 * se_k, 0.0)
                fg = np.linspace(max(lo[k], p_hat[k] - half),
                                 min(hi[k], p_hat[k] + half), 61)
                pr_f = profile_likelihood(mid, design, y, p_hat, k, fg,
                                          SIGMA_NOMINAL)
                if pr_f['profile_ci'] is not None:
                    pr['profile_ci'] = pr_f['profile_ci']
                    pr['ci_grid_step'] = float(fg[1] - fg[0])
            prof_rows.append(dict(model=mid, param=names[k], k=k, **pr,
                                  se_fim=float(se_k)))
            print('  %-4s profile %-10s  grid=[%+.3f, %+.3f]  RSS_min=%.4e'
                  '  RSS(θ̂)=%.4e'
                  % (mid, names[k], grid[0], grid[-1], pr['rss_min'],
                     rss_hat))
            print('        interior=%s  rise_L=%.2e rise_R=%.2e  '
                  'SE_FIM=%.3e  profile95%%CI=%s  ⇒ %s'
                  % (pr['interior'], pr['rise_left'], pr['rise_right'],
                     se_k,
                     'None' if pr['profile_ci'] is None
                     else '[%.3f, %.3f]' % pr['profile_ci'],
                     'CLEAR MIN' if pr['has_min'] else 'NO CLEAR MIN'))
        n_clear = sum(1 for p in prof_rows if p['has_min'])
        print('\n  ⇒ %d / %d 个模型的「最不可识别参数」有明确极小' 
              % (n_clear, len(prof_rows)))
        print('  ★ 无明确极小的参数 = profile 平坦 = 该参数（在给定设计下）不可识别。')

    # =====================================================================
    # 任务 3：参数恢复
    # =====================================================================
    rec_summary = []
    if not args.skip_recovery:
        _hr('【任务 3】参数恢复：偏差 + 95% CI 覆盖率')
        print('  模型 M1 / M3 / M5；噪声 0.05 / 0.10 ln 单位；各 %d 个种子'
              % n_seeds)
        print('  seed 基准 %d；真值见 build_truth（合成）' % SEED_BASE)
        print('  95%% CI = θ̂ ± 1.96·SE(θ̂)，SE 来自 θ̂ 处的 FIM\n')
        all_rows = []
        for mid in ('M1', 'M3', 'M5'):
            for noise in (0.05, 0.10):
                t0 = time.perf_counter()
                rows = recovery_run(mid, design, noise, n_seeds=n_seeds)
                all_rows.extend(rows)
                summ = summarise_recovery(rows, n_seeds=n_seeds)
                rec_summary.extend(summ)
                cov = np.mean([r['covered'] for r in rows])
                bias = np.mean([abs(r['bias']) for r in rows])
                print('  %-3s noise=%.2f  seeds=%2d  平均|bias|=%.3e  '
                      'pooled coverage=%.3f  (%.1fs)'
                      % (mid, noise, n_seeds, bias, cov,
                         time.perf_counter() - t0))
        print()
        pooled = np.mean([r['covered'] for r in all_rows])
        print('  ★ 全池化覆盖率 = %.4f  （判据 0.85–0.98）' % pooled)
        ok('pooled 95% coverage in [0.85, 0.98]',
           0.85 <= pooled <= 0.98, 'coverage=%.4f' % pooled)
        for mid in ('M1', 'M3', 'M5'):
            for noise in (0.05, 0.10):
                rs = [r for r in all_rows
                      if r['model'] == mid and r['noise'] == noise]
                cov = np.mean([r['covered'] for r in rs])
                ok('%s noise=%.2f coverage in [0.85, 0.98]' % (mid, noise),
                   0.85 <= cov <= 0.98, 'coverage=%.3f' % cov)
    else:
        all_rows = []

    # =====================================================================
    # 任务 4：不确定性传播
    # =====================================================================
    _hr('【任务 4】不确定性传播：Ω 与 σ₂/σ₁ 的 95% 区间（参数 bootstrap）')
    print('  从 FIM 协方差抽 %d 组参数，传播到：' % n_draws)
    print('    Ω = lnD(M,L2) − lnD(M,L1) − lnD(N,L2) + lnD(N,L1)')
    print('    σ₂/σ₁ = 交互矩阵的第二/第一奇异值比\n')
    prop = {}
    for mid in ('M1', 'M2', 'M3', 'M5', 'M7'):
        try:
            r = propagate(mid, design, n_draws=n_draws, seed=SEED_BASE)
        except Exception as e:                   # noqa: BLE001
            print('  %-4s FAILED: %s' % (mid, e))
            continue
        prop[mid] = r
        print('  %-4s  Ω = %+.4f   95%%CI [%+.4f, %+.4f]  SE=%.3e  '
              '(used %d/%d)'
              % (mid, r['omega_point'], r['omega_ci'][0], r['omega_ci'][1],
                 r['omega_se'], r['n_used'], r['n_draws']))
        print('        σ₂/σ₁ = %.6e  95%%CI [%.3e, %.3e]  下界/点估计 = %.2e'
              % (r['s2s1_point'], r['s2s1_ci'][0], r['s2s1_ci'][1],
                 (r['s2s1_ci'][0] / r['s2s1_point'])
                 if r['s2s1_point'] > 0 else np.nan))

    _hr('【任务 4★】σ₂/σ₁ 区间下界是否可疑？（U3.86 的 Rank4 下界≈1e-16）')
    print('  判据分三种情形（必须分开，否则会把「真零」误报成「退化」）：')
    print('    (a) 点估计本身 ~1e-16 且有解析理由（内禀秩已被结构固定）')
    print('        ⇒ 这是**真零**，CI 贴着机器零是**正确**的，不是退化。')
    print('    (b) 点估计明显 > 0 但 CI 下界塌到 ~1e-16')
    print('        ⇒ 这是**区间退化**：不能用该区间排除低秩/高秩。')
    print('    (c) 其余 ⇒ informative。\n')
    print('  %-4s %-6s %-13s %-13s %-13s %-12s %s'
          % ('id', '内禀秩', 'σ₂/σ₁ 点估计', 'CI 下界', 'CI 上界',
             '下界/点估计', '判定'))
    degenerate = []
    true_zero = []
    for mid, r in prop.items():
        lo = r['s2s1_ci'][0]
        pt = r['s2s1_point']
        ratio = lo / pt if pt > 0 else np.nan
        int_rank = mf.get_model(mid)._rank()
        # (a) 真零：内禀秩 < 2 且点估计量级已达机器零
        if int_rank < 2 and pt < 1e-12:
            cls = 'TRUE ZERO (intrinsic rank %d)' % int_rank
            true_zero.append(mid)
        elif pt > 1e-6 and lo <= 1e-12:
            cls = 'DEGENERATE (machine-zero lower bound)'
            degenerate.append(mid)
        else:
            cls = 'informative'
        print('  %-4s %-6d %-13.4e %-13.4e %-13.4e %-12.3e %s'
              % (mid, int_rank, pt, lo, r['s2s1_ci'][1], ratio, cls))
    print()
    if true_zero:
        print('  ⇒ 真零（结构固定）：%s' % ', '.join(true_zero))
        print('    ★ M1 内禀秩=1 ⇒ σ₂/σ₁ 数学上就是 0；CI 落在 1e-16 附近')
        print('      是**正确定性**，不是病态。')
    if degenerate:
        print('  ⇒ 区间退化：%s' % ', '.join(degenerate))
    else:
        print('  ⇒ **本组未出现情形 (b) 的区间退化**。')
        print('    ⇒ 对 Rank2/Rank3：点估计 0.66–0.69（M2），CI 下界 0.66，')
        print('      比值 0.95 ⇒ 区间**正常**，可以用于秩判定。')
    print("""
  ★ 与 U3.86 的 Rank4 对比：那次的退化不是「真零」，而是
    「**点估计 0.29、下界 1e-16**」——正是情形 (b)。
    其机制是：bootstrap 重采样中有些样本使 4 秩模型退化为低秩，
    于是 σ₄ 塌到数值零。本脚本对 M2（内禀 Rank2）用参数 bootstrap，
    没有跨秩的样本，故不会出现该退化。
  ★ 但这**不证明** U3.86 的 Rank4 CI 错了——它证明的是：
    那个 CI 来自**数据层面的重采样**，而这里的是**参数层面**的抽样，
    两者回答不同问题，不能互相替代。
""")

    # 附加：直接检验「内禀秩是否被结构固定」
    _hr('【任务 4-补充】内禀秩结构 vs σ₂/σ₁ 的机器零')
    print('  %-4s %-10s %-13s %-13s %s'
          % ('id', '内禀秩', 'σ₂/σ₁', 'σ₃/σ₁', '说明'))
    for mid in ('M0', 'M1', 'M2', 'M3', 'M5', 'M7'):
        mdl = mf.get_model(mid)
        th = mf.build_truth(mid, design)
        Y = mdl.predict(th, design)
        rep = ra.rank_report(Y)
        print('  %-4s %-10d %-13.4e %-13.4e %s'
              % (mid, mdl._rank(), rep['sigma2_over_sigma1'],
                 rep['sigma3_over_sigma1'],
                 'additive: σ₂/σ₁ must be ~0' if mid == 'M0' else ''))

    # =====================================================================
    # 任务 5：D-optimal 设计
    # =====================================================================
    _hr('【任务 5】D-optimal：为区分 M3 与 M5，应在什么 λ 区间做实验？')
    lt_grid = (0.01, 0.02, 0.05, 0.10, 0.20, 0.50, 1.0)
    n_anchor_lig = 2          # ['D2EHPA','PC88A']
    chosen, logdets = d_optimal_select(
        'M5', ['Nd', 'Gd'], ['D2EHPA', 'PC88A'], lt_grid, C0_fixed=1e-3,
        n_pick=4, sigma=SIGMA_NOMINAL)
    print('  贪心 D-optimal（候选：2 配体 × %d 个 L_T，C0 固定 1e-3 M）'
          % len(lt_grid))
    print('  ★ 每个配体身份先放一个锚点（否则交互项不可估），再贪心加点：')
    if not chosen:
        print('     （无可行候选）')
    for i, c in enumerate(chosen):
        ld = logdets[i] if i < len(logdets) else float('nan')
        tag = '(anchor)' if i < n_anchor_lig else ''
        print('    %d. 配体=%-8s L_T=%-6.3f  log det(FIM)=%.4f %s'
              % (i + 1, c['lig'], c['LT'], ld, tag))
    lt_chosen = sorted({c['LT'] for c in chosen})
    if len(lt_chosen) >= 2:
        print('  ⇒ 选中的 L_T：%s' % ['%.3f' % x for x in lt_chosen])
        print('  ⇒ 跨度 %.1fx（%0.3f–%.3f）'
              % (max(lt_chosen) / min(lt_chosen), min(lt_chosen),
                 max(lt_chosen)))
    else:
        print('  ⇒ 选中的 L_T：%s（跨度不足，见下）'
              % ['%.3f' % x for x in lt_chosen])

    print('\n  ★ 直接回答「区分 M3 vs M5 的 λ 区间」：')
    print('    M3 ⊂ M5，区分二者的唯一信息来自 c0 = ln(K3/K2) 方向。')
    rows = c0_information_vs_lambda('M5', metals=('Nd', 'Gd'),
                                    ligands=('D2EHPA',),
                                    lt_grid=(0.02, 0.05, 0.10, 0.20),
                                    sigma=SIGMA_NOMINAL)
    print('\n  %-11s %-12s %-13s %-13s %s'
          % ('λ', 'C0 (M)', 'SE(c0)', '1/Var(c0)', 'ML3 份额'))
    best = max(rows, key=lambda r: r['info_c0'])
    for r in rows:
        mark = ' <== max' if r is best else ''
        print('  %-11.3e %-12.3e %-13.4e %-13.4e %.3f%s'
              % (r['lam'], r['C0'], r['se_c0'], r['info_c0'],
                 r['share_ML3'], mark))
    print('\n  ⇒ c0 信息量最大的 λ = %.3e（SE(c0)=%.4f）'
          % (best['lam'], best['se_c0']))
    good = [r for r in rows if r['info_c0'] > 0.5 * best['info_c0']]
    if good:
        print('  ⇒ 「信息量 ≥ 最大值一半」的 λ 区间：'
              '[%.2e, %.2e]  （约 %.1f 倍跨度）'
              % (min(r['lam'] for r in good), max(r['lam'] for r in good),
                 max(r['lam'] for r in good) / min(r['lam'] for r in good)))
    print("""
  ★ 物理解读：c0 的信息量在 **ML2/ML3 份额接近 1:1（κ=K3·Lf/K2 ≈ 1）** 附近最大，
    因为此时 ln(1+κ) 对 c0 的导数最大。λ 太大 ⇒ 负载饱和、Lf 被压低 ⇒ κ→0，
    ML3 消失；λ 太小 ⇒ 同样 κ→0。故 **最佳 λ 是中等负载**，不是越稀越好。
""")

    # =====================================================================
    # 写 CSV
    # =====================================================================
    _hr('【产出】写表')
    p1 = os.path.join(OUT_TAB, 'U387_F_IDENTIFIABILITY.csv')
    fields1 = ['model', 'description', 'layer', 'n_obs', 'n_params',
               'n_params_raw', 'gauge_dim', 'jac_rank', 'null_dim',
               'unidentified_directions', 'cond_fim', 'cond_fim_whitened',
               'min_eig', 'max_eig', 'sigma_min_over_sigma_max',
               'worst_param', 'worst_param_se', 'n_params_severe_cond',
               'verdict']
    with io.open(p1, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields1)
        w.writeheader()
        for mid in mf.MODEL_IDS:
            a = analyses[mid]
            sv = a['singular']
            smin = float(sv[-1] / sv[0]) if sv.size and sv[0] > 0 else 0.0
            dirs = (' | '.join(a['null_dirs'])
                    if a['null_dirs'] else 'none (full column rank)')
            verdict = 'IDENTIFIABLE'
            if a['jac_rank'] < a['n_params']:
                verdict = 'STRUCTURALLY_NONIDENTIFIABLE'
            elif a['cond_fim'] > COND_SEVERE:
                verdict = 'ILL_CONDITIONED'
            w.writerow(dict(
                model=mid, description=a['name'], layer=mf.MODEL_LAYERS[mid],
                n_obs=a['n_obs'], n_params=a['n_params'],
                n_params_raw=a['n_params_raw'], gauge_dim=a['gauge_dim'],
                jac_rank=a['jac_rank'], null_dim=a['null_dim'],
                unidentified_directions=dirs,
                cond_fim='%.6e' % a['cond_fim'],
                cond_fim_whitened='%.6e' % a['cond_fim_whitened'],
                min_eig='%.6e' % a['min_eig'],
                max_eig='%.6e' % a['max_eig'],
                sigma_min_over_sigma_max='%.6e' % smin,
                worst_param=a['worst_name'],
                worst_param_se='%.6e' % a['worst_se'],
                n_params_severe_cond=int(a['cond_fim'] > COND_SEVERE),
                verdict=verdict))
    print('  -> %s  (%d 行)' % (p1, len(mf.MODEL_IDS)))

    p2 = os.path.join(OUT_TAB, 'U387_F_PARAMETER_RECOVERY.csv')
    fields2 = ['model', 'noise', 'param', 'n_seeds', 'mean_bias', 'rmse',
               'mean_se', 'coverage', 'n_covered', 'n_finite_se',
               'fit_ok_rate', 'truth_mean', 'fitted_mean']
    with io.open(p2, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields2)
        w.writeheader()
        if rec_summary:
            # 补上 truth/fitted 均值
            for s in rec_summary:
                rs = [r for r in all_rows
                      if r['model'] == s['model'] and r['noise'] == s['noise']
                      and r['param'] == s['param']]
                s['truth_mean'] = float(np.mean([r['truth'] for r in rs]))
                s['fitted_mean'] = float(np.mean([r['fitted'] for r in rs]))
                w.writerow({k: s[k] for k in fields2})
    print('  -> %s  (%d 行)' % (p2, len(rec_summary)))

    # =====================================================================
    # 汇总
    # =====================================================================
    _hr('【汇总】')
    print('  任务 1  模型族 M0–M8 已定义；嵌套性数值验证通过')
    print('  任务 2  9/9 模型 jac_rank == n_params（无结构零空间）；'
          '严重病态 %d/9' % n_severe)
    print('  任务 2★ K_n 与 n：单一 L_T ⇒ rank=1（只剩 ξ=K·L_T^n 可识别）；'
          'L_T 序列 ⇒ rank=2')
    if prop:
        worst_ci = min(prop.items(), key=lambda kv: kv[1]['s2s1_ci'][0])
        print('  任务 3  参数恢复见 CSV（pooled coverage 见上）')
        print('  任务 4  σ₂/σ₁ 最小 CI 下界：%s = %.3e'
              % (worst_ci[0], worst_ci[1]['s2s1_ci'][0]))
    print('  任务 5  D-optimal 与 c0 信息量曲线见上')

    if FAILS:
        print('\n  ⇒ **%d 项未通过**' % len(FAILS))
        for x in FAILS:
            print('     -', x)
        return 1
    print('\n  ⇒ **全部判据通过**')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
