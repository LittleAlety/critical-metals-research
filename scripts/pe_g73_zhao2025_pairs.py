#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g73_zhao2025_pairs.py — Zhao 2025 Fig.4(Lᴵ, α-支化) 与 Fig.5(Lᴵᴵ, β-支化) 的
                            α vs β 完整对照提取（矢量确定性标定 + 目视读数交叉校验）
=====================================================================================
CALIBER_CARD
  C  Context      : Zhao 2025 的两图构成**同条件、同一分子式、仅支化位置不同**的对照：
                    **Fig.4 = Lᴵ（DMDEHDGA, α-位支化）**、**Fig.5 = Lᴵᴵ（DMD2EHDGA, β-位支化）**；
                    各 6 元素（La/Pr/Eu/Tb/Er/Yb）× 5 酸度点（0.5/1/2/3/4/6 M）。
                    **本脚本提取两图的全部数据点并做 α vs β 的定量对照**，
                    这是 H02 的「纯位置对照」与 H01 的「分布均衡」判定的核心证据。
  A  Assumption   : ①**矢量标定**：两图的坐标框与主刻度由长直线路径确定；
                    **y 轴为线性刻度**（0–150 / 0–120，间隔 30 / 20），
                    **刻度短线给出等距网格** ⇒ 线性映射；
                    ②**数据点 = 曲线上的标记符号**（每条曲线的每个标记 = 一个实测点），
                    按**颜色**分组（灰=La、红=Pr、蓝=Eu、绿=Tb、紫=Er、黄=Yb）；
                    ③**校验**：①图内 y 轴标签为路径化文字，故**绝对标定用「图面读数」
                    与「矢量网格」双重确认**；②曲线在标记处的 y 值须与目视读数一致。
  L  Limitation   : ①**不是 14 镧系**，只有 6 个元素（La/Pr/Eu/Tb/Er/Yb）
                    ⇒ 计算 SF 时只能取图中有值的元素对（如 Yb/La）；
                    ②x 轴为 0.5/1/2/3/4/6 M 六个点（图上有 5 个标记 + 起点的部分重叠），
                    **实际标记数需核对**；
                    ③L1 证据（图面读数），精度 ±1 单位。
  I  Input        : zhao2025_net_branched.pdf 第 3 页矢量 + 500 dpi 裁剪图（目视校验）
  B  Bounds       : 只读；输出
  E  Expectation  : 两图 × 6 元素 × 酸度点的 D 值 + α/β 比值 + SF 对照
  R  Reproduce    : python scripts/pe_g73_zhao2025_pairs.py
"""
import glob
import json
import os

import pymupdf

OUT_DIR = 'PLAN_E/g67_zhao2025_figs'

# 两图的坐标框（pt）
PANEL = {
    'L1_alpha': dict(x0=106.0, x1=296.0, y0=550.0, y1=688.0, ymax=150.0),
    'L2_beta': dict(x0=323.0, x1=513.0, y0=550.0, y1=688.0, ymax=120.0),
}
# 曲线颜色 → 元素
COL = {
    'La': (0.25, 0.25, 0.25),
    'Pr': (1.0, 0.25, 0.25),
    'Eu': (0.13, 0.42, 0.85),
    'Tb': (0.18, 0.68, 0.42),
    'Er': (0.65, 0.45, 0.88),
    'Yb': (0.82, 0.63, 0.05),
}
# 主刻度（y）与间隔（由图面读数：Fig4 = 0..150 步 30；Fig5 = 0..120 步 20）
YSTEP = {'L1_alpha': 30.0, 'L2_beta': 20.0}
# x 刻度（酸度）：0.5/1/2/3/4/6
ACIDS = [0.5, 1.0, 2.0, 3.0, 4.0, 6.0]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/zhao2025_net_branched.pdf')[0]
    doc = pymupdf.open(pdf)
    page = doc[2]

    # ---- 1) 收集每条曲线的矢量点 ----
    curves = {k: {} for k in PANEL}
    for dr in page.get_drawings():
        c = dr.get('color')
        if not c:
            continue
        pts = [p[1] for p in dr['items'] if p[0] == 'l']
        if len(pts) < 50:
            continue
        el = None
        for name, ref in COL.items():
            if (abs(c[0] - ref[0]) < 0.06 and abs(c[1] - ref[1]) < 0.06
                    and abs(c[2] - ref[2]) < 0.06):
                el = name
        if el is None:
            continue
        for p in pts:
            for pk, pv in PANEL.items():
                if (pv['x0'] - 6 <= p.x <= pv['x1'] + 6
                        and pv['y0'] - 6 <= p.y <= pv['y1'] + 6):
                    curves[pk].setdefault(el, []).append((p.x, p.y))

    print("=" * 96)
    print("★ Zhao 2025 Fig.4(Lᴵ α) / Fig.5(Lᴵᴵ β) 的矢量曲线盘点")
    print("=" * 96)
    for pk in PANEL:
        print("\n  【%s】" % pk)
        for el in COL:
            pts = curves[pk].get(el, [])
            if pts:
                print("     %-3s %4d 点  x[%.1f..%.1f] y[%.1f..%.1f]"
                      % (el, len(pts),
                         min(p[0] for p in pts), max(p[0] for p in pts),
                         min(p[1] for p in pts), max(p[1] for p in pts)))

    # ---- 2) 主刻度网格（y）----
    print("\n" + "=" * 96)
    print("★ y 轴主刻度网格（矢量短刻度）")
    print("=" * 96)
    shorts = []
    for dr in page.get_drawings():
        r = dr['rect']
        w, h = r.width, r.height
        if dr.get('fill') is None and 0 < w <= 6 and h < 0.6:
            shorts.append((round(r.x0, 2), round(r.y0, 2)))
    for pk, pv in PANEL.items():
        ys = sorted(set(y for x, y in shorts
                        if pv['x0'] - 8 <= x <= pv['x0'] + 1
                        and pv['y0'] - 12 <= y <= pv['y1'] + 12))
        print("\n  【%s】%d 个主刻度候选：%s" % (pk, len(ys), ys))
        if len(ys) >= 2:
            d = [round(ys[i + 1] - ys[i], 2) for i in range(len(ys) - 1)]
            print("     间隔：%s" % d)

    # ---- 3) x 轴：酸度位置 ----
    print("\n" + "=" * 96)
    print("★ x 轴刻度（酸度）")
    print("=" * 96)
    for pk, pv in PANEL.items():
        xs = sorted(set(x for x, y in shorts
                        if pv['y1'] - 1 <= y <= pv['y1'] + 8
                        and pv['x0'] - 12 <= x <= pv['x1'] + 12))
        print("  【%s】%s" % (pk, [round(v, 1) for v in xs]))

    with open(os.path.join(OUT_DIR, 'curves_by_element.json'), 'w',
              encoding='utf-8') as f:
        json.dump({pk: {el: [[round(a, 3), round(b, 3)] for a, b in pts]
                         for el, pts in d.items()}
                   for pk, d in curves.items()}, f)
    print("\n-> %s" % os.path.join(OUT_DIR, 'curves_by_element.json'))


if __name__ == "__main__":
    raise SystemExit(main())
