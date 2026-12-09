# -*- coding: utf-8 -*-
"""scratch5: projection-corrected rho (exact leading coefficient) + minor sign scan."""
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


al = [mp.mpf(0), mp.mpf('0.2'), mp.mpf('-0.3')]
be = [mp.mpf(0), mp.mpf('-0.1'), mp.mpf('0.25')]
u = [mp.mpf(-1), mp.mpf('0.3'), mp.mpf('0.7')]
v = [mp.mpf(1), mp.mpf('-0.5'), mp.mpf('0.9')]
Z = mp.matrix(3, 3)
for i in range(3):
    for j in range(3):
        Z[i, j] = al[i] + be[j] + u[i] * v[j]

# rank-1 part of centered Z
CZ = center(Z)
U, S, V = mp.svd_r(CZ)
s1 = S[0]
uu = [CZ[i, 0] / mp.sqrt(sum(CZ[k, 0] ** 2 for k in range(3))) for i in range(3)]
# left singular vector: column of U
uu = [U[i, 0] for i in range(3)]
vv = [V[0, j] for j in range(3)]
print("s1(centered Z) =", mp.nstr(s1, 12))
print("HZH == s1*u v^T residual:", mp.nstr(max(abs(CZ[i, j] - s1 * uu[i] * vv[j])
                                               for i in range(3) for j in range(3)), 6))

# W = -n^2*phi*H[Sigmoid(Z)]H  (leading order of H Psi H / lam)
W = mp.matrix(3, 3)
for i in range(3):
    for j in range(3):
        t = mp.e ** Z[i, j]
        W[i, j] = -n ** 2 * phi * (t / (1 + phi * t))
W = center(W)

# project out the rank-1 singular directions of CZ
P = mp.matrix(3, 3)
Q = mp.matrix(3, 3)
for i in range(3):
    for j in range(3):
        P[i, j] = (1 if i == j else 0) - uu[i] * uu[j]
        Q[i, j] = (1 if i == j else 0) - vv[i] * vv[j]
PWQ = P * W * Q
U2, S2, V2 = mp.svd_r(PWQ)
rho_exact = S2[0] / s1
print("rho (projection-corrected) =", mp.nstr(rho_exact, 12))
print("rho (naive s2(W)/s1)       =", mp.nstr(0.001092448606, 12))

print("\n=== test s2/s1 == lam*rho with corrected rho ===")
print("  %-10s %-20s %-20s %-12s" % ('lam', 'measured', 'lam*rho', 'rel.err'))
for ls in ['1e-14', '1e-12', '1e-9', '1e-6', '1e-4', '1e-3', '1e-2']:
    lm = mp.mpf(ls)
    Y = mp.matrix(3, 3)
    for i in range(3):
        for j in range(3):
            Y[i, j] = Phi(Z[i, j], lm)
    CY = center(Y)
    U, S, V = mp.svd_r(CY)
    meas = S[1] / S[0]
    pred = lm * rho_exact
    print("  %-10s %-20s %-20s %-12s" % (ls, mp.nstr(meas, 10), mp.nstr(pred, 10),
          mp.nstr(abs(meas - pred) / meas, 3)))

print("\n=== minor sign scan over physical lambda in (0,1/3) ===")
neg = True
for k in range(1, 34):
    ls = mp.mpf(k) / 100
    lm = mp.mpf(ls)
    if n * lm >= 1:
        break
    Y = mp.matrix(3, 3)
    for i in range(3):
        for j in range(3):
            Y[i, j] = Phi(Z[i, j], lm)
    R = center(Y)
    M11 = R[0, 0] * R[1, 1] - R[0, 1] * R[1, 0]
    print("  lam=%-6s M11=%-22s sign=%s" % (ls, mp.nstr(M11, 8), "-" if M11 < 0 else "+"))
    neg = neg and (M11 < 0)
print("  all negative:", neg)

print("\n=== rank ceiling for non-square ===")
for (m, nn) in [(2, 2), (2, 5), (3, 3), (3, 4), (4, 4), (4, 7), (5, 5)]:
    aa = [mp.mpf(i - (m - 1) / 2) / 3 for i in range(m)]
    bb = [mp.mpf((-1) ** j) * (j + 1) / 4 for j in range(nn)]
    M = mp.matrix(m, nn)
    for i in range(m):
        for j in range(nn):
            t = aa[i] * bb[j]
            M[i, j] = mp.e ** t
    U, S, V = mp.svd_r(center(M))
    rk = sum(1 for x in S if x / S[0] > mp.mpf('1e-25'))
    print("  %dx%d rank=%d ceiling=%d" % (m, nn, rk, min(m - 1, nn - 1)))
