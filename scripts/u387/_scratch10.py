# -*- coding: utf-8 -*-
"""scratch10: verify T3' (power-law characterisation) and non-power-law of Psi."""
import mpmath as mp
from fractions import Fraction as F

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


def rank_of(M, tol=mp.mpf('1e-25')):
    S = sv(center(M))
    return sum(1 for x in S if x / S[0] > tol), S

print("=== f(t)=t^c for real c: rank should stay 1 (power law) ===")
a = [mp.mpf('0.7'), mp.mpf('1.3'), mp.mpf('2.1')]
b = [mp.mpf('0.5'), mp.mpf('1.7'), mp.mpf('3.1')]
for c in ['0.5', '1.5', '2.3', '3', '-0.5', '-2.7']:
    cc = mp.mpf(c)
    M = mp.matrix(3, 3)
    for i in range(3):
        for j in range(3):
            M[i, j] = (a[i] * b[j]) ** cc
    rk, S = rank_of(M)
    print("  c=%-6s rank=%d  s/s1=%s" % (c, rk, [mp.nstr(x / S[0], 4) for x in S]))

print("\n=== f(t)=C t^c + affine: rank still 1? ===")
for extra in ['0', '5']:
    cc = mp.mpf('2.3')
    M = mp.matrix(3, 3)
    for i in range(3):
        for j in range(3):
            M[i, j] = 5 * (a[i] * b[j]) ** cc + mp.mpf(extra) * (a[i] * b[j])
    rk, S = rank_of(M)
    print("  C t^2.3 + %s*t  rank=%d  s/s1=%s" % (extra, rk, [mp.nstr(x / S[0], 4) for x in S]))

print("\n=== Psi is NOT a power law: Psi(z)-z must be a non-constant bounded fn ===")
for ls in ['1e-4', '1e-2', '0.1', '0.3']:
    lam = mp.mpf(ls)
    lim = n * mp.log(1 - n * lam) if n * lam < 1 else None
    print("  lam=%-8s analytic limit n*ln(1-n*lam) = %s" % (
        ls, mp.nstr(lim, 10) if lim is not None else 'N/A'))
    for zs in ['-60', '-30', '0', '30', '60']:
        z = mp.mpf(zs)
        print("      z=%-5s Psi-z = %s" % (zs, mp.nstr(Psi(z, lam) - z, 8)))

print("\n=== so Psi(z)-z bounded & non-constant => Psi not affine in z => not power law ===")
lam = mp.mpf('0.1')
d1 = mp.diff(lambda t: Psi(t - 10, lam), mp.mpf(0))
d2 = mp.diff(lambda t: Psi(t + 10, lam), mp.mpf(0))
print("  dPsi/dz at z=-10: %s ; at z=+10: %s  (unequal => not linear)" % (
    mp.nstr(d1, 8), mp.nstr(d2, 8)))
print("  equality would be required for power law. equal?", abs(d1 - d2) < mp.mpf('1e-30'))

print("\n=== sanity: T2 polynomial rank formula table ===")
from math import factorial
uu = [F(1, 3), F(2, 5), F(7, 9), F(11, 13)]
vv = [F(1, 2), F(-3, 4), F(5, 6), F(-7, 8)]


def rank_frac(M):
    A = [[F(x) for x in row] for row in M]
    m, nn = len(A), len(A[0])
    r = 0
    for c in range(nn):
        piv = None
        for i in range(r, m):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        for i in range(r + 1, m):
            if A[i][c] != 0:
                f = A[i][c] / pv
                for j in range(c, nn):
                    A[i][j] -= f * A[r][j]
        r += 1
    return r


def center_frac(M):
    m, nn = len(M), len(M[0])
    A = [[F(x) for x in row] for row in M]
    rm = [sum(row, F(0)) / nn for row in A]
    cm = [sum(A[i][j] for i in range(m)) / m for j in range(nn)]
    tot = sum(sum(row, F(0)) for row in A) / (m * nn)
    return [[A[i][j] - rm[i] - cm[j] + tot for j in range(nn)] for i in range(m)]


tests = [
    ("t^5", {5}), ("t^2+t^5", {2, 5}), ("1+t+t^3", {1, 3}),
    ("t^2+t^3+t^4", {2, 3, 4}), ("1+t^2", {2}), ("2-3t+7t^4", {1, 4}),
]
print("  %-16s %-14s %-10s %s" % ('f', 'exponents>=1', 'predicted', 'measured'))
for desc, exps in tests:
    M = []
    for i in range(4):
        row = []
        for j in range(4):
            t = uu[i] * vv[j]
            row.append(sum(t ** k for k in exps))
        M.append(row)
    pred = len(exps)
    meas = rank_frac(center_frac(M))
    print("  %-16s %-14s %-10d %d  %s" % (desc, sorted(exps), pred, meas,
                                         "OK" if pred == meas else "MISMATCH"))
