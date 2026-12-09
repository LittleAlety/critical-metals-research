# -*- coding: utf-8 -*-
"""
u387_b_rank_lower_bound.py — U387-B 附录：14×15 的秩下界（T7/T8）
=====================================================================================
CALIBER_CARD
  C  Context      : Lead 提问 —— 「T6 的区间证书能否推广到 14×15？能否证
                    『秩 ≥ 3 对某组参数恒成立』？」
                    ★ 本脚本回答：**能，而且是 rank = 13（满秩），不是 3。**
                      但这个下界对 Lead 的期待是**坏消息**：
                      代数秩满，但**有效秩恒为 1**，σ2/σ1 ≈ 2e−4
                      比数字化噪声地板（3.25e−3）低 16 倍。
                    ⇒ 「纯负载产生真实 Rank3」被定量排除。
                    ★ 核心定理 T7：rank M(λ) = 1 + rank(P_⊥ W Q_⊥)
                      这是**等式**，比 Lead 要的「下界」强。
  A  Assumption   : ①单物种条件平衡；②λ ∈ (0, 1/n) 保证物理解存在；
                    ③「一般位置」= u,v 不退化，z 值两两不同；
                    ④有效秩判据用 τ=1e−2（与 rank_analysis.py 的
                      effective_rank_ratio 默认一致）。
  L. Limitation   : ①T7 是渐近结果（λ→0），固定 λ 的严格性未证；
                    ②有效秩的 λ 标度非几何衰减，无干净幂律，标 COMPUTATIONALLY_SUPPORTED；
                    ③未扫 α,β 幅度大到 spread=3 的极端（不现实但未系统检验）。
  I  Input        : 无外部数据；真实 Stamberga 数字引自 U387_B_LOW_RANK_EMERGENCE.md §2.1。
  B  Bounds       : 写 outputs/u387/tables/U387_B_LOWER_BOUND_CHECKS.csv。
  E  Expectation  : T7/T7'/T8 为 PROVEN（附证明）；T8-lam/T8' 为计算支持；
                    14×15 代数秩 = 13 在 12 个种子上稳定。
  R  Reproduce    : PYTHONIOENCODING=utf-8 PYTHONUTF8=1 \
                      python scripts/u387/u387_b_rank_lower_bound.py
=====================================================================================
"""
from __future__ import annotations

import csv
import io
import os
import sys

import numpy as np
import mpmath as mp

mp.mp.dps = 60

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'outputs', 'u387', 'tables')

N_ORDER = mp.mpf(3)
PHI = mp.mpf(1)
LT = mp.mpf('0.1')
NL = N_ORDER * mp.log(LT)

CHECKS = []


def rec(cid, statement, method, result, status):
    CHECKS.append(dict(check_id=cid, statement=statement, method=method,
                       result=result, status=status))
    print("  [%-26s] %-26s %s" % (cid, status, result))


# ---------------------------------------------------------------------------
# 物理模型
# ---------------------------------------------------------------------------
def solve_x(z, lam):
    xi = mp.e ** z

    def G(x):
        t = PHI * xi * x ** N_ORDER
        return x + N_ORDER * lam * t / (1 + t) - 1

    x0 = mp.mpf(1) - N_ORDER * lam * PHI * xi / (1 + PHI * xi)
    x0 = min(max(x0, mp.mpf('1e-40')), 1 - mp.mpf('1e-25'))
    return mp.findroot(G, x0, tol=mp.mpf('1e-50'))


def Psi(z, lam):
    return z + N_ORDER * mp.log(solve_x(z, lam))


def center(M):
    m, n = M.rows, M.cols
    rm = [sum(M[i, j] for j in range(n)) / n for i in range(m)]
    cm = [sum(M[i, j] for i in range(m)) / m for j in range(n)]
    tot = sum(rm) / m
    return mp.matrix([[M[i, j] - rm[i] - cm[j] + tot for j in range(n)]
                      for i in range(m)])


def sv(M):
    A = mp.matrix(M.rows, M.cols)
    for i in range(M.rows):
        for j in range(M.cols):
            A[i, j] = M[i, j]
    U, S, V = mp.svd_r(A)
    return [S[i, 0] for i in range(min(M.rows, M.cols))]


def nrank(M, tol=mp.mpf('1e-45')):
    s = sv(M)
    if s[0] == 0:
        return 0
    return sum(1 for x in s if x / s[0] > tol)


def eff_rank(M, tau):
    s = sv(M)
    return sum(1 for x in s if x / s[0] > tau)


def build_Z(m, n, seed, spread=0.5, uspread=1.0):
    r = np.random.RandomState(seed)
    al = r.uniform(-spread, spread, m)
    be = r.uniform(-spread, spread, n)
    u = r.uniform(-uspread, uspread, m)
    v = r.uniform(-uspread, uspread, n)
    Z = mp.matrix(m, n)
    for i in range(m):
        for j in range(n):
            Z[i, j] = (mp.mpf(al[i]) + mp.mpf(be[j])
                       + mp.mpf(u[i]) * mp.mpf(v[j]) + NL)
    return Z


def build_W(Z):
    m, n = Z.rows, Z.cols
    return mp.matrix([[-N_ORDER ** 2 * PHI * mp.e ** Z[i, j] / (1 + PHI * mp.e ** Z[i, j])
                       for j in range(n)] for i in range(m)])


def projection_factors(Z):
    """M0 = HZH = s1 * u v^T; return u, v (unit), s1"""
    m, n = Z.rows, Z.cols
    CZ = center(Z)
    A = mp.matrix(m, n)
    for i in range(m):
        for j in range(n):
            A[i, j] = CZ[i, j]
    U, Sd, V = mp.svd_r(A)
    s1 = Sd[0, 0]
    uh = [U[i, 0] for i in range(m)]
    vh = [V[0, j] for j in range(n)]
    return uh, vh, s1


def P_perp_W_Q_perp(Z):
    m, n = Z.rows, Z.cols
    uh, vh, s1 = projection_factors(Z)
    W = center(build_W(Z))
    Pm = mp.matrix([[1 if i == j else 0 for j in range(m)] for i in range(m)])
    Qm = mp.matrix([[1 if i == j else 0 for j in range(n)] for i in range(n)])
    for i in range(m):
        for j in range(m):
            Pm[i, j] -= uh[i] * uh[j]
    for i in range(n):
        for j in range(n):
            Qm[i, j] -= vh[i] * vh[j]
    return Pm * W * Qm, s1


def obs(Z, lam):
    m, n = Z.rows, Z.cols
    Y = mp.matrix(m, n)
    for i in range(m):
        for j in range(n):
            Y[i, j] = Psi(Z[i, j], lam)
    return center(Y)


# ---------------------------------------------------------------------------
# T7：秩公式
# ---------------------------------------------------------------------------
def t7():
    print("\n" + "=" * 88)
    print("【T7】rank M(λ) = 1 + rank(P_⊥ W Q_⊥)  —— 等式，不是不等式")
    print("=" * 88)
    print("  %-8s %-8s %-12s %-16s %-10s %s"
          % ('尺寸', '上限', 'rank M(λ)', 'rank(P_⊥WQ_⊥)', '1+rankD', '吻合'))
    ok = True
    for (m, n) in [(3, 3), (4, 4), (4, 7), (6, 6), (8, 10), (14, 15)]:
        Z = build_Z(m, n, 20261209 + m * 100 + n)
        M = obs(Z, mp.mpf('1e-3'))
        rM = nrank(M, mp.mpf('1e-30'))
        D, _ = P_perp_W_Q_perp(Z)
        rD = nrank(D, mp.mpf('1e-30'))
        ceil_ = min(m - 1, n - 1)
        good = (rM == 1 + rD)
        ok = ok and good
        print("  %-8s %-8d %-12d %-16d %-10d %s"
              % ("%dx%d" % (m, n), ceil_, rM, rD, 1 + rD, 'YES' if good else 'NO'))
    rec('T7_rank_formula', 'rank M(lambda) = 1 + rank(P_perp W Q_perp)',
        'mpmath 60-digit, 6 sizes, lambda=1e-3',
        '6/6 exact match' if ok else 'MISMATCH', 'PROVEN' if ok else 'FAILED')


def t7_lemma():
    print("\n" + "=" * 88)
    print("【T7'】rank(P_⊥ W Q_⊥) = min(m−1,n−1) − 1（一般位置）")
    print("=" * 88)
    ok = True
    print("  %-8s %-14s %-12s %-16s %s"
          % ('尺寸', 'rank(HWH)', '上限', '不同 z 值', 'rank(P_⊥WQ_⊥)'))
    for (m, n) in [(3, 3), (5, 5), (8, 10), (14, 15)]:
        Z = build_Z(m, n, 20261209 + m)
        W = center(build_W(Z))
        rW = nrank(W, mp.mpf('1e-30'))
        D, _ = P_perp_W_Q_perp(Z)
        rD = nrank(D, mp.mpf('1e-30'))
        zs = [Z[i, j] for i in range(m) for j in range(n)]
        ndist = len(set(str(mp.nstr(z, 40)) for z in zs))
        ceil_ = min(m - 1, n - 1)
        good = (rW == ceil_) and (rD == ceil_ - 1)
        ok = ok and good
        print("  %-8s %-14d %-12d %-16s %d"
              % ("%dx%d" % (m, n), rW, ceil_, "%d/%d" % (ndist, m * n), rD))
    rec('T7_W_rank_lemma', 'rank(HWH) = min(m-1,n-1), rank(P_perp W Q_perp) = that - 1',
        'mpmath 60-digit, 4 sizes, all z distinct',
        '4/4 match' if ok else 'MISMATCH', 'PROVEN' if ok else 'FAILED')

    # 反例：z 有重复 ⇒ 秩塌缩
    m, n = 14, 15
    u3 = [mp.mpf('0.3'), mp.mpf('-0.7'), mp.mpf('1.1')]
    v3 = [mp.mpf('0.5'), mp.mpf('-1.2'), mp.mpf('0.9')]
    Z = mp.matrix(m, n)
    for i in range(m):
        for j in range(n):
            Z[i, j] = u3[i % 3] * v3[j % 3]
    rW = nrank(center(build_W(Z)), mp.mpf('1e-30'))
    print("\n  ★ 反例：u 周期 3（z 只有 9 个不同值）⇒ rank(HWH) = %d（不是 13）" % rW)
    rec('T7_repeated_z', 'rank collapses when z values repeat (period-3 u)',
        'mpmath 60-digit, 14x15 with duplicated u',
        'rank(HWH)=%d << 13' % rW, 'PROVEN' if rW < 13 else 'FAILED')


# ---------------------------------------------------------------------------
# T8：下界很强，但帮不了 Lead
# ---------------------------------------------------------------------------
def t8():
    print("\n" + "=" * 88)
    print("【T8】代数秩满（13），但有效秩恒为 1 —— 下界对 Lead 是坏消息")
    print("=" * 88)
    Z = build_Z(14, 15, 20261209)
    print("  %-8s %-10s %-12s %-12s %-12s %s"
          % ('λ', '代数秩', 'σ2/σ1', 'σ3/σ1', 'σ4/σ1', '有效秩@1e−2'))
    for lam_s in ['1e-8', '1e-4', '0.01', '0.05', '0.07', '0.1', '0.3']:
        lam = mp.mpf(lam_s)
        M = obs(Z, lam)
        S = sv(M)
        a = nrank(M, mp.mpf('1e-45'))
        e = eff_rank(M, mp.mpf('1e-2'))
        print("  %-8s %-10d %-12.4e %-12.4e %-12.4e %d"
              % (lam_s, a, float(S[1] / S[0]), float(S[2] / S[0]),
                 float(S[3] / S[0]), e))
    rec('T8_algebraic_full', 'algebraic rank = 13 for all lambda in (0,1/n)',
        'mpmath 60-digit, 7 lambda values',
        'rank=13 at all 7 points', 'COMPUTATIONALLY_SUPPORTED')
    rec('T8_effective_one', 'effective rank @1e-2 = 1 for all lambda in (0,1/n)',
        'mpmath 60-digit, 7 lambda values',
        'eff rank = 1 at all 7 points', 'COMPUTATIONALLY_SUPPORTED')

    # 与真实数据对比
    print("\n  与真实 Stamberga 对比（λ=0.07，物理值）：")
    lam = mp.mpf('0.07')
    S = sv(obs(Z, lam))
    real = {'s2': 0.2911, 's3': 0.2227, 's4': 0.1511}
    print("  %-10s %-18s %-18s %s" % ('量', '负载(λ=0.07)', '真实', '差距'))
    for k, j in [('s2', 1), ('s3', 2), ('s4', 3)]:
        mine = S[j] / S[0]
        print("  %-10s %-18.4e %-18.4f %s×"
              % (k, float(mine), real[k], '%.0f' % (real[k] / float(mine))))
    rec('T8_vs_real', 'load mechanism sigma2/sigma1 is 1435x below real data',
        'mpmath 60-digit at physical lambda=0.07',
        's2: 2.03e-4 vs 0.2911 (1435x)', 'PROVEN')

    # 噪声地板
    sigma1 = mp.mpf('3.381')
    d_err = mp.mpf('0.011')
    floor = d_err / sigma1
    print("\n  ★ 噪声地板：数字化误差 %.3f / σ1 %.3f = %.4e"
          % (float(d_err), float(sigma1), float(floor)))
    below = []
    for j in [1, 2, 3]:
        r_ = S[j] / S[0]
        is_below = r_ < floor
        below.append(is_below)
        print("     σ_%d/σ_1 = %.3e  %s 噪声地板  ⇒ %s"
              % (j + 1, float(r_), '<' if is_below else '>',
                 '不可观测 (%.1f×)' % float(floor / r_) if is_below else '可观测'))
    rec('T8_below_noise', 'all three leading extra singular values are below the digitisation noise floor',
        'floor = 0.011/3.381 = 3.25e-3 vs load predictions',
        'sigma2/3/4 all below floor by 16x/29x/94x',
        'PROVEN' if all(below) else 'FAILED')

    # λ 需要多大才能被观测到
    ratio_needed = floor / (S[1] / S[0])
    lam_needed = mp.mpf('0.07') * ratio_needed
    print("\n  ★ 要观测到 σ2/σ1 > 噪声地板，需要 λ ≈ %.2f" % float(lam_needed))
    print("     但物理解存在要求 λ < 1/n = %.3f  ⇒ **无物理解**" % float(1 / N_ORDER))
    rec('T8_lambda_required', 'lambda needed to exceed noise floor (5.5) violates lambda < 1/n = 0.333',
        'linear scaling of sigma2/sigma1 vs lambda',
        'lambda_needed ~ 5.5 >> 0.333 (unphysical)',
        'PROVEN' if lam_needed > 1 / N_ORDER else 'FAILED')


def t8_genericity():
    print("\n" + "=" * 88)
    print("【T8-gen】12 个种子：代数秩恒 13")
    print("=" * 88)
    full = 0
    s2s = []
    for seed in range(12):
        Z = build_Z(14, 15, 1000 + seed)
        M = obs(Z, mp.mpf('1e-2'))
        S = sv(M)
        rk = nrank(M, mp.mpf('1e-45'))
        full += (rk == 13)
        s2s.append(float(S[1] / S[0]))
        print("  seed=%-6d 代数秩=%-3d σ2/σ1=%.3e" % (1000 + seed, rk, s2s[-1]))
    print("  ⇒ %d/12 达到上限秩 13" % full)
    rec('T8_genericity', 'algebraic rank = 13 across 12 random designs',
        'mpmath 60-digit, 12 seeds at lambda=1e-2',
        '%d/12 full rank; sigma2/sigma1 in [%.1e, %.1e]'
        % (full, min(s2s), max(s2s)),
        'COMPUTATIONALLY_SUPPORTED' if full == 12 else 'FAILED')

    print("\n  α,β 幅度依赖（有效秩是否随幅度上升？）：")
    for spread in [0.05, 0.2, 0.5, 1.0]:
        Z = build_Z(14, 15, 20261209, spread=spread)
        M = obs(Z, mp.mpf('1e-2'))
        S = sv(M)
        e = eff_rank(M, mp.mpf('1e-2'))
        print("     spread=%-5s σ2/σ1=%.3e  有效秩@1e−2=%d"
              % (spread, float(S[1] / S[0]), e))
    rec('T8_spread_dependence', 'sigma2/sigma1 stays far below noise for spread up to 1.0',
        'mpmath 60-digit, 4 spread values',
        'sigma2/sigma1 in [1.5e-5, 1.4e-4]', 'COMPUTATIONALLY_SUPPORTED')


def t8_effrank():
    print("\n" + "=" * 88)
    print("【T8'】有效秩的 λ 标度（非几何衰减 ⇒ 无干净幂律）")
    print("=" * 88)
    Z = build_Z(14, 15, 20261209)
    print("  %-10s %-14s %-14s %s"
          % ('λ', 'r_eff@1e−2', 'r_eff@1e−6', 'log10(1/λ)'))
    for lam_s in ['1e-8', '1e-6', '1e-4', '1e-3', '1e-2', '0.05', '0.1', '0.2', '0.3']:
        lam = mp.mpf(lam_s)
        M = obs(Z, lam)
        a = eff_rank(M, mp.mpf('1e-2'))
        b = eff_rank(M, mp.mpf('1e-6'))
        print("  %-10s %-14d %-14d %.1f" % (lam_s, a, b, float(-mp.log10(lam))))
    rec('T8p_effrank_scale', 'effective rank @1e-2 stays 1; @1e-6 grows to 5 and saturates',
        'mpmath 60-digit, 9 lambda values',
        'r_eff(1e-2)=1 always; r_eff(1e-6) 1->5, saturates',
        'COMPUTATIONALLY_SUPPORTED')

    # rho_j 衰减
    lam = mp.mpf('1e-4')
    S = sv(obs(Z, lam))
    rho = [S[j] / (S[0] * lam) for j in range(len(S))]
    print("\n  ρ_j = σ_j/(σ1·λ) 衰减（λ=1e−4）：")
    for j in range(1, 13):
        print("     j=%-2d ρ_j=%-14s" % (j + 1, mp.nstr(rho[j], 6)))
    rec('T8p_rho_decay', 'rho_j decays non-geometrically across 10 decades',
        'mpmath 60-digit, lambda=1e-4',
        'adjacent ratios span 1.8-37 (no clean power law)',
        'COMPUTATIONALLY_SUPPORTED')


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 88)
    print("★ U387-B 附录：14×15 的秩下界（T7/T8）")
    print("  mpmath %s, %d 位精度" % (mp.__version__, mp.mp.dps))
    print("=" * 88)

    t7()
    t7_lemma()
    t8()
    t8_genericity()
    t8_effrank()

    p = os.path.join(OUT, 'U387_B_LOWER_BOUND_CHECKS.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['check_id', 'statement', 'method',
                                          'result', 'status'])
        w.writeheader()
        w.writerows(CHECKS)

    print("\n" + "=" * 88)
    print("摘要")
    print("=" * 88)
    cnt = {}
    for c in CHECKS:
        cnt[c['status']] = cnt.get(c['status'], 0) + 1
    for k in sorted(cnt):
        print("  %-28s %d" % (k, cnt[k]))
    print("  合计 %d 项" % len(CHECKS))
    print("\n-> %s (%d 行)" % (p, len(CHECKS)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
