#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_liu2020_thermo_recover2.py — 完整重建 Liu2020 Table 2（坐标法 + 列聚类）
=====================================================================
CALIBER_CARD
  C  Context      : 第一版坐标重建已成功还原 Table 2 的金属行与 **Stoichiometry 行**
                    （2.03/2.16/2.11/3.09/3.03/2.85/2.94/2.86/2.95/3.06/2.91/3.04/2.97/3.04，
                    与本项目 28 条印制方程的 n 完全一致），
                    但 ΔH/ΔS/ΔG 列未读到。本版改为：
                    ①先按 y 聚类成行；②对「含金属名」的行做列切分；
                    ③在整页范围内按 x 聚类成列，再按列序拼回各行。
  A  Assumption   : 同一表格的所有单元格共享一组 x 坐标（列锚点）；
                    因此先由金属行确定列锚点集合，再按 x 匹配各行数值。
  L  Limitation   : 负号可能被拆成独立字块；需按 x 容差合并相邻块。
  I  Input        : PLAN_D/raw/source_pdf/s10967-020-07242-1.pdf
  B  Bounds       : 只读
  E  Expectation  : Table 2 的完整行（n / ΔG / ΔS / ΔH / logK）
  R  Reproduce    : python scripts/pd_liu2020_thermo_recover2.py
"""
import os
import re
import zlib

PDF = "PLAN_D/raw/source_pdf/s10967-020-07242-1.pdf"
OUT = "outputs/c248/Liu2020_Table2_RECOVERED.csv"
T = 298.0
ORDER = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]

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


def get_streams(data):
    out = []
    for m in re.finditer(rb"(\d+)\s+(\d+)\s+obj\b", data):
        start = m.end(); end = data.find(b"endobj", start)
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


def group_rows(items, ytol=2.5):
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


def main():
    data = open(PDF, "rb").read()
    streams = get_streams(data)
    for si, dec in enumerate(streams):
        items = extract_items(dec)
        if len(items) < 150:
            continue
        # 放宽 y 容差：表格行高约 12-14 pt
        rows = group_rows(items, ytol=2.5)
        # 找金属行
        metal_rows = []
        for y, cells in rows:
            names = [t.strip() for x, t in cells if t.strip() in ORDER]
            if len(names) >= 3:
                metal_rows.append((y, cells, names))
        if not metal_rows:
            continue
        print("\n" + "=" * 96)
        print("流 #%d：%d 项 / %d 行；找到 %d 个含金属名的行"
              % (si, len(items), len(rows), len(metal_rows)))
        print("=" * 96)
        # 用所有金属行的 x 建立列锚点（按金属名去重，取 x 的中位数）
        import statistics
        xs_by_m = {}
        for y, cells, names in metal_rows:
            for x, t in cells:
                tt = t.strip()
                if tt in ORDER:
                    xs_by_m.setdefault(tt, []).append(x)
        col_x = {}
        for m, xs in xs_by_m.items():
            col_x[m] = statistics.median(xs)
        # 按 x 排序列
        cols = sorted(col_x.items(), key=lambda kv: kv[1])
        print("列锚点：%s" % "  ".join("%s@%.0f" % (m, x) for m, x in cols))
        if len(cols) < 6:
            continue
        # 打印整个 y 区间
        ys = [y for y, _, _ in metal_rows]
        lo, hi = min(ys) - 45, max(ys) + 45
        print("\n重建：")
        for y, cells in rows:
            if not (lo <= y <= hi):
                continue
            cells = sorted(cells, key=lambda c: c[0])
            out = []
            for m, ax in cols:
                best = None
                for x, t in cells:
                    if abs(x - ax) <= 26:
                        if best is None or abs(x - ax) < abs(best[0] - ax):
                            best = (x, t)
                out.append("%s=%s" % (m, best[1] if best else "—"))
            filled = sum(1 for o in out if "—" not in o)
            if filled < 6:
                continue
            print("  y=%8.1f  %s" % (y, " ".join(out)[:250]))
        break
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
