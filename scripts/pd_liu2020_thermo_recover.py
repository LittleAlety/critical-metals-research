#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_liu2020_thermo_recover.py — 从 Liu2020 原文重建 Table 2 的正确 ΔH/ΔS
============================================================================
CALIBER_CARD
  C  Context      : Nd 论文 Table 2 证明本项目 Liu2020(LI) 的 ΔH/ΔS 两列转录有误
                    （14/14 不自洽，残差 −6.5 ~ −40.9 kJ/mol）；
                    而 ΔG 列是对的（12/14 与 ΔH+TΔS 精确吻合，印证「原文用错符号公式」）。
                    须回 Liu2020 原文重新提取 ΔH/ΔS。
  A  Assumption   : 用**坐标法**（Tm/Td 定位 → y 聚类成行 → x 聚类成列）重建表格，
                    不用文本流顺序（那正是当初出错的原因）。
                    正确性判据：ΔG = ΔH − T·ΔS（T=298 K）自洽。
  L  Limitation   : 数学字体子集可能使个别字符不可辨；逐格自洽性检验可筛出错误组合。
  I  Input        : PLAN_D/raw/source_pdf/s10967-020-07242-1.pdf（Liu2020 原文）
  B  Bounds       : 只读；输出到 PLAN_D/analysis/D04_acid_scan/（或 outputs/c248 修正区）
  E  Expectation  : Table 2 的 14 行正确 ΔH/ΔS/ΔG
  R  Reproduce    : python scripts/pd_liu2020_thermo_recover.py
"""
import os
import re
import sys
import zlib

PDF = "PLAN_D/raw/source_pdf/s10967-020-07242-1.pdf"
OUT = "outputs/c248/Liu2020_Table2_RECOVERED.csv"
T = 298.0
ORDER = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]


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
    items = []
    x = y = 0.0
    for m in TOK.finditer(dec):
        s = m.group(0)
        if s.endswith(b"Td") or s.endswith(b"TD"):
            x += float(m.group(1)); y += float(m.group(2)); continue
        if s.endswith(b"Tm"):
            x = float(m.group(5)); y = float(m.group(6)); continue
        if s.startswith(b"("):
            t = unescape(s[1:-1]).decode("latin-1").strip()
            if t:
                items.append((round(x, 1), round(y, 1), t))
            continue
        if s.startswith(b"["):
            parts = []; last = None
            for sm in re.finditer(rb"\((?:\\.|[^\\()])*\)|(-?\d+(?:\.\d+)?)", s):
                if sm.group(1) is not None:
                    last = float(sm.group(1)); continue
                t = unescape(sm.group(0)[1:-1]).decode("latin-1")
                if last is not None and last <= -100 and parts:
                    parts.append(" ")
                parts.append(t); last = None
            t = "".join(parts).strip()
            if t:
                items.append((round(x, 1), round(y, 1), t))
    return items


def group_rows(items, ytol=3.0):
    rows = {}
    for x, y, t in items:
        key = None
        for k in rows:
            if abs(k - y) <= ytol:
                key = k; break
        if key is None:
            key = y; rows[key] = []
        rows[key].append((x, t))
    return sorted(rows.items(), key=lambda kv: -kv[0])


NUMRX = re.compile(r"^[+\-−]?\d+(?:\.\d+)?$")


def parse_num(t):
    t = t.replace("−", "-").replace("–", "-").strip()
    if not NUMRX.match(t):
        return None
    return float(t)


def main():
    if not os.path.exists(PDF):
        print("原文不在：%s" % PDF)
        return 1
    data = open(PDF, "rb").read()
    streams = get_streams(data)
    print("内容流 %d" % len(streams))

    # 找出含 La/Ce/Pr... 与数值密集的行
    best = []
    for si, dec in enumerate(streams):
        items = extract_items(dec)
        if len(items) < 80:
            continue
        rows = group_rows(items)
        hits = 0
        cand = []
        for y, cells in rows:
            metals = [t for x, t in cells if t.strip() in ORDER]
            nums = [parse_num(t) for x, t in cells]
            nv = [n for n in nums if n is not None]
            if metals and len(nv) >= 3:
                hits += 1
                cand.append((y, cells))
        if hits >= 5:
            best.append((hits, si, cand))
    best.sort(reverse=True, key=lambda z: z[0])
    if not best:
        print("未找到 Table 2 候选行")
        return 1

    for hits, si, cand in best[:2]:
        print("\n" + "=" * 92)
        print("流 #%d：%d 行含金属名 + ≥3 数值" % (si, hits))
        print("=" * 92)
        for y, cells in cand[:22]:
            cells.sort(key=lambda c: c[0])
            print("y=%8.1f  %s" % (y, " | ".join("%.12s" % t for x, t in cells)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
