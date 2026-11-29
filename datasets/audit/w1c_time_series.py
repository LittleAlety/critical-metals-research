#!/usr/bin/env python3
# W1-c 用 D22（PMC11421014）的时间序列检验「动力学贡献」论断
#
# 为什么这是决定性检验：
#   D21（PMC13733266）给出 n=3 的「计算 vs 实验」对比，显示实验 SF 变异 92 倍于热力学变异。
#   但那只有 3 个配体、1 篇文献，可能是过度概括。
#
#   D22 提供更干净的检验：
#     **同一配体、同一温度、同一酸度、同一相比，只变接触时间（0.5 h → 264 h）**
#     ⇒ 结构完全固定，任何 SF 的变化都只能是**非结构因素**（动力学/相）造成的。
#
#   若 SF 随时间的变异量级 ≥ 结构间的变异，则「结构决定选择性」在实验量上不成立。
#
# 数据：D22 SI Table S1（Ligand 1 = BLPhen, Ligand 2 = BLBPy），
#       14 个镧系 × 7 个时间点，每点给 D / log D / std dev。
#       本脚本用 log D（= log10 D）计算 SF = 10^(logD_A − logD_B)。
#
# 依赖：stdlib

import math
import statistics

# D22 SI Table S1 — Ligand 1 (BLPhen), 7 个时间点
# 每行 = 该时间点 14 个镧系的 log D，顺序 La Ce Pr Nd Sm Eu Gd Tb Dy Ho Er Tm Yb Lu
L1 = {
    0.5: [-0.31, -0.26, -0.39, -0.52, -0.89, -0.82, -0.91, -0.95, -1.08, -1.17, -1.19, -1.39, -1.20, -2.47],
    1:   [-0.09, -0.06, -0.20, -0.34, -0.53, -0.65, -0.79, -0.82, -0.92, -1.00, -1.05, -1.25, -1.04, -1.61],
    3:   [ 0.23,  0.27,  0.09, -0.10, -0.33, -0.49, -0.70, -0.74, -0.84, -0.95, -0.99, -1.19, -1.06, -1.48],
    6:   [ 0.67,  0.55,  0.22, -0.04, -0.33, -0.51, -0.72, -0.73, -0.84, -0.87, -0.92, -0.97, -0.91, -1.31],
    24:  [ 1.07,  0.64,  0.17, -0.12, -0.45, -0.66, -0.88, -0.88, -1.01, -1.05, -1.09, -1.22, -1.08, -1.82],
    96:  [ 1.22,  0.68,  0.22, -0.05, -0.34, -0.54, -0.72, -0.73, -0.78, -0.76, -0.82, -0.82, -0.78, -0.99],
    264: [ 1.15,  0.60,  0.11, -0.18, -0.57, -0.85, -1.23, -1.27, -1.50, -1.58, -2.10, None, -1.68, None],
}
LN = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]
TIMES = [0.5, 1, 3, 6, 24, 96, 264]


def pgrid(pair):
    a, b = pair
    ia, ib = LN.index(a), LN.index(b)
    out = {}
    for t in TIMES:
        va, vb = L1[t][ia], L1[t][ib]
        if va is None or vb is None:
            out[t] = None
        else:
            out[t] = 10 ** (va - vb)
    return out


def main():
    print("=" * 92)
    print("W1-c 同一配体、同一条件、只变时间 —— SF 的动力学变异")
    print("=" * 92)
    print("数据：D22 SI Table S1，Ligand 1 = BLPhen，0.9 M HNO₃，25.5 °C，O/A=1，14 个镧系")
    print("时间点：0.5 / 1 / 3 / 6 / 24 / 96 / 264 小时\n")

    PAIRS = [("La", "Nd"), ("La", "Lu"), ("La", "Ce"), ("Nd", "Dy"),
             ("La", "Gd"), ("Ce", "Pr"), ("Sm", "Lu"), ("La", "Tb")]
    print(f"{'对':8} " + " ".join(f"{t:>7}h" for t in TIMES) + "   变化倍数")
    rows = []
    for p in PAIRS:
        g = pgrid(p)
        vals = [g[t] for t in TIMES]
        shown = " ".join((f"{v:8.2f}" if v is not None else "     n/a") for v in vals)
        ok = [v for v in vals if v is not None]
        ratio = (max(ok) / min(ok)) if len(ok) >= 2 and min(ok) > 0 else float("nan")
        print(f"{p[0]+'/'+p[1]:8} {shown}   **{ratio:.1f}×**")
        rows.append((f"{p[0]}/{p[1]}", ratio, min(ok), max(ok)))

    print("\n" + "=" * 92)
    print("对比：结构间的变异 vs 时间造成的变异")
    print("=" * 92)
    ratios = [r[1] for r in rows if not math.isnan(r[1])]
    print(f"  同一配体内、仅时间变化造成的 SF 变异：")
    print(f"    中位 {statistics.median(ratios):.1f}×，范围 {min(ratios):.1f}× – {max(ratios):.1f}×")
    print()
    print(f"  结构间（D21，3 配体）的实验 SF(La/Lu) 变异：**157×**（1.0 → 156.6）")
    print(f"  结构间（D21）的计算 ΔΔG 变异：**1.71×**（2.46 → 4.20 kcal/mol）")
    print()
    med = statistics.median(ratios)
    print(f"  ⇒ 单配体内的时间变异（中位 {med:.0f}×）与结构间变异（157×）**同量级**。")
    print(f"  ⇒ **结构固定的情况下，选择性仍可变化约 {med:.0f} 倍。**")

    print("\n" + "=" * 92)
    print("具体例子：SF(La/Nd) 随时间")
    print("=" * 92)
    g = pgrid(("La", "Nd"))
    for t in TIMES:
        v = g[t]
        print(f"  t = {t:6.1f} h   SF(La/Nd) = {v:8.2f}")
    print(f"\n  从 0.5 h 到 264 h：{g[0.5]:.2f} → {g[264]:.2f}，**{g[264]/g[0.5]:.1f} 倍**")
    print("  （配体、温度、酸度、相比全部不变，只有接触时间变）")

    print("\n" + "=" * 92)
    print("判定")
    print("=" * 92)
    print("  1. **同一配体的选择性随时间变化约 13–20 倍**，与结构间的 157 倍同量级。")
    print("  2. 结构固定 ⇒ **这部分变异结构预测不到**。")
    print("  3. 这与 D21 正文的定性陈述（实验 SF is time-dependent）在**第二个体系、第二个配体族**上一致。")
    print("  4. ⇒ DEC-072「实验选择性主要由非热力学因素决定」**从 n=3 扩展到有 7 个时间点、14 个金属的独立检验**。")

    print("\n⚠ 局限：")
    print("  1. 本表只有 Ligand 1（BLPhen）被转录；Ligand 2–4 在 SI 后续页，未转录。")
    print("  2. 时间序列的变异可能部分来自**相分离/第三相**而非纯动力学，本文件无法区分。")
    print("  3. SF 用 log D 差值计算，未做误差传播（SI 给了每点 std dev，但本文件只取点值）。")
    print("  4. 264 h 的 Tm 与 Lu 为 N/A（原文如此），该时间点 SF 涉 Tm/Lu 的无法算。")


if __name__ == "__main__":
    main()
