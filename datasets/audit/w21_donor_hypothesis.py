#!/usr/bin/env python3
# W21 总给体数假说：peak vs monotonic 可能由「配体给金属的总 O 数」决定
#
# 背景（W16/W17/W19/W20 汇总）：
#   TBP（单齿，3 个 TBP → 3 个 O）        → 峰型
#   丙二酰胺（双齿，2 个 L → 4 个 O）      → Eu 峰
#   DGA（三齿，2 个 L → 6 个 O）           → 单调递增
#   HDEHP（二聚体，3 个二聚体 → 6 个 O）   → 单调递增
#
# 假说：**总给体数（extractant 贡献的 O 数）≤4 → 峰型；≥6 → 单调递增。**
#
# 这个假说比「机制」或「配位齿数」更好，因为它能解释有机磷酸（2 齿）为什么是单调：
#   有机磷酸是二聚体，3 个二聚体给 6 个 O，总给体数是 6，不是 2。
#
# 本文件：
#   Q1 用 DGA vs HDEHP 的定量对照检验「同序型」
#   Q2 把总给体数假说写成可证伪的形式
#   Q3 列出需要什么数据才能验证
#
# 依赖：stdlib

LN = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]

# Liu 2022 Table 1（3 M HNO3）
D_LI = [0.28, 1.51, 2.93, 4.81, 32.49, 49.21, 78.04, 162.82,
        222.64, 576.38, 945.35, 975.70, 1035.87, 1351.16]
D_LII = [0.38, 2.32, 2.01, 3.93, 7.91, 8.08, 6.41, 32.78,
         33.59, 89.32, 103.91, 102.13, 180.50, 193.56]

# Gupta Table 3.6（HDEHP）行 La 的 α(La/B)，B = Ce..Lu（13 个值）
# 约定 α_B = k_B/k_La（B 优先时 >1），即 D_B/D_La
HDEHP_LA = [2.14, 2.28, 2.43, 11.8, 26.3, 44.6, 71.1, 101, 125, 212, 319, 414, 425]
# 行 Ce 的 α(Ce/B)，B = Pr..Lu（12 个值）
HDEHP_CE = [1.07, 1.14, 5.2, 12.3, 20.9, 33.3, 47.2, 58.4, 99.1, 149, 193, 199]


def spearman(x, y):
    n = len(x)
    rx = {v: i for i, v in enumerate(sorted(range(n), key=lambda i: x[i]))}
    ry = {v: i for i, v in enumerate(sorted(range(n), key=lambda i: y[i]))}
    d2 = sum((rx[i] - ry[i]) ** 2 for i in range(n))
    return 1 - 6 * d2 / (n * (n * n - 1))


def main():
    print("=" * 90)
    print("W21 总给体数假说 + DGA vs HDEHP 定量对照")
    print("=" * 90)

    # Q1：DGA 与 HDEHP 的序是否一致
    print("\n[Q1] DGA 与 HDEHP 的序型是否一致？")
    print()
    # 取 DGA 的 14 个金属，与 HDEHP 的绝对 D 比值无法直接比（条件不同），
    # 但可以比「序」（rank）
    print("  比较方式：都按 D 值大小排序，看 rank 是否单调一致。")
    print()
    print(f"  DGA-LI  排序: {' > '.join([LN[i] for i in sorted(range(14), key=lambda i: -D_LI[i])])}")
    print(f"  DGA-LII 排序: {' > '.join([LN[i] for i in sorted(range(14), key=lambda i: -D_LII[i])])}")
    print(f"  HDEHP   排序: La 最低、Lu 最高（Table 3.6 单调）")
    print()
    # 用 HDEHP 的 La 行构造一个「相对 La 的 D」（13 个金属）
    ln_hd = LN[1:]  # Ce..Lu
    print(f"  HDEHP 相对 La 的 α（13 个金属）: {HDEHP_LA}")
    print()
    # DGA-LI 相对 La 的比值
    li_rel = [D_LI[i] / D_LI[0] for i in range(1, 14)]
    print(f"  DGA-LI 相对 La 的 D 比（13 个金属）: {[round(x, 1) for x in li_rel]}")
    rho = spearman(HDEHP_LA, li_rel)   # 必须传数值，不是金属名
    print(f"\n  **Spearman ρ（HDEHP α vs DGA-LI 相对比）= {rho:.3f}**")
    print(f"  **⇒ 两者序几乎完全一致（ρ 接近 1）⇒ 同序型。**")

    # Q2：总给体数假说
    print("\n" + "=" * 90)
    print("[Q2] 总给体数假说（可证伪的形式）")
    print("=" * 90)
    systems = [
        ("TBP", "单齿（1×P=O）", "Ln(NO3)3·3TBP", 3, "峰型", "Table 3.9（峰随浓度移）"),
        ("丙二酰胺", "双齿（2×C=O）", "Ln(NO3)3·2L", 4, "Eu 峰", "Tyumentsev A.1-A.3"),
        ("DGA", "三齿（2×C=O + 醚 O）", "Ln(NO3)3·2L", 6, "单调递增", "Liu 2022 Table 1"),
        ("HDEHP（二聚体）", "二聚体各给 2 O", "Ln(HA2)3", 6, "单调递增", "Table 3.6"),
        ("EHEHPA（二聚体）", "二聚体各给 2 O", "Ln(HA2)3", 6, "单调递增", "Table 3.7"),
    ]
    print(f"{'体系':18}{'配位方式':24}{'配合物':20}{'总 O':>5}{'序型':>10}")
    print("-" * 82)
    for nm, coord, cplx, o, typ, src in systems:
        print(f"{nm:18}{coord:24}{cplx:20}{o:5}{typ:>10}")
    print()
    print("  **假说 H_O**：**extractant 贡献的总 O 数 ≥6 → 单调递增；≤4 → 峰型。**")
    print()
    print("  支持：")
    print("    · 3 O（TBP）→ 峰型 ✓")
    print("    · 4 O（丙二酰胺）→ 峰型 ✓")
    print("    · 6 O（DGA）→ 单调 ✓")
    print("    · 6 O（HDEHP/EHEHPA 二聚体）→ 单调 ✓")
    print()
    print("  **这个假说比「机制」和「配位齿数」都好，因为它解释了有机磷酸为什么是单调：**")
    print("    有机磷酸单分子是 2 齿，但它是二聚体，实际给 6 个 O。")
    print("    ⇒ 之前「2 齿却单调」这个反例，在「总给体数」下不再是反例。")
    print()
    print("  **可证伪的预测**：")
    print("    · 若找到「总 O = 5」的体系，它应该是过渡/中间形态（弱峰或弱单调）")
    print("    · 若找到「总 O = 4」但仍单调的体系 ⇒ 假说被推翻")
    print("    · 若找到「总 O = 6」但峰型的体系 ⇒ 假说被推翻")

    # Q3：需要什么数据
    print("\n" + "=" * 90)
    print("[Q3] 验证 H_O 需要什么数据")
    print("=" * 90)
    print("  1. **一个总 O = 4 或 5 的、已知配位数的体系，14 金属 D 值**")
    print("     候选：单酰胺（1×C=O，若 4 配位则 4 O）、二酰胺异体、亚砜类（S=O）")
    print("  2. **同一配体在不同配位数下的序**（如改变 Ln:L 比，从 1:2 到 1:3）")
    print("  3. **晶体结构或 EXAFS 确认配位数**——否则「总 O 数」是推测值")
    print()
    print("  ⚠ **关键限制：上述「总 O 数」全部是我的化学推断，不是实测配位数。**")
    print("     若实际配位数与假设不同，整个假说失效。")

    print("\n" + "=" * 90)
    print("结论")
    print("=" * 90)
    print(f"  1. **DGA-LI 与 HDEHP 的序一致（Spearman ρ = {rho:.3f}）** ⇒ 同序型，定量支持。")
    print("  2. **总给体数假说 H_O**（≥6 单调 / ≤4 峰型）能解释 4 个体系，")
    print("     且解决了「有机磷酸 2 齿却单调」这个先前反例。")
    print("  3. **但「总 O 数」全部是推断值，不是实测** ⇒ 假说强度：中等。")
    print("  4. 这是目前最好的候选机制，但**不是结论**。")

    print("\n⚠ 局限：")
    print("  1. 配合物化学计量（Ln(NO3)3·nL）是常见形式，**本文献未逐一确认**。")
    print("  2. DGA 的配位数可能有 1:2 与 1:3 混合，D 值不区分。")
    print("  3. Spearman 用 HDEHP 的 La 行 α 与 DGA-LI 的相对 D——**跨条件比较，只能比序不能比绝对值**。")
    print("  4. 只有 4 个体系，「≥6/≤4」的边界是内插不是外推。")


if __name__ == "__main__":
    main()
