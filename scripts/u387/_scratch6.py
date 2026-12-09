# -*- coding: utf-8 -*-
"""scratch6: (i) correct leading constant formula, (ii) rank-1 designs search,
(iii) monomial counterexample with/without additive offsets."""
import mpmath as mp

mp.mp.dps = 50
n = mp.mpf(3)
phi = mp.mpf(1)


def x_of(z, lam):
    xi = mp.e ** z

    def G(x):
        t = phi * xi * x ** n
        return x + n * lam * t / (1 + t) - 1
    x0 = mp.mpf(1) - n * lam * phi * xi / (1 + phi * xi)
    x0 = min(max(x0, mp.mpf('1e-40')), 1 - mp.mpf('1e-25'))
    return mp.findroot(G, x0, tol=mp.mpf('1e-40'))


def Phi(z, lam):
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
    return [S[i] for i in range(min(M.rows, M.cols))], U, V


al = [mp.mpf(0), mp.mpf('0.2'), mp.mpf('-0.3')]
be = [mp.mpf(0), mp.mpf('-0.1'), mp.mpf('0.25')]
u = [mp.mpf(-1), mp.mpf('0.3'), mp.mpf('0.7')]
v = [mp.mpf(1), mp.mpf('-0.5'), mp.mpf('0.9')]
Z = mp.matrix(3, 3)
for i in range(3):
    for j in range(3):
        Z[i, j] = al[i] + be[j] + u[i] * v[j]

CZ = center(Z)
SZ, U, V = sv(CZ)
s1 = SZ[0]
uh = [U[i, 0] for i in range(3)]
vh = [V[0, j] for j in range(3)]

W = center(mp.matrix([[-n ** 2 * phi * (mp.e ** Z[i, j]) / (1 + phi * mp.e ** Z[i, j])
                       for j in range(3)] for i in range(3)]))

Pm = mp.matrix([[1 if i == j else 0 for j in range(3)] for i in range(3)])
Qm = mp.matrix([[1 if i == j else 0 for j in range(3)] for i in range(3)])
for i in range(3):
    for j in range(3):
        Pm[i, j] -= uh[i] * uh[j]
        Qm[i, j] -= vh[i] * vh[j]

PWQ = Pm * W * Qm
SP, _, _ = sv(PWQ)
rho_A = SP[0] / s1

# augmented formula: [PWQ ; c^T] where c = Q_perp W^T uh
cvec = [sum(Qm[j, k] * sum(W[l, k] * uh[l] for l in range(3)) for k in range(3))
        for j in range(3)]
# careful: c_j = uh^T W Q_perp e_j
cvec = [sum(uh[l] * W[l, k] * Qm[k, j] for l in range(3) for k in range(3))
        for j in range(3)]
AUG = mp.matrix(6, 3)
for i in range(3):
    for j in range(3):
        AUG[i, j] = PWQ[i, j]
for j in range(3):
    AUG[3 + j, j] = 1  # placeholder, overwritten below
# build [PWQ rows; c^T]
AUG = mp.matrix(4, 3)
for i in range(3):
    for j in range(3):
        AUG[i, j] = PWQ[i, j]
for j in range(3):
    AUG[3, j] = cvec[j]
SA, _, _ = sv(AUG)
rho_B = SA[0] / s1

# exact derivative of s2/s1 at lam->0
h = mp.mpf('1e-25')


def ratio(lam):
    Y = mp.matrix(3, 3)
    for i in range(3):
        for j in range(3):
            Y[i, j] = Phi(Z[i, j], lam)
    S, _, _ = sv(center(Y))
    return S[1] / S[0]


rho_num = ratio(h) / h
print("rho_A  = sigma1(P_perp W Q_perp)/s1 =", mp.nstr(rho_A, 14))
print("rho_B  = sigma1([PWQ; c^T])/s1      =", mp.nstr(rho_B, 14))
print("rho_num= measured at lam=1e-25      =", mp.nstr(rho_num, 14))
print("A vs num rel err:", mp.nstr(abs(rho_A - rho_num) / rho_num, 4))
print("B vs num rel err:", mp.nstr(abs(rho_B - rho_num) / rho_num, 4))

print("\n=== rank-1 designs search (lam=0.1): minimise |minor| over (u,v) ===")
best = None
for k in range(200):
    a1 = mp.mpf(k % 10) / 10 - mp.mpf('0.5')
    b1 = mp.mpf(k // 10) / 20 - mp.mpf('0.25')
    uu = [-1, mp.mpf('0.3') + a1, mp.mpf('0.7') + b1]
    vv = [1, mp.mpf('-0.5') + b1, mp.mpf('0.9') + a1]
    ZZ = mp.matrix(3, 3)
    for i in range(3):
        for j in range(3):
            ZZ[i, j] = uu[i] * vv[j]
    Y = mp.matrix(3, 3)
    for i in range(3):
        for j in range(3):
            Y[i, j] = Phi(ZZ[i, j], mp.mpf('0.1'))
    R = center(Y)
    S, _, _ = sv(R)
    r = S[1] / S[0]
    if best is None or r < best[0]:
        best = (r, list(uu), list(vv))
print("  smallest s2/s1 found: %.6e  at u=%s v=%s" % (
    float(best[0]), [float(x) for x in best[1]], [float(x) for x in best[2]]))

print("\n=== monomial f=t^3: pure uv^T vs with additive offsets ===")
from fractions import Fraction as F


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


uf = [F(-1), F(3, 10), F(7, 10)]
vf = [F(1), F(-1, 2), F(9, 10)]
af = [F(0), F(1, 5), F(-3, 10)]
bf = [F(0), F(-1, 10), F(1, 4)]
for label, withoff in [("pure uv^T (alpha=beta=0)", False), ("with alpha,beta offsets", True)]:
    for p in (2, 3):
        M = []
        for i in range(3):
            row = []
            for j in range(3):
                t = uf[i] * vf[j]
                if withoff:
                    t = t + af[i] + bf[j]
                row.append(t ** p)
            M.append(row)
        print("  f=t^%d, %-28s centered rank = %d" % (p, label, rank_frac(center_frac(M))))
