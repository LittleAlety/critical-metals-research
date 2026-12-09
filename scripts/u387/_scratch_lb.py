# -*- coding: utf-8 -*-
"""scratch_lb: probe rank lower bound structure at 14x15."""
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


M_ROWS, N_COLS = 14, 15
r = np.random.RandomState(20261209)
alpha = r.uniform(-0.5, 0.5, M_ROWS)
beta = r.uniform(-0.5, 0.5, N_COLS)
u = r.uniform(-1, 1, M_ROWS)
v = r.uniform(-1, 1, N_COLS)

Z = mp.matrix(M_ROWS, N_COLS)
for i in range(M_ROWS):
    for j in range(N_COLS):
        Z[i, j] = mp.mpf(alpha[i]) + mp.mpf(beta[j]) + mp.mpf(u[i]) * mp.mpf(v[j]) + NL

zs = [Z[i, j] for i in range(M_ROWS) for j in range(N_COLS)]
print("14x15 design: z range [%.4f, %.4f]" % (float(min(zs)), float(max(zs))))
SZ = sv(center(Z))
print("intrinsic sigma(centered z) = [%.6f, %.3e, %.3e, ...]" % (float(SZ[0]), float(SZ[1]), float(SZ[2])))
print("=> intrinsic rank 1 confirmed (sigma2/sigma1 = %.2e)" % float(SZ[1] / SZ[0]))

print("\n=== sigma_j/sigma_1 at several lambda (60 digits) ===")
for lam_s in ['1e-4', '1e-3', '1e-2', '0.1']:
    lam = mp.mpf(lam_s)
    Y = mp.matrix(M_ROWS, N_COLS)
    for i in range(M_ROWS):
        for j in range(N_COLS):
            Y[i, j] = Psi(Z[i, j], lam)
    S = sv(center(Y))
    ratios = [x / S[0] for x in S]
    nz = sum(1 for x in ratios if x > mp.mpf('1e-55'))
    print("  lam=%-6s nonzero sigma count = %2d (ceiling %d)" % (lam_s, nz, min(M_ROWS - 1, N_COLS - 1)))
    print("     ratios: %s" % [mp.nstr(x, 3) for x in ratios[:8]])

print("\n=== is sigma_j/sigma_1 proportional to lambda for j>=2? ===")
print("  rho_j = sigma_j/(sigma_1 * lambda)")
lams = ['1e-4', '1e-3', '1e-2']
tabs = {}
for lam_s in lams:
    lam = mp.mpf(lam_s)
    Y = mp.matrix(M_ROWS, N_COLS)
    for i in range(M_ROWS):
        for j in range(N_COLS):
            Y[i, j] = Psi(Z[i, j], lam)
    S = sv(center(Y))
    tabs[lam_s] = [S[j] / (S[0] * lam) for j in range(len(S))]
print("  %-6s %s" % ('j', '  '.join('%-14s' % ('lam=' + x) for x in lams)))
for j in range(2, 9):
    print("  %-6d %s" % (j, '  '.join('%-14s' % mp.nstr(tabs[x][j], 6) for x in lams)))
