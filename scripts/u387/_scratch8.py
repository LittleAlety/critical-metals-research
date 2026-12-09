# -*- coding: utf-8 -*-
"""scratch8: CORRECT normalisation z = ln xi = ln K' + n ln L_T."""
import mpmath as mp

mp.mp.dps = 60
n = mp.mpf(3)
phi = mp.mpf(1)
LT = mp.mpf('0.1')


def x_of(z, lam):
    """z = ln xi, xi = K' LT^n. 1 = x + n lam phi xi x^n/(1+phi xi x^n)"""
    xi = mp.e ** z

    def G(x):
        t = phi * xi * x ** n
        return x + n * lam * t / (1 + t) - 1
    x0 = mp.mpf(1) - n * lam * phi * xi / (1 + phi * xi)
    x0 = min(max(x0, mp.mpf('1e-40')), 1 - mp.mpf('1e-25'))
    return mp.findroot(G, x0, tol=mp.mpf('1e-45'))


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
    return [S[i] for i in range(min(M.rows, M.cols))], U, V


al = [mp.mpf(0), mp.mpf('0.2'), mp.mpf('-0.3')]
be = [mp.mpf(0), mp.mpf('-0.1'), mp.mpf('0.25')]
u = [mp.mpf(-1), mp.mpf('0.3'), mp.mpf('0.7')]
v = [mp.mpf(1), mp.mpf('-0.5'), mp.mpf('0.9')]
lnK = mp.matrix(3, 3)
for i in range(3):
    for j in range(3):
        lnK[i, j] = al[i] + be[j] + u[i] * v[j]
# z = ln xi = ln K' + n ln LT
Z = mp.matrix(3, 3)
for i in range(3):
    for j in range(3):
        Z[i, j] = lnK[i, j] + n * mp.log(LT)

print("ln xi range:", mp.nstr(min(Z[i, j] for i in range(3) for j in range(3)), 6),
      mp.nstr(max(Z[i, j] for i in range(3) for j in range(3)), 6))

print("\n=== sigma2/sigma1 vs lambda (CORRECT normalisation) ===")
print("  %-10s %-22s %-22s" % ('lam', 's2/s1', '(s2/s1)/lam'))
for ls in ['1e-14', '1e-12', '1e-9', '1e-7', '1e-6', '1e-5', '1e-4', '1e-3', '1e-2', '0.1']:
    lam = mp.mpf(ls)
    Y = mp.matrix(3, 3)
    for i in range(3):
        for j in range(3):
            Y[i, j] = Psi(Z[i, j], lam)
    S, _, _ = sv(center(Y))
    print("  %-10s %-22s %-22s" % (ls, mp.nstr(S[1] / S[0], 12), mp.nstr(S[1] / S[0] / lam, 12)))

print("\n=== exact leading constant rho (d s2/dlam at 0) ===")
Zc = center(Z)
SZ, U, V = sv(Zc)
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
print("  rho = sigma1(P_perp W Q_perp)/s1 =", mp.nstr(SP[0] / s1, 14))

h = mp.mpf('1e-30')
Y = mp.matrix(3, 3)
for i in range(3):
    for j in range(3):
        Y[i, j] = Psi(Z[i, j], h)
S, _, _ = sv(center(Y))
print("  numeric rho = s2/(s1*lam) at lam=1e-30 =", mp.nstr(S[1] / S[0] / h, 14))

print("\n=== compare to Lead's reported series ===")
lead = {'1e-11': 1.11e-14, '1e-9': 5.34e-13, '1e-7': 5.37e-11, '1e-6': 5.36e-10, '1e-5': 5.36e-9}
print("  %-10s %-16s %-16s %-10s" % ('lam(Lead)', 'Lead', 'mine', 'ratio'))
for k in ['1e-11', '1e-9', '1e-7', '1e-6', '1e-5']:
    lam = mp.mpf(k)
    Y = mp.matrix(3, 3)
    for i in range(3):
        for j in range(3):
            Y[i, j] = Psi(Z[i, j], lam)
    S, _, _ = sv(center(Y))
    mine = S[1] / S[0]
    print("  %-10s %-16.3e %-16s %-10s" % (k, lead[k], mp.nstr(mine, 6),
          mp.nstr(mine / mp.mpf(lead[k]), 5)))

print("\n=== rank=2 certificate: M'(0) ===")
def minor_at(lam):
    Y = mp.matrix(3, 3)
    for i in range(3):
        for j in range(3):
            Y[i, j] = Psi(Z[i, j], lam)
    R = center(Y)
    return R[0, 0] * R[1, 1] - R[0, 1] * R[1, 0]

M0 = minor_at(mp.mpf(0))
d = mp.diff(minor_at, mp.mpf(0))
print("  M(0) =", mp.nstr(M0, 6))
print("  M'(0) =", mp.nstr(d, 12))
print("  nonzero:", d != 0)
for ls in ['1e-20', '1e-12', '1e-8', '1e-5']:
    lam = mp.mpf(ls)
    print("    lam=%-9s M=%-22s M/(lam*M')=%s" % (ls, mp.nstr(minor_at(lam), 8),
          mp.nstr(minor_at(lam) / (lam * d), 8)))
