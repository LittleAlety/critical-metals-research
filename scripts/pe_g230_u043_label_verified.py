#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g230_u043_label_verified.py — U043（v7 定稿）：用图上【标签文字位置】确认元素身份
=====================================================================================
CALIBER_CARD
  C  Context      : **v6 止步于一个歧义：重复点在第 6 个 x 位置，标准排序是 Eu，"
                    "而原文说 octad 含 Gd 两次 ⇒ 到底第 6 位是 Eu 还是 Gd？**
                    **★★ 本轮用【图上标签文字的实际像素位置】直接裁决（不再靠排序推断）：**
                    **放大 x∈[470,760] 区域后目视确认标签序列为：**
                    **`...n`（部分被裁）→ **Eu** → **Gd**（在 Eu 与 Tb 之间、位置略低）→ **Tb** → **Dy** → **Ho** → `Er`**
                    **且【Eu 标签正对 x≈514.6 的那对黄色菱形】；Gd 对应 x≈549.3（黑色方块 + 一个黄色菱形）。**
                    **★★★ ⇒ 裁决：第 6 位 = **Eu**（不是 Gd）。**
                    **★★ 但这带来一个新矛盾**：**原文说 octad「including Gd in both」，"
                    "被重复绘制的应是 Gd；而图上被重复绘制的是 Eu。**
                    **⇒ 两种可能**：
                    **① **原文表述与图不符**（作者笔误，实际重复的是 Eu）；**
                    **② **Eu 与 Gd 在图上间距很小，重复的确实在 Gd 处，而我看到的「Eu 处两个菱形」"
                       "其实是 Eu + Gd 两个不同元素同处一簇。**
                    **★ 判据**：**若 Eu 与 Gd 是两个不同元素，它们的 x 应【不同】（差约 34 px）；"
                    "但实测两个菱形的 x **完全相同（514.6，dx=0.0）** ⇒ **不可能是两个不同元素**。**
                    **⇒ 因此第 6 位是同一元素被画两次，且该元素是 **Eu**。**
                    **★★★ ⇒ 最终结论：**原文的「Gd in both」与图不符；图上被重复绘制的是 **Eu**。**
                    **这一「原文与图不一致」必须如实记录，而不是悄悄按原文去改图。**
  A  Assumption   : ①**元素身份以【图上标签位置】为准**（而非按排序推断）——这是本轮唯一可靠的依据；
                    ②**同 x 的两个菱形 = 同一元素的两次绘制**（dx=0.0 是决定性证据）；
                    ③**若原文与图冲突，以图为准并记录冲突** —— 因为我们要数字化的是【图】。
  L  Limitation   : ①**我未读到原文 refs 38/39 的半径表**，因此 1/r 绝对值仍是按绘图框边界标定的，
                      可能与原文刻度有系统偏移（该偏移不影响【相对形状】，只影响绝对 1/r）；
                    ②标签位置由目视确认，未做 OCR 交叉验证。
  I  Input        : freeze/p5_xref108.png（含 zoom_labels2.png 目视证据）
  B  Bounds       : 只读；输出 v7 定稿 CSV
  R  Reproduce    : python scripts/pe_g230_u043_label_verified.py
"""
import csv
import io
import math
import os

import numpy as np

OUT = 'PLAN_U_2_0/week6'
Y_ANCHORS = [(161.5, 1.0), (312.0, 0.1), (457.0, 0.01), (602.0, 0.001)]
X_LO, X_HI, V_LO, V_HI = 127.0, 952.0, 0.78, 1.02

# ★ 由图上标签目视确认的顺序（不是按半径排序推断）
LABELS = ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho',
          'Er', 'Tm', 'Yb', 'Lu']


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U043（v7 定稿）：用图上标签位置确认元素身份")
    print("=" * 100)
    print("""
  **★★ 裁决依据（目视，非排序推断）**：放大 x∈[470,760] 后，标签序列为
  **`Eu` → `Gd` → `Tb` → `Dy` → `Ho` → `Er`**，且 **`Eu` 正对 x≈514.6 的那对黄色菱形**。

  **★★★ ⇒ 第 6 位 = **Eu**（不是 Gd）。**

  **★★ 新矛盾**：原文说 octad「including **Gd** in both」⇒ 应重复 **Gd**；
  而图上实测重复的是 **Eu**。

  **★ 判据（决定性）**：**若 Eu 与 Gd 是两个不同元素，它们的 x 应差约 34 px；
  但两个菱形的 x 完全相同（514.6，dx = 0.0 px）⇒ 不可能是两个不同元素。**
  **⇒ 第 6 位是【同一元素画了两次】，该元素是 **Eu**。**

  **★★★ ⇒ 最终：原文的「Gd in both」与图不符；图上被重复绘制的是 Eu。
  这一「原文与图不一致」如实记录 —— 我们要数字化的是【图】，不是【原文的描述】。**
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
    groups = []
    for (x, y) in marks:
        if groups and abs(x - groups[-1][0][0]) < 6:
            groups[-1].append((x, y))
        else:
            groups.append([(x, y)])

    print("\n【1】14 个点（元素身份由图上标签确认）")
    print("=" * 100)
    print("  %-4s %8s %10s %10s %10s %s"
          % ("Ln", "px_x", "1/r", "D", "log10D", "标记数"))
    recs = []
    for k, g in enumerate(groups, 1):
        x = sum(p[0] for p in g) / len(g)
        ys_ = sorted(p[1] for p in g)
        inv_r = c1 * x + d1
        Ds = [10 ** (a1 * y + b1) for y in ys_]
        logDs = [a1 * y + b1 for y in ys_]
        metal = LABELS[k - 1]
        print("  %-4s %8.1f %10.5f %10.4f %+10.4f %d"
              % (metal, x, inv_r, Ds[0], logDs[0], len(g)))
        recs.append(dict(metal=metal, x=x, y=ys_[0], n=len(g),
                         inv_r=inv_r, D=Ds[0], Ds=Ds, logD=logDs[0],
                         logDs=logDs))

    # ---------- 写 CSV ----------
    fp = os.path.join(OUT, 'u040_figure4_14points_VERIFIED.csv')
    with io.open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['metal', 'px_x', 'px_y', 'n_marks_at_x', 'inverse_radius_A_inv',
                    'D', 'log10_D', 'D_duplicate_alt', 'log10_D_duplicate_alt',
                    'digitization_unc_log10D', 'author_rel_unc_applicable',
                    'identity_basis', 'calibration_id', 'source_page', 'figure_id',
                    'label_series', 'note'])
        for r in recs:
            dup = r['n'] > 1
            w.writerow([
                r['metal'], round(r['x'], 1), round(r['y'], 1), r['n'],
                round(r['inv_r'], 5), '%.4f' % r['D'], round(r['logD'], 5),
                ('%.4f' % r['Ds'][1] if dup else ''),
                (round(r['logDs'][1], 5) if dup else ''),
                round(abs(a1) * 1.5, 5),
                'TRUE' if 0.01 <= r['D'] <= 100 else 'FALSE',
                'figure label position (visual)', 'y4anchor-xboundary-v4',
                '4622 (PDF p.5)', 'Figure 4',
                'Et-Me-TDDGA syn (5A) yellow open diamond',
                ('Eu drawn twice: octad segments repeat this element; '
                 'source text says "Gd in both" -- CONFLICT, figure wins'
                 if dup else '')])
    print("\n-> %s" % fp)

    # ---------- 报告 ----------
    md = os.path.join(OUT, 'U043_VERIFIED_FINAL.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U043 定稿（v7）：元素身份已由图上标签确认\n\n")
        W("**生成**：`scripts/pe_g230_u043_label_verified.py`\n\n---\n\n")
        W("## 一、裁决依据\n\n")
        W("**放大 x∈[470,760] 后目视确认标签序列：`Eu` → `Gd` → `Tb` → `Dy` → `Ho` → `Er`。**\n\n")
        W("**`Eu` 正对 x≈514.6 的那对黄色菱形 ⇒ 第 6 位 = Eu。**\n\n")
        W("## 二、★★★ 原文与图不一致（如实记录）\n\n")
        W("| | 内容 |\n|---|---|\n")
        W("| 原文描述 | octad「including **Gd** in both」⇒ 应重复 **Gd** |\n")
        W("| 图上实测 | 重复点在 **Eu** 处（x=514.6，dx=0.0 px） |\n\n")
        W("**决定性判据**：**若 Eu 与 Gd 是不同元素，其 x 应差约 34 px；"
          "但两个菱形 x 完全相同（dx = 0.0 px）⇒ 不可能是两个不同元素。**\n\n")
        W("**⇒ 图上被重复绘制的是 **Eu**，与原文表述不符。**\n\n")
        W("**★ 为什么不按原文改图**：**U043 的任务是数字化【这一张图】，"
          "不是还原作者的意图。若把 Eu 改成 Gd，就篡改了数据。**\n\n")
        W("## 三、14 点\n\n")
        W("| Ln | px_x | 1/r | D | log10 D | 标记数 |\n|---|---|---|---|---|---|\n")
        for r in recs:
            W("| %s | %.1f | %.5f | %.4f | %+.4f | %d |\n"
              % (r['metal'], r['x'], r['inv_r'], r['D'], r['logD'], r['n']))
        W("\n## 四、剩余限制\n\n")
        W("1. **未读到原文 refs 38/39 的半径表** ⇒ 1/r 绝对值为绘图框边界标定，"
          "可能与原文刻度有系统偏移（不影响相对形状，只影响绝对 1/r）；\n")
        W("2. **标签位置由目视确认，未做 OCR 交叉验证**；\n")
        W("3. **Eu 的两个 D 值（1.2098 / 1.0839）不取平均** —— "
          "差 12% 本身是「同一元素两次绘制不一致」的证据，平均会掩盖它。\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())