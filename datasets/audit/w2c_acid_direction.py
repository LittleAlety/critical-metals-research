#!/usr/bin/env python3
# W2c 同一配体内，**酸度**是否翻转方向？（D22 Table S2）
#
# 这是 G4 的「跨酸 高→中 6/6 失败」在独立体系上的直接检验，且数据更干净：
#   - 严格同条件：同一配体、同一温度（25.0 °C）、同一相比（O/A=1）、同一接触时间（12 h）
#   - 14 个镧系在**每个酸度**下都有实测 D
#   - 6 个酸度：0.225 / 0.6 / 1.0 / 2.0 / 3.0 / 5.0 M HNO₃
#
# 对比 W2（时间维度，0/66 翻转）：若酸度能翻转方向，则
#   **方向对酸度敏感、对时间不敏感** ⇒ 预测器只需酸度（+HBD/xTOPO），不需时间。
#
# 数据：D22 SI Table S2（Ligand 1 = BLPhen，6 个酸度 × 14 镧系，D 值）
# 判定：对每个金属对，看 6 个酸度下方向符号是否一致。
#
# 依赖：stdlib

import math
from itertools import combinations

LN = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]
ACIDS = [0.225, 0.6, 1.0, 2.0, 3.0, 5.0]

# D22 SI Table S2 — Ligand 1 (BLPhen)，每行 = 该酸度下 14 个镧系的 D
D_L1 = {
    0.225: [2.16, 1.85, 1.24, 0.67, 0.31, 0.20, 0.10, 0.07, 0.07, 0.06, 0.10, 0.07, 0.06, 0.08],
    0.6:   [4.81, 2.59, 1.45, 0.73, 0.40, 0.25, 0.13, 0.09, 0.08, 0.06, 0.09, 0.06, 0.06, 0.07],
    1.0:   [11.19, 2.63, 1.37, 0.72, 0.43, 0.26, 0.14, 0.10, 0.08, 0.07, 0.09, 0.06, 0.06, 0.07],
    2.0:   [5.73, 2.26, 1.36, 0.90, 0.60, 0.34, 0.16, 0.13, 0.10, 0.08, 0.08, 0.06, 0.06, 0.07],
    3.0:   [3.03, 1.82, 1.29, 0.95, 0.73, 0.42, 0.22, 0.18, 0.15, 0.11, 0.11, 0.09, 0.09, 0.09],
    5.0:   [2.37, 1.69, 1.24, 0.88, 0.68, 0.41, 0.23, 0.19, 0.13, 0.12, 0.12, 0.08, 0.10, 0.10],
}

# 方向阈值：|log10(Da/Db)| > 0.02（与 G2–G5 一致）
THRESH = 0.02
# D 的相对不确定度（Table S2 未给每点 SD；用 Table S1 的典型相对 SD ~10% 作为参考）
REL_SD = 0.10


def main():
    print("=" * 92)
    print("W2c 同一配体内，酸度是否翻转方向？（D22 Table S2，Ligand 1）")
    print("=" * 92)
    print("严格同条件：BLPhen、25.0 °C、O/A=1、12 h；只变 HNO₃ 0.225→5.0 M")
    print(f"方向判定：|Δlog10D| > {THRESH}\n")

    flip = stable = insufficient = 0
    flips = []
    for a, b in combinations(LN, 2):
        ia, ib = LN.index(a), LN.index(b)
        signs = []
        for ac in ACIDS:
            da, db = D_L1[ac][ia], D_L1[ac][ib]
            if da <= 0 or db <= 0:
                continue
            d = math.log10(da / db)
            if abs(d) <= THRESH:
                continue
            signs.append((ac, "+" if d > 0 else "-", d))
        if len(signs) < 3:
            insufficient += 1
            continue
        uniq = {s[1] for s in signs}
        if len(uniq) == 1:
            stable += 1
        else:
            flip += 1
            flips.append((f"{a}/{b}", signs))

    n_eval = flip + stable
    print(f"{'对':9} {'酸度序列（0.225→5.0 M）':44} 判定")
    print("-" * 78)
    for nm, sig in flips:
        seq = " ".join(f"{s[0]:g}{s[1]}" for s in sig)
        print(f"{nm:9} {seq:44} **翻转**")

    print("\n" + "=" * 92)
    print("汇总")
    print("=" * 92)
    print(f"  可评估对: {n_eval} / 91")
    print(f"  **方向翻转**: {flip}" + (f" ({flip/n_eval:.1%})" if n_eval else ""))
    print(f"  方向稳定:   {stable}" + (f" ({stable/n_eval:.1%})" if n_eval else ""))
    print(f"  可判定点不足: {insufficient}")

    print("\n" + "=" * 92)
    print("与 W2（时间维度）的对照 —— 这是本轮最关键的一张表")
    print("=" * 92)
    print(f"{'条件维度':14} {'翻转率':>10} {'数据':>28}")
    print("-" * 60)
    print(f"{'时间（0.5→264 h）':14} {'0/66 = 0%':>10} {'D22 Table S1（2σ）':>28}")
    print(f"{'酸度（0.225→5.0 M）':14} {(f'{flip}/{n_eval} = {flip/n_eval:.0%}' if n_eval else 'n/a'):>10} {'D22 Table S2（本文件）':>28}")
    print()
    if n_eval:
        if flip / n_eval > 0.3:
            print("  ⇒ **酸度显著翻转方向，时间不翻转** ⇒ 方向对酸度敏感、对时间不敏感。")
            print("     预测器只需酸度（+HBD/xTOPO），**不需要时间**。")
        elif flip / n_eval < 0.1:
            print("  ⇒ 酸度也基本不翻转方向 ⇒ 在本体系内方向极稳定。")
            print("     这与 G4 的「跨酸 6/6 失败」**表面矛盾**，需查明差异。")
        else:
            print("  ⇒ 酸度部分翻转方向 ⇒ 方向对酸度中等敏感。")

    print("\n⚠ 局限：")
    print("  1. **只有 Ligand 1 一个配体**；Ligand 2–4 在 SI 后续页未转录。")
    print("  2. Table S2 **未给每点 SD** ⇒ 无法做 2σ 检验；用 |Δlog10D|>0.02 阈值口径。")
    print("  3. D 值在低酸度端量级差大（La 2.16→11.19），高酸端压低（0.06–0.23），")
    print("     小 D 值的相对误差可能很大（Table S1 显示低 D 时相对 SD 可达 30%+）。")
    print("  4. 酸度只有 6 个点，且 1.0 M 是峰值（La 11.19），非单调。")
    print("  5. 与 G4 的 R06 体系不同（低共熔/有机磷 vs 菲罗啉二酰胺）⇒ **不可直接对照数值**。")


if __name__ == "__main__":
    main()
