# -*- coding: utf-8 -*-
"""scratch_lb2: verify T7 rank = 1 + rank(P_perp W Q_perp) and full-rank claim."""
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


def nrank(M, tol=mp.mpf('1e-40')):
    s = sv(M)
    if s[0] == 0:
        return 0, s
    return sum(1 for x in s if x / s[0] > tol), s


def build(m, n, seed):
    r = np.random.RandomState(seed)
    al = r.uniform(-0.5, 0.5, m)
    be = r.uniform(-0.5, 0.5, n)
    u = r.uniform(-1, 1, m)
    v = r.uniform(-1, 1, n)
    Z = mp.matrix(m, n)
    for i in range(m):
        for j in range(n):
            Z[i, j] = mp.mpf(al[i]) + mp.mpf(be[j]) + mp.mpf(u[i]) * mp.mpf(v[j]) + NL
    return Z


print("=== T7: rank M(lam) == 1 + rank(P_perp W Q_perp) ? ===")
print("  %-8s %-8s %-10s %-12s %-10s %s" % ('size', 'ceiling', 'rank M', 'rank D', '1+rankD', 'match'))
for (m, n) in [(3, 3), (4, 4), (4, 7), (6, 6), (8, 10), (14, 15)]:
    Z = build(m, n, 20261209 + m * 100 + n)
    lam = mp.mpf('1e-3')
    Y = mp.matrix(m, n)
    for i in range(m):
        for j in range(n):
            Y[i, j] = Psi(Z[i, j], lam)
    M = center(Y)
    rM, _ = nrank(M, mp.mpf('1e-30'))

    # P_perp W Q_perp from leading-order W
    CZ = center(Z)
    U, Sd, V = mp.svd_r(mp.matrix([[CZ[i, j] for j in range(n)] for i in range(m)]))
    uh = [U[i, 0] for i in range(m)]
    vh = [V[0, j] for j in range(n)]
    W = mp.matrix([[-N_ORDER ** 2 * PHI * mp.e ** Z[i, j] / (1 + PHI * mp.e ** Z[i, j])
                    for j in range(n)] for i in range(m)])
    W = center(W)
    Pm = mp.matrix([[1 if i == j else 0 for j in range(m)] for i in range(m)])
    Qm = mp.matrix([[1 if i == j else 0 for j in range(n)] for i in range(n)])
    for i in range(m):
        for j in range(m):
            Pm[i, j] -= uh[i] * uh[j]
    for i in range(n):
        for j in range(n):
            Qm[i, j] -= vh[i] * vh[j]
    D = Pm * W * Qm
    rD, _ = nrank(D, mp.mpf('1e-30'))
    ceil_ = min(m - 1, n - 1)
    print("  %-8s %-8d %-10d %-12d %-10d %s" % ("%dx%d" % (m, n), ceil_, rM, rD, 1 + rD,
                                                'YES' if rM == 1 + rD else 'NO'))

print("\n=== does rank stay FULL for all lambda in (0,1/n)? 14x15 ===")
Z = build(14, 15, 20261209)
for lam_s in ['1e-6', '1e-4', '1e-3', '1e-2', '0.05', '0.1', '0.2', '0.3']:
    lam = mp.mpf(lam_s)
    Y = mp.matrix(14, 15)
    for i in range(14):
        for j in range(15):
            Y[i, j] = Psi(Z[i, j], lam)
    S = sv(center(Y))
    nz = sum(1 for x in S if x / S[0] > mp.mpf('1e-50'))
    print("  lam=%-7s algebraic rank = %2d (ceiling 13)  s2/s1=%.3e  s13/s1=%.3e"
          % (lam_s, nz, float(S[1] / S[0]), float(S[12] / S[0])))

print("\n=== NUMERICAL rank at realistic tolerances, 14x15 ===")
print("  %-8s %s" % ('lam', '  '.join('%-10s' % ('tol=' + t) for t in ['1e-2', '1e-3', '1e-4', '1e-6', '1e-10'])))
for lam_s in ['1e-4', '1e-3', '1e-2', '0.1']:
    lam = mp.mpf(lam_s)
    Y = mp.matrix(14, 15)
    for i in range(14):
        for j in range(15):
            Y[i, j] = Psi(Z[i, j], lam)
    S = sv(center(Y))
    row = []
    for tol in ['1e-2', '1e-3', '1e-4', '1e-6', '1e-10']:
        t = mp.mpf(tol)
        row.append(str(sum(1 for x in S if x / S[0] > t)))
    print("  %-8s %s" % (lam_s, '  '.join('%-10s' % v for v in row)))

print("\n=== singular value decay profile (lam=1e-2, 14x15) ===")
lam = mp.mpf('1e-2')
Y = mp.matrix(14, 15)
for i in range(14):
    for j in range(15):
        Y[i, j] = Psi(Z[i, j], lam)
S = sv(center(Y))
for j, s in enumerate(S):
    print("  sigma_%-2d / sigma_1 = %.4e" % (j + 1, float(s / S[0])))
