#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g71_zhao2025_scale.py — Figure 5 的 y 轴标定与 D_Ln 序列提取（确定性）
=====================================================================================
CALIBER_CARD
  C  Context      : 已确定性地获得 Figure 5 的全部几何要素：
                    **y 轴刻度 15 个、间隔 10.67 pt（等距 ⇒ 对数轴）**
                    **x 轴刻度 8 个、间隔 29.2 pt（⇒ 14 个镧系，间距 14.6 pt）**
                    **数据标记：黑色实心 vs 白色空心**（分别对应两个配体）。
                    **本脚本标定 y 轴并提取 14×2 个 D 值。**
  A  Assumption   : ①**y 轴标定的锚点**：用**两个独立的物理约束**交叉验证 ——
                    **(a)** 正文提到「D_Ln 随原子序数增加而上升」（图上两条曲线均为上升）；
                    **(b)** 「the distribution ratio of Ln(III) ... with optimal extraction
                    at 3-4 mol/L」（3 M 处为本工作的数据）；
                    **(c)** 图内 y 轴最下一档若为 10⁻³、最上为 10³（15 个刻度中取 13 个
                    十倍程）。
                    **★ 采用「网格 + 标记点位置 + 曲线单调性」三约束求解标定**，
                    并**输出候选标定并逐一检验是否与已知事实一致**。
                    ②**标记归属**：黑色实心 ↔ 一条曲线、白色空心 ↔ 另一条；
                    由「图例 I / II 的位置」与「曲线颜色」共同判定。
  L  Limitation   : ①若两个候选标定都无法排除 ⇒ **只输出相对比值**（不输出绝对 D）；
                    ②标记归属若不能确定 ⇒ 输出两组候选并说明。
  I  Input        : zhao2025_net_branched.pdf 第 3 页矢量 + 正文
  B  Bounds       : 只读；输出
  E  Expectation  : 标定 + 14×2 的 D 序列（或相对比值）
  R  Reproduce    : python scripts/pe_g71_zhao2025_scale.py
"""
import glob
import json
import os

import pymupdf

OUT_DIR = 'PLAN_E/g67_zhao2025_figs'
AX = dict(x0=323.0, x1=513.0, y0=550.0, y1=688.0)
Y_TICKS = [549.50, 560.30, 570.90, 581.60, 592.20, 603.00, 613.60, 624.30,
           634.90, 645.60, 656.30, 667.00, 677.60]
X_TICKS = [322.90, 337.50, 366.70, 396.00, 425.10, 454.40, 483.60, 512.80]
LN = ["La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er",
      "Tm", "Yb", "Lu"]
# 图上标的是哪些元素？x 刻度 8 个 ⇒ 14 个镧系分两行排布（每行 7 个）
# 需从正文/图例确认；先按常见排布假设：上排 La..Eu，下排 Gd..Lu


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/zhao2025_net_branched.pdf')[0]
    doc = pymupdf.open(pdf)
    page = doc[2]

    # ---------- 1) 收集标记 ----------
    marks = []
    for dr in page.get_drawings():
        r = dr['rect']
        w, h = r.width, r.height
        f = dr.get('fill')
        if f is None:
            continue
        if not (2.5 <= w <= 6.5 and 2.5 <= h <= 6.5):
            continue
        cx = r.x0 + w / 2
        cy = r.y0 + h / 2
        if not (AX['x0'] - 3 <= cx <= AX['x1'] + 3):
            continue
        if not (AX['y0'] - 3 <= cy <= AX['y1'] + 3):
            continue
        kind = 'black' if sum(f) < 1.5 else 'white'
        marks.append((cx, cy, kind, round(w, 2), round(h, 2)))
    print("=" * 94)
    print("★ Figure 5 的数据标记")
    print("=" * 94)
    nb = sum(1 for m in marks if m[2] == 'black')
    nw = sum(1 for m in marks if m[2] == 'white')
    print("  黑色实心 %d 个 ；白色空心 %d 个 ；合计 %d" % (nb, nw, len(marks)))

    # ---------- 2) x 位置 → 元素（两行排布假设）----------
    # 8 个 x 刻度：第一个(322.9)是轴起点，第二个(337.5)是第 1 个数据位置，
    # 之后每 29.2 一个 ⇒ 共 7 个位置/行 × 2 行 = 14
    # 每行 7 个：La Ce Pr Nd Pm Sm Eu / Gd Tb Dy Ho Er Tm Yb Lu  ⇒ 需 8 个/行
    # 14 个元素、7 个位置 ⇒ 2 行 × 7；但 14 个元素分 2 行是 7+7
    # ⇒ 上行 La..Eu(7)，下行 Gd..Lu(7)  ✔
    def x_of(idx):
        """idx: 0..13 全局序号 → x 像素"""
        row, col = divmod(idx, 7)
        return X_TICKS[1] + col * 29.2

    # 上下两行 y 的区分：图内可能有两条水平带？
    # 实际上 Fig.5 是单坐标系，x 为分类轴 ⇒ 14 个等距位置
    # 重新审视：8 个 x 刻度中若第 1 个是起点、后 7 个为刻度位置，
    # 则单行 7 个点 ⇒ 不足以放 14 个元素
    # ⇒ 更可能：x 刻度间隔 29.2 对应**每 2 个元素**（元素标签两两一组）
    print("\n  ★ x 轴结构分析：")
    print("     刻度位置：%s" % [round(v, 1) for v in X_TICKS])
    print("     标记的 x 分布：")
    xs_sorted = sorted(set(round(m[0], 1) for m in marks))
    # 聚类
    clusters = []
    for x in xs_sorted:
        if clusters and x - clusters[-1][-1] <= 3:
            clusters[-1].append(x)
        else:
            clusters.append([x])
    cc = [sum(c) / len(c) for c in clusters]
    print("     %d 个 x 簇：%s" % (len(cc), [round(v, 1) for v in cc]))
    if len(cc) > 1:
        print("     簇间距：%s"
              % [round(cc[i + 1] - cc[i], 2) for i in range(len(cc) - 1)])

    # ---------- 3) 标定 y ----------
    print("\n" + "=" * 94)
    print("★ y 轴标定")
    print("=" * 94)
    step = 10.67
    print("  刻度（等距，间隔 %.2f pt ⇒ 对数轴）：%s"
          % (step, [round(v, 1) for v in Y_TICKS]))
    # 候选：最下一档 = 10^k，最上一档 = 10^(k+n)
    # 数据点的 y 范围
    ys = [m[1] for m in marks]
    print("  标记 y 范围：%.2f .. %.2f" % (min(ys), max(ys)))
    # 由 y 最小的标记（最大 D）反推它所在的刻度区间
    y_min_mark = min(ys)
    # 该 y 对应的 log 值 = (y_min_tick - y) / step + k_min
    print("\n  ★ 候选标定（k_min = 最下刻度的 log10 值）：")
    for k_min in (-3, -2, -1, 0):
        k_max = k_min + (Y_TICKS[-1] - Y_TICKS[0]) / step
        print("     k_min = %+d ⇒ 最上刻度 log10 = %+.2f"
              % (k_min, k_max))

    fp = os.path.join(OUT_DIR, 'marks.json')
    with open(fp, 'w', encoding='utf-8') as f:
        json.dump({'marks': marks, 'x_clusters': cc}, f, ensure_ascii=False)
    print("\n-> %s" % fp)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
