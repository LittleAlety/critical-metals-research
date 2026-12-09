# -*- coding: utf-8 -*-
"""scratch: explore exact rank structure of F(Z) for rank-1 Z."""
import numpy as np
import mpmath as mp

mp.mp.dps = 60


def rank_frac(M):
    """exact rank over Fraction"""
    from fractions import Fraction
    A = [[Fraction(x) for x in row] for row in M]
    m, n = len(A), len(A[0])
    r = 0
    for c in range(n):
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
                for j in range(c, n):
                    A[i][j] -= f * A[r][j]
        r += 1
    return r


def center_frac(M):
    from fractions import Fraction
    m, n = len(M), len(M[0])
    A = [[Fraction(x) for x in row] for row in M]
    rm = [sum(row, Fraction(0)) / n for row in A]
    cm = [sum(A[i][j] for i in range(m)) / m for j in range(n)]
    tot = sum(sum(row, Fraction(0)) for row in A) / (m * n)
    return [[A[i][j] - rm[i] - cm[j] + tot for j in range(n)] for i in range(m)]


# ---------- exact: T1 additive+rank1 identity ----------
from fractions import Fraction as F

al = [F(0), F(1, 5), F(-3, 10)]
be = [F(0), F(-1, 10), F(1, 4)]
u = [F(-1), F(3, 10), F(7, 10)]
v = [F(1), F(-1, 2), F(9, 10)]
M = [[al[i] + be[j] + u[i] * v[j] for j in range(3)] for i in range(3)]
C = center_frac(M)
print("T1: rank(centered alpha+beta+u v) =", rank_frac(C))
print("    first row:", [str(x) for x in C[0]])

# ---------- exact: monomial keeps rank 1 ----------
def mat_F(u, v, f):
    return [[f(u[i] * v[j]) for j in range(len(v))] for i in range(len(u))]


print("\n-- rank of centered F(Z), Z=uv^T --")
for name, f in [
    ("affine 2t+3", lambda t: 2 * t + 3),
    ("t^2", lambda t: t * t),
    ("t^3", lambda t: t * t * t),
    ("7+5t^3", lambda t: 7 + 5 * t * t * t),
    ("1+t+t^2", lambda t: 1 + t + t * t),
    ("1+t+t^2+t^3", lambda t: 1 + t + t * t + t * t * t),
]:
    rk3 = rank_frac(center_frac(mat_F(u, v, f)))
    u4 = [F(-1), F(3, 10), F(7, 10), F(11, 10)]
    v4 = [F(1), F(-1, 2), F(9, 10), F(-3, 10)]
    rk4 = rank_frac(center_frac(mat_F(u4, v4, f)))
    print("  %-12s 3x3 rank=%d   4x4 rank=%d" % (name, rk3, rk4))

# ---------- 2x2 always rank<=1 after centering ----------
print("\n-- 2x2 centered always rank<=1 --")
for f in [lambda t: t, lambda t: t * t + 1, lambda t: t ** 5 - 3 * t]:
    uu = [F(2), F(-5)]
    vv = [F(3), F(7)]
    print("  rank =", rank_frac(center_frac(mat_F(uu, vv, f))))

# ---------- sigmoid exact model, mpmath ----------
print("\n== exact physical model ==")


def Y_single(xi, n, phi, lam):
    """solve 1 = x + n*lam*phi*xi*x^n/(1+phi*xi*x^n), return ln xi + n ln x"""
    n = mp.mpf(n); phi = mp.mpf(phi); lam = mp.mpf(lam)
    xi = mp.mpf(xi)
    def G(x):
        t = phi * xi * x ** n
        return x + n * lam * t / (1 + t) - 1
    x0 = 1 - n * lam * phi * xi / (1 + phi * xi)
    x0 = min(max(x0, mp.mpf('1e-8')), 1 - mp.mpf('1e-12'))
    x = mp.findroot(G, x0)
    return mp.log(xi) + n * mp.log(x), x


def build_Y(u, v, al, be, LT, n, phi, C, lam):
    m, l = len(u), len(v)
    Y = mp.matrix(m, l)
    Lf = mp.matrix(m, l)
    for i in range(m):
        for j in range(l):
            xi = mp.e ** (al[i] + be[j] + u[i] * v[j]) * LT ** n
            y, x = Y_single(xi, n, phi, lam)
            Y[i, j] = y
            Lf[i, j] = x * LT
    return Y, Lf


def center_mp(M):
    m, n = M.rows, M.cols
    rm = [sum(M[i, j] for j in range(n)) / n for i in range(m)]
    cm = [sum(M[i, j] for i in range(m)) / m for j in range(n)]
    tot = sum(rm) / m
    R = mp.matrix(m, n)
    for i in range(m):
        for j in range(n):
            R[i, j] = M[i, j] - rm[i] - cm[j] + tot
    return R


def svd_mp(M):
    m, n = M.rows, M.cols
    A = mp.matrix(m, n)
    for i in range(m):
        for j in range(n):
            A[i, j] = M[i, j]
    U, S, V = mp.svd_r(A)
    return [S[i] for i in range(min(m, n))]


n, phi, LT = 3, 1, mp.mpf('0.1')
al = [mp.mpf(0), mp.mpf('0.2'), mp.mpf('-0.3')]
be = [mp.mpf(0), mp.mpf('-0.1'), mp.mpf('0.25')]
u3 = [mp.mpf(-1), mp.mpf('0.3'), mp.mpf('0.7')]
v3 = [mp.mpf(1), mp.mpf('-0.5'), mp.mpf('0.9')]

for C0 in ['1e-9', '1e-4', '1e-2']:
    lam = mp.mpf(C0) / (phi * LT)
    Y, Lf = build_Y(u3, v3, al, be, LT, n, phi, C0, lam)
    R = center_mp(Y)
    s = svd_mp(R)
    print("  C0=%-8s lam=%-10s s=%s" % (C0, mp.nstr(lam, 4),
          [mp.nstr(x, 6) for x in s]))
    print("        s2/s1=%s  s3/s1=%s" % (mp.nstr(s[1] / s[0], 6), mp.nstr(s[2] / s[0], 6)))
    # det should be ~0 (centered 3x3 always singular)
    print("        det(R)=%s" % mp.nstr(mp.det(R), 6))

# 4x4: does rank reach 3?
print("\n-- 4x4 and 5x5: does centered rank keep growing? --")
u4 = [mp.mpf(-1), mp.mpf('0.3'), mp.mpf('0.7'), mp.mpf('1.15')]
v4 = [mp.mpf(1), mp.mpf('-0.5'), mp.mpf('0.9'), mp.mpf('-1.3')]
u5 = u4 + [mp.mpf('-0.45')]
v5 = v4 + [mp.mpf('0.35')]
al5 = al + [mp.mpf('0.15')]
be5 = be + [mp.mpf('-0.2')]
for m_, uu, vv, aa, bb in [(4, u4, v4, al + [mp.mpf('0.15')], be + [mp.mpf('-0.2')]),
                           (5, u5, v5, al5, be5)]:
    for C0 in ['1e-6', '1e-2']:
        lam = mp.mpf(C0) / (phi * LT)
        Y, _ = build_Y(uu, vv, aa, bb, LT, n, phi, C0, lam)
        R = center_mp(Y)
        s = svd_mp(R)
        print("  %dx%d C0=%-7s s/s1 = %s" % (m_, m_, C0,
              [mp.nstr(x / s[0], 5) for x in s]))
