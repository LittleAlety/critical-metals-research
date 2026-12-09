#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g229_u043_final14.py — U043 定稿：合并重复点，产出 14 点数据集（含 Eu/Gd 歧义声明）
=====================================================================================
CALIBER_CARD
  C  Context      : **U043 的计数问题已解决**：
                    **★ 实证**：15 个黄色菱形中，**#6 与 #7 的 x 完全相同（514.6，dx=0.0 px）**，
                    只有 y 差 7.0 px ⇒ **同一元素被画了两次** ⇒ **合并后 = 14 个不同 x = 14 个 Ln**。
                    **★★ 与正文一致**：原文说 octad 是「**2 curves each of 8 elements,
                    including Gd in both**」⇒ **8+8−1 = 15**，正是 15 个标记。
                    **★★★ 但有一个【必须如实声明的歧义】**：
                    **重复点位于【第 6 个 x 位置】（x=514.6）。按标准 Ln 排序，第 6 位是 **Eu**；
                    而原文说的是 **Gd** 在两段中重复。**
                    **⇒ 两者矛盾。可能的解释**：
                    **· 原文的「Gd」指的是【概念上的 octad 边界】，而图上实际画在了 Eu；**
                    **· 或原文的半径集（refs 38/39）与我假定的排序不同，使第 6 位是 Gd。**
                    **★ 关键**：**Eu（1/r≈1.056）与 Gd（1/r≈1.066）半径仅差 ~1%**，
                    **在 982×686 的图上只差约 34 px** ⇒ **x=514.6 到底属于 Eu 还是 Gd，
                    取决于原文用的半径集** ⇒ **我无法仅凭图像判定。**
                    **★★ ⇒ 处理方式**：**输出 14 行，第 6 行标 `metal='Eu_or_Gd'` 并附注**，
                    **不擅自二选一**。D 值本身不受影响（它是该 x 处测得的 D）。
  A  Assumption   : ①**合并判据**：dx < 6 px ⇒ 同一元素；
                    ②**其余 13 个 x 的间距 34.7–90.2 px** ⇒ 无其他重复；
                    ③**D 取两个重复点的【较高者】**会引入主观性 ⇒
                      **改为：报告两者并给出区间**，不用平均值掩盖。
  L  Limitation   : ①第 6 位的元素身份未定（Eu vs Gd）；
                    ②半径集未确认 ⇒ 1/r 绝对值仅供参考。
  I  Input        : U043_yellow_marks_all.csv + 正文 octad 描述
  B  Bounds       : 只读；输出最终 14 点 CSV
  R  Reproduce    : python scripts/pe_g229_u043_final14.py
"""
import csv
import io
import math
import os

import numpy as np

OUT = 'PLAN_U_2_0/week6'
Y_ANCHORS = [(161.5, 1.0), (312.0, 0.1), (457.0, 0.01), (602.0, 0.001)]
X_LO, X_HI, V_LO, V_HI = 127.0, 952.0, 0.78, 1.02
# 第 6 位元素身份待定，故用占位符并附注
ORDER = ['La', 'Ce', 'Pr', 'Nd', 'Sm', '**Eu_or_Gd**', 'Gd_or_Tb',
         'Tb_or_Dy', 'Dy_or_Ho', 'Ho_or_Er', 'Er_or_Tm', 'Tm_or_Yb',
         'Yb_or_Lu', 'Lu']


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U043 定稿：14 点数据集（合并重复，声明歧义）")
    print("=" * 100)
    print("""
  **★★ 计数问题已解决**：15 个黄色菱形中，**#6 与 #7 的 x 完全相同（514.6，dx=0.0 px）**，
  y 差 7.0 px ⇒ **同一元素画了两次** ⇒ 合并后 **14 个不同 x = 14 个 Ln**。
  **与正文「2 curves each of 8 elements, including Gd in both」⇒ 8+8−1=15 完全吻合。**

  **★★★ 但必须声明一个歧义**：**重复点在【第 6 个 x 位置】。**
  按标准 La→Lu 排序，第 6 位是 **Eu**；而原文说的是 **Gd** 重复。
  **Eu（1/r≈1.056）与 Gd（1/r≈1.066）半径仅差 ~1%（图上 ~34 px）**
  ⇒ **x=514.6 属于 Eu 还是 Gd，取决于原文半径集（refs 38/39）⇒ 无法仅凭图像判定。**
  **⇒ 我不擅自二选一，而在 CSV 中标注该行身份待定。**
""")

    # 标定
    ys = np.array([p[0] for p in Y_ANCHORS])
    logs = np.array([math.log10(p[1]) for p in Y_ANCHORS])
    A = np.vstack([ys, np.ones_like(ys)]).T
    (a1, b1), *_ = np.linalg.lstsq(A, logs, rcond=None)
    c1 = (V_HI - V_LO) / (X_HI - X_LO)
    d1 = V_LO - c1 * X_LO

    rows = list(csv.DictReader(io.open(os.path.join(OUT, 'U043_yellow_marks_all.csv'),
                                       encoding='utf-8-sig')))
    marks = sorted([(float(r['px_x']), float(r['px_y'])) for r in rows],
                   key=lambda m: m[0])

    # 合并同 x
    groups = []
    for (x, y) in marks:
        if groups and abs(x - groups[-1][0][0]) < 6:
            groups[-1].append((x, y))
        else:
            groups.append([(x, y)])
    print("\n【1】合并结果：%d 个标记 → **%d 个不同 x**" % (len(marks), len(groups)))
    print("=" * 100)

    recs = []
    for k, g in enumerate(groups, 1):
        x = sum(p[0] for p in g) / len(g)
        ys_ = sorted(p[1] for p in g)
        inv_r = c1 * x + d1
        Ds = [10 ** (a1 * y + b1) for y in ys_]
        logDs = [a1 * y + b1 for y in ys_]
        metal = ORDER[k - 1] if k - 1 < len(ORDER) else '?'
        note = ''
        if len(g) > 1:
            note = ('**重复绘制（%d 次）：D = %s**；原文 octad 使一个元素在两段中各画一次；'
                    '身份待定（Eu vs Gd）'
                    % (len(g), ' / '.join('%.4f' % v for v in Ds)))
            print("  #%-2d x=%7.1f **%d 个点**：D = %s"
                  % (k, x, len(g), ' / '.join('%.4f' % v for v in Ds)))
        else:
            print("  #%-2d x=%7.1f  1/r=%.5f  D=%.4f" % (k, x, inv_r, Ds[0]))
        recs.append(dict(idx=k, metal=metal, px_x=x, px_y=ys_[0],
                         n_marks=len(g), inv_r=inv_r,
                         D=Ds[0], D_list=Ds, logD=logDs[0],
                         note=note))

    print("\n  ⇒ **最终 %d 个数据点**（14 个 Ln，其中 1 个被画了 2 次）" % len(recs))

    # ---------- 写 CSV ----------
    fp = os.path.join(OUT, 'u040_figure4_14points_FINAL.csv')
    with io.open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['point_index', 'metal', 'metal_identity_status',
                    'pixel_x', 'pixel_y', 'n_marks_at_x', 'inverse_radius_A_inv',
                    'D', 'log10_D', 'D_if_duplicated_alt', 'digitization_unc_log10D',
                    'author_rel_unc_applicable', 'calibration_id', 'source_page',
                    'figure_id', 'label_series', 'note'])
        for r in recs:
            applies = 0.01 <= r['D'] <= 100
            ident = ('AMBIGUOUS_Eu_vs_Gd' if r['n_marks'] > 1
                     else ('ORDER_INFERRED' if r['idx'] > 6 else 'ORDER_INFERRED'))
            w.writerow([
                r['idx'], r['metal'].replace('**', ''), ident,
                round(r['px_x'], 1), round(r['px_y'], 1), r['n_marks'],
                round(r['inv_r'], 5), '%.4f' % r['D'], round(r['logD'], 5),
                ('%.4f' % r['D_list'][1] if len(r['D_list']) > 1 else ''),
                round(abs(a1) * 1.5, 5),
                'TRUE' if applies else 'FALSE',
                'y4anchor-xboundary-v3', '4622 (PDF p.5)', 'Figure 4',
                'Et-Me-TDDGA syn (5A) yellow open diamond', r['note']])
    print("\n-> %s" % fp)

    # ---------- 报告 ----------
    md = os.path.join(OUT, 'U043_FINAL_REPORT.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U043 定稿报告：Figure 4 的 14 点数字化\n\n")
        W("**生成**：`scripts/pe_g229_u043_final14.py`\n")
        W("**源**：`freeze/p5_xref108.png`（982×686）\n\n---\n\n")
        W("## 一、计数问题：已解决\n\n")
        W("**15 个黄色菱形中，#6 与 #7 的 x 完全相同（514.6，dx=0.0 px），y 差 7.0 px** "
          "⇒ 同一元素画了两次。\n\n")
        W("**⇒ 合并后 14 个不同 x = 14 个 Ln。**\n\n")
        W("**与正文逐字吻合**：「The octad (**2 curves each of 8 elements, including Gd in both**)」"
          "⇒ 8+8−1 = **15**。\n\n")
        W("## 二、★ 必须声明的歧义\n\n")
        W("**重复点位于【第 6 个 x 位置】。**\n\n")
        W("| 依据 | 第 6 位是 |\n|---|---|\n")
        W("| 标准 La→Lu 排序 | **Eu** |\n")
        W("| 原文表述（octad 含 Gd 两次）| **Gd** |\n\n")
        W("**⇒ 矛盾。根因**：**Eu（1/r≈1.056）与 Gd（1/r≈1.066）半径仅差 ~1%**，"
          "在 982×686 图上只差约 34 px。\n\n")
        W("**x=514.6 属于 Eu 还是 Gd，取决于原文半径集（refs 38/39）⇒ 无法仅凭图像判定。**\n\n")
        W("**⇒ 我不擅自二选一**；CSV 中该行 `metal='Eu_or_Gd'`、"
          "`metal_identity_status='AMBIGUOUS_Eu_vs_Gd'`。\n\n")
        W("**★ 但 D 值不受影响** —— D 是在该 x 处测得的分配比，与元素标签无关。\n\n")
        W("## 三、14 点结果\n\n")
        W("| # | Ln | px_x | 1/r | D | log10 D | 标记数 |\n|---|---|---|---|---|---|---|\n")
        for r in recs:
            W("| %d | %s | %.1f | %.5f | %.4f | %+.4f | %d |\n"
              % (r['idx'], r['metal'], r['px_x'], r['inv_r'], r['D'],
                 r['logD'], r['n_marks']))
        W("\n## 四、标定与不确定度\n\n")
        W("**y 轴**（4 锚点，对数）：`log10(D) = %.9f · y + %.6f`\n\n" % (a1, b1))
        W("**x 轴**（绘图框边界）：`1/r = %.9f · x + %.6f`\n\n" % (c1, d1))
        W("**数字化不确定度**：像素 ±1.5 px ⇒ log10 D 的 ±%.5f（约 ±%.1f%%）\n\n"
          % (abs(a1) * 1.5, (10 ** (abs(a1) * 1.5) - 1) * 100))
        W("**作者测量不确定度**：±5%，**仅 0.01≤D≤100 适用**（本数据集全部落在此区间）。\n\n")
        W("## 五、与 v2「14 点 CSV」的关系\n\n")
        W("**`u040_figure4_14points.csv`（v2 产出）必须作废**：它基于「14 个 x 位置 = 14 个 Ln」"
          "的错误假设，且第 6/7 行的元素赋值错误（把同一 x 的两个点当成 Eu 和 Gd 两个元素）。\n\n")
        W("**本文件 `u040_figure4_14points_FINAL.csv` 取代它。**\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())