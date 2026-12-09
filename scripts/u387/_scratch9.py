# -*- coding: utf-8 -*-
"""scratch9: rank ceiling & spectra for larger matrices; correct z normalisation."""
import mpmath as mp

mp.mp.dps = 50
n = mp.mpf(3)
phi = mp.mpf(1)
LT = mp.mpf('0.1')
NL = n * mp.log(LT)


def x_of(z, lam):
    xi = mp.e ** z

    def G(x):
        t = phi * xi * x ** n
        return x + n * lam * t / (1 + t) - 1
    x0 = mp.mpf(1) - n * lam * phi * xi / (1 + phi * xi)
    x0 = min(max(x0, mp.mpf('1e-40')), 1 - mp.mpf('1e-25'))
    return mp.findroot(G, x0, tol=mp.mpf('1e-40'))


def Psi(z, lam):
    return z + n * mp.log(x_of(z, lam))


def center(M):
    m, l = M.rows, M.cols
    rm = [sum(M[i, j] for j in range(l)) / l for i in range(m)]
    cm = [sum(M[i, j] for i in range(m)) / m for j in range(l)]
    tot = sum(rm) / m
    return mp.matrix([[M[i, j] - rm[i] - cm[j] + tot for j in range(l)] for i in range(m)])


def sv(M):
    A = mp.matrix(M.rows, M.cols)
    for i in range(M.rows):
        for j in range(M.cols):
            A[i, j] = M[i, j]
    U, S, V = mp.svd_r(A)
    return [S[i] for i in range(min(M.rows, M.cols))]


def design(sz):
    aa = [mp.mpf(i + 1) / (2 * sz) for i in range(sz)]
    bb = [mp.mpf((-1) ** j) * (j + 1) / (3 * sz) for j in range(sz)]
    uu = [mp.mpf(1) / (i + 2) for i in range(sz)]
    vv = [mp.mpf((-1) ** j) * (j + 2) / (2 * sz) for j in range(sz)]
    return aa, bb, uu, vv


print("=== yes: rank grows with matrix size (lam=1e-3, 1e-2) ===")
print("  %-8s %-8s %-10s %s" % ('size', 'lam', 'numeric rank', 'singular ratios'))
for sz in (3, 4, 5, 6, 8):
    aa, bb, uu, vv = design(sz)
    Z = mp.matrix(sz, sz)
    for i in range(sz):
        for j in range(sz):
            Z[i, j] = aa[i] + bb[j] + uu[i] * vv[j] + NL
    for ls in ['1e-3', '1e-2']:
        lam = mp.mpf(ls)
        Y = mp.matrix(sz, sz)
        for i in range(sz):
            for j in range(sz):
                Y[i, j] = Psi(Z[i, j], lam)
        S = sv(center(Y))
        tol = mp.mpf('1e-12')
        rk = sum(1 for x in S if x / S[0] > tol)
        print("  %-8s %-8s %-10d %s  (ceiling %d)" % (
            "%dx%d" % (sz, sz), ls, rk,
            [mp.nstr(x / S[0], 4) for x in S][:6], sz - 1))

print("\n=== lambda-dependence of rank pattern, 6x6 ===")
aa, bb, uu, vv = design(6)
Z = mp.matrix(6, 6)
for i in range(6):
    for j in range(6):
        Z[i, j] = aa[i] + bb[j] + uu[i] * vv[j] + NL
for ls in ['1e-8', '1e-6', '1e-4', '1e-3', '1e-2', '0.05', '0.1']:
    lam = mp.mpf(ls)
    Y = mp.matrix(6, 6)
    for i in range(6):
        for j in range(6):
            Y[i, j] = Psi(Z[i, j], lam)
    S = sv(center(Y))
    print("  lam=%-8s s/s1 = %s" % (ls, [mp.nstr(x / S[0], 4) for x in S]))

print("\n=== check sigma2/sigma1 vs lam^1 slope, 6x6 ===")
prev = None
for ls in ['1e-8', '1e-7', '1e-6', '1e-5', '1e-4']:
    lam = mp.mpf(ls)
    Y = mp.matrix(6, 6)
    for i in range(6):
        for j in range(6):
            Y[i, j] = Psi(Z[i, j], lam)
    S = sv(center(Y))
    r = S[1] / S[0]
    if prev:
        sl = mp.log(r / prev[1]) / mp.log(lam / prev[0])
        print("  lam=%-8s s2/s1=%-18s slope=%s" % (ls, mp.nstr(r, 8), mp.nstr(sl, 6)))
    else:
        print("  lam=%-8s s2/s1=%-18s" % (ls, mp.nstr(r, 8)))
    prev = (lam, r)
