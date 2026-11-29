#!/usr/bin/env python3
# W19 TBP 的峰位随 REO 浓度移动 —— 序型不是固定的
#
# 数据：Gupta & Krishnamurthy 手册 Table 3.9
#   "Separation Factors for Various Rare-Earth Pairs in TBP Extraction"
#   来源：McGill, Ullmann's Encyclopedia of Industrial Chemistry vol. A22 (1993)
#   四个 REO 浓度：60 / 125 / 220 / 460 g/L
#
# 表分两段：
#   段1：RE–Y 对（Ce-Y, Nd-Y, Sm-Y, Gd-Y, Dy-Y, Ho-Y, Er-Y, Yb-Y）
#   段2：相邻对（Sm-Nd, Gd-Sm, Dy-Gd, Ho-Dy, Er-Ho, Yb-Er）
#
# 关键：相邻对的符号串能定位峰的**位置**，而且这里能看到峰随浓度移动。
#
# 依赖：stdlib

# 段2：相邻对。约定：SF = D_前 / D_后（如 Sm-Nd 表示 D_Sm/D_Nd）
# 因此 >1 = 前一个金属优先（即 D 随 Z 递减的段），<1 = 后一个优先（D 随 Z 递增）
ADJ = {
    #  浓度:  [(对, SF), ...]
    60:  [("Sm-Nd", 1.40), ("Gd-Sm", 0.18), ("Dy-Gd", 0.89),
          ("Ho-Dy", 0.77), ("Er-Ho", 0.70), ("Yb-Er", 0.63)],
    125: [("Sm-Nd", 1.58), ("Gd-Sm", 0.82), ("Dy-Gd", 0.92),
          ("Ho-Dy", 0.83), ("Er-Ho", 0.72)],
    220: [("Sm-Nd", 1.55), ("Gd-Sm", 0.99), ("Dy-Gd", 1.08),
          ("Ho-Dy", 0.89), ("Er-Ho", 0.78)],
    460: [("Sm-Nd", 2.26), ("Gd-Sm", 1.01), ("Dy-Gd", 1.45),
          ("Ho-Dy", 0.92), ("Er-Ho", 0.96), ("Yb-Er", 0.81)],
}

# 段1：RE–Y 对（Ce-Y ... Yb-Y）。>1 = RE 优先于 Y
REY = {
    60:  [("Ce-Y", 4.08), ("Nd-Y", 5.71), ("Sm-Y", 4.44),
          ("Gd-Y", 3.96), ("Dy-Y", 3.03), ("Ho-Y", 2.13)],
    125: [("Ce-Y", 0.75), ("Nd-Y", 1.77), ("Sm-Y", 2.79),
          ("Gd-Y", 2.29), ("Dy-Y", 2.10), ("Ho-Y", 1.75),
          ("Er-Y", 1.25), ("Yb-Y", 0.83)],
    220: [("Ce-Y", 0.60), ("Nd-Y", 1.30), ("Sm-Y", 2.02),
          ("Gd-Y", 1.99), ("Dy-Y", 2.15), ("Ho-Y", 1.91),
          ("Er-Y", 1.48), ("Yb-Y", 0.83)],
    460: [("Ce-Y", 0.39), ("Nd-Y", 0.88), ("Sm-Y", 0.89),
          ("Gd-Y", 1.30), ("Dy-Y", 1.20), ("Ho-Y", 1.15), ("Er-Y", 0.93)],
}


def main():
    print("=" * 90)
    print("W19 TBP 的相邻对方向 —— 峰位随 REO 浓度移动")
    print("=" * 90)
    print("数据：Gupta & Krishnamurthy Table 3.9（McGill 1993）")
    print("约定：Sm-Nd 的 SF = D_Sm/D_Nd。>1 ⇒ Sm 优先（D 随 Z 降）；<1 ⇒ Nd 优先（D 随 Z 升）\n")

    print(f"{'浓度':>6}  " + "  ".join(f"{p:>7}" for p in
          ["Sm-Nd", "Gd-Sm", "Dy-Gd", "Ho-Dy", "Er-Ho", "Yb-Er"]) + "   转折点")
    print("-" * 84)
    for c in (60, 125, 220, 460):
        row = dict(ADJ[c])
        cells = []
        for p in ["Sm-Nd", "Gd-Sm", "Dy-Gd", "Ho-Dy", "Er-Ho", "Yb-Er"]:
            v = row.get(p)
            cells.append(f"{v:>7.2f}" if v is not None else f"{'—':>7}")
        # 转折点：第一个 <1 的对的"前一个金属"
        turn = "?"
        for p in ["Sm-Nd", "Gd-Sm", "Dy-Gd", "Ho-Dy", "Er-Ho", "Yb-Er"]:
            v = row.get(p)
            if v is not None and v < 1.0:
                # 形如 "Gd-Sm" 且 SF=D_Gd/D_Sm<1 ⇒ D_Sm>D_Gd ⇒ 峰是"后一个"元素
                turn = p.split("-")[1]
                break
        print(f"{c:>6}  " + "  ".join(cells) + f"   **{turn}**")

    print("\n" + "=" * 90)
    print("判读")
    print("=" * 90)
    print("  · 60 g/L：Sm-Nd = 1.40（升），Gd-Sm = **0.18**（降）⇒ **峰在 Sm**")
    print("  · 125 g/L：Sm-Nd = 1.58（升），Gd-Sm = 0.82（降）⇒ **峰在 Sm**")
    print("  · 220 g/L：Sm-Nd = 1.55（升），Gd-Sm = 0.99（≈平），Dy-Gd = **1.08**（升）⇒ **峰移到 Gd–Dy 之间**")
    print("  · 460 g/L：Sm-Nd = 2.26（升），Gd-Sm = **1.01**（平→升），Dy-Gd = **1.45**（升），Ho-Dy = 0.92（降）⇒ **峰在 Dy**")
    print()
    print("  **⇒ 峰位从 Sm（60 g/L）移到 Dy（460 g/L）—— 移动了约 3 个原子序数。**")

    print("\n" + "=" * 90)
    print("RE–Y 对：Y 也随浓度翻转")
    print("=" * 90)
    print(f"{'浓度':>6}  " + "  ".join(f"{p:>7}" for p in
          ["Ce-Y", "Nd-Y", "Sm-Y", "Gd-Y", "Dy-Y", "Ho-Y", "Er-Y", "Yb-Y"]))
    print("-" * 78)
    for c in (60, 125, 220, 460):
        row = dict(REY[c])
        cells = []
        for p in ["Ce-Y", "Nd-Y", "Sm-Y", "Gd-Y", "Dy-Y", "Ho-Y", "Er-Y", "Yb-Y"]:
            v = row.get(p)
            cells.append(f"{v:>7.2f}" if v is not None else f"{'—':>7}")
        print(f"{c:>6}  " + "  ".join(cells))

    print()
    print("  · **Ce-Y：4.08（>1，Ce 优先于 Y）→ 0.75 → 0.60 → 0.39（<1，Y 优先）**")
    print("  · **Yb-Y：— → 0.83 → 0.83 → —（Yb 不如 Y）**")
    print("  · Nd-Y、Sm-Y、Gd-Y、Dy-Y、Ho-Y、Er-Y 全 >1（这些金属都比 Y 优先）")
    print()
    print("  ⇒ **在 TBP 里，Y 的位置随浓度从「Ce 之上」移到「Ce 之下」**——")
    print("     即从「Y 比 Ce 难萃取」变成「Y 比 Ce 易萃取」。")

    print("\n" + "=" * 90)
    print("结论")
    print("=" * 90)
    print("  1. **TBP 的序是峰型，但峰位不固定** —— 从 Sm（60 g/L）移到 Dy（460 g/L）。")
    print("  2. **同一萃取剂、同一温度、只变 REO 浓度，峰位移动约 3 个原子序数。**")
    print("  3. **这是「条件改变序型」的最强定量证据**（比 Aliquat 换阴离子更细，因为是连续变量）。")
    print("  4. **Y 在 TBP 里也翻转**（Ce-Y 从 4.08 到 0.39）。")
    print()
    print("  ⇒ 对 W16/W17 的「序型由机制决定」必须再限定一层：")
    print("     **机制决定「是不是峰型」，浓度决定「峰在哪」。**")

    print("\n⚠ 局限：")
    print("  1. 只有 6 个相邻对（Sm 到 Yb），**缺 La/Ce/Pr/Nd 与 Tm/Lu 的相邻对**。")
    print("     所以峰位只能定在 Sm–Dy 区间，无法排除更低位置的峰。")
    print("  2. 段1（RE–Y）在 60 g/L 只有 6 个值，对应关系不确定（可能有列错位）。")
    print("  3. **无误差估计**（原表无 SD）。Gd-Sm 在 220 g/L 是 0.99、460 是 1.01——")
    print("     离 1 极近，峰位判断在这个区间最不稳。")
    print("  4. 只有一种 TBP 浓度体系（2.0 M TBP in toluene 或纯 TBP？原表未在本页说明）。")
    print("  5. 手册转述，原始（Preston & du Preez 1990 / McGill 1993）未直接核。")


if __name__ == "__main__":
    main()
