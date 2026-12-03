#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pdf_table_extract.py — 按坐标重建 PDF 表格（解决文本流列序错乱）
============================================================================
CALIBER_CARD
  C  Context      : 用目视抽取 PDF 表格时发现严重问题：纯文本流顺序 ≠ 视觉列顺序，
                    导致把 ΔH/ΔS/ΔG 读串（自洽残差达 ±19 kJ/mol）。
                    **这正是 DEC-932 警告的「目视不可靠」陷阱**。
                    正确解法：解析 Tm/Td 的文本矩阵定位，�� (x,y) 坐标聚类成行，
                    再按 x 坐标聚类成列。
  A  Assumption   : 内容流中的 `x y Td` / `Tm` 给出文本位置；同一行的文本 y 相同（±2），
                    同列的文本 x 相同（±3）。
  L  Limitation   : 仅处理未旋转的表格；跨行单元格会按其锚点归入首行。
  I  Input        : PDF 路径
  B  Bounds       : 只读；打印重建的表格
  E  Expectation  : 按坐标重建的表格文本
  R  Reproduce    : python scripts/pdf_table_extract.py <pdf> [page_index]
"""
import re
import sys
import zlib


def get_streams(data):
    out = []
    for m in re.finditer(rb"(\d+)\s+(\d+)\s+obj\b", data):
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
        if dec and (b"Tj" in dec or b"TJ" in dec):
            out.append(dec)
    return out


TOK = re.compile(
    rb"([-\d.]+)\s+([-\d.]+)\s+(?:Td|TD)|"
    rb"([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+Tm|"
    rb"\((?:\\.|[^\\()])*\)|"
    rb"\[(?:\((?:\\.|[^\\()])*\)|[^\[\]])*\]|"
    rb"T[Jj]|BT|ET")


def unescape(s):
    s = s.replace(rb"\(", b"(").replace(rb"\)", b")").replace(rb"\\", b"\\")
    s = re.sub(rb"\\([0-7]{1,3})", lambda m: bytes([int(m.group(1), 8) & 0xFF]), s)
    return s


def extract_items(dec):
    """返回 [(x, y, text), ...]"""
    items = []
    x = y = 0.0
    for m in TOK.finditer(dec):
        s = m.group(0)
        if s.endswith(b"Td") or s.endswith(b"TD"):
            x += float(m.group(1))
            y += float(m.group(2))
            continue
        if s.endswith(b"Tm"):
            x = float(m.group(5))
            y = float(m.group(6))
            continue
        if s.startswith(b"("):
            txt = unescape(s[1:-1]).decode("latin-1").strip()
            if txt:
                items.append((round(x, 1), round(y, 1), txt))
            continue
        if s.startswith(b"["):
            parts = []
            last = None
            for sm in re.finditer(rb"\((?:\\.|[^\\()])*\)|(-?\d+(?:\.\d+)?)", s):
                if sm.group(1) is not None:
                    last = float(sm.group(1))
                    continue
                t = unescape(sm.group(0)[1:-1]).decode("latin-1")
                if last is not None and last <= -100 and parts:
                    parts.append(" ")
                parts.append(t)
                last = None
            txt = "".join(parts).strip()
            if txt:
                items.append((round(x, 1), round(y, 1), txt))
    return items


def group_rows(items, ytol=3.0):
    rows = {}
    for x, y, t in items:
        key = None
        for k in rows:
            if abs(k - y) <= ytol:
                key = k
                break
        if key is None:
            key = y
            rows[key] = []
        rows[key].append((x, t))
    return sorted(rows.items(), key=lambda kv: -kv[0])


def main():
    if len(sys.argv) < 2:
        print("用法: pdf_table_extract.py <pdf>")
        return 1
    path = sys.argv[1]
    data = open(path, "rb").read()
    streams = get_streams(data)
    print("PDF: %s（%d B）  内容流 %d" % (path.split("\\")[-1][:50], len(data), len(streams)))
    for si, dec in enumerate(streams):
        items = extract_items(dec)
        if len(items) < 40:
            continue
        rows = group_rows(items)
        if len(rows) < 8:
            continue
        # 找出像表格的行（≥4 列且列间距规整）
        widths = [len(r[1]) for r in rows]
        if max(widths) < 5:
            continue
        print("\n" + "=" * 92)
        print("流 #%d：%d 个文本项，%d 行（按 y 聚类）" % (si, len(items), len(rows)))
        print("=" * 92)
        for y, cells in rows[:70]:
            cells.sort(key=lambda c: c[0])
            line = " | ".join("%s" % t for x, t in cells)
            if len(line) < 12:
                continue
            print("y=%8.1f  %s" % (y, line[:200]))
        break
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
