# -*- coding: utf-8 -*-
"""scratch11: exact integer 3x3 counterexample, hand-checkable."""
from fractions import Fraction as F


def center(M):
    m, n = len(M), len(M[0])
    rm = [sum(r) / n for r in M]
    cm = [sum(M[i][j] for i in range(m)) / m for j in range(n)]
    tot = sum(sum(r) for r in M) / (m * n)
    return [[M[i][j] - rm[i] - cm[j] + tot for j in range(n)] for i in range(m)]


def rank(M):
    A = [[F(x) for x in row] for row in M]
    m, n = len(A), len(A[0])
    r = 0
    for c in range(n):
        piv = next((i for i in range(r, m) if A[i][c] != 0), None)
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


u = [1, 2, 3]
v = [1, 2, 4]
Z = [[u[i] * v[j] for j in range(3)] for i in range(3)]
print("Z = u v^T, u=(1,2,3), v=(1,2,4):")
for r in Z:
    print("   ", r)
print("  rank(Z)              =", rank(Z))
print("  rank(centered Z)     =", rank(center(Z)))
print("  centered Z:")
for r in center(Z):
    print("   ", [str(x) for x in r])

# f(t) = 1 + t + t^2
Fm = [[1 + Z[i][j] + Z[i][j] ** 2 for j in range(3)] for i in range(3)]
print("\nf(t) = 1 + t + t^2 applied elementwise:")
for r in Fm:
    print("   ", r)
print("  rank(f(Z))           =", rank(Fm))
print("  rank(centered f(Z))  =", rank(center(Fm)), "  <-- rank 2")
print("  centered f(Z) [exact fractions]:")
for r in center(Fm):
    print("   ", [str(x) for x in r])

# determinant of the 2x2 minor, rows 0,1 cols 0,1
C = center(Fm)
M11 = C[0][0] * C[1][1] - C[0][1] * C[1][0]
print("\n  2x2 minor (rows 0,1 / cols 0,1) =", M11, "  != 0 ->", M11 != 0)

# compare with the additive-offset version (does the additive part matter?)
Zoff = [[Z[i][j] + 3 - 1 * j + (i) for j in range(3)] for i in range(3)]
Foff = [[1 + Zoff[i][j] + Zoff[i][j] ** 2 for j in range(3)] for i in range(3)]
print("\n  with additive offsets alpha=(0,1,2), beta=(3,2,1):")
print("    rank(centered Z)      =", rank(center(Zoff)))
print("    rank(centered f(Z))   =", rank(center(Foff)))

# pure monomial f=t^2 -> rank 1
F2 = [[Z[i][j] ** 2 for j in range(3)] for i in range(3)]
print("\n  f(t)=t^2 (pure monomial) -> rank(centered) =", rank(center(F2)), " <-- rank 1!")

# show it: t^2 = (u^2)(v^2)^T
u2 = [x * x for x in u]
v2 = [x * x for x in v]
print("  because t^2 = u_i^2 * v_j^2, still an outer product:", u2, "*", v2)

# two monomials -> rank 2
Fmix = [[Z[i][j] ** 2 + Z[i][j] ** 5 for j in range(3)] for i in range(3)]
print("\n  f(t)=t^2 + t^5 -> rank(centered) =", rank(center(Fmix)))
