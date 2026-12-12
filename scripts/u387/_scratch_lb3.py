# -*- coding: utf-8 -*-
"""scratch_lb3: genericity across seeds + effective rank vs real data."""
import numpy as np
import mpmath as mp

mp.mp.dps = 60
N_ORDER = mp.mpf(3)
PHI = mp.mpf(1)
LT = mp.mpf('0.1')
NL = N_ORDER * mp.log(LT)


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


def build(m, n, seed, spread=0.5, uspread=1.0):
    r = np.random.RandomState(seed)
    al = r.uniform(-spread, spread, m)
    be = r.uniform(-spread, spread, n)
    u = r.uniform(-uspread, uspread, m)
    v = r.uniform(-uspread, uspread, n)
    Z = mp.matrix(m, n)
    for i in range(m):
        for j in range(n):
            Z[i, j] = mp.mpf(al[i]) + mp.mpf(be[j]) + mp.mpf(u[i]) * mp.mpf(v[j]) + NL
    return Z


print("=== genericity: 14x15, 12 seeds, lam=1e-2 ===")
print("  %-6s %-10s %-10s %s" % ('seed', 'alg rank', 'ceiling', 'sigma2/s1'))
full = 0
for seed in range(12):
    Z = build(14, 15, 1000 + seed)
    lam = mp.mpf('1e-2')
    Y = mp.matrix(14, 15)
    for i in range(14):
        for j in range(15):
            Y[i, j] = Psi(Z[i, j], lam)
    S = sv(center(Y))
    rk = sum(1 for x in S if x / S[0] > mp.mpf('1e-45'))
    full += (rk == 13)
    print("  %-6d %-10d %-10d %.3e" % (1000 + seed, rk, 13, float(S[1] / S[0])))
print("  => %d/12 at full ceiling rank 13" % full)

print("\n=== also: narrow designs (small spread) ===")
for spread in [0.05, 0.2, 0.5, 1.0]:
    Z = build(14, 15, 20261209, spread=spread)
    lam = mp.mpf('1e-2')
    Y = mp.matrix(14, 15)
    for i in range(14):
        for j in range(15):
            Y[i, j] = Psi(Z[i, j], lam)
    S = sv(center(Y))
    rk = sum(1 for x in S if x / S[0] > mp.mpf('1e-45'))
    print("  alpha/beta spread=%-5s  alg rank=%2d  sigma2/s1=%.3e" % (spread, rk, float(S[1] / S[0])))

print("\n=== EFFECTIVE rank comparison: load mechanism vs real Stamberga ===")
Z = build(14, 15, 20261209)
print("  %-8s %-12s %-12s %-12s %s" % ('lam', 's2/s1', 's3/s1', 'eff_rank(entropy)', 'numrank@1e-2'))
for lam_s in ['0.05', '0.07', '0.1', '1e-2']:
    lam = mp.mpf(lam_s)
    Y = mp.matrix(14, 15)
    for i in range(14):
        for j in range(15):
            Y[i, j] = Psi(Z[i, j], lam)
    S = sv(center(Y))
    e = [x ** 2 for x in S]
    tot = sum(e)
    p = [x / tot for x in e if x > 0]
    eff = mp.e ** (-sum(x * mp.log(x) for x in p))
    nr = sum(1 for x in S if x / S[0] > mp.mpf('1e-2'))
    print("  %-8s %-12.4e %-12.4e %-12.4f %d" % (lam_s, float(S[1] / S[0]),
                                                 float(S[2] / S[0]), float(eff), nr))
print("\n  real Stamberga (from U387-B §2.1): s2/s1=0.2911, s3/s1=0.2227, s4/s1=0.1511")
print("  => load at lam=0.07 gives s2/s1 ~ 2e-4: gap factor ~1.5e3")

print("\n=== does rank ever DROP below ceiling as lam grows? 14x15 lam up to 1/3 ===")
for lam_s in ['1e-8', '1e-4', '0.01', '0.1', '0.2', '0.3', '0.3333']:
    lam = mp.mpf(lam_s)
    Y = mp.matrix(14, 15)
    for i in range(14):
        for j in range(15):
            Y[i, j] = Psi(Z[i, j], lam)
    S = sv(center(Y))
    rk = sum(1 for x in S if x / S[0] > mp.mpf('1e-45'))
    print("  lam=%-8s alg rank=%2d  s2/s1=%.3e" % (lam_s, rk, float(S[1] / S[0])))
