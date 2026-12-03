#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_step_a3_extract.py — 从 PDF 直接提取嵌入式图像（图的原生分辨率）
==================================================================
CALIBER_CARD
  C  Context      : PLAN D 步骤 6。无 fitz/pdftoppm/gs；探查发现四张目标图在 PDF 内
                    均为嵌入式位图（FlateDecode 或 DCTDecode），故直接解出图像对象，
                    避免"渲染整页再裁"带来的重采样损失。
  A  Assumption   : 图像对象为单流、非分片(/DecodeParms 无 /ColorTransform 复杂情形)；
                    支持 FlateDecode(+PNG Predictor 10~15) 与 DCTDecode(JPEG 直出)。
  L  Limitation   : 不做 JBIG2/CCITT/索引色+SMask 合成；不做页面放置矩阵还原，
                    故裁剪框以"整幅图像"为单位，靠尺寸与目视比对确认图号。
  I  Input        : PLAN_D/raw/source_pdf/{s10967-020-07242-1.pdf, d1ra07020g.pdf}
  B  Bounds       : 只读 PDF；输出写入 PLAN_D/raw/figure_crops/_extracted/
  E  Expectation  : 每张候选图存为 PNG，记录 宽x高/过滤器/字节数 到清单 CSV。
  R  Reproduce    : python scripts/pd_step_a3_extract.py
"""
import os
import re
import zlib
import struct
import csv

from PIL import Image

PDFS = [
    ("LIU2020", "PLAN_D/raw/source_pdf/s10967-020-07242-1.pdf"),
    ("LIU2022", "PLAN_D/raw/source_pdf/d1ra07020g.pdf"),
]
OUT = "PLAN_D/raw/figure_crops/_extracted"
MIN_PIX = 400 * 300          # 小于此的当作图标/装饰
MIN_BYTES = 8000             # 过滤极小流


def load_objects(data):
    objs = {}
    for m in re.finditer(rb"(?<![0-9])(\d+)\s+(\d+)\s+obj\b", data):
        num = int(m.group(1))
        start = m.end()
        end = data.find(b"endobj", start)
        if end >= 0:
            objs[num] = data[start:end]
    return objs


def split_stream(body):
    i = body.find(b"stream")
    if i < 0:
        return None, body
    dict_part = body[:i]
    j = i + len(b"stream")
    if body[j:j + 2] == b"\r\n":
        j += 2
    elif body[j:j + 1] in (b"\n", b"\r"):
        j += 1
    k = body.rfind(b"endstream")
    if k < 0:
        return None, dict_part
    return body[j:k], dict_part


def getint(d, key, default=None):
    m = re.search(rb"/" + key.encode() + rb"\s+(\d+)", d)
    return int(m.group(1)) if m else default


def png_unpredict(raw, w, h, bpp, colors):
    """PNG 行预测器（Predictor>=10），按行重建"""
    stride = w * colors * bpp
    out = bytearray()
    prev = bytearray(stride)
    pos = 0
    for _ in range(h):
        if pos >= len(raw):
            break
        ft = raw[pos]
        pos += 1
        row = bytearray(raw[pos:pos + stride])
        pos += stride
        if len(row) < stride:
            row.extend(b"\x00" * (stride - len(row)))
        if ft == 1:      # Sub
            for i in range(colors * bpp, stride):
                row[i] = (row[i] + row[i - colors * bpp]) & 0xFF
        elif ft == 2:    # Up
            for i in range(stride):
                row[i] = (row[i] + prev[i]) & 0xFF
        elif ft == 3:    # Average
            for i in range(stride):
                left = row[i - colors * bpp] if i >= colors * bpp else 0
                row[i] = (row[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ft == 4:    # Paeth
            for i in range(stride):
                a = row[i - colors * bpp] if i >= colors * bpp else 0
                b = prev[i]
                c = prev[i - colors * bpp] if i >= colors * bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                row[i] = (row[i] + pr) & 0xFF
        out.extend(row)
        prev = row
    return bytes(out)


def extract(tag, path):
    data = open(path, "rb").read()
    objs = load_objects(data)
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for num in sorted(objs):
        body = objs[num]
        raw, d = split_stream(body)
        if raw is None:
            continue
        if not (b"/Subtype" in d and b"/Image" in d):
            continue
        w = getint(d, "Width")
        h = getint(d, "Height")
        if not w or not h or w * h < MIN_PIX or len(raw) < MIN_BYTES:
            continue
        bpc = getint(d, "BitsPerComponent", 8)
        is_mask = b"/ImageMask" in d and b"/ImageMask true" in d
        if is_mask or bpc != 8:
            continue
        cs = b"DeviceGray"
        colors = 1
        if b"/DeviceRGB" in d or b"/CalRGB" in d:
            cs, colors = b"DeviceRGB", 3
        elif b"/DeviceCMYK" in d:
            cs, colors = b"DeviceCMYK", 4
        # 索引色暂跳过（需调色板）
        if b"/Indexed" in d:
            continue

        img = None
        try:
            if b"/DCTDecode" in d:
                import io
                img = Image.open(io.BytesIO(raw))
                img.load()
            elif b"/FlateDecode" in d:
                dec = zlib.decompress(raw)
                pred = getint(d, "Predictor", 1)
                if pred >= 10:
                    dec = png_unpredict(dec, w, h, bpc // 8, colors)
                mode = {1: "L", 3: "RGB", 4: "CMYK"}[colors]
                img = Image.frombytes(mode, (w, h), dec[:w * h * colors])
            else:
                continue
        except Exception as e:
            print("    [跳过] obj %-4d %dx%d  %s" % (num, w, h, e))
            continue

        if img is None:
            continue
        if img.mode == "CMYK":
            img = img.convert("RGB")
        fn = "%s_obj%03d_%dx%d.png" % (tag, num, w, h)
        fp = os.path.join(OUT, fn)
        img.save(fp)
        filt = "DCT" if b"/DCTDecode" in d else ("FLATE+pred" if getint(d, "Predictor", 1) >= 10 else "FLATE")
        rows.append({
            "tag": tag, "obj": num, "file": fn,
            "width": w, "height": h, "filter": filt,
            "stream_bytes": len(raw),
            "png_bytes": os.path.getsize(fp),
        })
        print("    obj %-4d %4dx%-4d %-10s -> %s" % (num, w, h, filt, fn))
    return rows


def main():
    print("=" * 78)
    print("提取 PDF 嵌入式图像（原生分辨率）")
    print("=" * 78)
    allrows = []
    for tag, path in PDFS:
        print("\n[%s] %s" % (tag, path))
        if not os.path.exists(path):
            print("  [缺失]")
            continue
        allrows += extract(tag, path)

    man = os.path.join(OUT, "_EXTRACT_MANIFEST.csv")
    with open(man, "w", newline="", encoding="utf-8-sig") as f:
        wtr = csv.DictWriter(f, fieldnames=["tag", "obj", "file", "width", "height",
                                            "filter", "stream_bytes", "png_bytes"])
        wtr.writeheader()
        wtr.writerows(allrows)
    print("\n共提取 %d 张 -> %s" % (len(allrows), man))
    print("清单：%s" % man)


if __name__ == "__main__":
    main()
