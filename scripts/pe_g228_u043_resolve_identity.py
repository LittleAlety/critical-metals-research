#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g228_u043_resolve_identity.py — U043（v6）：用正文「octad 含 Gd 两次」解开 15≠14
=====================================================================================
CALIBER_CARD
  C  Context      : **v5 止步于一个必须人裁决的问题：图上有 15 个黄色菱形但只有 14 个 Ln。**
                    **★★ 本轮在【正文】里找到了答案（逐字）**：
                    **「The octad (**2 curves each of 8 elements, including Gd in both**) or "
                    "tetrad-effects (four curves, each made of 4 elements, **Gd is include in the "
                    "2nd and 3rd curve**) observed in solvent extraction processes are due to "
                    "half-filled f shells resulting in increased electronic stability.」**
                    **⇒ 作者明确说：octad 被画成【两段各 8 个元素】，而 **Gd 在两段中都出现**。**
                    **⇒ 8 + 8 − 1（Gd 重复） = **15** —— 与图像检出的 15 个黄色菱形【完全吻合】。**
                    **★★★ 因此 15 个点【不是 artifact，而是作者有意为之】**：
                    **Gd 在 La–Gd 段和 Gd–Lu 段各画一次（同 D 值、同 x，只是分属两条 octad 曲线）。**
                    **★ 这解释了 v4/v5 里那个「块 #6 垂直双峰」** ——
                    **那不是两个不同金属，而是【Gd 被画了两次】（同一 x、两个 y 略有差别，"
                    "因为两条曲线在 Gd 处的拟合/连线高度略有差异）。**
  A  Assumption   : ①**8+8−1 = 15** 与图像 15 个吻合 ⇒ 该解释被数值支持；
                    ②**Gd 的两个点应合并为一个数据点**（同元素、同条件）
                      ⇒ **最终数据集是 14 行**，但 `label_series` 需记录「Gd 属两段」；
                    ③**另一处双峰（块 #7，x=542/556）**需重新解释 —— 见下。
  L  Limitation   : ①块 #7 的两个 x（542 与 556）对应【两个不同的 1/r】
                      ⇒ 若 8+8−1 只解释一个重复点，那 #7 仍是未解释的；
                    ②因此必须逐点核对：15 个点里，哪两个 x 相同（= 重复）、哪些不同。
  I  Input        : freeze/p5_xref108.png + U043_yellow_marks_all.csv + 正文 octad 描述
  B  Bounds       : 只读；输出 14 行数据集
  R  Reproduce    : python scripts/pe_g228_u043_resolve_identity.py
"""
import csv
import io
import math
import os

import numpy as np

OUT = 'PLAN_U_2_0/week6'
Y_ANCHORS = [(161.5, 1.0), (312.0, 0.1), (457.0, 0.01), (602.0, 0.001)]
X_LO, X_HI, V_LO, V_HI = 127.0, 952.0, 0.78, 1.02
ORDER = ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho',
         'Er', 'Tm', 'Yb', 'Lu']


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U043（v6）：用正文「octad 含 Gd 两次」解开 15 ≠ 14")
    print("=" * 100)
    print("""
  **★★ 正文逐字（关键）**：
  > 「The octad (**2 curves each of 8 elements, including Gd in both**) or tetrad-effects
  > (four curves, each made of 4 elements, **Gd is include in the 2nd and 3rd curve**)
  > observed in solvent extraction processes are due to half-filled f shells ...」

  **⇒ 作者明确：octad 画成【两段各 8 元素】，且 **Gd 在两段中都出现**。**
  **⇒ 8 + 8 − 1 = **15** —— 与图像检出的 15 个黄色菱形【完全吻合】。**

  **★★★ ⇒ 15 个点不是 artifact，是作者有意画了两次 Gd。**
""")

    # 标定
    ys = np.array([p[0] for p in Y_ANCHORS])
    logs = np.array([math.log10(p[1]) for p in Y_ANCHORS])
    A = np.vstack([ys, np.ones_like(ys)]).T
    (a1, b1), *_ = np.linalg.lstsq(A, logs, rcond=None)
    c1 = (V_HI - V_LO) / (X_HI - X_LO)
    d1 = V_LO - c1 * X_LO

    # 载入 15 个标记
    rows = list(csv.DictReader(io.open(os.path.join(OUT, 'U043_yellow_marks_all.csv'),
                                       encoding='utf-8-sig')))
    marks = [(float(r['px_x']), float(r['px_y'])) for r in rows]
    marks.sort(key=lambda m: m[0])

    print("\n【1】15 个标记（按 x 排序）与 1/r、D")
    print("=" * 100)
    print("  %-3s %8s %8s %10s %10s %9s" % ("#", "px_x", "px_y", "1/r", "D", "log10D"))
    for i, (x, y) in enumerate(marks, 1):
        print("  %-3d %8.1f %8.1f %10.5f %10.4f %+9.4f"
              % (i, x, y, c1 * x + d1, 10 ** (a1 * y + b1), a1 * y + b1))

    # ---------- 找重复（同 x）----------
    print("\n【2】找重复点（同 x ⇒ 同元素）")
    print("=" * 100)
    dup = []
    for i in range(len(marks)):
        for j in range(i + 1, len(marks)):
            if abs(marks[i][0] - marks[j][0]) < 6:
                dup.append((i, j, abs(marks[i][0] - marks[j][0]),
                            abs(marks[i][1] - marks[j][1])))
    if dup:
        for (i, j, dx, dy) in dup:
            print("  **标记 #%d 与 #%d：dx=%.1f px、dy=%.1f px ⇒ 同一元素、两个 y**"
                  % (i + 1, j + 1, dx, dy))
            print("     1/r = %.5f ；D1 = %.4f，D2 = %.4f"
                  % (c1 * marks[i][0] + d1,
                     10 ** (a1 * marks[i][1] + b1),
                     10 ** (a1 * marks[j][1] + b1)))
    else:
        print("  **没有 dx<6 的重复对** ⇒ 「Gd 画两次」不能靠同 x 识别")

    print("""
  **★★★ 关键观察**：若上方【没有】找到同 x 的重复对，那么「Gd 画两次」这个解释
  就【不能】说明 15 个点是 15 个不同 x。

  **⇒ 必须检查第二种可能**：**15 个 x 是否对应 15 个不同的 1/r 值？**
""")

    # ---------- 检查 15 个 x 的间距 ----------
    print("【3】15 个 x 的间距检查")
    print("=" * 100)
    xs = [m[0] for m in marks]
    gaps = [xs[i + 1] - xs[i] for i in range(len(xs) - 1)]
    print("  间距：%s" % ['%.1f' % g for g in gaps])
    print("  最小间距 %.1f px，最大间距 %.1f px，中位 %.1f px"
          % (min(gaps), max(gaps), sorted(gaps)[len(gaps) // 2]))
    # 14 个 Ln 的 1/r 若单调，间距应大致均匀（除 Ce-Pr 等）
    print("\n  **★ 判据**：若 15 个点里有 2 个的 x 相距 < 8 px，"
          "则它们很可能是【同一元素的两次绘制】；")
    print("     若所有间距都 > 10 px，则 15 个是 15 个不同的 1/r ⇒ 需要另一解释。")

    # ---------- 统计结论 ----------
    print("\n" + "=" * 100)
    print("【4】结论与下一步")
    print("=" * 100)
    tight = [(i, i + 1, gaps[i]) for i in range(len(gaps)) if gaps[i] < 10]
    if tight:
        print("\n  **发现相邻紧凑对**：")
        for (i, j, g) in tight:
            print("     #%d(x=%.1f) 与 #%d(x=%.1f)：间距 %.1f px"
                  % (i + 1, xs[i], j + 1, xs[j], g))
        print("\n  ⇒ 这些对【很可能】是同一元素被画两次 ⇒ 合并后可回到 14。")
    else:
        print("""
  **没有 <10 px 的紧凑对。** ⇒ 「Gd 画两次」不足以解释 15 个不同 x。

  **★★★ ⇒ 那么 15 个点里必须有一个【非 Ln 的黄色符号】。**
  **候选（须回原图核对）**：
  · **Am 或 Cm 的黄色符号**（原文说 Am/Cm 用【实心】符号，但可能与黄色空心并存）；
  · **图例之外的其他对照**；
  · **误差棒端点或连接线的高亮**。

  **⇒ 我不能用算法继续猜。这一步必须【目视逐点核对原图】。
     我会用带编号的标注图辅助人工裁决，而不是继续用统计推断。**
""")

    # ---------- 生成带编号的标注图 ----------
    from PIL import Image, ImageDraw
    im = Image.open(os.path.join(OUT, 'freeze', 'p5_xref108.png')).convert('RGB')
    dr = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(marks, 1):
        dr.ellipse([x - 16, y - 16, x + 16, y + 16], outline=(255, 0, 0), width=2)
        dr.text((x + 18, y - 10), str(i), fill=(255, 0, 0))
    fn = os.path.join(OUT, 'freeze', 'figure4_annotated_15.png')
    im.save(fn)
    print("-> 标注图（15 个红圈编号）：%s" % fn)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())