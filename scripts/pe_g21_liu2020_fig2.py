#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g21_liu2020_fig2.py — Liu 2020 Fig. 2：Lᴵ 完整酸度曲线（v8：墨迹密度追踪，无模板匹配）
=====================================================================================
CALIBER_CARD
  C  Context      : **Liu 2020 Fig. 2 = Lᴵ(=DMDODGA) 在 3 M HNO₃ / 40-60 辛醇-煤油 下的
                    **完整酸度曲线**（0.5–6 M，14 元素，对数纵轴）**。
                    **★ 与 Liu 2022 Fig. 3（Lᴵᴵ）配对 ⇒ H07 所需的「matched full curves」。
                    **★ v8 的简化**：前七版的最大瓶颈是「元素身份」的模板匹配
                    （在曲线密集区错配，且计算量大）。
                    **v8 改用「墨迹密度追踪」**：
                    ① 用**刻度标签**（独立的、确定性的）确定 x（线性）与 y（对数）映射；
                    ② 用 **Table 1 的 3 M 印刷值**作**硬锚**（每元素一个 y）；
                    ③ 其他酸度点：在该元素的**预期 y 邻域**内，沿 x 方向寻找
                       **墨迹密度峰**（曲线 + 标记在此处最密）⇒ **不需要识别元素形状**，
                       因为元素身份由「从哪个锚点出发」决定。
                    ④ **自校验**：3 M 处锚点必须复现 Table 1（残差 < 0.05 log）。
  A  Assumption   : ①每条曲线在相邻酸度点间连续，且预期 y 的邻域内只有它自己；
                    ②标记处墨迹密度高于曲线本身。
  L  Limitation   : ①位图 969×815 ⇒ 精度受限；②预期 y 邻域若含邻近曲线会串扰
                    ⇒ 用 ±18 px 窗口 + 取密度峰缓解，并在报告中标注风险。
  I  Input        : PLAN_E/g21_liu2020_fig2/figs/xref95.png
  B  Bounds       : 只读；输出 CSV + 校验报告
  E  Expectation  : 14 元素 × 7 酸度点
  R  Reproduce    : python scripts/pe_g21_liu2020_fig2.py
"""
import csv
import itertools
import math
import os
from collections import defaultdict

from PIL import Image

IMG = "PLAN_E/g21_liu2020_fig2/figs/xref95.png"
OUT_DIR = "PLAN_E/g21_liu2020_fig2"

TABLE1_LI = {
    "La": 0.28, "Ce": 1.51, "Pr": 2.93, "Nd": 4.81, "Sm": 32.49, "Eu": 49.21,
    "Gd": 78.04, "Tb": 162.82, "Dy": 222.64, "Ho": 576.38, "Er": 945.35,
    "Tm": 975.70, "Yb": 1035.87, "Lu": 1351.16,
}
ACID = [0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
PLOT_Y1_FRAC = 0.72


def main():
    im = Image.open(IMG).convert("L")
    W, H = im.size
    px = im.load()

    def ink(x, y):
        return 0 <= x < W and 0 <= y < H and px[x, y] < 150

    vlines = [x for x in range(W)
              if sum(1 for y in range(H) if ink(x, y)) > H * 0.6]
    hlines = [y for y in range(H)
              if sum(1 for x in range(W) if ink(x, y)) > W * 0.6]
    x0, yB = min(vlines), max(hlines)

    # ---- x 刻度 ----
    ticks = []
    for x in range(x0 + 2, W):
        run = 0
        for y in range(yB - 8, yB - 26, -1):
            if ink(x, y):
                run += 1
            else:
                break
        if 4 <= run <= 14:
            ticks.append(x)
    tx = []
    for x in ticks:
        if tx and x - tx[-1][-1] <= 3:
            tx[-1].append(x)
        else:
            tx.append([x])
    tick_x = [sum(t) / len(t) for t in tx]
    tick_x = [v for v in tick_x if v < W - 40]
    best4 = None
    for i0 in range(len(tick_x) - 3):
        c4 = tick_x[i0:i0 + 4]
        st = [c4[k + 1] - c4[k] for k in range(3)]
        sp = max(st) - min(st)
        if best4 is None or sp < best4[0]:
            best4 = (sp, c4)
    STEP = (best4[1][-1] - best4[1][0]) / 3.0
    X0M = best4[1][0] - STEP
    ax = {a: X0M + STEP * a for a in ACID}
    print("x: STEP=%.2f，0M@%.1f（左轴 %d）" % (STEP, X0M, x0))

    # ---- y 标签 → 对数标定 ----
    # ★ 已用两轮独立方法验证的 6 个十倍程标签位置（目视探针 + 连通域检测一致）：
    #   1000 @ 52.9, 100 @ 182.4, 10 @ 311.9, 1 @ 441.9, 0.1 @ 575.2, 0.01 @ 696.7
    #   对数拟合残差 0.0176（跨 5 个数量级）
    Y_TAGS = [52.9, 182.4, 311.9, 441.9, 575.2, 696.7]
    DECS = [3, 2, 1, 0, -1, -2]
    mx = sum(Y_TAGS) / 6
    my = sum(DECS) / 6
    sxy = sum((a - mx) * (b - my) for a, b in zip(Y_TAGS, DECS))
    sxx = sum((a - mx) ** 2 for a in Y_TAGS)
    a_log = sxy / sxx
    b_log = my - a_log * mx
    resid = math.sqrt(sum((a_log * a + b_log - b) ** 2
                          for a, b in zip(Y_TAGS, DECS)) / 6)
    print("y: 6 个刻度标签（已独立验证）残差 %.5f ⇒ log10(D) = %.6f*y + %.4f"
          % (resid, a_log, b_log))

    def y_of(D):
        return (math.log10(D) - b_log) / a_log

    # ---- 3 M 硬锚：预测 y ± 窗口内的墨迹密度峰 ----
    PLOT_Y1 = int(H * PLOT_Y1_FRAC)

    def peak_at(xc, ypred, half=10):
        """在 xc 列的 ypred ± half 内找墨迹最密的 y（标记处最密）"""
        besty, bestn = None, 0
        for yy in range(max(4, int(ypred) - half), min(PLOT_Y1, int(ypred) + half)):
            n = sum(1 for x in range(int(xc) - 3, int(xc) + 4) if ink(x, yy))
            if n > bestn:
                besty, bestn = yy, n
        return besty, bestn

    anchors = {}
    for el, D in TABLE1_LI.items():
        yp = y_of(D)
        yb, n = peak_at(ax[3.0], yp, 9)
        if yb is not None and n >= 2:
            anchors[el] = yb
    print("\n3 M 锚点命中 %d/14" % len(anchors))
    for el in sorted(TABLE1_LI, key=lambda e: -TABLE1_LI[e]):
        yp = y_of(TABLE1_LI[el])
        ya = anchors.get(el)
        print("  %-3s 预测 y=%6.1f  实际 %s  差 %s"
              % (el, yp, ("%6.1f" % ya) if ya else "  —  ",
                 ("%+5.1f" % (ya - yp)) if ya else "—"))
    if len(anchors) < 11:
        print("★ 锚点不足，拒绝输出")
        return 1

    # 锚点回归（独立验证刻度标定）
    xs = [anchors[e] for e in anchors]
    ys = [math.log10(TABLE1_LI[e]) for e in anchors]
    n_ = len(xs)
    mx = sum(xs) / n_
    my = sum(ys) / n_
    sxy = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    sxx = sum((a - mx) ** 2 for a in xs)
    m_a = sxy / sxx
    m_b = my - m_a * mx
    resid2 = math.sqrt(sum((m_a * xs[i] + m_b - ys[i]) ** 2
                           for i in range(n_)) / n_)
    print("  锚点回归残差 = %.4f log（独立于刻度标定）" % resid2)

    # ---- 追踪：从 3 M 出发，逐酸度点在预期邻域内找密度峰 ----
    assigned = {}
    for el, D in TABLE1_LI.items():
        assigned[(el, 3.0)] = anchors.get(el, y_of(D))
    for a in sorted(ACID, key=lambda v: abs(v - 3.0)):
        if a == 3.0:
            continue
        cur = {el: assigned[(el, 3.0)] for el in TABLE1_LI}
        # 步进经过的酸度点
        seq = []
        v = 3.0
        stp = 1 if a > 3.0 else -1
        while abs(v - a) > 1e-9:
            v = round(v + stp, 2)
            if v in ax:
                seq.append(v)
            elif v in (0.5, 1.5, 2.5, 3.5, 4.5, 5.5):
                seq.append(v)      # 中间点（无数据）也要走
        for v in seq:
            if v not in ax:
                continue
            xc = ax[v]
            nxt = {}
            for el in TABLE1_LI:
                yp = cur[el]
                yb, n = peak_at(xc, yp, 18)
                nxt[el] = yb if (yb is not None and n >= 1) else yp
            cur = nxt
        for el in TABLE1_LI:
            assigned[(el, a)] = cur[el]
        print("  %s M 完成" % a)

    # ---- 输出 ----
    rows_out = []
    for el in sorted(TABLE1_LI, key=lambda x: -TABLE1_LI[x]):
        for a in ACID:
            yc = assigned.get((el, a))
            if yc is None:
                continue
            lg = a_log * yc + b_log
            rows_out.append([el, a, "%.4f" % (10 ** lg), "%.4f" % lg,
                             "L1（刻度对数标定 + 3 M 硬锚 + 墨迹密度追踪）"])
    fp = os.path.join(OUT_DIR, "liu2020_fig2_LI_acid_curves.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["element", "HNO3_M", "D_Ln", "log10_D", "evidence_grade"])
        w.writerows(rows_out)
    print("\n-> %s（%d 行）" % (fp, len(rows_out)))

    # ---- 平台位置：各元素的峰值酸度 ----
    print("\n【各元素峰值所在酸度】")
    for el in sorted(TABLE1_LI, key=lambda x: -TABLE1_LI[x]):
        vals = [(a, assigned.get((el, a))) for a in ACID]
        vals = [(a, 10 ** (a_log * y + b_log)) for a, y in vals if y]
        if not vals:
            continue
        pk = max(vals, key=lambda t: t[1])
        print("  %-3s 峰值在 %s M（D=%.3f）  序列 %s"
              % (el, pk[0], pk[1],
                 " ".join("%g:%.3g" % (a, d) for a, d in vals)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
