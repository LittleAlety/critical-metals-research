# -*- coding: utf-8 -*-
"""scratch_lb5: final numbers for T7/T8 report."""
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


r = np.random.RandomState(20261209)
al = r.uniform(-0.5, 0.5, 14)
be = r.uniform(-0.5, 0.5, 15)
u = r.uniform(-1, 1, 14)
v = r.uniform(-1, 1, 15)
Z = mp.matrix(14, 15)
for i in range(14):
    for j in range(15):
        Z[i, j] = mp.mpf(al[i]) + mp.mpf(be[j]) + mp.mpf(u[i]) * mp.mpf(v[j]) + NL

print("=== 1. effective rank: how many sigma above tolerance? ===")
print("  %-8s %-12s %-12s %-12s %s" % ('lam', 's2/s1', 's3/s1', 's5/s1', 'count>1e-2'))
for lam_s in ['0.05', '0.07', '0.1', '0.2', '0.3']:
    lam = mp.mpf(lam_s)
    Y = mp.matrix(14, 15)
    for i in range(14):
        for j in range(15):
            Y[i, j] = Psi(Z[i, j], lam)
    S = sv(center(Y))
    cnt = sum(1 for x in S if x / S[0] > mp.mpf('1e-2'))
    print("  %-8s %-12.4e %-12.4e %-12.4e %d" % (lam_s, float(S[1] / S[0]),
                                                 float(S[2] / S[0]), float(S[4] / S[0]), cnt))

print("\n=== 2. comparison to real Stamberga, at realistic lambda=0.07 ===")
lam = mp.mpf('0.07')
Y = mp.matrix(14, 15)
for i in range(14):
    for j in range(15):
        Y[i, j] = Psi(Z[i, j], lam)
S = sv(center(Y))
real = {'s2': 0.2911, 's3': 0.2227, 's4': 0.1511}
print("  %-10s %-16s %-16s %s" % ('quantity', 'load (lam=0.07)', 'real Stamberga', 'gap factor'))
for k, j in [('s2', 1), ('s3', 2), ('s4', 3)]:
    mine = S[j] / S[0]
    print("  %-10s %-16.4e %-16.4f %s" % (k, float(mine), real[k],
                                          '%.1f' % (real[k] / float(mine))))

print("\n=== 3. data-precision floor ===")
sigma1 = mp.mpf('3.381')
digit_err = mp.mpf('0.011')
floor = digit_err / sigma1
print("  Stamberga sigma1 = 3.381, digitisation error = 0.011 logD")
print("  => noise floor in sigma_j/sigma1 ~ %.4f" % float(floor))
lam = mp.mpf('0.07')
Y = mp.matrix(14, 15)
for i in range(14):
    for j in range(15):
        Y[i, j] = Psi(Z[i, j], lam)
S = sv(center(Y))
for j in [1, 2, 3]:
    r_ = S[j] / S[0]
    print("  load sigma_%d/sigma_1 = %.3e   vs noise floor %.3e   => %s"
          % (j + 1, float(r_), float(floor),
             'DETECTABLE' if r_ > floor else 'BELOW NOISE (%.1fx)' % float(floor / r_)))

print("\n=== 4. rank=full vs rank=1: both statements, precise ===")
print("  %-8s %-12s %-12s %s" % ('lam', 'alg rank', 'eff rank@1e-2', 'eff rank@1e-6'))
for lam_s in ['1e-8', '1e-4', '0.01', '0.07', '0.1', '0.3']:
    lam = mp.mpf(lam_s)
    Y = mp.matrix(14, 15)
    for i in range(14):
        for j in range(15):
            Y[i, j] = Psi(Z[i, j], lam)
    S = sv(center(Y))
    a = sum(1 for x in S if x / S[0] > mp.mpf('1e-45'))
    b = sum(1 for x in S if x / S[0] > mp.mpf('1e-2'))
    c = sum(1 for x in S if x / S[0] > mp.mpf('1e-6'))
    print("  %-8s %-12d %-12d %d" % (lam_s, a, b, c))
