#!/usr/bin/env python3
# W20 DGA 的 14 金属序型 —— 反驳「机制决定序型」
#
# 数据：Liu Yaoyang et al., RSC Adv. 2022, 12, 790-798, DOI: 10.1039/D1RA07020G
#   Table 1：两个 DGA 异构体对 14 个镧系的 D 值（3 M HNO3，带 SD）
#     LI  = Me2DODGA（对称：N,N'-二甲基-N,N'-二辛基二甘醇酰胺）
#     LII = 异构体（不对称：N,N-二甲基-N',N'-二辛基二甘醇酰胺）
#   条件：0.024 M 配体，3 mM Ln，40/60 n-辛醇/煤油，O:A=1:1，室温
#   Table 2：热力学（ΔH、ΔS、ΔG），带 SD
#
# 要回答：
#   Q1 两个 DGA 的序型是什么？（单调 / 峰型 / 其他）
#   Q2 与 Tyumentsev 的丙二酰胺（Eu 峰）比，同不同？
#   Q3 与 HDEHP（单调递增）比，同不同？
#   Q4 异构体（同分子式、不同连接）会不会改变序型？
#
# 这是本项目第一次拿到「酰胺类 × 14 金属」数据。
#
# 依赖：stdlib

LN = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]

# Table 1：D 值（3 M HNO3）
D_LI = [0.28, 1.51, 2.93, 4.81, 32.49, 49.21, 78.04, 162.82,
        222.64, 576.38, 945.35, 975.70, 1035.87, 1351.16]
SD_LI = [0.01, 0.01, 0.02, 0.03, 0.03, 0.09, 0.23, 1.13,
         1.27, 3.33, 3.89, 9.23, 10.88, 10.27]
D_LII = [0.38, 2.32, 2.01, 3.93, 7.91, 8.08, 6.41, 32.78,
         33.59, 89.32, 103.91, 102.13, 180.50, 193.56]
SD_LII = [0.01, 0.02, 0.03, 0.03, 0.09, 0.23, 0.13, 1.28,
          1.34, 1.89, 1.23, 2.02, 1.80, 2.24]

# Table 2：ΔG（kJ/mol）
dG_LI = [-10.28, -10.58, -12.90, -17.31, -28.45, -30.09, -29.13, -33.21,
         -34.00, -35.34, -36.26, -37.04, -36.62, -37.18]
dG_LII = [-13.77, -12.91, -10.04, -15.46, -19.25, -15.73, -20.32, -16.69,
          -16.89, -22.74, -21.35, -23.14, -23.60, -24.09]


def rank(v):
    """返回按值降序的金属名列表"""
    return [LN[i] for i in sorted(range(len(LN)), key=lambda i: -v[i])]


def adj_signs(v):
    return "".join("+" if v[i + 1] > v[i] else "-" for i in range(len(v) - 1))


def flips(v):
    s = adj_signs(v)
    return sum(1 for i in range(1, len(s)) if s[i] != s[i - 1])


def main():
    print("=" * 92)
    print("W20 DGA 的 14 金属序型")
    print("=" * 92)
    print("数据：Liu et al., RSC Adv. 2022, 12, 790-798（DOI 10.1039/D1RA07020G）")
    print("条件：0.024 M 配体，3 mM Ln，40/60 n-辛醇/煤油，O:A=1:1，3 M HNO3，室温\n")

    print("=== Q1 两个 DGA 的 D 值与排序 ===")
    print(f"{'Ln':>4}{'D(LI)':>10}{'±SD':>7}{'D(LII)':>10}{'±SD':>7}")
    print("-" * 40)
    for i, l in enumerate(LN):
        print(f"{l:>4}{D_LI[i]:10.2f}{SD_LI[i]:7.2f}{D_LII[i]:10.2f}{SD_LII[i]:7.2f}")

    print(f"\n  LI  排序: {' > '.join(rank(D_LI))}")
    print(f"  LII 排序: {' > '.join(rank(D_LII))}")
    print(f"\n  LI  相邻对符号: {adj_signs(D_LI)}   翻转次数={flips(D_LI)}")
    print(f"  LII 相邻对符号: {adj_signs(D_LII)}   翻转次数={flips(D_LII)}")

    # 判型
    print("\n" + "=" * 92)
    print("序型判定")
    print("=" * 92)
    for nm, v, sd in [("LI", D_LI, SD_LI), ("LII", D_LII, SD_LII)]:
        f = flips(v)
        if f == 0 and v[-1] > v[0]:
            t = "**单调递增（重稀土优先）**"
        elif f == 0 and v[-1] < v[0]:
            t = "**单调递减（轻稀土优先）**"
        elif f <= 6:
            t = f"**近似单调递增 + {f//2} 处反转（{f} 次符号变化）**"
        else:
            t = f"**非单调（{f} 处翻转）**"
        print(f"  {nm:4}: {t}")
        # 列出所有反转
        rev = []
        for i in range(len(v) - 1):
            if v[i + 1] <= v[i]:
                rev.append(f"{LN[i]}→{LN[i+1]} ({v[i]:.2f}→{v[i+1]:.2f})")
        if rev:
            print(f"        反转处: {'; '.join(rev)}")

    print("\n" + "=" * 92)
    print("Q2/Q3 与已知序型的对照")
    print("=" * 92)
    print("| 体系 | 序型 | 依据 |")
    print("|---|---|---|")
    print("| HDEHP（有机磷酸） | 单调递增 | Table 3.6 完整 14×14 |")
    print("| EHEHPA（有机磷酸） | 单调递增 | Table 3.7 完整 14×14 |")
    print("| **LI = Me2DODGA** | **单调递增（0 翻转）** | **本轮 Table 1** |")
    print("| **LII = 异构体** | **近似单调递增（3 处小反转）** | **本轮 Table 1** |")
    print("| 丙二酰胺（Tyumentsev） | **Eu 峰（非单调）** | Table A.1–A.3 |")
    print("| TBP（溶剂化） | **峰型（峰随浓度移）** | Table 3.9 |")
    print("| Aliquat 硝酸盐（阴离子交换） | 单调递减 | Table 3.10 |")
    print()
    print("  **⇒ 关键反驳：DGA 与 TBP 都是「溶剂化」，但序型不同。**")
    print("  **⇒ 所以「机制决定序型」不成立。**")
    print()
    print("  可能的替代解释（待检验）：")
    print("    · TBP 单齿（只有 P=O）→ 峰型")
    print("    · 丙二酰胺双齿（2×C=O）→ Eu 峰")
    print("    · DGA 三齿（2×C=O + 1 醚 O）→ 单调递增")
    print("    · 有机磷酸（二聚体，给 2 个 O）→ 单调递增")
    print("  ⇒ **假说：配位齿数/给体数决定序型，而不是「机制」**")
    print("     ⚠ 这只是从 5 个数据点归纳的，未验证。")

    print("\n" + "=" * 92)
    print("Q4 异构体是否改变序型？")
    print("=" * 92)
    print("  同分子式、不同连接（对称 vs 不对称二甘醇酰胺）：")
    print()
    print(f"{'Ln':>4}{'D(LI)':>10}{'D(LII)':>10}{'比值 LI/LII':>12}")
    print("-" * 36)
    for i, l in enumerate(LN):
        print(f"{l:>4}{D_LI[i]:10.2f}{D_LII[i]:10.2f}{D_LI[i]/D_LII[i]:12.2f}")
    print()
    print("  LI 的相邻对符号（0 翻转）：", adj_signs(D_LI))
    print("  LII 的相邻对符号（3 处反转）：", adj_signs(D_LII))
    print()
    print("  **⇒ 同一分子式的两个异构体，序型的「规整度」不同：**")
    print("     · 对称 LI → 完全不同翻转")
    print("     · 不对称 LII → 3 处反转（Pr<Ce、Gd<Eu、Tm<Er）")
    print("  **⇒ 这是一个真实的「结构 → 序」效应**：连接方式改变序的规整性。")
    print("  **⇒ 注意：改变的不是「大方向」（都递增），而是「局部规整度」。**")

    print("\n" + "=" * 92)
    print("热力学对照（Table 2，ΔG）")
    print("=" * 92)
    print(f"{'Ln':>4}{'ΔG(LI)':>10}{'ΔG(LII)':>11}")
    print("-" * 28)
    for i, l in enumerate(LN):
        print(f"{l:>4}{dG_LI[i]:10.2f}{dG_LII[i]:11.2f}")
    # 关键：dG 越负 = 越易萃取，必须先取负再比大小
    nG_LI = [-x for x in dG_LI]
    nG_LII = [-x for x in dG_LII]
    print()
    print("  注意：dG 越负 = 越易萃取，下面用 -dG 比较。")
    print("  -dG(LI)  符号串:", adj_signs(nG_LI), " 翻转=", flips(nG_LI))
    print("  -dG(LII) 符号串:", adj_signs(nG_LII), " 翻转=", flips(nG_LII))
    print("  对照：D(LI) 翻转=", flips(D_LI), "；D(LII) 翻转=", flips(D_LII))
    rev_g = [LN[k] + "->" + LN[k+1] for k in range(len(nG_LI)-1) if nG_LI[k+1] <= nG_LI[k]]
    print("  -dG(LI) 的反转处:", "; ".join(rev_g) if rev_g else "无")
    print()
    print("  => 两者大方向一致（都递增），但局部不严格相同：")
    print("     D(LI) 无反转，-dG(LI) 有", flips(nG_LI)//2, "处反转。")
    print("     => 局部反转可能来自活度/相分配，不只来自 dG。")
    print("\n" + "=" * 92)
    print("判定")
    print("=" * 92)
    print("  1. **两个 DGA 都是「单调递增」序型**，与有机磷酸同向、与丙二酰胺（Eu 峰）不同。")
    print("  2. **⇒ 「机制决定序型」被反驳**：DGA 与 TBP 同为溶剂化，序型不同。")
    print("  3. **⇒ 「酰胺类 = Eu 峰」也被反驳**：丙二酰胺是 Eu 峰，DGA 单调递增。")
    print("  4. **异构体改变局部规整度（0 反转 vs 3 反转）**，但不改大方向。")
    print("  5. **配位齿数假说**（单/双齿→峰型，三齿/二聚→单调）**是待检验的推测**，未验证。")

    print("\n⚠ 局限：")
    print("  1. **只有 1 篇论文、2 个配体**，不能代表全部 DGA。")
    print("  2. 只有 **一个条件**（3 M HNO3），未测浓度/酸度依赖。")
    print("  3. LI 的 ΔG 来自该文引用的 ref 16（同组、同条件），**不是同一篇**。")
    print("  4. 无 Ce/Pr 的 ΔH/ΔS（表 2 有，但本脚本只用 ΔG）。")
    print("  5. 「配位齿数假说」是从 5 个体系归纳的，**样本太小，不能当结论**。")


if __name__ == "__main__":
    main()
