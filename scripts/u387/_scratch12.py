# -*- coding: utf-8 -*-
"""scratch12: EXACT rational 3x3 counterexample."""
from fractions import Fraction as F


def center(M):
    m, n = len(M), len(M[0])
    A = [[F(x) for x in row] for row in M]
    rm = [sum(r, F(0)) / n for r in A]
    cm = [sum(A[i][j] for i in range(m)) / m for j in range(n)]
    tot = sum((sum(r, F(0)) for r in A), F(0)) / (m * n)
    return [[A[i][j] - rm[i] - cm[j] + tot for j in range(n)] for i in range(m)]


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


def show(M, label):
    print("  %s:" % label)
    for r in M:
        print("     ", [str(x) for x in r])


u = [1, 2, 3]
v = [1, 2, 6]
Z = [[u[i] * v[j] for j in range(3)] for i in range(3)]
show(Z, "Z = u v^T, u=(1,2,3), v=(1,2,6)")
print("   rank(Z) =", rank(Z), "  rank(HZH) =", rank(center(Z)))
show(center(Z), "centered Z (rank 1)")

Fm = [[1 + Z[i][j] + Z[i][j] ** 2 for j in range(3)] for i in range(3)]
show(Fm, "f(t)=1+t+t^2 elementwise")
print("   rank(f(Z)) =", rank(Fm), "  rank(H f(Z) H) =", rank(center(Fm)))
show(center(Fm), "centered f(Z)")

C = center(Fm)
print("\n   2x2 minor rows(0,1) cols(0,1) =", C[0][0] * C[1][1] - C[0][1] * C[1][0])

F2 = [[Z[i][j] ** 2 for j in range(3)] for i in range(3)]
print("\n   f(t)=t^2 pure monomial -> rank(H f H) =", rank(center(F2)), "(rank 1)")

Fm2 = [[5 * Z[i][j] ** 2 + 3 * Z[i][j] for j in range(3)] for i in range(3)]
print("   f(t)=5t^2+3t -> rank(H f H) =", rank(center(Fm2)), "(rank 1: single exponent)")

Fm3 = [[Z[i][j] ** 2 + Z[i][j] ** 5 for j in range(3)] for i in range(3)]
print("   f(t)=t^2+t^5 -> rank(H f H) =", rank(center(Fm3)), "(rank 2: two exponents)")

# a 4x4 to show rank can exceed 2
u4 = [1, 2, 3, 5]
v4 = [1, 2, 6, 11]
Z4 = [[u4[i] * v4[j] for j in range(4)] for i in range(4)]
F4 = [[1 + Z4[i][j] + Z4[i][j] ** 2 + Z4[i][j] ** 3 for j in range(4)] for i in range(4)]
print("\n   4x4, f(t)=1+t+t^2+t^3 -> rank(H f H) =", rank(center(F4)), "(ceiling 3)")
