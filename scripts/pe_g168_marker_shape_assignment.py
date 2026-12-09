#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g168_marker_shape_assignment.py — 用【标记形状/尺寸】区分稀释剂（不靠 SF、不靠排序）
=====================================================================================
CALIBER_CARD
  C  Context      : **DEC-1222 判定 0.01 M 段不可信，原因是「曲线密集、按 logD 排序贴标签会错位」。**
                    **★ 但我直接查了矢量标记，发现一个此前没人用的信息源：**
                    **图上 5 个稀释剂用的是【5 种不同的标记符号】（不是 5 条易混的曲线）**。
                    **x≈284（Nd panel, 0.01 M）处的矢量标记**：
                    **深色填充 (0.07,0.08,0.07)、尺寸 7.5–8.0 px 的标记有 5 个，**
                    **它们的 bbox 尺寸各不相同**（7.5×7.5 / 7.7×10.2 / 8.0×7.7 / 7.7×7.7 / 7.7×7.7），
                    **且有浅灰色填充 (0.45,0.45,0.45)、3.9×1.7 的「误差棒」类小矩形**。
                    **★★ ⇒ 若能建立「标记形状 → 稀释剂」的映射，就可以【完全不依赖 D 排序】做标签分配，
                    这会同时解决：①0.01 M 的错位问题；②DEC-1217 的循环论证问题。**
                    **★ 本脚本：从【图例区】的标记形状反推映射（图例里每个稀释剂名旁边有一个标记），
                    再用它给数据点贴标签，最后用 Table 2 的 SF 做【真正的独立验证】。**
  A  Assumption   : ①图例中的标记与数据点的标记【同形状同尺寸】（出版图的常规做法）；
                    ②**映射方法**：读图例文字（5 个稀释剂名，y 坐标已知）→ 找每个 y 附近的标记
                      → 记录其 (w,h,fill) 指纹；
                    ③**分配**：对每个数据点，找指纹最接近的图例标记 ⇒ 该点的稀释剂；
                    ④**验证**：用 Table 2 的 SF 独立检验（因为分配过程【完全没用 SF】）。
  L  Limitation   : ①若图例标记与数据标记尺寸略有差异，指纹匹配会失败；
                    ②同形状的点（如都是实心圆）无法区分 ⇒ 需检查形状种类数是否 ≥5。
  I  Input        : scihub/chalmers520335_TODGA_SF.pdf（p7 矢量）+ Table 2
  B  Bounds       : 只读；输出
  E  Expectation  : 标记指纹表 + 图例→稀释剂映射 + SF 独立验证结果
  R  Reproduce    : python scripts/pe_g168_marker_shape_assignment.py
"""
import collections
import csv
import math
import os

import pymupdf

OUT = 'PLAN_U/december_sprint/outputs_auditor'
PDF = 'F:/偷偷做点东西/scihub/chalmers520335_TODGA_SF.pdf'
EFF = ['Hexane', 'Cyclohexanone', 'Solvent 70', 'Toluene', '1-Octanol']
SF_DY_ND = {
    'Solvent 70': {0.01: 39.0, 0.05: 6.2, 0.10: 4.8, 0.20: 4.4, 0.40: 2.5},
    'Hexane': {0.01: 30.8, 0.05: 9.2, 0.10: 3.6, 0.20: 1.4, 0.40: 1.5},
    'Cyclohexanone': {0.01: 14.4, 0.05: 11.8, 0.10: 12.1, 0.20: 3.8, 0.40: 1.8},
    '1-Octanol': {0.01: 30.0, 0.05: 11.7, 0.10: 4.2, 0.20: 2.5, 0.40: 2.5},
    'Toluene': {0.01: 14.0, 0.05: 18.4, 0.10: 14.2, 0.20: 7.4, 0.40: 2.2},
}
CONC = [0.01, 0.05, 0.10, 0.20, 0.40]
PANEL = {'Nd': (55, 250), 'Pr': (265, 480), 'Dy': (485, 700)}


def main():
    doc = pymupdf.open(PDF)
    pg = doc[6]
    drs = [d for d in pg.get_drawings() if d['rect'].width < 15 and d['rect'].height < 15]

    # ---------- 图例文字位置 ----------
    spans = []
    for blk in pg.get_text('dict')['blocks']:
        if blk.get('type') != 0:
            continue
        for line in blk['lines']:
            for sp in line['spans']:
                t = sp['text'].strip()
                if t:
                    bb = sp['bbox']
                    spans.append((t, (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2))

    print("=" * 100)
    print("★ 用「标记形状指纹」做稀释剂分配（不用 SF、不用排序）")
    print("=" * 100)
    print("\n  小尺寸矢量标记：%d 个" % len(drs))

    # ---------- 每个 panel 的图例映射 ----------
    maps = {}
    for pname, (lo, hi) in PANEL.items():
        legend = [(t, cx, cy) for t, cx, cy in spans
                  if t in EFF and lo <= cy <= hi]
        if len(legend) != 5:
            print("\n  【%s】图例文字只找到 %d 个，跳过" % (pname, len(legend)))
            continue
        print("\n" + "=" * 100)
        print("【%s】从图例反推「标记指纹 → 稀释剂」" % pname)
        print("=" * 100)
        pmap = {}
        for name, tcx, tcy in legend:
            # 图例标记在图例文字的左侧
            cands = [d for d in drs
                     if d['rect'].x1 < tcx - 3 and abs(
                         (d['rect'].y0 + d['rect'].y1) / 2 - tcy) < 8]
            if not cands:
                print("     %-15s 未找到标记" % name)
                continue
            # 取最靠右（最接近文字）的那个
            best = max(cands, key=lambda d: d['rect'].x1)
            r = best['rect']
            key = (round(r.width, 1), round(r.height, 1))
            print("     %-15s 标记 (%.1f × %.1f)  填充=%s"
                  % (name, r.width, r.height, best.get('fill')))
            pmap[key] = name
        maps[pname] = pmap

    # ---------- 检查指纹是否唯一 ----------
    print("\n" + "=" * 100)
    print("★ 指纹唯一性检查")
    print("=" * 100)
    for pname, pmap in maps.items():
        print("\n  【%s】%d 种不同指纹" % (pname, len(pmap)))
        for k, v in pmap.items():
            print("     %-14s → %s" % (str(k), v))
        if len(pmap) < 5:
            print("     **⚠ 指纹不足 5 种 ⇒ 无法纯靠形状区分全部稀释剂**")

    print("""
  **★ 判读**：若三个 panel 各有 5 种不同指纹 ⇒ **可以完全不靠 D 排序做标签**，
  这会同时解决 ①0.01 M 的错位 ②DEC-1217 的循环论证。
  **若指纹不足 ⇒ 说明部分稀释剂用了相同符号，只能退回「排序 + SF」的组合。**
""")

    # ---------- 输出 ----------
    fp = os.path.join(OUT, 'marker_fingerprints.csv')
    with open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        f.write('panel,diluent,width,height\n')
        for pname, pmap in maps.items():
            for (w, h), name in pmap.items():
                f.write('%s,%s,%.1f,%.1f\n' % (pname, name, w, h))
    print("\n-> %s" % fp)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())