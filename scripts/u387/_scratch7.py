# -*- coding: utf-8 -*-
"""scratch7: exact rational M'(0); nondegeneracy; verify rank=2 is a theorem."""
import sympy as sp

n, phi = sp.Integer(3), sp.Integer(1)

al = [sp.Rational(0), sp.Rational(1, 5), sp.Rational(-3, 10)]
be = [sp.Rational(0), sp.Rational(-1, 10), sp.Rational(1, 4)]
u = [sp.Rational(-1), sp.Rational(3, 10), sp.Rational(7, 10)]
v = [sp.Rational(1), sp.Rational(-1, 2), sp.Rational(9, 10)]

Z = sp.Matrix(3, 3, lambda i, j: al[i] + be[j] + u[i] * v[j])

# double centering operator as matrix
def Hmat(m):
    I = sp.eye(m)
    J = sp.ones(m, m) / m
    return I - J

H3 = Hmat(3)

# Psi(z, lam) = z - lam*n^2*phi*sigmoid(z) + O(lam^2)
# first-order part: d/dlam Psi at lam=0 = -n^2*phi*sigma(z)
def sig(x):
    e = sp.exp(x)
    return e / (1 + phi * e)

W = sp.Matrix(3, 3, lambda i, j: -n ** 2 * phi * sig(Z[i, j]))
WH = H3 * W * H3

Zc = H3 * Z * H3
# centered Z = s1 * uh vh^T ; get exact rank-1 factors from 3x3 structure:
# for double-centered 3x3, R_ij = u_i v_j with u = row-deviation, v = col pattern
# exact: R = (1/3)*sum ... use symbolic: R_ij known; pick u_i = R[i,0], v_j = R[0,j]/R[0,0]
s = Zc[0, 0]
uh = [sp.simplify(Zc[i, 0] / s) for i in range(3)]
vh = [sp.simplify(Zc[0, j]) for j in range(3)]
# then Zc = s * uh_i * vh_j  (check)
chk = sp.simplify(sp.Matrix(3, 3, lambda i, j: Zc[i, j] - s * uh[i] * vh[j]))
print("rank-1 factorization residual zero?", chk == sp.zeros(3, 3))
print("s =", sp.nsimplify(s))

# Instead of diagonalising, a cleaner exact criterion:
# rank(H Psi H) >= 2  <=>  some 2x2 minor of H Psi H is nonzero.
# Use the adjacent 2x2 minor from rows 0,1 cols 0,1.
# M(lam) = R00 R11 - R01 R10 with R = H Psi(Z,lam) H.
# dM/dlam at 0: since R(0) = Zc is rank1, only first-order terms matter.

# Build the first-order coefficient matrix F1 = H * dPsi/dlam * H = WH
# R(lam) = Zc + lam*WH + O(lam^2)
# M(lam) = (Zc00+l*W00)(Zc11+l*W11) - (Zc01+l*W01)(Zc10+l*W10)
#        = M0 + l*(Zc00*W11 + W00*Zc11 - Zc01*W10 - W01*Zc10) + O(l^2)
# M0 = 0 exactly (rank 1)
M0 = sp.simplify(Zc[0, 0] * Zc[1, 1] - Zc[0, 1] * Zc[1, 0])
M1 = sp.simplify(Zc[0, 0] * WH[1, 1] + WH[0, 0] * Zc[1, 1]
                 - Zc[0, 1] * WH[1, 0] - WH[0, 1] * Zc[1, 0])
print("\nM(0)      =", M0)
print("M'(0)     =", sp.nsimplify(M1))
print("M'(0) num/den =", sp.nsimplify(sp.numer(M1)), "/", sp.denom(M1))
print("M'(0) != 0 :", M1 != 0)
print("M'(0) sign :", sp.sign(M1))

# check all 9 adjacent 2x2 minors' derivatives, see how many nonzero
print("\nall adjacent 2x2 minor derivatives at lam=0:")
cnt = 0
for i in range(2):
    for j in range(2):
        mm = sp.simplify(Zc[i, j] * WH[i + 1, j + 1] + WH[i, j] * Zc[i + 1, j + 1]
                         - Zc[i, j + 1] * WH[i + 1, j] - WH[i, j + 1] * Zc[i + 1, j])
        nz = mm != 0
        cnt += nz
        print("   minor(%d,%d)  M'(0) = %-24s nonzero=%s" % (i, j, sp.nsimplify(mm), nz))
print("nonzero count:", cnt, "/ 4")

# 2x2 case: prove rank <= 1 always
print("\n=== 2x2: H M H for any M ===")
H2 = Hmat(2)
M2 = sp.Matrix(2, 2, sp.symbols('a b c d'))
R2 = sp.simplify(H2 * M2 * H2)
print("   R2 =", R2)
print("   det(R2) =", sp.simplify(R2.det()))

# 4x4: is rank 3 (ceiling) attained exactly? check det of 3x3 leading block
print("\n=== ceiling check: H(m) has rank m-1 -> rank(HMH) <= min(m-1,n-1) ===")
for m in range(2, 7):
    print("   rank(H_%d) = %d" % (m, Hmat(m).rank()))
