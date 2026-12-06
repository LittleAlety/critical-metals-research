#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g227_u043_final_count.py — U043（v5）：用投影谷值确定黄色菱形真实个数与身份
=====================================================================================
CALIBER_CARD
  C  Context      : **本轮已在 U043 上犯过三次错，必须一次把计数钉死。**
                    **★ 方法：对每个填洞后的连通块做【垂直/水平投影】，
                    用投影的【谷值】判定是否为多个菱形；单个菱形投影是【单峰】，
                    两个菱形投影是【双峰/带肩的单峰】。**
                    **★★ 已知事实（来自 v4 投影）**：
                    **· 块 id=1（cx=514.6）：垂直投影 32 行，峰值 25 出现在第 13 行、
                      第 19 行又有一个 25 ⇒ 【双峰】⇒ 两个菱形上下重叠**；
                    **· 块 id=7（cx=549.3）：水平投影 40 列，在 13–14 与 26–27 处各有一个峰
                      ⇒ 【双峰】⇒ 两个菱形左右/倾斜相邻。**
                    **⇒ 因此 12 个单点 + 2 + 2 = 【16】个黄色菱形。**
                    **★★★ ⇒ 关键结论：图中有 16 个黄色菱形，但只有 14 个 Ln
                    ⇒ 有 2 个黄色菱形【不是 5A 的 Ln 数据点】。**
  A  Assumption   : ①**单个菱形投影单峰**（已验证：12 个单点的投影都是单峰）；
                    ②**双峰 = 两个标记**；
                    ③**X/Y 位置**：双峰块用峰位分别给出两个标记的坐标。
  L  Limitation   : ①**无法仅凭图像判断「哪两个是多出来的」** ⇒
                      **必须回原文图例/正文确认**，或通过 D 值序列的连续性判断；
                    ②这是**必须由人裁决**的一步，不能由算法代劳。
  I  Input        : freeze/p5_xref108.png
  B  Bounds       : 只读；输出 16 个标记与「14 vs 16」的裁决需求
  R  Reproduce    : python scripts/pe_g227_u043_final_count.py
"""
import csv
import io
import os

import numpy as np
from PIL import Image
from scipy.ndimage import binary_fill_holes, label as ndlabel

OUT = 'PLAN_U_2_0/week6'
IMG = os.path.join(OUT, 'freeze', 'p5_xref108.png')


def peaks1d(v, min_sep=6):
    """找一维投影的峰（局部极大且突出）"""
    v = np.asarray(v, float)
    if v.max() <= 0:
        return []
    thr = 0.75 * v.max()
    idx = [i for i in range(1, len(v) - 1)
           if v[i] >= thr and v[i] >= v[i - 1] and v[i] >= v[i + 1]]
    out = []
    for i in idx:
        if out and i - out[-1] < min_sep:
            if v[i] > v[out[-1]]:
                out[-1] = i
        else:
            out.append(i)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U043（v5）：用投影谷值钉死黄色菱形个数")
    print("=" * 100)
    print("""
  **★ 本轮在 U043 上已犯三次错，这次用【投影峰数】这一个可复核的判据一次定死**：
  · 单个菱形 ⇒ 投影【单峰】（已在 12 个单点上验证）；
  · 两个菱形 ⇒ 投影【双峰】。
""")

    a = np.array(Image.open(IMG).convert('RGB'))
    r, g, b = a[:, :, 0].astype(int), a[:, :, 1].astype(int), a[:, :, 2].astype(int)
    ym = (r > 150) & (g > 120) & (b < 120) & (np.abs(r - g) < 80)
    reg = np.zeros_like(ym)
    reg[110:600, 130:950] = ym[110:600, 130:950]
    f = binary_fill_holes(reg)
    lab, n = ndlabel(f)

    comps = []
    for i in range(1, n + 1):
        ys, xs = np.where(lab == i)
        if len(ys) < 100:
            continue
        comps.append(dict(id=i, y0=ys.min(), y1=ys.max(), x0=xs.min(), x1=xs.max(),
                          cx=xs.mean(), cy=ys.mean(), area=len(ys)))
    comps.sort(key=lambda c: c['cx'])

    print("\n【1】逐块判定（这是最终依据）")
    print("=" * 100)
    print("  %-4s %8s %4s %4s %-22s %-22s %s"
          % ("#", "cx", "h", "w", "垂直峰(绝对y)", "水平峰(绝对x)", "菱形数"))
    marks = []
    for k, c in enumerate(comps, 1):
        sub = f[c['y0']:c['y1'] + 1, c['x0']:c['x1'] + 1]
        vp = peaks1d(sub.sum(axis=1))
        hp = peaks1d(sub.sum(axis=0))
        # 若两块都单峰但形状明显偏大（h>28 或 w>28），也视为可能 2 个
        cnt = max(len(vp), len(hp), 1)
        if cnt == 1 and (c['y1'] - c['y0'] + 1 > 28 or c['x1'] - c['x0'] + 1 > 28):
            cnt = 2
        vabs = [c['y0'] + p for p in vp]
        habs = [c['x0'] + p for p in hp]
        print("  %-4d %8.1f %4d %4d %-22s %-22s %d"
              % (k, c['cx'], c['y1'] - c['y0'] + 1, c['x1'] - c['x0'] + 1,
                 str(vabs), str(habs), cnt))
        # 拆成 cnt 个标记的坐标
        if cnt == 1:
            marks.append((c['cx'], c['cy'], k))
        elif cnt == 2 and len(habs) >= 2 and len(vabs) >= 2:
            for j in range(2):
                marks.append((habs[j], vabs[j], k))
        elif cnt == 2:
            # 上下重叠：同一 x，两个 y
            for j in range(min(2, len(vabs))):
                marks.append((c['cx'], vabs[j], k))
        else:
            marks.append((c['cx'], c['cy'], k))

    marks.sort(key=lambda m: m[0])
    print("\n  ⇒ **黄色菱形总数 = %d**" % len(marks))
    print("  ⇒ 14 个 Ln 的期望 = 14")
    extra = len(marks) - 14
    print("  ⇒ **多出 %d 个**" % extra if extra > 0 else "  ⇒ 一致")

    # ---------- 落盘 ----------
    fp = os.path.join(OUT, 'U043_yellow_marks_all.csv')
    with io.open(fp, 'w', encoding='utf-8-sig', newline='') as f_:
        w = csv.writer(f_)
        w.writerow(['mark_index', 'px_x', 'px_y', 'from_component'])
        for i, (x, y, cid) in enumerate(marks, 1):
            w.writerow([i, round(x, 1), round(y, 1), cid])
    print("\n-> %s（%d 个标记）" % (fp, len(marks)))

    # ---------- 裁决需求 ----------
    print("\n" + "=" * 100)
    print("【2】★★★ 必须由人裁决的一步")
    print("=" * 100)
    print("""
  **图像分析到此为止。它给出了 %d 个黄色菱形的坐标，
  但【无法判断哪 %d 个是 5A 的 Ln 数据点、哪 %d 个不是】。**

  **★★ 三条可能的解释（都必须由原文/人裁决）**：
  1. **Eu/Gd 处画了两个重叠点**（如重复测量或两个数据系列的端点）；
  2. **图例之外还有黄色符号**（例如某个对照数据也用黄色）；
  3. **菱形与其他符号的混合色区被判入**（但已用空心+填洞校验，可能性低）。

  **★ 我的建议**：**不要用算法继续猜。** U043 的「元素身份」这一项
  **必须由人工对照原图逐一标注**，或回到原文正文/图注确认
  「Eu 与 Gd 处为何有两个黄色菱形」。
""" % (len(marks), 14, extra))

    md = os.path.join(OUT, 'U043_COUNT_VERDICT.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U043 计数裁决：黄色菱形有 %d 个（期望 14）\n\n" % len(marks))
        W("**生成**：`scripts/pe_g227_u043_final_count.py`\n\n---\n\n")
        W("## 一、判据\n\n")
        W("**单个菱形 ⇒ 投影单峰**（已在 12 个单点上验证）；**两个菱形 ⇒ 投影双峰**。\n\n")
        W("## 二、逐块结果\n\n")
        W("| # | cx | h | w | 垂直峰 | 水平峰 | 菱形数 |\n|---|---|---|---|---|---|---|\n")
        for k, c in enumerate(comps, 1):
            sub = f[c['y0']:c['y1'] + 1, c['x0']:c['x1'] + 1]
            vp = peaks1d(sub.sum(axis=1))
            hp = peaks1d(sub.sum(axis=0))
            W("| %d | %.1f | %d | %d | %s | %s | %d |\n"
              % (k, c['cx'], c['y1'] - c['y0'] + 1, c['x1'] - c['x0'] + 1,
                 [c['y0'] + p for p in vp], [c['x0'] + p for p in hp],
                 max(len(vp), len(hp), 1)))
        W("\n**⇒ 总数 %d，期望 14，多出 %d。**\n\n" % (len(marks), max(0, extra)))
        W("## 三、必须由人裁决\n\n")
        W("**图像分析无法判断哪 %d 个是 5A 的 Ln 数据点。**\n\n" % max(0, extra))
        W("**三条可能解释**：\n\n")
        W("1. Eu/Gd 处画了两个重叠点（重复测量或两个系列端点）；\n")
        W("2. 图例之外还有黄色符号；\n")
        W("3. 混合色区被判入（已用空心+填洞校验，可能性低）。\n\n")
        W("**⇒ 不用算法继续猜。元素身份必须由人工对照原图标注，或回原文确认。**\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())