#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g74_zhao2025_extract.py — Zhao 2025 Fig.4/Fig.5 数据点提取（修正标定）
=====================================================================================
CALIBER_CARD
  C  Context      : **标定的三个关键修正（均在本次确定）**：
                    **① 每条曲线的 7 个标记中，前 2 个是「图例符号」**
                    （图例在绘图区内左上角）⇒ 真正的数据点是 **5 个**，
                    对应酸度 **1 / 2 / 3 / 4 / 6 M**（x 间距 29.2/29.3/29.1/**58.5**，
                    末段恰为 2 倍 ⇒ 自洽 ✓）；
                    **② y 轴每「主刻度间隔」对应的 D 单位**：
                    Lᴵ(Fig.4) 的 11 个刻度覆盖 0..150，间隔 13.0 pt ⇒ **13.0 pt = 15 单位**；
                    Lᴵᴵ(Fig.5) 的 14 个刻度覆盖 0..120，间隔 10.67 pt ⇒ **10.67 pt = 10 单位**；
                    **③ D = 0 线**：Lᴵ 在 y = 679.68 pt、Lᴵᴵ 在 y = 677.63 pt
                    （由「底轴 + 刻度序列 + 图面读数」三重确定）。
  A  Assumption   : ①x 轴线性：0 M 在坐标框左缘内侧、6 M 在右缘内侧；
                    ②y 轴线性，D = (y_zero − y) × units_per_pt；
                    ③**校验**：提取值必须与 500 dpi 目视读数一致（±2 D 单位）。
  L  Limitation   : ①L1 证据（图面读数 + 矢量标定）；
                    ②仅 6 个元素（La/Pr/Eu/Tb/Er/Yb），**非全镧系**；
                    ③**0.5 M 的点未在图中以独立标记出现**（与起点重叠）⇒ 不采用。
  I  Input        : zhao2025_net_branched.pdf 第 3 页矢量 + 500 dpi 裁剪图
  B  Bounds       : 只读；输出
  E  Expectation  : 两图 × 6 元素 × 5 酸度的 D 表（带目视交叉校验）+ α/β 比值
  R  Reproduce    : python scripts/pe_g74_zhao2025_extract.py
"""
import csv
import glob
import json
import os
from collections import defaultdict

import pymupdf

OUT_DIR = 'PLAN_E/g67_zhao2025_figs'

PANEL = {
    'L1_alpha': dict(
        x0=106.0, x1=296.0,
        x_one=135.0, x_six=281.1,        # 1 M 与 6 M 的标记 x
        y_zero=679.68, units_per_pt=15.0 / 13.0),
    'L2_beta': dict(
        x0=323.0, x1=513.0,
        x_one=352.1, x_six=498.2,
        y_zero=677.63, units_per_pt=10.0 / 10.67),
}
COL = {
    'La': (0.25, 0.25, 0.25),
    'Pr': (1.0, 0.25, 0.25),
    'Eu': (0.13, 0.42, 0.85),
    'Tb': (0.18, 0.68, 0.42),
    'Er': (0.65, 0.45, 0.88),
    'Yb': (0.82, 0.63, 0.05),
}
ACIDS = [1.0, 2.0, 3.0, 4.0, 6.0]
# 目视读数（500 dpi 裁剪图，L1，±1）
VISUAL = {
    'L1_alpha': {
        'La': [0.0, 0.0, 0.0, 0.0, 0.0],
        'Pr': [0.2, 0.5, 0.6, 0.6, 0.6],
        'Eu': [1.5, 4.0, 11.5, 17.0, 10.5],
        'Tb': [2.0, 10.0, 19.5, 30.0, 26.0],
        'Er': [4.5, 24.0, 59.0, 99.0, 78.0],
        'Yb': [6.0, 43.0, 99.0, 120.0, 116.0],
    },
    'L2_beta': {
        'La': [0.0, 0.0, 0.0, 0.0, 0.0],
        'Pr': [0.1, 0.3, 0.4, 0.4, 0.4],
        'Eu': [1.0, 4.0, 12.5, 11.5, 1.5],
        'Tb': [2.0, 14.0, 19.0, 40.5, 29.0],
        'Er': [4.0, 27.5, 39.0, 55.0, 48.5],
        'Yb': [6.0, 28.5, 43.0, 95.0, 75.0],
    },
}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/zhao2025_net_branched.pdf')[0]
    doc = pymupdf.open(pdf)
    page = doc[2]

    marks = {k: {e: [] for e in COL} for k in PANEL}
    for dr in page.get_drawings():
        c = dr.get('color')
        if not c:
            continue
        el = None
        for name, ref in COL.items():
            if (abs(c[0] - ref[0]) < 0.08 and abs(c[1] - ref[1]) < 0.08
                    and abs(c[2] - ref[2]) < 0.08):
                el = name
        if el is None:
            continue
        r = dr['rect']
        if not (1.5 <= r.width <= 8.0 and 1.5 <= r.height <= 8.0):
            continue
        cx, cy = r.x0 + r.width / 2, r.y0 + r.height / 2
        for pk, pv in PANEL.items():
            if (pv['x0'] - 4 <= cx <= pv['x1'] + 4 and 545 <= cy <= 692):
                marks[pk][el].append((cx, cy))

    # 取「数据点」：排除图例符号（x < x_one - 5）
    data = {}
    for pk, pv in PANEL.items():
        print("=" * 96)
        print("★ 【%s】" % pk)
        print("=" * 96)
        d = {}
        for el in COL:
            pts = [p for p in marks[pk][el] if p[0] > pv['x_one'] - 5]
            pts.sort()
            d[el] = pts
        # x → 酸度（线性，1M 与 6M 为锚）
        def acid(x, pv=pv):
            return 1.0 + (x - pv['x_one']) / (pv['x_six'] - pv['x_one']) * 5.0

        print("\n  %-3s %8s %10s %10s %8s" %
              ("元素", "酸度(M)", "提取 D", "目视 D", "差"))
        rows = []
        for el in COL:
            for x, y in d[el]:
                a = acid(x)
                dv = (pv['y_zero'] - y) * pv['units_per_pt']
                ai = min(range(len(ACIDS)), key=lambda k: abs(ACIDS[k] - a))
                vis = VISUAL[pk][el][ai]
                rows.append((el, ACIDS[ai], dv, vis, a, x, y))
                print("  %-3s %8.2f %10.2f %10.1f %+8.2f"
                      % (el, a, dv, vis, dv - vis))
        data[pk] = rows

        # 残差统计
        diffs = [abs(r[2] - r[3]) for r in rows if r[3] > 1.0]
        if diffs:
            print("\n  ★ 与目视读数的差（仅 D>1 的点，n=%d）："
                  "均值 %.2f、最大 %.2f"
                  % (len(diffs), sum(diffs) / len(diffs), max(diffs)))

    # ---- α/β 对照 ----
    print("\n" + "=" * 96)
    print("★ α vs β 的对照（D_α / D_β）")
    print("=" * 96)
    tab = {}
    for pk, rows in data.items():
        for el, a, dv, vis, ar, x, y in rows:
            tab.setdefault((el, a), {})[pk] = dv
    print("\n  %-4s %8s %12s %12s %10s" %
          ("元素", "酸度(M)", "D_α (DMDEHDGA)", "D_β (DMD2EHDGA)", "α/β"))
    ratios = {}
    for (el, a), v in sorted(tab.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        if 'L1_alpha' in v and 'L2_beta' in v:
            r = v['L1_alpha'] / v['L2_beta'] if abs(v['L2_beta']) > 1e-9 else None
            ratios.setdefault(el, []).append((a, r))
            print("  %-4s %8.1f %12.2f %12.2f %10s"
                  % (el, a, v['L1_alpha'], v['L2_beta'],
                     ("%.2f" % r) if r else "—"))

    print("\n  ★ 每元素的 α/β 比值随酸度的走向：")
    for el, lst in ratios.items():
        s = "  ".join("%gM:%.2f" % (a, r) if r else "%gM:—" % a for a, r in lst)
        vals = [r for _, r in lst if r]
        print("     %-4s %s" % (el, s))

    # ---- 输出 ----
    fp = os.path.join(OUT_DIR, 'extracted_alpha_beta.csv')
    with open(fp, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['panel', 'ligand_full_name', 'element', 'acid_M',
                    'D_extracted', 'D_visual', 'diff', 'evidence_grade'])
        for pk, rows in data.items():
            lig = ('N,N′-dimethyl-N,N′-di(1-ethylhexyl) (DMDEHDGA)'
                   if pk == 'L1_alpha' else
                   'N,N′-dimethyl-N,N′-di(2-ethylhexyl) (DMD2EHDGA)')
            for el, a, dv, vis, ar, x, y in rows:
                w.writerow([pk, lig, el, '%.1f' % a, '%.2f' % dv, '%.1f' % vis,
                            '%+.2f' % (dv - vis),
                            'L1（矢量标定 + 500dpi 目视交叉校验）'])
    print("\n-> %s" % fp)

    md = os.path.join(OUT_DIR, 'ALPHA_BETA_EXTRACT.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# Zhao 2025：α-支化 vs β-支化的 D 值提取（Fig.4 vs Fig.5）\n\n")
        f.write("**生成**：`scripts/pe_g74_zhao2025_extract.py`\n\n")
        f.write("## 标定（三处关键修正）\n\n")
        f.write("1. **每条曲线 7 个标记中前 2 个是图例符号** ⇒ 数据点为 5 个，"
                "对应酸度 1/2/3/4/6 M（x 间距 29.2/29.3/29.1/**58.5**，末段 2 倍 ✓）\n")
        f.write("2. **y 轴每主刻度间隔的 D 单位**：Lᴵ 13.0 pt = **15** 单位；"
                "Lᴵᴵ 10.67 pt = **10** 单位\n")
        f.write("3. **D = 0 线**：Lᴵ y = 679.68 pt；Lᴵᴵ y = 677.63 pt\n\n")
        f.write("## 提取值\n\n")
        for pk in data:
            f.write("### %s\n\n" % pk)
            f.write("| 元素 | 酸度 (M) | 提取 D | 目视 D | 差 |\n|---|---|---|---|---|\n")
            for el, a, dv, vis, ar, x, y in data[pk]:
                f.write("| %s | %.1f | %.2f | %.1f | %+.2f |\n"
                        % (el, a, dv, vis, dv - vis))
            f.write("\n")
        f.write("## α/β 比值\n\n")
        f.write("| 元素 | 酸度 (M) | D_α | D_β | α/β |\n|---|---|---|---|---|\n")
        for (el, a), v in sorted(tab.items(), key=lambda kv: (kv[0][0], kv[0][1])):
            if 'L1_alpha' in v and 'L2_beta' in v:
                r = v['L1_alpha'] / v['L2_beta'] if abs(v['L2_beta']) > 1e-9 else None
                f.write("| %s | %.1f | %.2f | %.2f | %s |\n"
                        % (el, a, v['L1_alpha'], v['L2_beta'],
                           ("%.2f" % r) if r else "—"))
        f.write("\n")
    print("-> %s" % md)


if __name__ == "__main__":
    raise SystemExit(main())
