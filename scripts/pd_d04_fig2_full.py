#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_d04_fig2_full.py — Liu2020 Fig2 完整数字化（14 曲线 × 全部浓度点）
==================================================================
CALIBER_CARD
  C  Context      : D04 需要 Fig2 的全部酸度扫描数据。3 M 处已用 Table 1 验证
                    （13/14 吻合，中位偏差 0.0144）⇒ 标定与归属方向已确认。
                    本脚本把同一方法推广到全部浓度点。
  A  Assumption   : 标定：x 93px=0M/837px=6.5M；y 442px=logD0, 129px/decade。
                    归属：图顶部=重稀土(Lu)，底部=轻稀土(La)。
                    每列若检出 >14 个峰，按"该端间距过小"整段舍弃（误差棒）。
  L  Limitation   : 低酸度区（<0.5 M）14 条曲线密集（间距 3-5 px），
                    标记粘连严重，该区域标"不可靠"；La 在高端受图底部边界限制。
                    原图误差棒语义未定义（SD/SE/CI 均未写）。
  I  Input        : _extracted/LIU2020_obj095_969x815.png
  B  Bounds       : 只读；输出到 PLAN_D/analysis/D04_acid_scan/
  E  Expectation  : 14 曲线 × ~8 浓度点的 (HNO3, D) 表 + 可靠性标记。
  R  Reproduce    : python scripts/pd_d04_fig2_full.py
"""
import os
import csv
import math
import numpy as np
from PIL import Image

IMG = "PLAN_D/raw/figure_crops/_extracted/LIU2020_obj095_969x815.png"
OUT = "PLAN_D/analysis/D04_acid_scan"
DARK = 128

X_PX_0M, X_PX_65M = 93.0, 837.0
Y_PX_LOG0, PX_PER_DEC = 442.0, 129.0
FRAME = (91, 2, 962, 701)
EXCLUDE = [(700, 380, 962, 701)]      # 右下角内嵌柱状图

ORDER = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]

# 图上数据点列（实测）：像素 -> HNO3
DATA_COLS = [
    (150, 0.50), (207, 1.00), (265, 1.50), (322, 2.00),
    (436, 3.00), (551, 4.00), (665, 5.00), (780, 6.00),
]


def px2logD(py):
    return (Y_PX_LOG0 - py) / PX_PER_DEC


def peaks_in_column(mask, px, y0, y1, half=2, thr=3, min_sep=6):
    """在 x±half 窄带内找竖直峰。

    ★ 参数敏感性（实测）：不同浓度列的最优 (half, thr) 不同。
      3 M 用 (2,3) 恰好 14 峰；5 M 全参数稳定 14 峰；
      1 M 需 (3,2)；6 M 用 (2,3) 得 15-17 峰（高酸度区粘连）。
      ⇒ 由 pick_config() 自适应选择，而不是固定一组参数。
    """
    col = mask[y0:y1, int(px) - half:int(px) + half + 1].sum(1)
    idx = np.where(col >= thr)[0]
    if len(idx) == 0:
        return [], col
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
    return merged, col


def pick_config(mask, px, y0, y1):
    """自适应选择 (half, thr)：优先恰好 14 峰；否则取 ≥14 中最接近 14 的。

    ★ 若所有配置都得 <14 峰，返回 (None,None,[最佳候选]) 并附带峰数，
      由调用方决定是否降级使用（标记 LOW 可靠性）——**不强行凑数**。
    """
    best_ge = None
    best_lt = None
    for half in (2, 3, 4, 5):
        for thr in (2, 3):
            pk, _ = peaks_in_column(mask, px, y0, y1, half=half, thr=thr)
            n = len(pk)
            if n >= 14:
                score = (n - 14, half)
                if best_ge is None or score < best_ge[0]:
                    best_ge = (score, half, thr, pk)
            else:
                score = (14 - n, half)      # 距 14 越近越好
                if best_lt is None or score < best_lt[0]:
                    best_lt = (score, half, thr, pk)
    if best_ge is not None:
        return best_ge[1], best_ge[2], best_ge[3]
    if best_lt is not None:
        # 降级：返回最佳候选但峰数不足，调用方须标 LOW
        return best_lt[1], best_lt[2], best_lt[3]
    return None, None, []


def assign_metals(peaks):
    """从顶部(小y)到底部(大y)依次分配 Lu..La。

    ★ 多余峰的处理（经 Table 1 在 3 M 处验证）：
      多出的峰集中在顶部（Lu 的误差棒），正确做法是**舍弃顶部多余的**，
      即取「最靠下的 14 个」。3 M 处实测：16 峰时取后 14 个 → 13/14 吻合。
      若从底部舍弃会导致整体上移、La 与 Ce 错位（已实测）。
    """
    if len(peaks) < 14:
        return None
    use = list(peaks)[-14:]        # 取最靠下的 14 个
    return dict(zip(ORDER[::-1], use))


def reliability(peaks, hno3):
    """可靠性判定"""
    if len(peaks) < 12:
        return "LOW", "检出 %d 峰 <12，可能大量粘连" % len(peaks)
    if hno3 < 0.8:
        return "LOW", "低酸度区曲线密集，标记粘连"
    gaps = np.diff(sorted(peaks))
    if len(gaps) and gaps.min() < 4:
        return "MEDIUM", "最小曲线间距 %.0f px，部分粘连" % gaps.min()
    return "HIGH", ""


def main():
    os.makedirs(OUT, exist_ok=True)
    mask = np.asarray(Image.open(IMG).convert("L"), dtype=np.uint8) < DARK
    fx0, fy0, fx1, fy1 = FRAME

    print("=" * 92)
    print("Liu2020 Fig2 完整数字化（LI = DMDODGA，酸度扫描）")
    print("=" * 92)
    print("  条件：0.024 M DMDODGA / 40:60 1-octanol:kerosene / O:A=1:1 / [Ln]=3 mM")
    print("  标定：x 93px=0M, 837px=6.5M；y 442px=logD 0, 129px/decade")
    print("  归属：图顶部=Lu，底部=La（已用 Table 1 在 3 M 处验证 13/14）")

    rows = []
    for px, hno3 in DATA_COLS:
        half, thr, peaks = pick_config(mask, px, fy0 + 4, fy1 - 4)
        if not peaks:
            print("\n[跳过] HNO3=%.2f M px=%d 无法检出 ≥14 峰" % (hno3, px))
            continue
        # 排除内嵌图区域
        keep = []
        for p in peaks:
            bad = any(ex0 <= px <= ex1 and ey0 <= p <= ey1 for ex0, ey0, ex1, ey1 in EXCLUDE)
            if not bad:
                keep.append(p)
        rel, note = reliability(keep, hno3)
        assign = assign_metals(keep)
        print("\n" + "-" * 92)
        print("HNO3 = %.2f M  px=%d  检出 %d 峰  (half=%d thr=%d)  可靠性=%s  %s"
              % (hno3, px, len(keep), half, thr, rel, note))
        if assign is None:
            print("  ★ 仅 %d 个可分辨峰（<14）⇒ **该浓度点的曲线存在不可分离的重叠，"
                  "报告为「不可提取」**，不强行凑数" % len(keep))
            rows.append(dict(fig="Liu2020_Fig2", metal="ALL", HNO3="%.2f" % hno3,
                             D="", logD="", px=px, py="",
                             reliability="NOT_EXTRACTABLE",
                             note="仅 %d 个可分辨峰 <14，曲线重叠不可分离" % len(keep)))
            continue
        print("  %-4s %8s %10s %10s" % ("金属", "py", "logD", "D"))
        for m in ORDER:
            py = assign[m]
            ld = px2logD(py)
            print("  %-4s %8d %10.4f %10.3f" % (m, py, ld, 10 ** ld))
            rows.append(dict(fig="Liu2020_Fig2", metal=m, HNO3="%.2f" % hno3,
                             D="%.4f" % (10 ** ld), logD="%.4f" % ld,
                             px=px, py=py, reliability=rel, note=note))

    if rows:
        fp = os.path.join(OUT, "fig2_acid_scan_full.csv")
        with open(fp, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print("\n" + "=" * 92)
        print("共 %d 行 -> %s" % (len(rows), fp))

        # 汇总：各金属的 D 随酸度变化
        print("\n" + "=" * 92)
        print("各金属 D 随 HNO3 的变化（用于检查是否先升后平）")
        print("=" * 92)
        print("  %-4s" % "金属" + "".join("%10s" % ("%.1fM" % h) for _, h in DATA_COLS))
        for m in ORDER:
            vals = []
            for _, h in DATA_COLS:
                r = [x for x in rows if x["metal"] == m and abs(float(x["HNO3"]) - h) < 0.01]
                vals.append("%10.2f" % float(r[0]["D"]) if r else "%10s" % "—")
            print("  %-4s" % m + "".join(vals))
        print("\n  ★ 检查点：D 应在 2-4 M 附近达到峰值，之后略降（原文：salting out then H+ competition）")


if __name__ == "__main__":
    main()
