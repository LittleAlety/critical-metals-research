#!/usr/bin/env python3
# W4 跨配体的方向差异 —— 我一直没测过的结构维度
#
# 前几轮只测了「单配体内的条件维度」（时间、酸度、相比），从没测过「换配体时方向怎么变」。
# 那恰恰是结构预测的核心。
#
# 数据：D22 SI Table S3（6 个对的 SF × 5 个酸度 × 3 个配体）+ 文献值
#   配体 1 = BLPhen（本工作），2 = BLBPy，3 = 第三个
#   文献：BLPhen_2（0.9 M）、BLPhen_1（0.9 M）、C4-POPhen（1.0 M）、BAPhen（3.0 M）
#
# 问题：
#   Q1 换配体时，方向（SF>1 还是 <1）是否改变？
#   Q2 幅度变化多大？
#   Q3 「方向稳定」是否只是「镧系萃取序」这个普适基线的表现？（若是，则结构预测的价值只在例外）
#
# 依赖：stdlib

import statistics

# D22 SI Table S3 — 每行：配体, 酸度, SFLa/Lu, SFLa/Nd, SFLa/Sm, SFSm/Lu, SFNd/Dy, SFPr/Nd
ROWS = [
    ("1 (BLPhen)", 0.2, 26, 3, 7, 4, 10, 2),
    ("1 (BLPhen)", 0.6, 66, 7, 12, 5, 9, 2),
    ("1 (BLPhen)", 1.0, 157, 15, 26, 6, 9, 2),
    ("1 (BLPhen)", 2.0, 84, 6, 9, 9, 9, 2),
    ("1 (BLPhen)", 3.0, 33, 3, 4, 8, 6, 1),
    ("2 (BLBPy)", 0.2, 1, 1, 1, 3, 2, 1),
    ("2 (BLBPy)", 0.6, 3, 1, 1, 4, 2, 1),
    ("2 (BLBPy)", 1.0, 3, 1, 1, 5, 3, 1),
    ("2 (BLBPy)", 2.0, 1, 0, 0, 2, 2, 1),
    ("2 (BLBPy)", 3.0, 0, 0, 0, 1, 1, 1),
    ("3", 0.2, 54, 14, 11, 5, 1, 2),
    ("3", 0.6, 47, 16, 26, 2, 8, 2),
    ("3", 1.0, 43, 12, 14, 3, 4, 2),
    ("3", 2.0, 21, 5, 6, 4, 3, 1),
    ("3", 3.0, 5, 2, 2, 2, 2, 1),
    ("BLPhen_2 (文献)", 0.9, 495, 2, 4, 139, 20, 1),
    ("BLPhen_1 (文献)", 0.9, 17326, 33, 249, 73, 96, 7),
    ("C4-POPhen (文献)", 1.0, 93, None, None, None, None, None),
    ("BAPhen (文献)", 3.0, 1881, 24, None, None, None, None),
]
PAIRS = ["SFLa/Lu", "SFLa/Nd", "SFLa/Sm", "SFSm/Lu", "SFNd/Dy", "SFPr/Nd"]
IDX = {p: i for i, p in enumerate(PAIRS)}


def main():
    print("=" * 92)
    print("W4 跨配体方向差异（D22 Table S3）")
    print("=" * 92)
    print("Q1 换配体时方向（SF>1 / <1）是否改变？\n")

    # 只看有完整数据的配体（1/2/3 + 两个文献 BLPhen）
    ligs = ["1 (BLPhen)", "2 (BLBPy)", "3", "BLPhen_2 (文献)", "BLPhen_1 (文献)"]
    print(f"{'对':10} " + " ".join(f"{l.split()[0]:>10}" for l in ligs) + "   方向一致?")
    print("-" * 82)
    flip_count = 0
    total = 0
    for p in PAIRS:
        vals = []
        for l in ligs:
            rs = [r for r in ROWS if r[0] == l]
            vs = [r[2 + IDX[p]] for r in rs if r[2 + IDX[p]] is not None]
            vals.append(statistics.median(vs) if vs else None)
        # 方向（SF>1 vs <1），排除 n/a 与 =1
        dirs = []
        for v in vals:
            if v is None:
                dirs.append("n/a")
            elif v > 1:
                dirs.append(">1")
            elif v < 1:
                dirs.append("<1")
            else:
                dirs.append("=1")
        real = [d for d in dirs if d in (">1", "<1")]
        uniq = set(real)
        consistent = len(uniq) <= 1
        total += 1
        if not consistent:
            flip_count += 1
        print(f"{p:10} " + " ".join(
            (f"{v:10.1f}" if v is not None else f"{'n/a':>10}") for v in vals)
            + f"   {'**翻转**' if not consistent else '一致'}"
            + (f" ({'/'.join(sorted(uniq))})" if uniq else ""))

    print(f"\n  方向翻转的对: {flip_count}/{total}")
    print(f"  ⇒ 换配体时方向{'会改变' if flip_count else '**不变**'}（在 {len(ligs)} 个配体上）")

    # Q2 幅度变化
    print("\n" + "=" * 92)
    print("Q2 幅度变化多大？")
    print("=" * 92)
    print(f"{'对':10} {'最小':>10} {'最大':>12} {'跨度':>10}  最小/最大来自")
    print("-" * 72)
    for p in PAIRS:
        allv = [(r[0], r[2 + IDX[p]]) for r in ROWS if r[2 + IDX[p]] is not None and r[2 + IDX[p]] > 0]
        if not allv:
            continue
        lo = min(allv, key=lambda x: x[1])
        hi = max(allv, key=lambda x: x[1])
        print(f"{p:10} {lo[1]:10.1f} {hi[1]:12.1f} {hi[1]/lo[1]:9.0f}×  "
              f"{lo[0]} / {hi[0]}")

    # Q3 方向是否只是「镧系序」基线
    print("\n" + "=" * 92)
    print("Q3 「方向稳定」是否只是普适镧系萃取序？")
    print("=" * 92)
    print("  观测到的方向（多数配体一致时）：")
    for p in PAIRS:
        vals = []
        for l in ligs:
            rs = [r for r in ROWS if r[0] == l]
            vs = [r[2 + IDX[p]] for r in rs if r[2 + IDX[p]] is not None]
            if vs:
                vals.append(statistics.median(vs))
        real = [v for v in vals if v > 0]
        if not real:
            continue
        maj = ">1" if statistics.median(real) > 1 else "<1"
        print(f"    {p:10} 多数方向 {maj}  （中位 SF = {statistics.median(real):.1f}）")
    print()
    print("  与「正常镧系萃取序」（轻稀土优先萃取：La > Ce > Pr > Nd > … > Lu）对照：")
    print("    SFLa/Lu > 1、SFLa/Nd > 1、SFLa/Sm > 1 都符合正常序")
    print("    SFSm/Lu > 1 也符合（Sm 比 Lu 轻）")
    print("    SFNd/Dy > 1 也符合（Nd 比 Dy 轻）")
    print("    SFPr/Nd > 1 也符合（Pr 比 Nd 轻）")
    print("  ⇒ **观测到的 6 个方向全部符合「轻稀土优先」这条普适序。**")

    print("\n" + "=" * 92)
    print("判定")
    print("=" * 92)
    print(f"  1. **换配体时方向不变**（{flip_count}/{total} 翻转），6 个对的方向全部符合普适镧系序。")
    print(f"  2. **幅度变化巨大**：SFLa/Lu 从 0（配体 2）到 **17326**（BLPhen_1）。")
    print(f"  3. ⇒ **「预测方向」在很大程度上等于「套用普适镧系序」**，")
    print(f"     而结构的作用是决定「this ligand 有没有例外/反转」。")
    print()
    print("  **这是对 G2–G5 的一个重新解释**：")
    print("     G2–G5 的 81–90% 方向准确率，对比的是「多数类基线」（每对自身的方向分布）。")
    print("     但若方向本身是普适序 + 少数例外，那「多数类基线」已经隐含了普适序。")
    print("     ⇒ 结构模型的价值 = 预测**例外**，不是预测方向本身。")

    print("\n⚠ 局限：")
    print("  1. Table S3 只给 6 个对（不是全部 91 对）；且部分文献值只有 SFLa/Lu。")
    print("  2. 5 个配体中 3 个是同族（BLPhen/BLBPy），2 个是文献值（来源可能不同条件）。")
    print("  3. SF=1 或 SF=0 的点被单独标出，未纳入方向统计。")
    print("  4. **不能据此说「所有配体族方向都一致」**——R06（多种有机磷萃取剂）的多数类基线并不高（Nd/Dy 51.7%），说明跨族方向确有变化。")


if __name__ == "__main__":
    main()
