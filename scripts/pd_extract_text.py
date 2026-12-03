#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_extract_text.py — 从 PDF 提取文本层（纯 Python，无第三方库）
=============================================================
CALIBER_CARD
  C  Context      : 需核对 Liu2020/Liu2022 的实验条件（配体浓度、接触时间、相比）
                    以判断两张酸度扫描图是否可比。无 pypdf/pdfplumber，
                    但 PDF 文本层可直接解 FlateDecode 内容流取 Tj/TJ 字符串。
  A  Assumption   : 文本以字面字符串 ( ) 或十六进制 < > 编码；单字节编码可 latin-1 解码。
  L  Limitation   : 不做 CID/ToUnicode 映射，希腊字母与上下标可能丢失或错位；
                    不还原版面顺序，词语可能跨行拼接。仅用于关键词定位与上下文阅读。
  I  Input        : PLAN_D/raw/source_pdf/*.pdf
  B  Bounds       : 只读 PDF；输出文本到 PLAN_D/raw/source_pdf/_text/
  E  Expectation  : 每份 PDF 一个 .txt；打印关键词命中处的上下文。
  R  Reproduce    : python scripts/pd_extract_text.py
"""
import os
import re
import zlib

PDFS = [
    ("Liu2020", "PLAN_D/raw/source_pdf/s10967-020-07242-1.pdf"),
    ("Liu2022", "PLAN_D/raw/source_pdf/d1ra07020g.pdf"),
]
OUTD = "PLAN_D/raw/source_pdf/_text"

KEYWORDS = ["0.024", "0.012", "contact", "min", "O:A", "O : A", "ratio",
            "kerosene", "octanol", "HNO3", "Fig", "extractant concentration",
            "DMDODGA", "LII", "LI ", "slope", "coordination"]


def load_objects(data):
    objs = {}
    for m in re.finditer(rb"(?<![0-9])(\d+)\s+(\d+)\s+obj\b", data):
        n = int(m.group(1))
        s = m.end()
        e = data.find(b"endobj", s)
        if e > 0:
            objs[n] = data[s:e]
    return objs


def decode_streams(objs):
    """返回 [(objnum, decompressed_bytes), ...]（仅含 BT 的文本流）"""
    out = []
    for n in sorted(objs):
        b = objs[n]
        i = b.find(b"stream")
        if i < 0:
            continue
        d = b[:i]
        if b"/FlateDecode" not in d:
            continue
        j = i + 6
        if b[j:j + 2] == b"\r\n":
            j += 2
        elif b[j:j + 1] in (b"\n", b"\r"):
            j += 1
        k = b.rfind(b"endstream")
        if k < 0:
            continue
        try:
            dec = zlib.decompress(b[j:k])
        except Exception:
            continue
        if b"BT" in dec:
            out.append((n, dec))
    return out


LIT = re.compile(rb"\((?:\\.|[^\\()])*\)")


def unescape(s):
    s = s.replace(b"\\(", b"(").replace(b"\\)", b")")
    s = s.replace(b"\\\\", b"\\")
    s = re.sub(rb"\\[0-7]{1,3}", lambda m: bytes([int(m.group(0)[1:], 8) & 0xFF]), s)
    return s


def extract_text(streams):
    """按对象顺序拼接，遇到 Td/TD/T* 插入空格或换行"""
    parts = []
    for n, dec in streams:
        # 以文本定位算子切段，保留粗略版面线索
        buf = []
        for m in LIT.finditer(dec):
            buf.append(unescape(m.group(0)[1:-1]).decode("latin-1"))
        parts.append(" ".join(buf))
    return "\n\n".join(parts)


def main():
    os.makedirs(OUTD, exist_ok=True)
    for tag, path in PDFS:
        if not os.path.exists(path):
            print("[缺失] %s" % path)
            continue
        data = open(path, "rb").read()
        objs = load_objects(data)
        streams = decode_streams(objs)
        txt = extract_text(streams)
        fp = os.path.join(OUTD, "%s.txt" % tag)
        with open(fp, "w", encoding="utf-8", newline="\n") as f:
            f.write(txt)
        print("\n" + "=" * 78)
        print("%s: %d 个文本流, %d 字符 -> %s" % (tag, len(streams), len(txt), fp))
        flat = re.sub(r"\s+", " ", txt)
        for kw in KEYWORDS:
            hits = [m.start() for m in re.finditer(re.escape(kw), flat)]
            if hits:
                print("  [%s] %d 处" % (kw, len(hits)))
                for h in hits[:3]:
                    seg = flat[max(0, h - 90):h + 110]
                    print("      …%s…" % seg)


if __name__ == "__main__":
    main()
