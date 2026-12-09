# -*- coding: utf-8 -*-
"""scratch13: rigorous interval certificate for M'(0) != 0."""
import mpmath as mp

mp.mp.dps = 60
n = mp.mpf(3)
phi = mp.mpf(1)
LT = mp.mpf('0.1')
NL = n * mp.log(LT)

al = [mp.mpf(0), mp.mpf('0.2'), mp.mpf('-0.3')]
be = [mp.mpf(0), mp.mpf('-0.1'), mp.mpf('0.25')]
u = [mp.mpf(-1), mp.mpf('0.3'), mp.mpf('0.7')]
v = [mp.mpf(1), mp.mpf('-0.5'), mp.mpf('0.9')]

Z = [[al[i] + be[j] + u[i] * v[j] + NL for j in range(3)] for i in range(3)]


def center(A):
    m, l = len(A), len(A[0])
    rm = [sum(A[i][j] for j in range(l)) / l for i in range(m)]
    cm = [sum(A[i][j] for i in range(m)) / m for j in range(l)]
    tot = sum(rm) / m
    return [[A[i][j] - rm[i] - cm[j] + tot for j in range(l)] for i in range(m)]


# closed form: dPsi/dlam at lam=0 = -n^2*phi*sigma(z), sigma(z)=e^z/(1+phi e^z)
def Wmat(conv):
    W = [[conv(-n ** 2 * phi) * conv(mp.e) ** conv(z) / (1 + phi * conv(mp.e) ** conv(z))
          for z in row] for row in Z]
    return W


# --- interval version ---
iv = mp.iv
Ziv = [[iv.mpf(al[i]) + iv.mpf(be[j]) + iv.mpf(u[i]) * iv.mpf(v[j]) + iv.mpf(NL)
        for j in range(3)] for i in range(3)]


def center_iv(A):
    m, l = len(A), len(A[0])
    rm = [sum((A[i][j] for j in range(l)), iv.mpf(0)) / l for i in range(m)]
    cm = [sum((A[i][j] for i in range(m)), iv.mpf(0)) / m for j in range(l)]
    tot = sum(rm, iv.mpf(0)) / m
    return [[A[i][j] - rm[i] - cm[j] + tot for j in range(l)] for i in range(m)]


Zc = center_iv(Ziv)
# W = -n^2 phi sigma(z)
W = [[iv.mpf(-n ** 2 * phi) * iv.exp(z) / (1 + iv.mpf(phi) * iv.exp(z)) for z in row]
     for row in Ziv]
Wc = center_iv(W)

M0 = Zc[0][0] * Zc[1][1] - Zc[0][1] * Zc[1][0]
M1 = (Zc[0][0] * Wc[1][1] + Wc[0][0] * Zc[1][1]
      - Zc[0][1] * Wc[1][0] - Wc[0][1] * Zc[1][0])
print("Interval enclosure:")
print("  M(0)  =", M0, "   contains 0?", 0 in M0)
print("  M'(0) =", M1)
print("  M'(0) excludes 0?", 0 not in M1)

# also for the 4 other adjacent minors
print("\nAll 4 adjacent 2x2 minors, M'(0):")
for i in range(2):
    for j in range(2):
        mm = (Zc[i][j] * Wc[i + 1][j + 1] + Wc[i][j] * Zc[i + 1][j + 1]
              - Zc[i][j + 1] * Wc[i + 1][j] - Wc[i][j + 1] * Zc[i + 1][j])
        print("   (%d,%d) = %-44s excludes0=%s" % (i, j, mm, 0 not in mm))

print("\n=== also certify: centered Z is rank 1 exactly ===")
# check M0 interval contains 0 => consistent with rank 1
print("  all 2x2 minors of centered Z contain 0?",
      all(0 in (Zc[i][j] * Zc[i+1][j+1] - Zc[i][j+1] * Zc[i+1][j])
          for i in range(2) for j in range(2)))

print("\n=== ordinary numeric values for the report ===")
Zn = center(Z)
Wn = [[-n ** 2 * phi * mp.e ** z / (1 + phi * mp.e ** z) for z in row] for row in Z]
Wn = center(Wn)
M1n = (Zn[0][0] * Wn[1][1] + Wn[0][0] * Zn[1][1]
       - Zn[0][1] * Wn[1][0] - Wn[0][1] * Zn[1][0])
print("  M'(0) =", mp.nstr(M1n, 20))
