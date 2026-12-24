# -*- coding: utf-8 -*-
"""scratch_lb4: verify the key lemma — W centered has rank n-1 (generic z)."""
import numpy as np
import mpmath as mp

mp.mp.dps = 60
N_ORDER = mp.mpf(3)
PHI = mp.mpf(1)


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
    return sum(1 for x in s if x / s[0] > tol), s


print("=== Lemma: W = -n^2 phi sigma(Z) elementwise, Z rank1. rank(H W H)? ===")
print("  sigma(z)=e^z/(1+phi e^z) is INJECTIVE, so distinct z -> distinct W entries")
print()
for (m, n) in [(3, 3), (5, 5), (8, 10), (14, 15)]:
    r = np.random.RandomState(20261209 + m)
    al = r.uniform(-0.5, 0.5, m)
    be = r.uniform(-0.5, 0.5, n)
    u = r.uniform(-1, 1, m)
    v = r.uniform(-1, 1, n)
    Z = mp.matrix(m, n)
    for i in range(m):
        for j in range(n):
            Z[i, j] = mp.mpf(al[i]) + mp.mpf(be[j]) + mp.mpf(u[i]) * mp.mpf(v[j])
    W = mp.matrix([[-N_ORDER ** 2 * PHI * mp.e ** Z[i, j] / (1 + PHI * mp.e ** Z[i, j])
                    for j in range(n)] for i in range(m)])
    rW, sW = nrank(center(W))
    # are all z distinct?
    zs = [Z[i, j] for i in range(m) for j in range(n)]
    distinct = len(set(str(mp.nstr(z, 40)) for z in zs))
    print("  %-8s rank(HWH)=%2d  ceiling=%2d  distinct z values=%d/%d"
          % ("%dx%d" % (m, n), rW, min(m - 1, n - 1), distinct, m * n))

print("\n=== counter-test: if z has repeats, rank drops ===")
# deliberately make z have only 3 distinct values
m, n = 14, 15
r = np.random.RandomState(7)
# rank-1 but with duplicated rows (u repeated)
u3 = [mp.mpf('0.3'), mp.mpf('-0.7'), mp.mpf('1.1')]
v3 = [mp.mpf('0.5'), mp.mpf('-1.2'), mp.mpf('0.9')]
Z = mp.matrix(m, n)
for i in range(m):
    for j in range(n):
        Z[i, j] = u3[i % 3] * v3[j % 3]
W = mp.matrix([[-N_ORDER ** 2 * PHI * mp.e ** Z[i, j] / (1 + PHI * mp.e ** Z[i, j])
                for j in range(n)] for i in range(m)])
rW, _ = nrank(center(W))
zs = [Z[i, j] for i in range(m) for j in range(n)]
print("  duplicated u (period 3): rank(HWH)=%d, distinct z=%d"
      % (rW, len(set(str(mp.nstr(z, 40)) for z in zs))))
print("  => rank tracks #distinct z values, not matrix size")

print("\n=== rank(H Psi H) vs #distinct z, monotone? ===")
for period in [2, 3, 5, 7, 15]:
    Z = mp.matrix(m, n)
    for i in range(m):
        for j in range(n):
            Z[i, j] = u3[i % period] * v3[j % period] + mp.mpf('0.1') * ((i % period) - (j % period))
    W = mp.matrix([[-N_ORDER ** 2 * PHI * mp.e ** Z[i, j] / (1 + PHI * mp.e ** Z[i, j])
                    for j in range(n)] for i in range(m)])
    rW, _ = nrank(center(W))
    zs = [Z[i, j] for i in range(m) for j in range(n)]
    print("  period=%-3d distinct z=%-4d rank(HWH)=%d" % (period,
          len(set(str(mp.nstr(z, 40)) for z in zs)), rW))
