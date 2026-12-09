#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g225_u043_split_touching.py — U043（v3）：分离 Eu/Gd 处粘连的菱形，定出真实点数
=====================================================================================
CALIBER_CARD
  C  Context      : **v2 的错误（必须留痕）**：我假设「A 路 14 个 x 位置 = 14 个 Ln」，
                    并把 2 个面积偏大的连通域当作「邻近黑色方块渗入」。
                    **★★ 投影行分析【否证了这个假设】**：
                    **· Eu 区（x≈514）bbox 高 32 行（单个菱形只有 24 行）⇒ 是【两个菱形上下重叠】**；
                    **· Gd 区（x≈548）bbox 宽 40 列（单个只有 24 列）⇒ 是【两个菱形倾斜相邻】**；
                    **· Nd 区（x≈368/371）腐蚀后也分出 2 个（y=166.2 与 176.9）**。
                    **⇒ 因此黄色菱形总数【不止 14 个】，至少 16–17 个。**
                    **★★★ 这动摇了「14 个点 = 14 个 Ln」的前提** ——
                    **正是用户警告过的「图里有额外符号」问题。**
                    **★ 本脚本用【距离变换 + 分水岭】把粘连菱形分开，如实报告真实点数。**
  A  Assumption   : ①**单个菱形**≈24×24 px、面积≈240；
                    ②**粘连判定**：bbox 高 >28 或宽 >28 或面积 >400；
                    ③**分离方法**：距离变换的局部极大值作为分水岭种子。
  L  Limitation   : ①分水岭对倾斜相邻的分离可能不完美；
                    ②**更重要的是：如果黄色菱形多于 14 个，就说明图里还有本系列之外的黄色符号**
                      （可能是重复绘制/误差棒端点/其他配体的同色标记）⇒ 需要回原文确认图例。
  I  Input        : freeze/p5_xref108.png
  B  Bounds       : 只读；输出分离结果
  R  Reproduce    : python scripts/pe_g225_u043_split_touching.py
"""
import csv
import io
import os

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.ndimage import distance_transform_edt, label as ndlabel

OUT = 'PLAN_U_2_0/week6'
IMG = os.path.join(OUT, 'freeze', 'p5_xref108.png')


def yellow_mask(a):
    r, g, b = a[:, :, 0].astype(int), a[:, :, 1].astype(int), a[:, :, 2].astype(int)
    return (r > 150) & (g > 120) & (b < 120) & (np.abs(r - g) < 80)


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U043（v3）：分离粘连菱形，确认真实点数")
    print("=" * 100)
    print("""
  **★★ 先记录 v2 的错误**：我假设「A 路 14 个 x 位置 = 14 个 Ln」，
  并把 2 个面积偏大的连通域判为「邻近黑色方块渗入」。
  **投影行分析否证了这个假设**：
  · **Eu 区 bbox 高 32 行（单个菱形 24 行）⇒ 两个菱形上下重叠**；
  · **Gd 区 bbox 宽 40 列（单个 24 列）⇒ 两个菱形倾斜相邻**；
  · **Nd 区腐蚀后也分出两个（y=166.2 / 176.9）**。
  **⇒ 黄色菱形总数【远多于 14】。这是「把 artifact 当实义」的第三次。**
""")

    a = np.array(Image.open(IMG).convert('RGB'))
    ym = yellow_mask(a)

    # 只在绘图区内（y 110–600, x 130–950），排除图例
    reg = np.zeros_like(ym)
    reg[110:600, 130:950] = ym[110:600, 130:950]

    # 距离变换 + 局部极大值作种子
    dist = distance_transform_edt(reg)
    # 单个菱形内切半径约 10–12 px
    print("\n【1】距离变换统计（用于判断单标记尺寸）")
    print("=" * 100)
    print("  距离最大值：%.2f px" % dist.max())
    print("  ⇒ 单个菱形内切半径约 **%.1f px** ⇒ 面积约 %.0f"
          % (dist.max(), np.pi * dist.max() ** 2))

    # 找局部极大（阈值 = 0.55*max，确保每个菱形一个种子）
    from scipy.ndimage import maximum_filter
    mx = maximum_filter(dist, size=13)
    peaks = (dist >= mx - 1e-9) & (dist > 0.55 * dist.max())
    plab, npk = ndlabel(peaks)
    seeds = []
    for i in range(1, npk + 1):
        ys, xs = np.where(plab == i)
        seeds.append((xs.mean(), ys.mean(), dist[int(ys.mean()), int(xs.mean())]))
    seeds.sort(key=lambda p: p[0])
    print("\n【2】距离变换的局部极大（= 每个菱形的中心候选）")
    print("=" * 100)
    print("  检出 **%d** 个种子：" % len(seeds))
    for (x, y, d) in seeds:
        print("     x=%6.1f  y=%6.1f  内切半径=%.2f" % (x, y, d))

    # 用分水岭分割
    try:
        from skimage.segmentation import watershed
        markers = np.zeros(reg.shape, dtype=int)
        for i, (x, y, _) in enumerate(seeds, 1):
            markers[int(y), int(x)] = i
        labels = watershed(-dist, markers, mask=reg)
        nseg = len(seeds)
    except ImportError:
        # 无 skimage：用最近种子分配
        yy, xx = np.mgrid[0:reg.shape[0], 0:reg.shape[1]]
        sy = np.array([s[1] for s in seeds])
        sx = np.array([s[0] for s in seeds])
        d2 = (yy[..., None] - sy) ** 2 + (xx[..., None] - sx) ** 2
        labels = np.argmin(d2, axis=2) + 1
        labels[~reg] = 0
        nseg = len(seeds)

    print("\n【3】分水岭结果（每个分割块）")
    print("=" * 100)
    print("  %-4s %8s %8s %8s %s" % ("seg", "cx", "cy", "area", "bbox_h x w"))
    segs = []
    for i in range(1, nseg + 1):
        ys, xs = np.where(labels == i)
        if len(ys) < 60:
            continue
        h = ys.max() - ys.min() + 1
        w = xs.max() - xs.min() + 1
        segs.append((xs.mean(), ys.mean(), len(ys), h, w))
        print("  %-4d %8.1f %8.1f %8d %d x %d"
              % (i, xs.mean(), ys.mean(), len(ys), h, w))
    segs.sort(key=lambda p: p[0])
    print("\n  ⇒ 有效分割块 **%d** 个" % len(segs))

    # ---------- 关键判定 ----------
    print("\n" + "=" * 100)
    print("【4】★★★ 关键判定：黄色菱形到底有几个？")
    print("=" * 100)
    n_seg = len(segs)
    print("\n  距离变换种子数：**%d**" % len(seeds))
    print("  分水岭有效块数：**%d**" % n_seg)
    print("  14 个 Ln 的期望：**14**")
    print()
    if n_seg > 14:
        print("  **⚠ 检出的黄色标记【多于 14 个】⇒ 图中存在本系列之外的黄色符号。**")
        print("  ⇒ 这意味着【不能简单地「按 x 升序赋 La…Lu」】——"
              "必须先确定哪些是 5A 的 Ln 数据点。")
    else:
        print("  ⇒ 与 14 个 Ln 一致。")

    # ---------- 写结果 ----------
    fp = os.path.join(OUT, 'U043_split_result.csv')
    with io.open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['seg_index', 'cx', 'cy', 'area', 'bbox_h', 'bbox_w',
                    'is_touching_artifact'])
        for k, (x, y, ar, h, wd) in enumerate(segs, 1):
            w.writerow([k, round(x, 1), round(y, 1), ar, h, wd,
                        'YES' if (h > 28 or wd > 28 or ar > 400) else 'no'])
    print("\n-> %s（%d 块）" % (fp, len(segs)))

    md = os.path.join(OUT, 'U043_SPLIT_FINDING.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U043 关键发现：黄色菱形多于 14 个\n\n")
        W("**生成**：`scripts/pe_g225_u043_split_touching.py`\n\n---\n\n")
        W("## 一、v2 的错误\n\n")
        W("**v2 假设「A 路 14 个 x 位置 = 14 个 Ln」**，并把 2 个面积偏大的连通域判为"
          "「邻近黑色方块渗入」。\n\n")
        W("**投影行分析否证了这个假设**：\n\n")
        W("- **Eu 区（x≈514）bbox 高 32 行，单个菱形只有 24 行 ⇒ 两个菱形上下重叠**；\n")
        W("- **Gd 区（x≈548）bbox 宽 40 列，单个只有 24 列 ⇒ 两个菱形倾斜相邻**；\n")
        W("- **Nd 区（x≈368/371）腐蚀后分出两个（y=166.2 / 176.9）**。\n\n")
        W("## 二、分水岭结果\n\n")
        W("| 项 | 值 |\n|---|---|\n")
        W("| 距离变换种子数 | **%d** |\n" % len(seeds))
        W("| 分水岭有效块数 | **%d** |\n" % n_seg)
        W("| 14 个 Ln 的期望 | 14 |\n\n")
        W("## 三、结论\n\n")
        if n_seg > 14:
            W("**⚠ 检出的黄色标记【多于 14 个】。**\n\n")
            W("**⇒ 图中存在本系列之外的黄色符号**（可能是重复绘制、误差棒端点、"
              "或其他配体采用相近颜色）。\n\n")
            W("**⇒ 因此不能简单地「按 x 升序赋 La…Lu」—— 必须先确定哪些是 5A 的 Ln 数据点。**\n")
            W("**这是 U043 的必要前置：元素身份不能靠排序推断，必须靠图面逐一核对。**\n")
        else:
            W("**与 14 一致**，但仍需逐点核对元素身份。\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())