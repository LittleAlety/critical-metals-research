#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g02_table3.py — 定位并重建 Nd 论文的 Table 3（LI/LII 热力学）
============================================================================
CALIBER_CARD
  C  Context      : 需要用**坐标法**重建 Table 3，因为纯文本流顺序与视觉列顺序不同
                    （目视抽取把 ΔH/ΔS/ΔG 读串，自洽残差达 ±19 kJ/mol）。
                    该表含 LI 与 LII 两列热力学数据 + logK，
                    是对 Liu2022 原表（以及本项目的 LI 转录）的**第三方独立核对源**。
  A  Assumption   : 按 (x,y) 聚类成行，再按 x 聚类成列；数值型单元格优先。
  L  Limitation   : 数学字体子集可能使个别字符不可辨；表头可能缺失。
                    输出用于人工核对，不直接入库。
  I  Input        : scihub 下载的 Nd 论文 PDF
  B  Bounds       : 只读；输出候选表格
  E  Expectation  : 重建 Table 3 的数值行
  R  Reproduce    : python scripts/pe_g02_table3.py <pdf>
"""
import re
import sys
import importlib.util

spec = importlib.util.spec_from_file_location("pxt", "scripts/pdf_table_extract.py")
pxt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pxt)

NUMRX = re.compile(r"^[+\-−]?\d+(?:\.\d+)?$")
PERCENT = re.compile(r"[%]")


def numeric(t):
    t = t.replace("−", "-").replace("–", "-").replace(",", "")
    t = t.strip()
    if not t:
        return None
    m = re.match(r"^([+\-]?\d+(?:\.\d+)?)\s*(.*)$", t)
    if not m:
        return None
    val = float(m.group(1))
    rest = m.group(2)
    unc = None
    if rest:
        m2 = re.match(r"^[±+\-]?\s*(\d+(?:\.\d+)?)", rest.replace("−", "-"))
        if m2:
            unc = float(m2.group(1))
    return val, unc, t


def main():
    path = sys.argv[1]
    data = open(path, "rb").read()
    streams = pxt.get_streams(data)
    print("内容流 %d" % len(streams))
    best = []
    for si, dec in enumerate(streams):
        items = pxt.extract_items(dec)
        if len(items) < 60:
            continue
        rows = pxt.group_rows(items, ytol=3.0)
        # 找数值密度高的行组
        numrows = 0
        best_rows = []
        for y, cells in rows:
            vals = [numeric(t) for x, t in cells]
            nv = [v for v in vals if v]
            if len(nv) >= 5 and len(nv) >= len(cells) * 0.5:
                numrows += 1
                best_rows.append((y, cells))
        if numrows >= 4:
            best.append((numrows, si, best_rows))
    best.sort(reverse=True, key=lambda z: z[0])
    if not best:
        print("未找到表格候选")
        return 1
    for numrows, si, rows in best[:2]:
        print("\n" + "=" * 92)
        print("流 #%d：%d 行数值密集行" % (si, numrows))
        print("=" * 92)
        for y, cells in rows[:20]:
            cells.sort(key=lambda c: c[0])
            print("y=%8.1f  %s" % (y, " | ".join("%.15s" % t for x, t in cells)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
