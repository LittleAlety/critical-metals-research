#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pdf_text_extract.py — 通用 PDF 文本层提取（纯 stdlib）
=======================================================
CALIBER_CARD
  C  Context      : 需要从 scihub 下载的 PDF 中提取正文与表格数据。
                    已有经验：直接解压 FlateDecode 流会混入字体子集噪声，
                    需要按内容流过滤 + 恢复阅读顺序（Td/TD/T* 定位）。
  A  Assumption   : 文本以字面字符串 ( ) 编码；Tj/TJ 为显示算子；
                    Td/TD/T* 为定位算子，可据此还原行序。
  L  Limitation   : 不做 ToUnicode 映射 ⇒ CID 字体子集可能解码错误；
                    表格结构靠坐标推断，不保证完美。
  I  Input        : 任意 PDF 路径
  B  Bounds       : 只读；输出 .txt 到指定目录
  E  Expectation  : 每 PDF 一个 txt；含行标记便于定位
  R  Reproduce    : python scripts/pdf_text_extract.py <pdf...> [--outdir DIR]
"""
import os
import re
import sys
import zlib


def decode_stream(raw, dict_part):
    if b"/FlateDecode" in dict_part:
        try:
            return zlib.decompress(raw)
        except Exception:
            try:
                return zlib.decompressobj().decompress(raw)
            except Exception:
                return None
    return raw


def unescape(s):
    s = s.replace(rb"\(", b"(").replace(rb"\)", b")").replace(rb"\\", b"\\")
    s = re.sub(rb"\\([0-7]{1,3})", lambda m: bytes([int(m.group(1), 8) & 0xFF]), s)
    return s


def extract_content_streams(data):
    """返回 [(objnum, decoded_bytes), ...]，仅含含文本算子的内容流"""
    out = []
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
        dict_part = body[:i]
        j = i + 6
        if body[j:j + 2] == b"\r\n":
            j += 2
        elif body[j:j + 1] in (b"\n", b"\r"):
            j += 1
        k = body.rfind(b"endstream")
        if k < 0:
            continue
        dec = decode_stream(body[j:k], dict_part)
        if not dec:
            continue
        if b"Tj" in dec or b"TJ" in dec:
            out.append((num, dec))
    return out


def stream_to_text(dec):
    """把内容流转成带行标记的文本"""
    lines = []
    cur = []
    # 逐个 token 处理：字符串、Tj/TJ、定位算子
    tok = re.compile(
        rb"\((?:\\.|[^\\()])*\)|"
        rb"\[(?:\((?:\\.|[^\\()])*\)|[^\[\]])*\]|"
        rb"T[dD*]|"
        rb"T[Jj]|"
        rb"BT|ET")
    for m in tok.finditer(dec):
        s = m.group(0)
        if s.startswith(b"("):
            cur.append(unescape(s[1:-1]).decode("latin-1"))
        elif s.startswith(b"["):
            # TJ 数组：相邻字串间的 kerning 偏移 <= -100 表示一个空格
            parts = []
            last_num = None
            for sm in re.finditer(
                    rb"\((?:\\.|[^\\()])*\)|(-?\d+(?:\.\d+)?)", s):
                if sm.group(1) is not None:
                    last_num = float(sm.group(1))
                    continue
                txt = unescape(sm.group(0)[1:-1]).decode("latin-1")
                if last_num is not None and last_num <= -100 and parts:
                    parts.append(" ")
                parts.append(txt)
                last_num = None
            cur.append("".join(parts))
        elif s in (b"Td", b"TD", b"T*"):
            if cur:
                lines.append("".join(cur))
                cur = []
        elif s in (b"Tj", b"TJ"):
            pass
    if cur:
        lines.append("".join(cur))
    return lines


def restore_spaces(line):
    """PDF 常用 kerning 定位而非空格，故抽取的文本单词会粘连。
    启发式：在「小写/大写字母 ↔ 字母」或「字母 ↔ 数字」之间补空格。"""
    if " " in line[:40] and len(line) > 40:
        return line          # 已有合理空格，跳过
    s = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", line)
    s = re.sub(r"(?<=[A-Za-z])(?=\d)", " ", s)
    s = re.sub(r"(?<=\d)(?=[A-Za-z])", " ", s)
    return s


def extract(path):
    data = open(path, "rb").read()
    streams = extract_content_streams(data)
    all_lines = []
    for num, dec in streams:
        all_lines.extend(stream_to_text(dec))
    # 合并：去掉空行与纯空白
    out = []
    for l in all_lines:
        l = l.strip()
        if l:
            out.append(restore_spaces(l))
    return out, len(streams)


def main():
    argv = sys.argv[1:]
    outdir = None
    files = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--outdir":
            outdir = argv[i + 1] if i + 1 < len(argv) else None
            i += 2
            continue
        if a.startswith("--"):
            i += 1
            continue
        files.append(a)
        i += 1
    if not files:
        print("用法: pdf_text_extract.py <pdf...> [--outdir DIR]")
        return 1
    if outdir:
        os.makedirs(outdir, exist_ok=True)
    for p in files:
        if not os.path.exists(p):
            print("[缺失] %s" % p)
            continue
        try:
            lines, nstreams = extract(p)
        except Exception as e:
            print("[失败] %s: %s" % (os.path.basename(p)[:50], e))
            continue
        name = os.path.splitext(os.path.basename(p))[0] + ".txt"
        dst = os.path.join(outdir, name) if outdir else os.path.splitext(p)[0] + ".txt"
        with open(dst, "w", encoding="utf-8", newline="\n") as f:
            for i, l in enumerate(lines):
                f.write("%05d\t%s\n" % (i, l))
        print("%-52s 流 %2d  行 %5d  -> %s"
              % (os.path.basename(p)[:52], nstreams, len(lines), dst))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
