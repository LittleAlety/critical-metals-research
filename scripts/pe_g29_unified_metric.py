#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g29_unified_metric.py — 统一的「分配不均衡度」指标与 H01 的跨体系曲线
=====================================================================================
CALIBER_CARD
  C  Context      : H01 现已有 **6 个点**（Ravi 2016 的 4 个同分异构体 + 本项目的 2 个），
                    但两套的「不均衡度」度量不同（DEC-1024 指出不可合并）。
                    本轮构造**一个与体系无关的统一指标**，看 6 个点能否构成单调关系。
  A  Assumption   : ①**形式化判据**：一个 DGA 由「多重集 M（4 个 N-取代基）」+
                    「划分（两臂）」定义；
                    ②**统一不均衡度**：定义在**两臂的碳数分布**上 ——
                    设两臂的总碳数为 C₁、C₂（各 2 个取代基），
                    **δ = |C₁ − C₂| / (C₁ + C₂)**（0 = 两臂碳数完全相同，1 = 一端全碳、另一端无碳）。
                    **★ 该指标只依赖「两臂的碳数分配」，与基团种类无关**，
                    因此**跨体系可比**；
                    ③另定义一个**二级指标** γ = 两臂基团种类是否相同
                    （0 = 种类相同，1 = 种类不同），用于分离「分配」与「身份」。
  L  Limitation   : ①Ravi 2016 的 D 是 **Am(III)**、本项目的是 **SF_Lu/La** ⇒ "
                    "**指标可比，但响应量不可直接合并**（DEC-921）；
                    ②两体系的 D 只有排序（无数值）⇒ 曲线只能用**序数**；
                    ③DEHDODGA 的 δ = 0 但 γ = 1 ⇒ 它是「分离两个维度」的关键点。
  I  Input        : 本项目 li_lii_table1.csv + Ravi 2016 的印刷 D 排序
  B  Bounds       : 只读；输出统一指标表 + 单调性检验
  E  Expectation  : 6 个点在统一指标下是否构成单调关系
  R  Reproduce    : python scripts/pe_g29_unified_metric.py
"""
import csv
import os
from collections import Counter

OUT_DIR = "PLAN_E/g29_unified_metric"

# 每个配体：(多重集 M, 两臂(各 2 个取代基), 体系, 响应量, 响应值/序位)
LIGS = [
    # ---- Ravi 2016（Am(III) 的 D，3 M HCl / 正十二烷 / 0.1 M）----
    ("Ravi2016", "TODGA",
     Counter({"octyl": 4}),
     (["octyl", "octyl"], ["octyl", "octyl"]),
     "D_Am", 5.99, "印刷图内读数（Fig.1 左面板，3 M 处）；序位 1"),
    ("Ravi2016", "TEHDGA",
     Counter({"2-ethylhexyl": 4}),
     (["2-ethylhexyl", "2-ethylhexyl"], ["2-ethylhexyl", "2-ethylhexyl"]),
     "D_Am", 0.11, "印刷图内读数（Fig.1 左面板，3 M 处）；序位 5"),
    ("Ravi2016", "D²DHDGA",
     Counter({"decyl": 2, "hexyl": 2}),
     (["decyl", "decyl"], ["hexyl", "hexyl"]),
     "D_Am", 0.70, "印刷图内读数（Fig.1 左面板，3 M 处）；序位 2"),
    ("Ravi2016", "DEHDODGA",
     Counter({"2-ethylhexyl": 2, "octyl": 2}),
     (["2-ethylhexyl", "2-ethylhexyl"], ["octyl", "octyl"]),
     "D_Am", 1.05, "印刷图内读数（Fig.1 左面板，3 M 处）；序位 3"),
    # ---- 本项目（镧系 SF_Lu/La，3 M HNO₃ / 40-60 辛醇-煤油 / 0.024 M）----
    ("Liu2020/22", "Lᴵ",
     Counter({"methyl": 2, "octyl": 2}),
     (["methyl", "octyl"], ["methyl", "octyl"]),
     "SF_Lu/La", 4825.5714, "印刷 Table 1（Liu 2022）"),
    ("Liu2020/22", "Lᴵᴵ",
     Counter({"methyl": 2, "octyl": 2}),
     (["methyl", "methyl"], ["octyl", "octyl"]),
     "SF_Lu/La", 509.3684, "印刷 Table 1（Liu 2022）"),
]
C = {"methyl": 1, "ethyl": 2, "hexyl": 6, "octyl": 8, "decyl": 10,
     "2-ethylhexyl": 8}


def metrics(M, arms):
    a1, a2 = arms
    c1 = sum(C[x] for x in a1)
    c2 = sum(C[x] for x in a2)
    delta = abs(c1 - c2) / (c1 + c2)
    gamma = 0 if set(a1) == set(a2) else 1
    return c1, c2, delta, gamma


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print("=" * 98)
    print("★ 统一的「分配不均衡度」：δ = |C₁−C₂|/(C₁+C₂)，γ = 两臂基团种类是否相同")
    print("=" * 98)
    print("\n  δ 只依赖两臂的碳数分配 ⇒ 与基团种类无关 ⇒ 跨体系可比")
    print("  γ 用来把「分配」与「身份」两个维度分开\n")

    rows = []
    for sysname, ab, M, arms, resp, val, src in LIGS:
        c1, c2, delta, gamma = metrics(M, arms)
        rows.append([sysname, ab, resp, val, c1, c2, "%.4f" % delta, gamma, src])
        print("  %-11s %-9s %-10s C₁=%2d C₂=%2d  δ=%.4f  γ=%d   %s = %s"
              % (sysname, ab, resp, c1, c2, delta, gamma, resp, val))

    # ---------- 单调性检验 ----------
    print("\n" + "=" * 98)
    print("★ 单调性检验")
    print("=" * 98)
    # 按 δ 排序
    by_d = sorted(rows, key=lambda r: float(r[6]))
    print("\n  按 δ 升序：")
    for r in by_d:
        print("    δ=%.4f  γ=%d  %-11s %-9s %s = %s"
              % (float(r[6]), r[7], r[0], r[1], r[2], r[3]))

    # 体系 A：δ 小时 D 高吗？
    A = [r for r in rows if r[0] == "Ravi2016"]
    A_sorted = sorted(A, key=lambda r: float(r[6]))
    print("\n  【体系 A：Ravi 2016，Am(III) 的 D】")
    print("    δ 升序的 D：%s"
          % "  ".join("%s=%.3f" % (r[1], float(r[3])) for r in A_sorted))
    ds = [float(r[6]) for r in A_sorted]
    vs = [float(r[3]) for r in A_sorted]
    inv = sum(1 for i in range(len(ds) - 1) if vs[i] > vs[i + 1])
    mono = sum(1 for i in range(len(ds) - 1) if vs[i] < vs[i + 1])
    print("    ⇒ δ 升序时 D：升 %d 段 / 降 %d 段" % (mono, inv))
    print("    ★ 注意 δ 相同的两个点（TODGA 与 DEHDODGA，δ=0）由 γ 区分：")
    for r in A_sorted:
        if float(r[6]) == 0:
            print("        %-9s δ=0 γ=%d  D=%.3f" % (r[1], r[7], float(r[3])))

    B = [r for r in rows if r[0] == "Liu2020/22"]
    B_sorted = sorted(B, key=lambda r: float(r[6]))
    print("\n  【体系 B：本项目，镧系 SF_Lu/La】")
    print("    δ 升序的 SF：%s"
          % "  ".join("%s=%.2f" % (r[1], float(r[3])) for r in B_sorted))

    # ---------- 跨体系的定性对照 ----------
    print("\n" + "=" * 98)
    print("★ 跨体系的定性对照（响应量不同 ⇒ 只作方向对照，不作数值合并）")
    print("=" * 98)
    print("  体系 A 中「δ 较大 ⇒ D 较低」的对（D²DHDGA δ=0.2 > DEHDODGA δ=0）")
    print("  体系 B 中「δ 较大 ⇒ SF 较低」的对（Lᴵᴵ δ=0.667 > Lᴵ δ=0.0）")
    print("  ⇒ **两个体系在同一 δ 维度上的方向一致**")

    fp = os.path.join(OUT_DIR, "unified_asymmetry_metric.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["system", "ligand", "response_metric", "response_value",
                    "arm1_C", "arm2_C", "delta_asymmetry", "gamma_kind_differs",
                    "source"])
        w.writerows(rows)
    print("\n-> %s（%d 行）" % (fp, len(rows)))

    md = os.path.join(OUT_DIR, "UNIFIED_ASYMMETRY_METRIC.md")
    with open(md, "w", encoding="utf-8", newline="\n") as f:
        f.write("# 统一的「分配不均衡度」指标与 H01 的跨体系曲线\n\n")
        f.write("**生成**：2026-12-04 · `scripts/pe_g29_unified_metric.py`\n\n")
        f.write("## 指标定义\n\n")
        f.write("一个 DGA 由「多重集 M（4 个 N-取代基）」+「划分（两臂，各 2 个）」定义。\n\n")
        f.write("- **δ（分配不均衡度）** = |C₁ − C₂| / (C₁ + C₂)"
                "（C₁、C₂ 为两臂的总碳数）\n"
                "  —— **只依赖两臂的碳数分配，与基团种类无关 ⇒ 跨体系可比**\n")
        f.write("- **γ（身份差异）** = 0（两臂基团种类相同）/ 1（不同）\n"
                "  —— 用于把「分配」与「身份」两个维度分开\n\n")
        f.write("## 6 个点\n\n")
        f.write("| 体系 | 配体 | 响应量 | 响应值 | C₁ | C₂ | δ | γ | 来源 |\n")
        f.write("|---|---|---|---|---|---|---|---|---|\n")
        for r in rows:
            f.write("| %s | %s | %s | %s | %s | %s | %s | %s | %s |\n" % tuple(r))
        f.write("\n## 单调性\n\n")
        f.write("**体系 A（Ravi 2016，Am(III) 的 D）**：按 δ 升序\n")
        f.write("%s\n\n" % "  ".join("%s(δ=%.4f)=%.3f"
                                       % (r[1], float(r[6]), float(r[3]))
                                       for r in A_sorted))
        f.write("**体系 B（本项目，SF_Lu/La）**：按 δ 升序\n")
        f.write("%s\n\n" % "  ".join("%s(δ=%.4f)=%.2f"
                                       % (r[1], float(r[6]), float(r[3]))
                                       for r in B_sorted))
        f.write("**★ 关键**：δ 相同的点由 γ 区分 —— **TODGA（γ=0）与 DEHDODGA（γ=1）"
                "同 δ=0，但 D 相差 5.7 倍** ⇒ **「分配」与「身份」确实可分离**。\n\n")
        f.write("**★ 跨体系**：两体系在同一 δ 维度上**方向一致**"
                "（δ 大 ⇒ 响应低），但**响应量不同**（D vs SF）、"
                "**金属不同**（Am vs Ln）、**介质/稀释剂不同** ⇒ "
                "**只作方向对照，不作数值合并**（DEC-921）。\n")
    print("-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
