#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g21_probe.py — 定位 Liu 2020 Fig. 2 的坐标轴刻度（用 PDF 矢量文字坐标）
=====================================================================================
CALIBER_CARD
  C  Context      : Fig. 2 本身是位图（xref95），但**坐标轴刻度数字是 PDF 的矢量文字**
                    ⇒ 可用 PyMuPDF 的 `get_text("dict")` 拿到刻度标签的**精确 bbox**，
                    从而**确定性地**定位 x 轴（0..6 M）与 y 轴（0.01..1000 对数刻度）。
                    **★ 这比任何图像启发式都可靠。**
  A  Assumption   : ①从 p3 的文字块中找出「0 1 2 3 4 5 6」这组 x 刻度标签
                       （位于 Fig.2 下方）与「0.01 0.1 1 10 100 1000」这组 y 刻度标签
                       （位于 Fig.2 左侧）；
                    ②用它们的中心坐标做线性映射。
  L  Limitation   : 需人工核对筛出的标签是否属于 Fig.2（页面上还有其他图与文字）。
  I  Input        : PLAN_D/raw/source_pdf/s10967-020-07242-1.pdf 第 3 页
  B  Bounds       : 只读；输出刻度坐标
  E  Expectation  : x 刻度 7 个、y 刻度 6 个的精确 pt 坐标
  R  Reproduce    : python scripts/pe_g21_probe.py
"""
import os

import pymupdf

PDF = "PLAN_D/raw/source_pdf/s10967-020-07242-1.pdf"
OUT = "PLAN_E/g21_liu2020_fig2"


def main():
    doc = pymupdf.open(PDF)
    page = doc[2]                      # p3
    print("页面 %.1f × %.1f pt" % (page.rect.width, page.rect.height))
    print("图块位置:", [page.get_image_rects(i[0]) for i in page.get_images(full=True)])

    d = page.get_text("dict")
    words = []
    for blk in d["blocks"]:
        if blk.get("type") != 0:
            continue
        for line in blk["lines"]:
            for sp in line["spans"]:
                t = sp["text"].strip()
                if t:
                    words.append((t, sp["bbox"]))
    print("文字块数: %d" % len(words))

    # Fig.2 的图块位置（PDF 坐标）
    rects = [page.get_image_rects(i[0]) for i in page.get_images(full=True)]
    fig = max((r[0] for r in rects if r), key=lambda r: r.get_area())
    print("Fig.2 位置: %s" % fig)

    # x 刻度候选：纯数字 0..6，位于图块下方
    print("\n【x 刻度候选】在 Fig.2 下方 (y > %.0f)" % fig.y1)
    xs = []
    for t, bb in words:
        if t in ("0", "1", "2", "3", "4", "5", "6") and bb[1] > fig.y1 - 5:
            xs.append((t, bb))
            print("   %-3s bbox=(%.1f, %.1f, %.1f, %.1f) 中心 x=%.1f"
                  % (t, bb[0], bb[1], bb[2], bb[3], (bb[0] + bb[2]) / 2))
    xs.sort(key=lambda v: v[1][0])
    if len(xs) >= 5:
        print("\n  ⇒ x 刻度中心: %s"
              % [(t, round((bb[0] + bb[2]) / 2, 1)) for t, bb in xs])

    # y 刻度候选：0.01/0.1/1/10/100/1000 位于图块左侧
    print("\n【y 刻度候选】在 Fig.2 左侧 (x < %.0f)" % fig.x0)
    ys = []
    for t, bb in words:
        if t in ("0.01", "0.1", "1", "10", "100", "1000") and bb[2] < fig.x0 + 8:
            ys.append((t, bb))
            print("   %-6s bbox=(%.1f, %.1f, %.1f, %.1f) 中心 y=%.1f"
                  % (t, bb[0], bb[1], bb[2], bb[3], (bb[1] + bb[3]) / 2))
    ys.sort(key=lambda v: v[1][1])
    if len(ys) >= 4:
        print("\n  ⇒ y 刻度中心: %s"
              % [(t, round((bb[1] + bb[3]) / 2, 1)) for t, bb in ys])

    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "fig2_tick_positions.txt"), "w",
              encoding="utf-8") as f:
        f.write("PDF 坐标（pt）\n")
        f.write("x 刻度:\n")
        for t, bb in xs:
            f.write("  %s  cx=%.3f\n" % (t, (bb[0] + bb[2]) / 2))
        f.write("y 刻度:\n")
        for t, bb in ys:
            f.write("  %s  cy=%.3f\n" % (t, (bb[1] + bb[3]) / 2))
    print("\n-> %s" % os.path.join(OUT, "fig2_tick_positions.txt"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
