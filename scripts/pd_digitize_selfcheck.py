#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_digitize_selfcheck.py — 数字化结果的自检工具（R² 判据 + 位置证据）
==================================================================
CALIBER_CARD
  C  Context      : D01 的预测-搜索法因「读到拟合线而非数据点」而失效（DEC-907），
                    而其 |Δslope| 恰好极小（0.006–0.09），使原验收标准无法发现。
                    复核时发现一个强判据：**R² > 0.999 几乎一定是读线**（DEC-932）。
                    本脚本把该判据与「位置证据」合并为可执行的自检。
  A  Assumption   : 真实实验数据的相对离散通常 1–5% ⇒ R² 通常 0.98–0.999；
                    完美共线（R²>0.9999）在真实数据中极罕见。
  L  Limitation   : 若原始数据本身是「拟合值」而非实测点（如某些论文只画拟合线），
                    则高 R² 是合法的。故本判据只能**提示可疑**，不能单独定罪。
  I  Input        : 数字化点表 CSV（需含 x, y 列，可选 px, py）
  B  Bounds       : 只读；打印诊断
  E  Expectation  : 每条曲线的 R²、残差幅度、可疑标记
  R  Reproduce    : python scripts/pd_digitize_selfcheck.py <csv> [metal_col] [x_col] [y_col]
"""
import sys
import csv
import collections

R2_SUSPICIOUS = 0.9990      # 超过此值高度可疑
R2_IMPOSSIBLE = 0.9999      # 超过此值几乎一定是读线


def linfit(xs, ys):
    n = len(xs)
    if n < 3:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    if sxx == 0:
        return None
    b = sxy / sxx
    a = my - b * mx
    ss_res = sum((y - (a + b * x)) ** 2 for x, y in zip(xs, ys))
    ss_tot = sum((y - my) ** 2 for y in ys)
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    resid = [y - (a + b * x) for x, y in zip(xs, ys)]
    return a, b, r2, resid


def main():
    if len(sys.argv) < 2:
        print("用法: pd_digitize_selfcheck.py <csv> [metal_col] [x_col] [y_col]")
        return 1
    path = sys.argv[1]
    mcol = sys.argv[2] if len(sys.argv) > 2 else "metal"
    xcol = sys.argv[3] if len(sys.argv) > 3 else "x"
    ycol = sys.argv[4] if len(sys.argv) > 4 else "y"

    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    if not rows:
        print("空文件")
        return 1

    # 自动探测列名
    keys = list(rows[0].keys())
    if mcol not in keys:
        for cand in ("series", "metal", "Metal", "name"):
            if cand in keys:
                mcol = cand
                break
    if xcol not in keys:
        for cand in ("x", "x_val", "cx_val", "cx"):
            if cand in keys:
                xcol = cand
                break
    if ycol not in keys:
        for cand in ("y", "y_val", "cy_val", "cy"):
            if cand in keys:
                ycol = cand
                break
    print("列映射: metal=%s  x=%s  y=%s" % (mcol, xcol, ycol))

    g = collections.defaultdict(list)
    for r in rows:
        try:
            g[r[mcol]].append((float(r[xcol]), float(r[ycol])))
        except (ValueError, KeyError):
            continue

    print("=" * 76)
    print("数字化自检：R² 判据（DEC-932）")
    print("=" * 76)
    print("判据：R² > %.4f 可疑；R² > %.4f 几乎一定是读到拟合线而非数据点"
          % (R2_SUSPICIOUS, R2_IMPOSSIBLE))
    print()
    print("%-6s %4s %10s %12s %10s %s"
          % ("series", "n", "slope", "R2", "残差幅度", "判定"))
    n_susp = 0
    n_tot = 0
    for k in sorted(g):
        pts = g[k]
        f = linfit([p[0] for p in pts], [p[1] for p in pts])
        if f is None:
            print("%-6s %4d %10s %12s %10s 点数不足" % (k, len(pts), "—", "—", "—"))
            continue
        a, b, r2, resid = f
        amp = max(abs(v) for v in resid)
        n_tot += 1
        if r2 > R2_IMPOSSIBLE:
            v = "★几乎一定读线"
            n_susp += 1
        elif r2 > R2_SUSPICIOUS:
            v = "☆可疑"
            n_susp += 1
        else:
            v = "正常"
        print("%-6s %4d %10.4f %12.6f %10.5f %s" % (k, len(pts), b, r2, amp, v))

    print()
    if n_tot:
        print("⇒ %d/%d 条曲线的 R² 超过 %.4f 阈值" % (n_susp, n_tot, R2_SUSPICIOUS))
    if n_susp == n_tot and n_tot > 0:
        print("⇒ **全部可疑 ⇒ 高度怀疑读到了拟合线而非数据点（DEC-907 型缺陷）**")
    elif n_susp > 0:
        print("⇒ **部分可疑 ⇒ 逐条核查采样位置是否落在真实标记上**")
    else:
        print("⇒ R² 分布正常，未见「读线」signature")

    print()
    print("补充检查（若能提供像素坐标）：")
    print("  · 每条曲线的 px 是否落在「竖直厚度 ≥6 px」的位置（标记）而非仅 1–3 px（线）")
    print("  · 见 scripts/pd_validate_x.py 的 thickness 方法")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
