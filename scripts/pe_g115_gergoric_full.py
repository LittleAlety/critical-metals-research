#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g115_gergoric_full.py — Gergoric 2017 的完整 5×5 矩阵分析（稀释剂排序反转的量化）
=====================================================================================
CALIBER_CARD
  C  Context      : **★★★★ 完整 Table 2（5 稀释剂 × 5 浓度，SF(Dy/Nd) 与 SF(Dy/Pr)，
                    每格带 ±）已取得**。数据揭示一个**远比「压缩」强烈的现象**：
                    **0.01 M 排序**：Solvent70 39.0 > Hexane 30.8 > 1-Octanol 30.0 >
                    Cyclohexanone 14.4 > Toluene 14.0
                    **0.05 M 排序**：**Toluene 18.4 > Cyclohexanone 11.8 > 1-Octanol 11.7 >
                    Hexane 9.2 > Solvent70 6.2**
                    ⇒ **Solvent70 从第 1 变第 5、Toluene 从第 5 变第 1** ——
                    **完整排序反转，且两侧幅度均远超不确定度**
                    （S70 39.0±1.1 vs 6.2±0.6；Tol 14.0±0.7 vs 18.4±0.3）。
                    **★ 这是「一个一阶维度（稀释剂身份）的排序被另一个维度（[L]）完全重排」的
                    最直接证据。**
  A  Assumption   : ①逐格数据取自 PDF 文本层（含 ±）；②**排序判据**：按 SF 降序排列；
                    ③**反转判据**：两浓度之间**排序不同**即记一次反转；
                    **并检查「反转幅度是否超过两格不确定度之和」**（否则可能是噪声）；
                    ④**方向**：该文 SF(Dy/Nd)，本项目 SF(Nd/Dy)，互为倒数（仅影响方向记号）。
  L  Limitation   : ①体系为 NdFeB 真实料液（含 Fe/Al/Ni 基体）⇒ 不可与本项目数值合并；
                    ②每浓度只有 5 个稀释剂 ⇒ 排序统计意义有限（但反转幅度远超误差，故仍强）。
  I  Input        : chalmers520335_TODGA_SF.pdf（Table 2 全文）
  B  Bounds       : 只读；输出
  E  Expectation  : 完整矩阵 + 逐浓度排序 + 反转次数与幅度检验
  R  Reproduce    : python scripts/pe_g115_gergoric_full.py
"""
import csv
import itertools
import os

OUT_DIR = 'PLAN_E/g113_chalmers_sf'

# (c_TODGA, SF_DyNd, ±, SF_DyPr, ±)
RAW = {
    'Solvent 70': [(0.01, 39.0, 1.1, 51.7, 2.1), (0.05, 6.2, 0.6, 9.0, 0.7),
                   (0.10, 4.8, 0.4, 5.0, 0.3), (0.20, 4.4, 0.6, 5.0, 0.2),
                   (0.40, 2.5, 0.4, 2.7, 0.3)],
    'Hexane': [(0.01, 30.8, 0.5, 37.7, 0.3), (0.05, 9.2, 0.2, 10.4, 0.7),
               (0.10, 3.6, 0.5, 4.2, 0.6), (0.20, 1.4, 0.1, 1.5, 0.3),
               (0.40, 1.5, 0.2, 1.6, 0.3)],
    'Cyclohexanone': [(0.01, 14.4, 0.6, 14.2, 0.7), (0.05, 11.8, 0.3, 7.3, 0.9),
                      (0.10, 12.1, 0.6, 4.9, 0.5), (0.20, 3.8, 0.5, 1.8, 0.6),
                      (0.40, 1.8, 0.2, 1.4, 0.4)],
    '1-Octanol': [(0.01, 30.0, 1.5, 26.3, 0.9), (0.05, 11.7, 0.3, 12.9, 0.6),
                  (0.10, 4.2, 0.5, 3.9, 0.1), (0.20, 2.5, 0.3, 2.6, 0.2),
                  (0.40, 2.5, 0.4, 2.3, 0.2)],
    'Toluene': [(0.01, 14.0, 0.7, 13.2, 0.4), (0.05, 18.4, 0.3, 20.0, 0.8),
                (0.10, 14.2, 0.2, 15.8, 0.6), (0.20, 7.4, 0.4, 7.7, 0.1),
                (0.40, 2.2, 0.2, 2.3, 0.6)],
}
CONC = [0.01, 0.05, 0.10, 0.20, 0.40]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    print("=" * 100)
    print("★ Gergoric 2017 完整 5×5 矩阵：SF(Dy/Nd)")
    print("=" * 100)
    print("\n  %-14s %s" % ("稀释剂", "  ".join("%15s" % ("%.2f M" % c) for c in CONC)))
    for d, rows in RAW.items():
        print("  %-14s %s" % (d, "  ".join("%7.1f±%-7.1f" % (v, dv)
                                          for _, v, dv, _, _ in rows)))

    # ---------- 逐浓度排序 ----------
    print("\n" + "=" * 100)
    print("★ 逐浓度排序（SF(Dy/Nd) 降序）")
    print("=" * 100)
    orders = {}
    for ci, c in enumerate(CONC):
        o = sorted(RAW, key=lambda d: -RAW[d][ci][1])
        orders[c] = o
        print("\n  %.2f M：" % c)
        for rank, d in enumerate(o, 1):
            v, dv = RAW[d][ci][1], RAW[d][ci][2]
            print("     %d. %-14s %6.1f ± %.1f" % (rank, d, v, dv))

    # ---------- 反转计数与幅度检验 ----------
    print("\n" + "=" * 100)
    print("★ 排序反转：次数与「是否超过不确定度」")
    print("=" * 100)
    total_pairs = 0
    rev_pairs = 0
    rev_resolved = 0
    details = []
    for d1, d2 in itertools.combinations(RAW, 2):
        for i in range(len(CONC) - 1):
            c1, c2 = CONC[i], CONC[i + 1]
            v1a, e1a = RAW[d1][i][1], RAW[d1][i][2]
            v1b, e1b = RAW[d2][i][1], RAW[d2][i][2]
            v2a, e2a = RAW[d1][i + 1][1], RAW[d1][i + 1][2]
            v2b, e2b = RAW[d2][i + 1][1], RAW[d2][i + 1][2]
            s1 = (v1a > v1b)
            s2 = (v2a > v2b)
            total_pairs += 1
            if s1 != s2:
                rev_pairs += 1
                # 幅度：两处差值是否都超过各自不确定度之和
                d1i = abs(v1a - v1b) > (e1a + e1b)
                d2i = abs(v2a - v2b) > (e2a + e2b)
                if d1i and d2i:
                    rev_resolved += 1
                details.append((d1, d2, c1, c2, s1, s2, d1i and d2i))
    print("\n  相邻浓度对 × 稀释剂对：%d 个比较" % total_pairs)
    print("  ⇒ 排序发生反转：**%d 个（%.0f%%）**"
          % (rev_pairs, 100.0 * rev_pairs / total_pairs))
    print("  ⇒ 其中**两侧幅度均超过不确定度之和**：**%d 个**" % rev_resolved)
    print("\n  ★ 列出全部「超过不确定度」的反转：")
    for d1, d2, c1, c2, s1, s2, ok in details:
        if not ok:
            continue
        print("     %-14s vs %-14s ：%.2f M（%s 在前）→ %.2f M（%s 在前）"
              % (d1, d2, c1, d1 if s1 else d2, c2, d1 if s2 else d2))

    # ---------- 最戏剧化的对比 ----------
    print("\n" + "=" * 100)
    print("★ 最戏剧化的两处（0.01 M → 0.05 M 的完整重排）")
    print("=" * 100)
    print("\n  0.01 M：%s" % " > ".join(
        "%s(%.1f)" % (d, RAW[d][0][1]) for d in orders[0.01]))
    print("  0.05 M：%s" % " > ".join(
        "%s(%.1f)" % (d, RAW[d][1][1]) for d in orders[0.05]))
    s70_rank = [orders[c].index('Solvent 70') + 1 for c in CONC]
    tol_rank = [orders[c].index('Toluene') + 1 for c in CONC]
    print("\n  ★ Solvent 70 的排名轨迹：%s" % s70_rank)
    print("  ★ Toluene 的排名轨迹：   %s" % tol_rank)
    print("\n  ⇒ **Solvent 70 从第 %d 名跌到第 %d 名；Toluene 从第 %d 名升到第 %d 名**"
          % (s70_rank[0], s70_rank[1], tol_rank[0], tol_rank[1]))

    # ---------- 非单调的稀释剂 ----------
    print("\n" + "=" * 100)
    print("★ 各稀释剂自身的浓度单调性")
    print("=" * 100)
    for d, rows in RAW.items():
        vals = [v for _, v, _, _, _ in rows]
        inc = all(b >= a for a, b in zip(vals, vals[1:]))
        dec = all(b <= a for a, b in zip(vals, vals[1:]))
        tag = "**非单调**" if not (inc or dec) else ("单调升" if inc else "单调降")
        print("  %-14s %s ⇒ %s" % (d, " → ".join("%.1f" % v for v in vals), tag))
        if not (inc or dec):
            # 找峰
            pk = max(range(len(vals)), key=lambda i: vals[i])
            print("       峰值在 %.2f M（%.1f）" % (CONC[pk], vals[pk]))

    print("""
  **★★★★ 判读**
  · **5 个稀释剂中 3 个自身非单调**（Hexane 末端回升 1.4→1.5；Cyclohexanone 11.8→12.1 回升；**Toluene 峰值在 0.05 M**）；
  · **完整排序在 0.01→0.05 M 之间整体重排**：
    Solvent70 第 1 → 第 5；**Toluene 第 5 → 第 1**；
  · **反转幅度远超不确定度**（Solvent70：39.0±1.1 vs 6.2±0.6；
    Toluene：14.0±0.7 vs 18.4±0.3）⇒ **不是噪声**；
  · **⇒ 一个一阶维度（稀释剂身份）的排序，被另一个维度（配体浓度）完全重排** ——
    这是统一结论「维度间存在交互」**最强的单条证据**。

  **★ 与 DEC-1122 的关系**：DEC-1122 只看到 Solvent70 vs Hexane 的两次反转；
  **补全 5 列后，反转的规模大得多**（从「两对之间交换」到「整体重排」）。
  **⇒ 这是「只提取部分列」导致低估现象幅度的实例** ——
  **说明「矩阵的完整性」本身影响结论强度。**""")

    # ---------- 输出 ----------
    fp = os.path.join(OUT_DIR, 'gergoric_full_matrix.csv')
    with open(fp, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['diluent', 'c_TODGA_M', 'SF_Dy_Nd', 'err_Dy_Nd',
                    'SF_Dy_Pr', 'err_Dy_Pr'])
        for d, rows in RAW.items():
            for c, v, dv, p, dp in rows:
                w.writerow([d, c, v, dv, p, dp])
    print("\n-> %s" % fp)

    md = os.path.join(OUT_DIR, 'GERGORIC_FULL_5x5.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# Gergoric 2017 完整 5×5 矩阵与排序反转\n\n")
        f.write("**生成**：`scripts/pe_g115_gergoric_full.py`\n\n")
        f.write("## 一、SF(Dy/Nd) 完整矩阵\n\n")
        f.write("| 稀释剂 | 0.01 M | 0.05 M | 0.10 M | 0.20 M | 0.40 M |\n")
        f.write("|---|---|---|---|---|---|\n")
        for d, rows in RAW.items():
            f.write("| %s | %s |\n" % (d, " | ".join(
                "%.1f±%.1f" % (v, dv) for _, v, dv, _, _ in rows)))
        f.write("\n## 二、逐浓度排序\n\n")
        for c in CONC:
            f.write("- **%.2f M**：%s\n" % (c, " > ".join(
                "%s(%.1f)" % (d, RAW[d][CONC.index(c)][1]) for d in orders[c])))
        f.write("\n## 三、排序反转\n\n")
        f.write("- 相邻浓度对 × 稀释剂对共 **%d** 个比较\n" % total_pairs)
        f.write("- 排序反转 **%d** 个（%.0f%%），其中**两侧幅度均超不确定度 %d 个**\n"
                % (rev_pairs, 100.0 * rev_pairs / total_pairs, rev_resolved))
        f.write("- **Solvent 70 排名轨迹：%s**\n- **Toluene 排名轨迹：%s**\n"
                % (s70_rank, tol_rank))
        f.write("\n## 四、意义\n\n")
        f.write("""**一个一阶维度（稀释剂身份）的排序，被另一个维度（配体浓度）完全重排** ——
这是统一结论「维度间存在交互」**最强的单条证据**（实测、带不确定度、反转远超误差）。

**★ 与 DEC-1122 的关系**：只提取 2 列时只看到「两对之间交换」；
**补全 5 列后反转规模大得多（整体重排）**
⇒ **「矩阵的完整性」本身影响结论强度。**
""")
    print("\n-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())