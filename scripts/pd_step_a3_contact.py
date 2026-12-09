#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_step_a3_contact.py — 生成提取图像的缩略总览图，用于确认图号归属
==================================================================
CALIBER_CARD
  C  Context      : 从两份 PDF 共提取 17 张嵌入式图像，需快速目视确认哪几张对应
                    PLAN D 指定的四张目标图（Liu2020 Fig2/Fig3、Liu2022 Fig3/Fig4）。
  A  Assumption   : 逐张 read_image 成本高；拼成带标签的缩略总览可一次判读。
  L  Limitation   : 缩略图仅用于"识别图号"，不作为数字化数据来源。
  I  Input        : PLAN_D/raw/figure_crops/_extracted/*.png + _EXTRACT_MANIFEST.csv
  B  Bounds       : 只读图像；输出 _CONTACT_SHEET.png
  E  Expectation  : 单张 PNG，每格标注 tag/obj/宽x高。
  R  Reproduce    : python scripts/pd_step_a3_contact.py
"""
import os
import csv
import math
from PIL import Image, ImageDraw

SRC = "PLAN_D/raw/figure_crops/_extracted"
MAN = os.path.join(SRC, "_EXTRACT_MANIFEST.csv")
OUTP = os.path.join(SRC, "_CONTACT_SHEET.png")

CELL_W = 620
COLS = 3
PAD = 8
LABEL_H = 20


def main():
    rows = []
    with open(MAN, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            rows.append(r)
    rows.sort(key=lambda r: (r["tag"], int(r["obj"])))

    cells = []
    for r in rows:
        fp = os.path.join(SRC, r["file"])
        if not os.path.exists(fp):
            continue
        im = Image.open(fp).convert("RGB")
        scale = CELL_W / im.width
        nh = max(40, int(im.height * scale))
        im = im.resize((CELL_W, nh), Image.LANCZOS)
        cells.append((im, "%s obj%s  %sx%s" % (r["tag"], r["obj"], r["width"], r["height"])))

    nrow = math.ceil(len(cells) / COLS)
    row_h = []
    for i in range(nrow):
        chunk = cells[i * COLS:(i + 1) * COLS]
        row_h.append(max(c[0].height for c in chunk) + LABEL_H + PAD)

    W = COLS * (CELL_W + PAD) + PAD
    H = sum(row_h) + PAD
    sheet = Image.new("RGB", (W, H), (255, 255, 255))
    dr = ImageDraw.Draw(sheet)

    y = PAD
    for i in range(nrow):
        chunk = cells[i * COLS:(i + 1) * COLS]
        x = PAD
        for im, lab in chunk:
            dr.rectangle([x - 1, y - 1, x + CELL_W, y + im.height], outline=(200, 200, 200))
            sheet.paste(im, (x, y))
            dr.text((x + 3, y + im.height + 4), lab, fill=(180, 0, 0))
            x += CELL_W + PAD
        y += row_h[i]

    sheet.save(OUTP)
    print("总览图 -> %s  (%dx%d, %d 格)" % (OUTP, W, H, len(cells)))


if __name__ == "__main__":
    main()
