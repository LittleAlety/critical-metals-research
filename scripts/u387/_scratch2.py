# -*- coding: utf-8 -*-
"""scratch 2: pin down theorems."""
import numpy as np
import mpmath as mp
from fractions import Fraction as F

mp.mp.dps = 60


def rank_frac(M):
    A = [[F(x) for x in row] for row in M]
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
    m, n = len(M), len(M[0])
    A = [[F(x) for x in row] for row in M]
    rm = [sum(row, F(0)) / n for row in A]
    cm = [sum(A[i][j] for i in range(m)) / m for j in range(n)]
    tot = sum(sum(row, F(0)) for row in A) / (m * n)
    return [[A[i][j] - rm[i] - cm[j] + tot for j in range(n)] for i in range(m)]


# ============ A. polynomial degree d => centered rank d ============
print("=== A. F=sum_{k=1..d} t^k/k! on Z=u v^T, 6x6 ===")
u = [F(i + 1, 7) for i in range(6)]      # 1/7..6/7 positive
v = [F(-1) ** i * F(i + 3, 11) for i in range(6)]
for d in range(1, 6):
    coef = [F(1, 1) for _ in range(d + 1)]
    def Feval(t, d=d):
        s = F(0)
        for k in range(d + 1):
            s += t ** k / F(np.math.factorial(k)) if False else s
        return s
    # simpler: taylor of exp truncated
    from math import factorial
    def Feval(t, d=d):
        s = F(0)
        for k in range(d + 1):
            s += t ** k / factorial(k)
        return s
    M = [[Feval(u[i] * v[j]) for j in range(6)] for i in range(6)]
    print("   d=%d  centered rank = %d" % (d, rank_frac(center_frac(M))))

print("\n=== A2. pure monomial t^k (k=1..8), 7x7 ===")
u7 = [F(i + 1, 9) for i in range(7)]
v7 = [F(-1) ** i * F(i + 2, 13) for i in range(7)]
for k in range(1, 9):
    M = [[u7[i] ** k * v7[j] ** k for j in range(7)] for i in range(7)]
    print("   k=%d  centered rank = %d" % (k, rank_frac(center_frac(M))))

print("\n=== A3. min(m-1,n-1) ceiling: 3x5, 4x4, 5x5 with exp ===")
from math import factorial
def Fexp(t):
    return sum(t ** k / factorial(k) for k in range(14))
for (m, nn) in [(3, 5), (4, 4), (5, 5), (2, 6), (3, 3)]:
    uu = [F(i + 1, 9) for i in range(m)]
    vv = [F(-1) ** i * F(i + 2, 13) for i in range(nn)]
    M = [[Fexp(uu[i] * vv[j]) for j in range(nn)] for i in range(m)]
    print("   %dx%d centered rank = %d  (ceiling min(m-1,n-1)=%d)"
          % (m, nn, rank_frac(center_frac(M)), min(m - 1, nn - 1)))

# ============ B. lambda scaling with 60 digits ============
print("\n=== B. exact lambda-scaling, sigmoid model, 3x3 ===")
n, phi = 3, mp.mpf(1)
LT = mp.mpf('0.1')
al = [mp.mpf(0), mp.mpf('0.2'), mp.mpf('-0.3')]
be = [mp.mpf(0), mp.mpf('-0.1'), mp.mpf('0.25')]
u3 = [mp.mpf(-1), mp.mpf('0.3'), mp.mpf('0.7')]
v3 = [mp.mpf(1), mp.mpf('-0.5'), mp.mpf('0.9')]


def Yval(xi, lam):
    def G(x):
        t = phi * xi * x ** n
        return x + n * lam * t / (1 + t) - 1
    x0 = mp.mpf(1) - n * lam * phi * xi / (1 + phi * xi)
    x = mp.findroot(G, x0)
    return mp.log(xi) + n * mp.log(x)


def s_of(lam):
    Y = mp.matrix(3, 3)
    for i in range(3):
        for j in range(3):
            xi = mp.e ** (al[i] + be[j] + u3[i] * v3[j]) * LT ** n
            Y[i, j] = Yval(xi, lam)
    rm = [sum(Y[i, j] for j in range(3)) / 3 for i in range(3)]
    cm = [sum(Y[i, j] for i in range(3)) / 3 for j in range(3)]
    tot = sum(rm) / 3
    R = mp.matrix(3, 3)
    for i in range(3):
        for j in range(3):
            R[i, j] = Y[i, j] - rm[i] - cm[j] + tot
    U, S, V = mp.svd_r(R)
    return S


print("  %-10s %-20s %-20s %-14s" % ('lambda', 's2/s1', '(s2/s1)/lambda', 'slope'))
prev = None
lams = ['1e-12', '1e-10', '1e-8', '1e-6', '1e-4', '1e-2', '1e-1']
vals = []
for L in lams:
    lam = mp.mpf(L)
    S = s_of(lam)
    r = S[1] / S[0]
    ratio = r / lam
    if prev is not None:
        slope = mp.log(r / prev[1]) / mp.log(lam / prev[0])
        print("  %-10s %-20s %-20s %-14s" % (L, mp.nstr(r, 8), mp.nstr(ratio, 8), mp.nstr(slope, 6)))
    else:
        print("  %-10s %-20s %-20s %-14s" % (L, mp.nstr(r, 8), mp.nstr(ratio, 8), '-'))
    prev = (lam, r)
    vals.append((lam, r))

# predicted constant
print("\n  theoretical: g(z) = -n^2*lam*phi*sigmoid(z), c=-n^2*phi =", -n ** 2 * phi)
coef = vals[2][1] / vals[2][0]
print("  empirical (s2/s1)/lam =", mp.nstr(coef, 10))
print("  => rho = coef / |c| =", mp.nstr(coef / (n ** 2 * phi), 10))

# ============ C. explicit 3x3 physical counterexample, printed to 12 digits ============
print("\n=== C. explicit 3x3 (C0=1e-2 => lam=0.1), full solution ===")
C0 = mp.mpf('1e-2')
lam = C0 / (phi * LT)


def solve_x(xi, lam):
    def G(x):
        t = phi * xi * x ** n
        return x + n * lam * t / (1 + t) - 1
    x0 = mp.mpf(1) - n * lam * phi * xi / (1 + phi * xi)
    return mp.findroot(G, x0)


print("  intrinsic lnK' = z:")
Z = mp.matrix(3, 3)
LFM = mp.matrix(3, 3)
DM = mp.matrix(3, 3)
for i in range(3):
    for j in range(3):
        Z[i, j] = al[i] + be[j] + u3[i] * v3[j]
for i in range(3):
    print("   ", [mp.nstr(Z[i, j], 10) for j in range(3)])
C = mp.matrix(3, 3)
rm = [sum(Z[i, j] for j in range(3)) / 3 for i in range(3)]
cm = [sum(Z[i, j] for i in range(3)) / 3 for j in range(3)]
tot = sum(rm) / 3
print("  centered z (should be rank1):")
for i in range(3):
    print("   ", [mp.nstr(Z[i, j] - rm[i] - cm[j] + tot, 10) for j in range(3)])
U, S, V = mp.svd_r(mp.matrix([[Z[i, j] - rm[i] - cm[j] + tot for j in range(3)] for i in range(3)]))
print("  sigma_z =", [mp.nstr(x, 8) for x in S])

print("\n  observed Y = ln D:")
Y = mp.matrix(3, 3)
for i in range(3):
    for j in range(3):
        xi = mp.e ** Z[i, j] * LT ** n
        Y[i, j] = Yval(xi, lam)
for i in range(3):
    print("   ", [mp.nstr(Y[i, j], 12) for j in range(3)])
rm = [sum(Y[i, j] for j in range(3)) / 3 for i in range(3)]
cm = [sum(Y[i, j] for i in range(3)) / 3 for j in range(3)]
tot = sum(rm) / 3
CY = mp.matrix([[Y[i, j] - rm[i] - cm[j] + tot for j in range(3)] for i in range(3)])
print("  centered Y:")
for i in range(3):
    print("   ", [mp.nstr(CY[i, j], 12) for j in range(3)])
print("  det(centered Y) =", mp.nstr(mp.det(CY), 6), " <- must be 0 (3x3 centered)")
U, S, V = mp.svd_r(CY)
print("  sigma(Y) =", [mp.nstr(x, 10) for x in S])
print("  sigma2/sigma1 =", mp.nstr(S[1] / S[0], 10))
