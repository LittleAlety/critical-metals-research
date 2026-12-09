# -*- coding: utf-8 -*-
"""scratch3: verify final claims."""
import mpmath as mp

mp.mp.dps = 60

n = mp.mpf(3)
phi = mp.mpf(1)
LT = mp.mpf('0.1')

al = [mp.mpf(0), mp.mpf('0.2'), mp.mpf('-0.3')]
be = [mp.mpf(0), mp.mpf('-0.1'), mp.mpf('0.25')]
u = [mp.mpf(-1), mp.mpf('0.3'), mp.mpf('0.7')]
v = [mp.mpf(1), mp.mpf('-0.5'), mp.mpf('0.9')]


def x_of(z, lam):
    xi = mp.e ** z
    def G(x):
        t = phi * xi * x ** n
        return x + n * lam * t / (1 + t) - 1
    x0 = mp.mpf(1) - n * lam * phi * xi / (1 + phi * xi)
    x0 = min(max(x0, mp.mpf('1e-30')), 1 - mp.mpf('1e-20'))
    return mp.findroot(G, x0, tol=mp.mpf('1e-50'))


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
    return [S[i] for i in range(min(M.rows, M.cols))]


print("=== 1. Phi monotonic: dPhi/dz in (0,1) ===")
for lam_s in ['1e-3', '1e-1', '1']:
    lam = mp.mpf(lam_s)
    for zs in ['-8', '-2', '0', '2', '8']:
        z = mp.mpf(zs)
        d = mp.diff(lambda t: Phi(t, lam), z)
        print("   lam=%-6s z=%-4s Phi'= %s  Phi= %s" % (lam_s, zs, mp.nstr(d, 8), mp.nstr(Phi(z, lam), 8)))

print("\n=== 2. rank vs matrix size, exact model, lam=0.1 ===")
for sz in [3, 4, 5, 6]:
    aa = [mp.mpf(0), mp.mpf('0.2'), mp.mpf('-0.3')] + [mp.mpf('0.05') * (k - 3) for k in range(3, sz)]
    aa = aa[:sz]
    bb = [mp.mpf(0), mp.mpf('-0.1'), mp.mpf('0.25')] + [mp.mpf('-0.07') * (k - 2) for k in range(3, sz)]
    bb = bb[:sz]
    uu = [mp.mpf(-1), mp.mpf('0.3'), mp.mpf('0.7')] + [mp.mpf('0.31') * (k - 2) for k in range(3, sz)]
    uu = uu[:sz]
    vv = [mp.mpf(1), mp.mpf('-0.5'), mp.mpf('0.9')] + [mp.mpf('-0.43') * (k - 2) for k in range(3, sz)]
    vv = vv[:sz]
    Y = mp.matrix(sz, sz)
    for i in range(sz):
        for j in range(sz):
            Y[i, j] = Phi(aa[i] + bb[j] + uu[i] * vv[j], mp.mpf('0.1'))
    S = sv(center(Y))
    print("   %dx%d  s/s1 = %s   (rank ceiling %d)" % (sz, sz,
          [mp.nstr(x / S[0], 5) for x in S], min(sz - 1, sz - 1)))

print("\n=== 3. sigma1 of centered z vs centered sigma(z); constant rho ===")
lam = mp.mpf('0.1')
Z = mp.matrix(3, 3)
for i in range(3):
    for j in range(3):
        Z[i, j] = al[i] + be[j] + u[i] * v[j]
CZ = center(Z)
SZ = sv(CZ)
print("   sigma(centered z) =", [mp.nstr(x, 10) for x in SZ])

# g-shape matrix: sigmoid(z)
T = mp.matrix(3, 3)
for i in range(3):
    for j in range(3):
        t = mp.e ** Z[i, j]
        T[i, j] = t / (1 + phi * t)
CT = center(T)
ST = sv(CT)
print("   sigma(centered sigmoid) =", [mp.nstr(x, 10) for x in ST])
rho = n ** 2 * phi * ST[1] / SZ[0]
print("   rho = n^2*phi*sigma2(centered sigma)/sigma1(centered z) =", mp.nstr(rho, 10))

print("\n=== 4. check sigma2/sigma1 ~ lam*rho for many lam ===")
print("   %-10s %-18s %-18s %-12s" % ('lam', 's2/s1 measured', 'lam*rho', 'rel.err'))
for ls in ['1e-12', '1e-9', '1e-6', '1e-4', '1e-3']:
    lm = mp.mpf(ls)
    Y = mp.matrix(3, 3)
    for i in range(3):
        for j in range(3):
            Y[i, j] = Phi(al[i] + be[j] + u[i] * v[j], lm)
    S = sv(center(Y))
    meas = S[1] / S[0]
    pred = lm * rho
    print("   %-10s %-18s %-18s %-12s" % (ls, mp.nstr(meas, 8), mp.nstr(pred, 8),
          mp.nstr(abs(meas - pred) / meas, 3)))

print("\n=== 5. 2x2 minor derivative at lam=0 (proves rank exactly 2) ===")
# minor using rows (0,1) cols (0,1) of centered Y
def centeredY(lam):
    Y = mp.matrix(3, 3)
    for i in range(3):
        for j in range(3):
            Y[i, j] = Phi(al[i] + be[j] + u[i] * v[j], lam)
    return center(Y)


def minor(lam):
    R = centeredY(lam)
    return R[0, 0] * R[1, 1] - R[0, 1] * R[1, 0]


m0 = mp.diff(minor, mp.mpf(0))
print("   M11(lam=0) =", mp.nstr(minor(mp.mpf(0)), 6))
print("   dM11/dlam  =", mp.nstr(m0, 8), " nonzero?", m0 != 0)
for ls in ['1e-8', '1e-6', '1e-4', '1e-2']:
    lm = mp.mpf(ls)
    print("     lam=%-8s M11=%-18s M11/(lam*M11')=%s" % (ls, mp.nstr(minor(lm), 8),
          mp.nstr(minor(lm) / (lm * m0), 6)))

print("\n=== 6. rank of 3x3 for several lam (should be 2 for all lam>0) ===")
for ls in ['0', '1e-14', '1e-8', '1e-2', '0.5']:
    lm = mp.mpf(ls)
    R = centeredY(lm)
    S = sv(R)
    print("   lam=%-8s s/s1 = %s" % (ls, [mp.nstr(x / S[0], 4) for x in S]))
