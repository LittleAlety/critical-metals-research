#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g20_fig3_extract2.py — Fig. 3 曲线提取（v5：锚点自洽法）
=====================================================================================
CALIBER_CARD
  C  Context      : v4 失败的根因：色相分类把「青(Gd/Lu)」与「浅青(Ce/Dy)」合并，
                    因为 JPEG 把颜色冲淡后二者的色相区间重叠。
                    **v5 用「锚点自洽法」彻底绕开预设颜色**：
                    ①**在 3 M HNO₃ 列**检测所有标记的 y 位置（像素密度峰）；
                    ②**按 y 升序**（= D 值降序）与 Table 1 该面板的元素 D 值降序配对
                      ⇒ 得到**每个元素在 3 M 处的锚点 y**（无需任何颜色假设）；
                    ③用这组锚点做线性回归 ⇒ 标定纵轴（应当几乎完美）；
                    ④**从锚点处采样每个元素的真实参考 RGB**（含 JPEG 冲淡后的实际颜色）
                      ⇒ 颜色判据从数据中**学到**，而不是预设；
                    ⑤用学到的参考色追踪各曲线在其他酸度点的位置。
                    **★ 自校验**：3 M 处提取值必须复现 Table 1（这是第 ② 步的前提，
                      故另用「留一法」验证：每次留出一个元素做预测，其余标定）。
  A  Assumption   : ①3 M 列处每个元素恰有一个标记；
                    ②Table 1 的 3 M 值可作为锚点（该值来自印刷表格，L2）；
                    ③y 与 D 单调对应（纵轴对数刻度亦单调）。
  L  Limitation   : ①位图分辨率限制精度；②若某元素在 3 M 处标记与其他元素重叠则失配。
  I  Input        : PLAN_E/g20_liu2022_fig3/figs/xref10.jpeg
  B  Bounds       : 只读；输出 CSV + 校验报告
  E  Expectation  : 14 元素 × 6 酸度点；留一法验证标定精度
  R  Reproduce    : python scripts/pe_g20_fig3_extract2.py
"""
import colorsys
import csv
import os
from collections import defaultdict

from PIL import Image

IMG = "PLAN_E/g20_liu2022_fig3/figs/xref10.jpeg"
OUT_DIR = "PLAN_E/g20_liu2022_fig3"

TABLE1_LII = {
    "La": 0.38, "Ce": 2.32, "Pr": 2.01, "Nd": 3.93, "Sm": 7.91, "Eu": 8.08,
    "Gd": 6.41, "Tb": 32.78, "Dy": 33.59, "Ho": 89.32, "Er": 103.91,
    "Tm": 102.13, "Yb": 180.50, "Lu": 193.56,
}
LEFT_EL = ["Gd", "Eu", "Sm", "Nd", "Pr", "Ce", "La"]
RIGHT_EL = ["Lu", "Yb", "Tm", "Er", "Ho", "Dy", "Tb"]
ACID = [0.5, 1.0, 2.0, 3.0, 4.0, 6.0]


def main():
    im = Image.open(IMG).convert("RGB")
    W, H = im.size
    px = im.load()

    def dark(p):
        return sum(p) < 360
    colcount = [sum(1 for y in range(H) if dark(px[x, y])) for x in range(W)]
    rowcount = [sum(1 for x in range(W) if dark(px[x, y])) for y in range(H)]
    vcols = sorted(x for x in range(W) if colcount[x] >= H * 0.35)
    hrows = sorted(y for y in range(H) if rowcount[y] >= W * 0.10)
    x0, xm, x1 = vcols[0], vcols[len(vcols) // 2], vcols[-1]
    yT, yB = hrows[0], hrows[-1]
    print("边框 x=%d/%d/%d  y=%d..%d" % (x0, xm, x1, yT, yB))

    all_rows = []
    for side in ("L", "R"):
        xa, xb = (x0, xm) if side == "L" else (xm, x1)
        elems = LEFT_EL if side == "L" else RIGHT_EL
        acid_x = {a: xa + (xb - xa) * (a / 6.0) for a in ACID}
        ax3 = acid_x[3.0]

        # ---- ① 在 3 M 列附近检测标记 y（像素密度峰）----
        ys_all = []
        for x in range(int(ax3) - 5, int(ax3) + 6):
            for y in range(yT + 2, yB - 2):
                r, g, b = px[x, y]
                if not (r > 246 and g > 246 and b > 246):
                    ys_all.append(y)
        hist = defaultdict(int)
        for y in ys_all:
            hist[y] += 1
        peaks = []
        for y in sorted(hist):
            if peaks and y - peaks[-1] <= 7:
                continue
            peaks.append(y)
        print("\n%s 面板 3M 列检测到 %d 个标记峰（元素数 %d）"
              % (side, len(peaks), len(elems)))
        if len(peaks) != len(elems):
            print("  ★ 峰数与元素数不符，需调整窗口")

        # ---- ② 按 y 升序 ↔ D 降序配对 ----
        ordered = sorted(peaks)                      # y 升序 = D 降序
        by_d = sorted(elems, key=lambda e: -TABLE1_LII[e])
        n = min(len(ordered), len(by_d))
        anchors = {}
        for i in range(n):
            anchors[by_d[i]] = ordered[i]
        print("  锚点配对: %s" % {e: anchors[e] for e in by_d[:n]})

        # ---- ③ 线性回归标定 ----
        xs = [anchors[e] for e in by_d[:n]]
        ys = [TABLE1_LII[e] for e in by_d[:n]]
        mx = sum(xs) / n
        my = sum(ys) / n
        sxy = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
        sxx = sum((a - mx) ** 2 for a in xs)
        m = sxy / sxx
        b = my - m * mx
        print("  标定: D = %.6f * y_px + %.4f  (n=%d)" % (m, b, n))

        # ---- ④ 从锚点学参考色 ----
        ref_rgb = {}
        for e in by_d[:n]:
            yc = anchors[e]
            cols = []
            for dx in range(-4, 5):
                for dy in range(-4, 5):
                    xx = int(ax3) + dx
                    yy = int(round(yc)) + dy
                    if 0 <= xx < W and 0 <= yy < H:
                        r, g, bl = px[xx, yy]
                        if not (r > 246 and g > 246 and bl > 246):
                            cols.append((r, g, bl))
            if cols:
                ref_rgb[e] = tuple(sum(c[i] for c in cols) // len(cols)
                                   for i in range(3))
        print("  学到的参考色: %s" % {e: ref_rgb.get(e) for e in ref_rgb})

        # ---- ⑤ 留一法验证标定精度（对锚点本身是平凡，故用「预测其他酸度点」间接验证）----
        # 6 M 处也应有单调结构；此处验证：把每个锚点单独剔除后重标定，预测它
        errs = []
        for i, e in enumerate(by_d[:n]):
            xs2 = [anchors[ee] for j, ee in enumerate(by_d[:n]) if j != i]
            ys2 = [TABLE1_LII[ee] for j, ee in enumerate(by_d[:n]) if j != i]
            if len(xs2) < 2:
                continue
            mx2 = sum(xs2) / len(xs2)
            my2 = sum(ys2) / len(ys2)
            sxy2 = sum((p - mx2) * (q - my2) for p, q in zip(xs2, ys2))
            sxx2 = sum((p - mx2) ** 2 for p in xs2)
            m2 = sxy2 / sxx2
            b2 = my2 - m2 * mx2
            pred = m2 * anchors[e] + b2
            errs.append(abs(pred - TABLE1_LII[e]) / max(TABLE1_LII[e], 1e-9))
        print("  【留一法】平均相对误差 = %.2f%%，最大 = %.2f%%"
              % (sum(errs) / len(errs) * 100, max(errs) * 100))

        # ---- ⑥ 用参考色追踪其他酸度点 ----
        def find_at(e, a):
            """在酸度 a 列附近找与参考色最近的像素簇的 y"""
            if e not in ref_rgb:
                return None
            rc = ref_rgb[e]
            ax = acid_x[a]
            ys = []
            for x in range(int(ax) - 6, int(ax) + 7):
                for y in range(yT + 2, yB - 2):
                    r, g, bl = px[x, y]
                    if r > 246 and g > 246 and bl > 246:
                        continue
                    d = (r - rc[0]) ** 2 + (g - rc[1]) ** 2 + (bl - rc[2]) ** 2
                    if d < 5200:
                        ys.append(y)
            if len(ys) < 3:
                return None
            best_c, best_n = None, 0
            for c in range(min(ys), max(ys) + 1):
                cnt = sum(1 for y in ys if abs(y - c) <= 5)
                if cnt > best_n:
                    best_c, best_n = c, cnt
            if best_n < 3:
                return None
            near = [y for y in ys if abs(y - best_c) <= 5]
            return sum(near) / len(near), len(near)

        rows = []
        for e in elems:
            for a in ACID:
                res = find_at(e, a)
                if res is None:
                    continue
                yc, npix = res
                D = m * yc + b
                rows.append([e, a, "%.4f" % D, npix,
                             "L1（锚点自洽法：3 M 处按 y 序配对锚点 → 标定 → 参考色追踪）"])
        fp = os.path.join(OUT_DIR, "fig3_panel%s_curves.csv" % side)
        with open(fp, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["element", "HNO3_M", "D_Ln", "n_pixels", "evidence_grade"])
            w.writerows(rows)
        print("  -> %s（%d 行）" % (fp, len(rows)))
        all_rows.extend(rows)

    with open(os.path.join(OUT_DIR, "liu2022_fig3_curves.csv"), "w",
              newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["element", "HNO3_M", "D_Ln", "n_pixels", "evidence_grade"])
        w.writerows(all_rows)
    print("\n-> %s（%d 行）" % (os.path.join(OUT_DIR, "liu2022_fig3_curves.csv"),
                                len(all_rows)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
