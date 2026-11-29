#!/usr/bin/env python3
# W3 方向稳定性 vs 效应量：能否给出一个可用的「拒答阈值」？
#
# 动机：
#   W2/W2c 发现方向在时间/酸度上基本稳定，少数翻转集中在「近简并对」。
#   若「方向是否稳定」可以由效应量（|ΔlogD|）预测，那就能给出一个
#   **可操作的拒答规则**：当 |ΔlogD| < 某阈值时拒绝预测方向。
#
#   这正是「能否达到可用精度」这个目标的核心：可用精度不是全局的 81–90%，
#   而是「在可判定的子集上高精度 + 在其余子集上明确拒答」。
#
# 数据：D22 SI Table S2（Ligand 1 = BLPhen，6 个酸度 × 14 镧系）
# 方法：对每个金属对，计算
#   eff  = 6 个酸度下 |Δlog10D| 的中位数（效应量）
#   flip = 6 个酸度下方向是否改变（稳定性）
#   然后看 flip 与 eff 的关系，并找分离阈值。
#
# 依赖：stdlib

import math
import statistics
from itertools import combinations

LN = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]
ACIDS = [0.225, 0.6, 1.0, 2.0, 3.0, 5.0]
D = {
    0.225: [2.16, 1.85, 1.24, 0.67, 0.31, 0.20, 0.10, 0.07, 0.07, 0.06, 0.10, 0.07, 0.06, 0.08],
    0.6:   [4.81, 2.59, 1.45, 0.73, 0.40, 0.25, 0.13, 0.09, 0.08, 0.06, 0.09, 0.06, 0.06, 0.07],
    1.0:   [11.19, 2.63, 1.37, 0.72, 0.43, 0.26, 0.14, 0.10, 0.08, 0.07, 0.09, 0.06, 0.06, 0.07],
    2.0:   [5.73, 2.26, 1.36, 0.90, 0.60, 0.34, 0.16, 0.13, 0.10, 0.08, 0.08, 0.06, 0.06, 0.07],
    3.0:   [3.03, 1.82, 1.29, 0.95, 0.73, 0.42, 0.22, 0.18, 0.15, 0.11, 0.11, 0.09, 0.09, 0.09],
    5.0:   [2.37, 1.69, 1.24, 0.88, 0.68, 0.41, 0.23, 0.19, 0.13, 0.12, 0.12, 0.08, 0.10, 0.10],
}
THRESH = 0.02


def main():
    print("=" * 88)
    print("W3 方向稳定性 vs 效应量：找可用的拒答阈值")
    print("=" * 88)
    print("数据：D22 Table S2，BLPhen，6 个酸度 × 14 镧系")
    print("eff = 6 个酸度下 |Δlog10D| 的中位数；flip = 方向是否在酸度间改变\n")

    rows = []
    for a, b in combinations(LN, 2):
        ia, ib = LN.index(a), LN.index(b)
        vals = []
        signs = []
        for ac in ACIDS:
            da, db = D[ac][ia], D[ac][ib]
            if da <= 0 or db <= 0:
                continue
            d = math.log10(da / db)
            vals.append(abs(d))
            if abs(d) > THRESH:
                signs.append("+" if d > 0 else "-")
        if len(vals) < 3:
            continue
        eff = statistics.median(vals)
        flip = len(set(signs)) > 1 if signs else False
        rows.append((f"{a}/{b}", eff, flip))

    # 按效应量排序，看翻转集中在哪
    rows.sort(key=lambda r: r[1])
    print(f"{'对':9} {'效应量(中位)':>10} {'翻转?':>6}")
    print("-" * 34)
    for nm, eff, flip in rows:
        print(f"{nm:9} {eff:10.3f} {'**是**' if flip else '否':>6}")

    # 分组统计
    print("\n" + "=" * 88)
    print("按效应量分层")
    print("=" * 88)
    flips = [r for r in rows if r[2]]
    stables = [r for r in rows if not r[2]]
    print(f"  翻转的对: {len(flips)}，效应量中位 {statistics.median([r[1] for r in flips]):.3f}"
          f"（范围 {min(r[1] for r in flips):.3f}–{max(r[1] for r in flips):.3f}）")
    print(f"  稳定的对: {len(stables)}，效应量中位 {statistics.median([r[1] for r in stables]):.3f}"
          f"（范围 {min(r[1] for r in stables):.3f}–{max(r[1] for r in stables):.3f}）")

    # 找最优阈值：分离翻转与稳定
    best = None
    effs = sorted({r[1] for r in rows})
    for t in effs:
        # 规则：eff < t ⇒ 拒答；eff >= t ⇒ 预测
        pred = [r for r in rows if r[1] >= t]
        if not pred:
            continue
        ok = sum(1 for r in pred if not r[2])
        acc = ok / len(pred)
        cover = len(pred) / len(rows)
        # 目标：准确率 >= 95% 且覆盖率最大
        if acc >= 0.95:
            if best is None or cover > best[2]:
                best = (t, acc, cover, len(pred))
    print("\n" + "=" * 88)
    print("阈值搜索（目标：可预测子集准确率 ≥95%）")
    print("=" * 88)
    if best:
        t, acc, cover, n = best
        print(f"  **最佳阈值：eff ≥ {t:.3f}**")
        print(f"    可预测子集: {n}/{len(rows)} = {cover:.0%}")
        print(f"    该子集方向稳定率: {acc:.1%}")
        print(f"    拒答子集: {len(rows)-n} 对（eff < {t:.3f}）")
    else:
        print("  找不到使准确率 ≥95% 的阈值 ⇒ 效应量不能单独作拒答规则")

    # 对照：不加阈值时的整体稳定率
    print(f"\n  不加阈值（全部预测）: {len(stables)}/{len(rows)} = {len(stables)/len(rows):.0%} 稳定")

    print("\n" + "=" * 88)
    print("判定")
    print("=" * 88)
    if best:
        t, acc, cover, n = best
        print(f"  ⇒ **可以用效应量做拒答规则**：")
        print(f"     |Δlog10D| ≥ {t:.2f} 时预测方向（覆盖 {cover:.0%}，准确 {acc:.0%}）")
        print(f"     |Δlog10D| < {t:.2f} 时拒答（{len(rows)-n} 对）")
        print()
        print(f"  ⇒ 这把「可用精度」从全局 93% 变成「**{acc:.0%} @ {cover:.0%} 覆盖**」。")
    else:
        print("  ⇒ 效应量不足以划分可靠子集，方向稳定性需别的判据。")

    print("\n⚠ 局限：")
    print("  1. 只有 Ligand 1 一个配体、1 个体系 ⇒ 阈值不可外推。")
    print("  2. Table S2 无每点 SD ⇒ 用阈值口径，不是 2σ。")
    print("  3. 阈值是从这 90 个对的同一批数据里搜出来的 ⇒ **过拟合风险**，")
    print("     未做留一验证。这是本文件最大的方法学弱点。")
    print("  4. 效应量与「是否为简并对」高度相关（简并对天然 eff 小），")
    print("     所以这条规则可能只是「拒答所有相邻/简并对」的另一种说法。")


if __name__ == "__main__":
    main()
