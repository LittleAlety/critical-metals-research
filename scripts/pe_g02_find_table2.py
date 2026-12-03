#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g02_find_table2.py — 定位 Swami 2020 的 Table 2（LOC/CAC）在 PDF 中的页码
============================================================================
CALIBER_CARD
  C  Context      : 需读取 Table 2 的 LOC/CAC 数值。逐页渲染试错成本高，
                    故先用文本层定位表头所在页，再渲染该页。
  A  Assumption   : Table 2 表头含 "LOC"/"CAC" 关键词与金属/配体/稀释剂列名。
  L  Limitation   : 仅定位页码，不解析表内容。
  I  Input        : scihub 得到的 accepted manuscript PDF
  B  Bounds       : 只读
  E  Expectation  : Table 2 所在页码
  R  Reproduce    : python scripts/pe_g02_find_table2.py
"""
import re
import zlib

PDF = ("F:/偷偷做点东西/scihub/The effect of alkyl chain length attached to the "
       "diglycolamide and n-paraffin on the aggregation behaviour of diglycolamide "
       "and MD simulation of aggregates.pdf")

KEYS = [b"LOC", b"CAC", b"Octane-", b"Decane-", b"Tetradecane-", b"Table 2"]


def main():
    data = open(PDF, "rb").read()
    # 逐个对象解码内容流，打印含关键词的流及其序号
    hits = {}
    for m in re.finditer(rb"(\d+)\s+(\d+)\s+obj\b", data):
        num = int(m.group(1))
        start = m.end()
        end = data.find(b"endobj", start)
        if end < 0:
            continue
        body = data[start:end]
        i = body.find(b"stream")
        if i < 0:
            continue
        j = i + 6
        if body[j:j + 2] == b"\r\n":
            j += 2
        elif body[j:j + 1] in (b"\n", b"\r"):
            j += 1
        k = body.rfind(b"endstream")
        if k < 0:
            continue
        raw = body[j:k]
        dec = None
        if b"/FlateDecode" in body[:i]:
            try:
                dec = zlib.decompress(raw)
            except Exception:
                try:
                    dec = zlib.decompressobj().decompress(raw)
                except Exception:
                    dec = None
        else:
            dec = raw
        if not dec:
            continue
        found = [k2.decode() for k2 in KEYS if k2 in dec]
        if found:
            hits[num] = found

    print("含关键词的对象：")
    for num in sorted(hits):
        print("  obj %-6d %s" % (num, hits[num]))

    # 页 → 内容流 映射
    print("\n页面结构（/Type /Page 的 /Contents 引用）：")
    pages = re.findall(rb"/Type\s*/Page[^s].{0,600}?/Contents\s+(\d+)\s+\d+\s+R", data, re.S)
    for pi, cref in enumerate(pages, 1):
        cn = int(cref)
        mark = " ★" if cn in hits else ""
        print("  PDF页 %2d -> obj %d%s %s"
              % (pi, cn, mark, hits.get(cn, "")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
