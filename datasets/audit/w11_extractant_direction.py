#!/usr/bin/env python3
# W11 用 Gupta & Krishnamurthy 手册的完整 14×14 矩阵测「换萃取剂方向是否翻转」
#
# 为什么这批数据重要：
#   R06 里 93 个配体、45 篇文献，但每个「配体×条件」组合几乎只有单一金属对（74% 只有 1 个条件键）。
#   所以之前无法干净地测「同一条件下、只换配体、方向怎么变」。
#
#   Table 3.6（HDEHP）与 3.7（EHEHPA）给出**同一条件（0.1 M HCl, 0.2 M 萃取剂/煤油）
#   下 14 个镧系的完整分离因子矩阵**——91 个对全部可算。
#
#   ⇒ 这是本项目第一次能做「单条件、双萃取剂、全 91 对」的方向对照。
#
# 数据来源：
#   Table 3.6 / 3.7：Bautista 1995, Handbook Phys. Chem. Rare Earths vol.21
#   Table 3.10：Preston 1996, Hydrometallurgy 42
#   均经 Gupta & Krishnamurthy, Extractive Metallurgy of Rare Earths (CRC Press) 转载
#
# 依赖：stdlib

import csv
import os
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
# 数据在项目外的用户目录
DATA = r"F:\偷偷做点东西\稀土萃取数据集（by lunwen）"

LN = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]


def parse_triangular(path):
    """解析上三角矩阵：row A，columns 从 i+1 开始。返回 {(A,B): alpha}"""
    out = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if not line.startswith("A="):
                continue
            parts = [x.strip() for x in line.split(",")]
            a = parts[0][2:]
            vals = parts[1:]
            if a not in LN:
                continue
            ai = LN.index(a)
            for k, v in enumerate(vals):
                if not v:
                    continue
                bi = ai + 1 + k
                if bi >= len(LN):
                    break
                try:
                    out[(a, LN[bi])] = float(v)
                except ValueError:
                    pass
    return out


def parse_pairs(path):
    """解析 pair,SF[,SF2,...] 格式"""
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = [x.strip() for x in line.split(",")]
            if len(parts) < 2 or parts[0].lower() == "pair":
                continue
            pair = parts[0]
            if "-" not in pair:
                continue
            a, b = pair.split("-")
            if a not in LN or b not in LN:
                continue
            out.append((a, b, parts[1:]))
    return out


def direction(alpha):
    if alpha is None:
        return None
    if alpha > 1.0:
        return "+"   # A 被优先萃取
    elif alpha < 1.0:
        return "-"
    return "="


def main():
    f36 = os.path.join(DATA, "Table3.6_HDEHP_HCl_SF_Bautista1995.csv")
    f37 = os.path.join(DATA, "Table3.7_EHEHPA_HCl_SF_Bautista1995.csv")
    f310 = os.path.join(DATA, "Table3.10_Aliquat_EHEHPA_HDEHP_SF_Preston1996.csv")

    m6 = parse_triangular(f36)
    m7 = parse_triangular(f37)

    print("=" * 92)
    print("W11 换萃取剂时方向是否翻转（HDEHP vs EHEHPA，同为 0.1 M HCl）")
    print("=" * 92)
    print(f"Table 3.6（HDEHP）解析出 {len(m6)} 个有序对")
    print(f"Table 3.7（EHEHPA）解析出 {len(m7)} 个有序对")
    print("注意：矩阵是上三角，α(A/B)=D_A/D_B，A 出现在行。\n")

    # 一致性核验：α(A/C) 应约等于 α(A/B)*α(B/C)
    print("=== 内部一致性核验（三角可乘性）===")
    test = [("La", "Ce", "Pr"), ("La", "Ce", "Nd"), ("Ce", "Pr", "Nd"), ("Nd", "Sm", "Eu")]
    for a, b, c in test:
        for name, m in (("HDEHP", m6), ("EHEHPA", m7)):
            left = m.get((a, c))
            right = (m.get((a, b)) or 0) * (m.get((b, c)) or 0) if m.get((a, b)) and m.get((b, c)) else None
            if left and right:
                print(f"  {name:7} α({a}/{c})={left:8.3f}   α({a}/{b})·α({b}/{c})={right:8.3f}   "
                      f"比={left/right:.3f}")

    # 方向对照
    print("\n" + "=" * 92)
    print("方向对照：91 个对，HDEHP vs EHEHPA")
    print("=" * 92)
    both = []
    only6 = only7 = 0
    for a, b in combinations(LN, 2):
        d6 = direction(m6.get((a, b)))
        d7 = direction(m7.get((a, b)))
        if d6 and d7:
            both.append((a, b, m6[(a, b)], m7[(a, b)], d6, d7))
        elif d6:
            only6 += 1
        elif d7:
            only7 += 1
    agree = sum(1 for r in both if r[4] == r[5])
    print(f"  两表都有数据的对: {len(both)} / 91")
    print(f"  **方向一致: {agree} / {len(both)} = {agree/len(both):.1%}**")
    print(f"  方向翻转: {len(both)-agree}")
    print(f"  只有 HDEHP: {only6}，只有 EHEHPA: {only7}")

    flips = [r for r in both if r[4] != r[5]]
    if flips:
        print("\n  翻转的对：")
        print(f"  {'对':9}{'α(HDEHP)':>10}{'α(EHEHPA)':>11}{'方向':>8}")
        for a, b, v6, v7, d6, d7 in flips:
            print(f"  {a+'/'+b:9}{v6:10.3f}{v7:11.3f}{d6+'→'+d7:>8}")

    print("\n" + "=" * 92)
    print("全部 91 对的方向（HDEHP / EHEHPA）")
    print("=" * 92)
    print(f"{'对':9}{'α(HDEHP)':>10}{'α(EHEHPA)':>11}{'方向':>10}")
    print("-" * 42)
    for a, b, v6, v7, d6, d7 in both:
        flag = "  **翻转**" if d6 != d7 else ""
        print(f"{a+'/'+b:9}{v6:10.3f}{v7:11.3f}{d6+'/'+d7:>10}{flag}")

    # 判读
    print("\n" + "=" * 92)
    print("判读")
    print("=" * 92)
    if len(both) >= 80:
        print(f"  ⇒ 在 {len(both)} 个对上，换成化学性质差异很大的两种萃取剂")
        print(f"    （HDEHP 是磷酸二酯、EHEHPA 是膦酸单酯），方向一致率 **{agree/len(both):.1%}**。")
        if agree / len(both) > 0.95:
            print("  ⇒ **方向几乎完全由金属对本身决定，与萃取剂结构无关。**")
            print("     ⇒ 这支持「方向 = 普适镧系序」的图景（W4）。")
            print("     ⇒ 也意味着：**结构对方向的预测力上限很低**——因为方向本来就不太变。")
        else:
            print("  ⇒ 方向有一定比例的翻转，说明萃取剂结构确实能改变某些对的方向。")
    print()
    print("⚠ 关键警告：")
    print("  1. **矩阵的方向约定需核实**。表头写 α(A/B)=D_A/D_B，但 HDEHP 的经典萃取序是")
    print("     「重稀土优先」，若表给出 La/Ce=2.14（>1）则与经典序矛盾。可能是：")
    print("     (a) 该体系（HCl + 煤油）确实轻稀土优先；(b) 表头符号约定与数据相反。")
    print("     **本文件只比较两表之间的一致性，不依赖绝对方向是否正确**——")
    print("     因为若约定反了，两表会同时反，一致性结论不变。")
    print("  2. 两表都是 0.1 M HCl、0.2 M 萃取剂/煤油、同一温度——**严格同条件**，")
    print("     这是本项目第一次拿到这样的对照。")
    print("  3. 未做误差传播（原表无 SD）。")
    print("  4. 数据经手册转载，原始出处（Bautista 1995）未直接核对。")


if __name__ == "__main__":
    main()
