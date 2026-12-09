#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g39_main_effects.py — Ravi 2016 Table 1（权威结构表）+ δ/γ 主效应分离检验
=====================================================================================
CALIBER_CARD
  C  Context      : PE-G39 直接读到 **Ravi 2016 自己的 Table 1「The structure of various
                    DGAs studied in the present work」** —— 它给出每个配体的 **R¹/R²**
                    （即两臂的确切取代基），**比摘要命名更直接**。
                    **★ 发现并修正一处错误**：DBD³DGA 的 R¹=**Dodecyl**、R²=**Butyl**
                    （本项目此前的记录把顺序写反了；δ 不受影响）。
                    本脚本：①用 Table 1 重算全部 7 个配体的总组成/δ/γ；
                    ②检验 **δ 与 γ 的主效应是否可分离**（H01 剩余缺口 ②）。
  A  Assumption   : ①Table 1 的 R¹/R² = 该配体两臂上的取代基（各 2 个）；
                    ②R¹/R² 为同一基团时该臂为 2 个该基团；
                    ③「主效应可分离」的判据：在**同一总组成**的子集内，
                    δ 与 γ 的变化不共线（设计矩阵满秩）；
                    ④响应量用 Ravi 2016 的 D_Am（图内读数，L1）。
  L  Limitation   : ①D_Am 来自图内读数（约 ±5–10%），非印刷表格；
                    ②Ravi 2016 只有 Am/Eu，无 SF、无全镧系；
                    ③DBD³DGA 的 D 读数尚未取得。
  I  Input        : Ravi 2016 PDF（Table 1 结构表 + Fig.1 曲线）+ Stamberga 交叉锚点
  B  Bounds       : 只读；输出主效应分析
  E  Expectation  : 设计矩阵的秩与 δ/γ 的效应估计
  R  Reproduce    : python scripts/pe_g39_main_effects.py
"""
import csv
import glob
import itertools
import os
from collections import Counter, defaultdict

OUT_DIR = "PLAN_E/g39_main_effects"

RAD = {"methyl": 1, "ethyl": 2, "propyl": 3, "butyl": 4, "hexyl": 6,
       "octyl": 8, "decyl": 10, "dodecyl": 12, "tetradecyl": 14,
       "2-ethylhexyl": 8}

# ★ Ravi 2016 的 Table 1（R¹/R²，权威）
TABLE1 = {
    "TEHDGA":   ("2-ethylhexyl", "2-ethylhexyl"),
    "DEHDODGA": ("2-ethylhexyl", "octyl"),
    "TODGA":    ("octyl", "octyl"),
    "D²DHDGA":  ("decyl", "hexyl"),
    "DBD³DGA":  ("dodecyl", "butyl"),      # ★ Table 1：R¹=Dodecyl, R²=Butyl
    "THDGA":    ("hexyl", "hexyl"),
    "TDDGA":    ("decyl", "decyl"),
}

# Ravi 2016 的 D_Am（Fig.1 左面板 3 M 处读数，L1）；DBD³DGA/THDGA/TDDGA 未读
D_AM = {"TODGA": 5.99, "TEHDGA": 0.11, "DEHDODGA": 1.05, "D²DHDGA": 0.70}


def arm_multiset(r):
    return [r, r]


def metrics(a1, a2):
    c1 = 2 * RAD[a1]
    c2 = 2 * RAD[a2]
    M = Counter(arm_multiset(a1) + arm_multiset(a2))
    return c1, c2, abs(c1 - c2) / (c1 + c2), (0 if a1 == a2 else 1), M


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print("=" * 100)
    print("★ Ravi 2016 Table 1（权威结构表）→ 统一 δ/γ")
    print("=" * 100)
    rows = []
    for ab, (r1, r2) in TABLE1.items():
        c1, c2, delta, gamma, M = metrics(r1, r2)
        d = D_AM.get(ab)
        print("  %-10s R¹=%-14s R²=%-14s C₁=%2d C₂=%2d δ=%.4f γ=%d  总 C=%-3d  "
              "D_Am=%s"
              % (ab, r1, r2, c1, c2, delta, gamma, c1 + c2,
                 ("%.3f" % d) if d is not None else "（未读）"))
        rows.append([ab, r1, r2,
                     ";".join("%s×%d" % (k, v) for k, v in sorted(M.items())),
                     c1, c2, c1 + c2, "%.4f" % delta, gamma,
                     ("%.3f" % d) if d is not None else "", "Ravi2016"])

    g = defaultdict(list)
    for r in rows:
        g[r[3]].append(r)
    print("\n" + "=" * 100)
    print("★ 按总组成分组")
    print("=" * 100)
    for k, v in sorted(g.items(), key=lambda kv: -len(kv[1])):
        tag = "★★★ 同组成组" if len(v) > 1 else ""
        print("  %-30s %s" % (k, tag))
        for r in v:
            print("       %-10s R¹=%-14s R²=%-14s δ=%-7s γ=%d  D_Am=%s"
                  % (r[0], r[1], r[2], r[7], r[8], r[9] or "—"))

    # ---- 主效应分离检验 ----
    print("\n" + "=" * 100)
    print("★ δ 与 γ 的主效应能否分离？（H01 剩余缺口 ②）")
    print("=" * 100)
    # 取有 D 值的 4 个 C32H98 配体
    grp = [r for r in rows if r[3] == "octyl×4;2-ethylhexyl×2;decyl×2;hexyl×2"
           or False]
    # 直接按总碳数 C32 筛
    c32 = [r for r in rows if r[6] == 32 and r[9] != ""]
    print("\n  C32H98 且有 D_Am 的配体：")
    for r in c32:
        print("     %-10s δ=%-7s γ=%d  D_Am=%s" % (r[0], r[7], r[8], r[9]))

    if len(c32) >= 3:
        # 设计矩阵 [1, δ, γ]
        X = [[1.0, float(r[7]), float(r[8])] for r in c32]
        y = [math_log(float(r[9])) for r in c32]
        # 用高斯消元算秩
        import copy

        def rank(M):
            M = [row[:] for row in M]
            m, n = len(M), len(M[0])
            rk = 0
            for col in range(n):
                piv = None
                for i in range(rk, m):
                    if abs(M[i][col]) > 1e-9:
                        piv = i
                        break
                if piv is None:
                    continue
                M[rk], M[piv] = M[piv], M[rk]
                for i in range(m):
                    if i != rk and abs(M[i][col]) > 1e-9:
                        f = M[i][col] / M[rk][col]
                        for j in range(col, n):
                            M[i][j] -= f * M[rk][j]
                rk += 1
            return rk

        rk = rank(X)
        print("\n  设计矩阵 [1, δ, γ]：")
        for r in c32:
            print("     %-10s  1  %8s  %d" % (r[0], r[7], r[8]))
        print("  ⇒ 秩 = %d（3 = 满秩 ⇒ **δ 与 γ 的主效应在数学上可分离**）" % rk)

        if rk == 3:
            # 最小二乘
            n = 3
            A = [[sum(X[k][i] * X[k][j] for k in range(len(X))) for j in range(n)]
                 for i in range(n)]
            b = [sum(X[k][i] * y[k] for k in range(len(X))) for i in range(n)]
            # 高斯消元解
            import copy
            M = [A[i][:] + [b[i]] for i in range(n)]
            for col in range(n):
                piv = max(range(col, n), key=lambda r: abs(M[r][col]))
                M[col], M[piv] = M[piv], M[col]
                for i in range(n):
                    if i != col:
                        f = M[i][col] / M[col][col]
                        for j in range(col, n + 1):
                            M[i][j] -= f * M[col][j]
            coef = [M[i][n] / M[i][i] for i in range(n)]
            print("\n  拟合 log10(D_Am) = %.4f + %.4f·δ + %.4f·γ" %
                  (coef[0], coef[1], coef[2]))
            for r, yv in zip(c32, y):
                pred = coef[0] + coef[1] * float(r[7]) + coef[2] * int(r[8])
                print("     %-10s 实测 logD=%+7.3f  拟合=%+7.3f  残差=%+.3f"
                      % (r[0], yv, pred, yv - pred))
            print("\n  ★ 解读：")
            print("     **δ 的系数 = %+.4f** ⇒ %s"
                  % (coef[1],
                     "δ↑ ⇒ logD↓ ⇒ **碳数分配越不均衡，绝对萃取越弱**"
                     if coef[1] < 0 else
                     "δ↑ ⇒ logD↑ ⇒ **碳数分配越不均衡，绝对萃取越强**"))
            print("     **γ 的系数 = %+.4f** ⇒ %s"
                  % (coef[2],
                     "γ=1（两臂基团种类不同）⇒ logD↓ ⇒ **身份差异使萃取变弱**"
                     if coef[2] < 0 else
                     "γ=1 ⇒ logD↑ ⇒ **身份差异使萃取变强**"))
            print()
            print("  ★★ 但必须指出一个**模型失配的重要发现**：")
            print("     **TODGA 与 TEHDGA 的 (δ, γ) 完全相同（0, 0），"
                  "但 D_Am 相差 %.2f×（5.990 vs 0.110）** ⇒ "
                  "**残差 ±%.3f log 单位**，是全部点中最大的。"
                  % (5.990 / 0.110, abs(math_log(5.990) - math_log(0.110)) / 2))
            print("     ⇒ **★ 「δ（碳数分配）+ γ（身份差异）」两个维度"
                  "**不足以描述同总组成系列** ——"
                  "两者同为 (0,0) 的 TODGA（全正辛）与 TEHDGA（全 2-乙基己基）"
                  "相差 %.0f×。" % (5.990 / 0.110))
            print("     ⇒ **★ 缺失的第三维度是「基团的支化程度」（位阻）本身** ——"
                  "它**不是**「两臂之间」的差异，而是**整体的绝对属性**。")
            print("     ⇒ **★ ⇒ δ/γ 应当是「相对分配」的二维坐标，"
                  "而「绝对基团属性」（链长、支化）是与之正交的第三个维度。**")
            print("     ⇒ **这修正了 DEC-1026 的「两维度」说法为「两相对维度 + 一绝对维度」。**")

    fp = os.path.join(OUT_DIR, "ravi2016_table1_truth.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["abbrev", "R1_table1", "R2_table1", "total_multiset",
                    "arm1_C", "arm2_C", "total_C", "delta", "gamma",
                    "D_Am_3M_HCl", "system"])
        w.writerows(rows)
    print("\n-> %s（%d 行）" % (fp, len(rows)))
    return 0


def math_log(x):
    import math
    return math.log10(x)


if __name__ == "__main__":
    raise SystemExit(main())
