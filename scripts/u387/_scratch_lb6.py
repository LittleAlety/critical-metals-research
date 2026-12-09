# -*- coding: utf-8 -*-
"""scratch_lb6: rho_j decay law -> effective rank scaling."""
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

lam = mp.mpf('1e-4')
Y = mp.matrix(14, 15)
for i in range(14):
    for j in range(15):
        Y[i, j] = Psi(Z[i, j], lam)
S = sv(center(Y))
print("=== rho_j = sigma_j/(sigma_1*lambda), lam=1e-4 ===")
rho = [S[j] / (S[0] * lam) for j in range(len(S))]
for j in range(1, 13):
    ratio = rho[j - 1] / rho[j] if j >= 2 and rho[j] > 0 else None
    print("  j=%-2d rho_j=%-14s  rho_{j-1}/rho_j=%s" % (
        j + 1, mp.nstr(rho[j], 6),
        mp.nstr(ratio, 5) if ratio else '-'))

print("\n=== effective rank vs lambda (tolerance 1e-2, 1e-6) ===")
print("  %-10s %-12s %-12s %s" % ('lam', 'eff@1e-2', 'eff@1e-6', 'log10(1/lam)'))
for lam_s in ['1e-8', '1e-6', '1e-4', '1e-3', '1e-2', '0.05', '0.1', '0.2', '0.3']:
    lm = mp.mpf(lam_s)
    Y = mp.matrix(14, 15)
    for i in range(14):
        for j in range(15):
            Y[i, j] = Psi(Z[i, j], lm)
    S = sv(center(Y))
    b = sum(1 for x in S if x / S[0] > mp.mpf('1e-2'))
    c = sum(1 for x in S if x / S[0] > mp.mpf('1e-6'))
    print("  %-10s %-12d %-12d %.1f" % (lam_s, b, c, float(-mp.log10(lm))))
