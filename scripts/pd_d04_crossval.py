#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_d04_crossval.py — Fig2 与 Table 1 的交叉验证（独立基准）
========================================================
CALIBER_CARD
  C  Context      : Liu2020 Fig2 无印制方程，归属只能靠单调性，缺乏客观验证手段。
                    但 Liu2022 Table 1 的 LI 列是 ref.16（=Liu2020）的转抄，
                    条件完全一致（3 M HNO3 / 0.024 M / 40:60 辛醇煤油 / O:A=1:1 / 3 mM）
                    ⇒ **Table 1 可作为 Fig2 在 3 M 处的独立验证基准**。
                    这是本任务唯一的客观正确性判据。
  A  Assumption   : 同一批实验数据以表格与图两种形式发表；图读点与表格值应一致
                    到读图精度（±0.10 log 单位）。
  L  Limitation   : 仅覆盖 3 M 一个浓度点；不能验证其他浓度的绝对值，
                    只能验证标定与归属方向。Table 1 的 LI 列本身是转抄，
                    故这是"内部一致性检验"，不是独立实验复现。
  I  Input        : _extracted/LIU2020_obj095_969x815.png + li_lii_table1.csv
  B  Bounds       : 只读；输出到 PLAN_D/analysis/D04_acid_scan/
  E  Expectation  : 14 个金属的 Fig2 读数 vs Table 1，|ΔlogD| 应 < 0.10。
  R  Reproduce    : python scripts/pd_d04_crossval.py
"""
import os
import csv
import math
import numpy as np
from PIL import Image

IMG = "PLAN_D/raw/figure_crops/_extracted/LIU2020_obj095_969x815.png"
T1 = "PLAN_D/normalized/li_lii_table1.csv"
OUT = "PLAN_D/analysis/D04_acid_scan"
DARK = 128

# 标定（Lead 实测）
X_PX_0M, X_PX_65M = 93.0, 837.0      # x 轴：0 M @93, 6.5 M @837
Y_PX_LOG0, PX_PER_DEC = 442.0, 129.0  # y 轴：logD=0 @442, 129 px/decade

ORDER = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]


def m2px(hno3):
    return X_PX_0M + hno3 / 6.5 * (X_PX_65M - X_PX_0M)


def px2logD(py):
    return (Y_PX_LOG0 - py) / PX_PER_DEC


def peaks_in_column(mask, px, y0=4, y1=700, half=3, thr=3, min_sep=6):
    col = mask[y0:y1, int(px) - half:int(px) + half + 1].sum(1)
    idx = np.where(col >= thr)[0]
    if len(idx) == 0:
        return []
    groups = [[idx[0]]]
    for v in idx[1:]:
        if v - groups[-1][-1] <= 2:
            groups[-1].append(v)
        else:
            groups.append([v])
    peaks = [y0 + g[0] + int(np.argmax(col[g[0]:g[-1] + 1])) for g in groups]
    merged = []
    for p in peaks:
        if merged and p - merged[-1] < min_sep:
            if col[p - y0] > col[merged[-1] - y0]:
                merged[-1] = p
            continue
        merged.append(p)
    return merged


def load_t1():
    d = {}
    with open(T1, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            d[r["metal"]] = (float(r["D_LI"]), float(r["logD_LI"]))
    return d


def main():
    os.makedirs(OUT, exist_ok=True)
    t1 = load_t1()
    mask = np.asarray(Image.open(IMG).convert("L"), dtype=np.uint8) < DARK

    print("=" * 86)
    print("D04 交叉验证：Liu2020 Fig2（图读点）vs Liu2022 Table 1 的 LI 列（表格值）")
    print("=" * 86)
    print("  ★ 为什么这是有效基准：Table 1 的 LI 列是 ref.16(=Liu2020) 的转抄，")
    print("    条件完全一致 ⇒ 两处应给出相同的 D 值")
    print("  ★ 局限：仅 3 M 一个点；且属「内部一致性」而非独立实验复现")

    for hno3 in (3.0,):
        px = m2px(hno3)
        print("\n" + "-" * 86)
        print("HNO3 = %.1f M   x 像素 = %.0f" % (hno3, px))
        peaks = peaks_in_column(mask, px)
        print("  检出标记 %d 个（14 条曲线，多出者为误差棒）" % len(peaks))
        print("  像素位置（从小到大 = 图从上到下）：%s" % peaks)

        # 按 y 从小到大归属：上方 = 重稀土
        # ★ 关键：若检出 >14 个，多出的峰是误差棒/粘连，须按"间距异常"舍弃，
        #   且**只能从顶部或底部整段舍弃**，不能中间插删（否则整体错位）。
        assign = {}
        use = list(peaks)
        dropped = []
        while len(use) > 14:
            gap_top = use[1] - use[0] if len(use) > 1 else 999
            gap_bot = use[-1] - use[-2] if len(use) > 1 else 999
            # 舍弃间距更小的那一端（间距小说明是同一标记的误差棒/粘连）
            if gap_top <= gap_bot:
                dropped.append(("top", use.pop(0), gap_top))
            else:
                dropped.append(("bottom", use.pop(), gap_bot))
        for side, py, gap in dropped:
            print("  舍弃%s端峰 py=%d（该端间距仅 %.0f px，判为误差棒/粘连）"
                  % ("顶" if side == "top" else "底", py, gap))
        if len(use) == 14:
            labels = ORDER[::-1]      # Lu ... La
            for lab, py in zip(labels, use):
                assign[lab] = py
        else:
            print("  [警告] 无法归约为 14 个（当前 %d 个），跳过归属" % len(use))

        print("\n  %-4s %8s %10s %10s %10s %8s"
              % ("金属", "py", "logD_Fig2", "logD_Table1", "Δ", "判定"))
        rows = []
        diffs = []
        for m in ORDER:
            if m not in assign:
                print("  %-4s %8s %10s %10.4f %10s %8s" % (m, "—", "—", t1[m][1], "—", "未检出"))
                continue
            py = assign[m]
            ld = px2logD(py)
            d = ld - t1[m][1]
            diffs.append(abs(d))
            ok = "OK" if abs(d) < 0.10 else ("接近" if abs(d) < 0.20 else "★偏离")
            print("  %-4s %8d %10.4f %10.4f %+10.4f %8s"
                  % (m, py, ld, t1[m][1], d, ok))
            rows.append(dict(metal=m, py=py,
                             logD_fig2="%.4f" % ld,
                             logD_table1="%.4f" % t1[m][1],
                             delta="%.4f" % d,
                             verdict=ok))

        if diffs:
            n_ok = sum(1 for v in diffs if v < 0.10)
            print("\n  ★ 吻合统计：|ΔlogD|<0.10 的有 %d/%d；中位 |Δ| = %.4f；最大 |Δ| = %.4f"
                  % (n_ok, len(diffs), sorted(diffs)[len(diffs) // 2], max(diffs)))
            if n_ok >= 12:
                print("  ⇒ **通过**：标定正确、归属方向正确（图上方=重稀土）")
            else:
                print("  ⇒ **未通过**：检查归属方向或标定")

        if rows:
            fp = os.path.join(OUT, "crossval_3M_Fig2_vs_Table1.csv")
            with open(fp, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
                w.writeheader()
                w.writerows(rows)
            print("  -> %s" % fp)

    print("\n" + "=" * 86)
    print("结论")
    print("=" * 86)
    print("  · 该交叉验证是 D04 唯一的客观正确性判据（Fig2 无印制方程）")
    print("  · 通过则说明：x 标定（93→0M, 837→6.5M）、y 标定（442→logD0, 129px/decade）、")
    print("    以及「图上方=重稀土」的归属方向三者同时正确")
    print("  · 不通过则三者至少有一个错，需逐一排查")
    print("  · **不能**由此推断其他浓度点也正确——只验证了 3 M")


if __name__ == "__main__":
    main()
