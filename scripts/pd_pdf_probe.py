#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_pdf_probe.py — 探查 PDF 内部结构，判断图是矢量还是位图
==========================================================
CALIBER_CARD
  C  Context      : PLAN D 步骤 6 卡在缺少 PDF 光栅化库（无 fitz/pdftoppm/gs）。
                    若图为矢量绘制，可直接解析内容流取精确坐标，精度远高于像素数字化。
  A  Assumption   : PDF 1.4+ 常规结构，FlateDecode 压缩，对象用 "N G obj ... endobj" 包裹。
  L  Limitation   : 不做完整 xref/加密/对象流(ObjStm)解析；只用于探查与定位，不作为最终数据源。
  I  Input        : PLAN_D/raw/source_pdf/*.pdf
  B  Bounds       : 只读；不修改原始 PDF。
  E  Expectation  : 输出每页内容流长度、路径算子计数、图像 XObject 清单。
  R  Reproduce    : python scripts/pd_pdf_probe.py
"""
import re
import sys
import zlib
import os

PDFS = [
    ("LIU2020", "PLAN_D/raw/source_pdf/s10967-020-07242-1.pdf"),
    ("LIU2022", "PLAN_D/raw/source_pdf/d1ra07020g.pdf"),
]


def load_objects(data):
    """粗解析：对象号 -> 对象体（不含 obj/endobj）"""
    objs = {}
    for m in re.finditer(rb"(?<![0-9])(\d+)\s+(\d+)\s+obj\b", data):
        num = int(m.group(1))
        start = m.end()
        end = data.find(b"endobj", start)
        if end < 0:
            continue
        objs[num] = data[start:end]
    return objs


def split_stream(body):
    """返回 (raw_stream_bytes_or_None, dict_part_bytes)"""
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


def decode(raw, dict_part):
    if raw is None:
        return None
    if b"/FlateDecode" in dict_part:
        try:
            return zlib.decompress(raw)
        except Exception:
            try:
                return zlib.decompressobj().decompress(raw)
            except Exception:
                return None
    return raw


def probe(tag, path):
    if not os.path.exists(path):
        print("  [缺失] %s" % path)
        return
    data = open(path, "rb").read()
    objs = load_objects(data)
    print("  %s: %d 字节, %d 个对象" % (path, len(data), len(objs)))

    n_img = 0
    n_content = 0
    tot_content = 0
    best = []
    for num, body in objs.items():
        raw, dict_part = split_stream(body)
        if raw is None:
            continue
        if b"/Subtype" in dict_part and b"/Image" in dict_part:
            n_img += 1
            w = re.search(rb"/Width\s+(\d+)", dict_part)
            h = re.search(rb"/Height\s+(\d+)", dict_part)
            f = re.search(rb"/Filter\s*/(\w+)", dict_part)
            print("    [图像XObject] obj %d  %sx%s  filter=%s  raw=%dB" % (
                num,
                w.group(1).decode() if w else "?",
                h.group(1).decode() if h else "?",
                f.group(1).decode() if f else "none",
                len(raw)))
            continue
        dec = decode(raw, dict_part)
        if dec is None:
            continue
        # 判断是否像内容流：含路径/文本算子
        nm = len(re.findall(rb"(?<![A-Za-z])\d*\.?\d+\s+\d*\.?\d+\s+m\b", dec))
        nl = len(re.findall(rb"(?<![A-Za-z])\d*\.?\d+\s+\d*\.?\d+\s+l\b", dec))
        if nm + nl > 50:
            n_content += 1
            tot_content += len(dec)
            best.append((nm + nl, num, len(dec), nm, nl))

    print("    图像 XObject 数 = %d" % n_img)
    print("    疑似内容流数 = %d, 合计 %d 字节" % (n_content, tot_content))
    best.sort(reverse=True)
    print("    路径算子最多的 6 个流：")
    for tot, num, ln, nm, nl in best[:6]:
        print("      obj %-5d  解压=%7dB  m=%-5d l=%-5d" % (num, ln, nm, nl))


def main():
    print("=" * 78)
    print("PDF 结构探查 — 判断图是矢量还是位图")
    print("=" * 78)
    for tag, path in PDFS:
        print("\n[%s]" % tag)
        probe(tag, path)
    print("\n" + "=" * 78)
    print("判读：若 图像XObject 数很少而路径算子很多 -> 图为矢量，可直接解析坐标")
    print("=" * 78)


if __name__ == "__main__":
    main()
