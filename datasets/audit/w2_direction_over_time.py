#!/usr/bin/env python3
# W2 直接检验研究问题：**方向**是否可预测？
#
# 前两轮发现：
#   - D21：实验 SF 变异 92× 热力学变异（n=3）
#   - D22：同一配体只变时间，SF 变异中位 10.8×
# 这些都是**幅度**。但本项目的研究问题是**方向**（哪个金属被优先萃取）。
#
# 本脚本用 D22 回答最尖锐的问题：
#   **结构固定、仅时间变化时，方向的翻转率是多少？**
#
# 若方向也随时间大幅翻转 ⇒ 「方向可预测」这个前提本身不成立。
# 若方向稳定 ⇒ 幅度虽有动力学噪声，方向仍可由结构/条件定。
#
# 数据：D22 SI Table S1，Ligand 1 = BLPhen，14 镧系 × 7 时间点（log D）
# 判定：对每个金属对，统计 7 个时间点里方向的符号；翻转 = 出现 ≥2 种符号。
#
# 依赖：stdlib

import math
import statistics
from itertools import combinations

LN = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]
TIMES = [0.5, 1, 3, 6, 24, 96, 264]

# D22 SI Table S1 — Ligand 1 (BLPhen)，每行 = 该时间点 14 个镧系的 log D
L1 = {
    0.5: [-0.31, -0.26, -0.39, -0.52, -0.89, -0.82, -0.91, -0.95, -1.08, -1.17, -1.19, -1.39, -1.20, -2.47],
    1:   [-0.09, -0.06, -0.20, -0.34, -0.53, -0.65, -0.79, -0.82, -0.92, -1.00, -1.05, -1.25, -1.04, -1.61],
    3:   [ 0.23,  0.27,  0.09, -0.10, -0.33, -0.49, -0.70, -0.74, -0.84, -0.95, -0.99, -1.19, -1.06, -1.48],
    6:   [ 0.67,  0.55,  0.22, -0.04, -0.33, -0.51, -0.72, -0.73, -0.84, -0.87, -0.92, -0.97, -0.91, -1.31],
    24:  [ 1.07,  0.64,  0.17, -0.12, -0.45, -0.66, -0.88, -0.88, -1.01, -1.05, -1.09, -1.22, -1.08, -1.82],
    96:  [ 1.22,  0.68,  0.22, -0.05, -0.34, -0.54, -0.72, -0.73, -0.78, -0.76, -0.82, -0.82, -0.78, -0.99],
    264: [ 1.15,  0.60,  0.11, -0.18, -0.57, -0.85, -1.23, -1.27, -1.50, -1.58, -2.10, None, -1.68, None],
}

# 方向判定阈值（与 G2-G5 一致：|ΔlogD| > 0.02 才算有方向）
THRESH = 0.02


def main():
    print("=" * 90)
    print("W2 方向是否随时间翻转？（结构固定、仅时间变化）")
    print("=" * 90)
    print("数据：D22 SI Table S1，Ligand 1 = BLPhen，0.9 M HNO₃，25.5 °C，O/A=1")
    print(f"方向判定：|ΔlogD| > {THRESH} 才算有方向（与 G2–G5 口径一致）\n")

    pairs = list(combinations(LN, 2))
    flip = stable = insufficient = 0
    details = []
    for a, b in pairs:
        ia, ib = LN.index(a), LN.index(b)
        signs = []
        for t in TIMES:
            va, vb = L1[t][ia], L1[t][ib]
            if va is None or vb is None:
                continue
            d = va - vb
            if abs(d) <= THRESH:
                continue
            signs.append("+" if d > 0 else "-")
        if len(signs) < 3:
            insufficient += 1
            continue
        uniq = set(signs)
        if len(uniq) == 1:
            stable += 1
            details.append((f"{a}/{b}", "稳定", "".join(signs), len(signs)))
        else:
            flip += 1
            details.append((f"{a}/{b}", "**翻转**", "".join(signs), len(signs)))

    n_eval = flip + stable
    print(f"{'对':9} {'判定':10} {'方向序列（按时间 0.5→264 h）':32} n")
    print("-" * 78)
    for nm, v, seq, n in sorted(details, key=lambda x: (x[1] != "**翻转**", x[0])):
        print(f"{nm:9} {v:10} {seq:32} {n}")

    print("\n" + "=" * 90)
    print("汇总")
    print("=" * 90)
    print(f"  可评估的镧系对: {n_eval} / {len(pairs)}")
    print(f"  **方向翻转**: {flip} ({flip/n_eval:.0%})" if n_eval else "  n/a")
    print(f"  方向稳定:   {stable} ({stable/n_eval:.0%})" if n_eval else "")
    print(f"  有效时间点不足: {insufficient}")

    print("\n" + "=" * 90)
    print("判定")
    print("=" * 90)
    if n_eval:
        rate = flip / n_eval
        print(f"  **{rate:.0%} 的镧系对，其方向在同一配体、同一条件、仅时间变化的序列中翻转。**")
        print()
        if rate > 0.5:
            print("  ⇒ **方向本身不是结构或条件定死的**，时间就能让它翻。")
            print("     「结构 + 条件 → 方向」这个研究问题的前提**在实验量上不成立**。")
            print("     ⇒ 支持把判定推向 NO-GO（对实验选择性方向）。")
        elif rate > 0.2:
            print("  ⇒ 方向部分稳定：多数对不翻转，但相当一部分会。")
            print("     ⇒ 只能做「方向稳定子集」的分类，且必须明确排除不稳定的对。")
        else:
            print("  ⇒ 方向基本稳定：时间主要影响幅度，不影响方向。")
            print("     ⇒ 「方向可预测」这个前提在时间维度上成立。")
    print()
    print("⚠ 局限：")
    print(" 1. 只有 Ligand 1（BLPhen）一个配体 ⇒ 这是「一个配体内部的时间稳定性」，")
    print("    不是「跨配体的方向稳定性」。")
    print(" 2. 7 个时间点，n 极小；且时间点不均匀（0.5/1/3/6/24/96/264）。")
    print(" 3. 未做误差传播（SI 有 std dev 但只取点值）；翻转可能部分在噪声内。")
    print(" 4. 时间变异可能部分来自相分离/第三相，非纯动力学。")


if __name__ == "__main__":
    main()
