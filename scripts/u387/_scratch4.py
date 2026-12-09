# -*- coding: utf-8 -*-
"""scratch4: (a) Phi-z bounded => non-polynomial, (b) rank vs wide lambda,
(c) exact polynomial rank formula, (d) minor sign over lambda."""
import mpmath as mp

mp.mp.dps = 60
n = mp.mpf(3)
phi = mp.mpf(1)


def x_of(z, lam):
    xi = mp.e ** z

    def G(x):
        t = phi * xi * x ** n
        return x + n * lam * t / (1 + t) - 1
    x0 = mp.mpf(1) - n * lam * phi * xi / (1 + phi * xi)
    x0 = min(max(x0, mp.mpf('1e-40')), 1 - mp.mpf('1e-25'))
    return mp.findroot(G, x0, tol=mp.mpf('1e-45'))


def Phi(z, lam):
    return z + n * mp.log(x_of(z, lam))


def center(M):
    m, l = M.rows, M.cols
    rm = [sum(M[i, j] for j in range(l)) / l for i in range(m)]
    cm = [sum(M[i, j] for i in range(m)) / m for j in range(l)]
    tot = sum(rm) / m
    return mp.matrix([[M[i, j] - rm[i] - cm[j] + tot for j in range(l)] for i in range(m)])


print("=== (a) Phi(z)-z across z: bounded & non-constant => not a polynomial ===")
for ls in ['0.1', '0.3']:
    lam = mp.mpf(ls)
    print("  lam=%s  predicted limit n*ln(1-n*lam)=%s" % (ls, mp.nstr(n * mp.log(1 - n * lam), 8)))
    for zs in ['-40', '-20', '-10', '-2', '0', '2', '10', '20', '40']:
        z = mp.mpf(zs)
        print("     z=%-5s  Phi-z = %s" % (zs, mp.nstr(Phi(z, lam) - z, 10)))

print("\n=== (b) 2x2 minor of centered Y vs wide lambda (does rank drop back to 1?) ===")
al = [mp.mpf(0), mp.mpf('0.2'), mp.mpf('-0.3')]
be = [mp.mpf(0), mp.mpf('-0.1'), mp.mpf('0.25')]
u = [mp.mpf(-1), mp.mpf('0.3'), mp.mpf('0.7')]
v = [mp.mpf(1), mp.mpf('-0.5'), mp.mpf('0.9')]
for ls in ['1e-12', '1e-6', '1e-2', '0.05', '0.1', '0.2', '0.3', '0.32', '0.333']:
    lam = mp.mpf(ls)
    if n * lam >= 1:
        print("  lam=%-8s unphysical (n*lam>=1)" % ls)
        continue
    Y = mp.matrix(3, 3)
    for i in range(3):
        for j in range(3):
            Y[i, j] = Phi(al[i] + be[j] + u[i] * v[j], lam)
    R = center(Y)
    U, S, V = mp.svd_r(R)
    M11 = R[0, 0] * R[1, 1] - R[0, 1] * R[1, 0]
    print("  lam=%-8s M11=%-20s s2/s1=%-14s s3/s1=%s" % (
        ls, mp.nstr(M11, 6), mp.nstr(S[1] / S[0], 6), mp.nstr(S[2] / S[0], 3)))

print("\n=== (c) exact rank formula: #distinct Taylor monomials - 1 (if constant present) ===")
u6 = [mp.mpf(i + 1) / 9 for i in range(6)]
v6 = [mp.mpf((-1) ** i) * (i + 2) / 13 for i in range(6)]
from math import factorial
for desc, K in [("t^2", [2]), ("1+t", [0, 1]), ("1+t+t^2", [0, 1, 2]),
                ("1+t+t^2+t^3", [0, 1, 2, 3]), ("t+t^3", [1, 3]),
                ("1+t^2+t^4", [0, 2, 4]), ("1+t+t^4", [0, 1, 4])]:
    M = mp.matrix(6, 6)
    for i in range(6):
        for j in range(6):
            M[i, j] = sum(u6[i] ** k * v6[j] ** k / factorial(k) for k in K)
    U, S, V = mp.svd_r(center(M))
    tol = mp.mpf('1e-30')
    rk = sum(1 for x in S if x / S[0] > tol)
    pred = len(K) - (1 if 0 in K else 0)
    print("  %-14s measured rank=%d   predicted=%d   %s" % (
        desc, rk, pred, "OK" if rk == pred else "MISMATCH"))
