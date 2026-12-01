# -*- coding: utf-8 -*-
"""提取 D16 的 45 条原始文献题录（references sheet）。

CALIBER_CARD（zip 7 字段）
1. 量: 提取的题录条数（整数）。
2. 比较方向: 不适用。
3. 符号约定: 不适用。
4. 统计: 仅提取与计数，不做推断。
5. 来源: datasets/raw/D16/au2c00122_si_002.xlsx 的 `references` sheet（45×2）。
6. 独立 n: 独立单位 = **文献条目（reference）**。
7. 阈值: 合格线 = 45 条全部提取；每条能解析出期刊/年/卷/页。

可复现: python scripts/c219_extract_references.py
"""
import csv
import io
import os
import re
import sys

import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX = os.path.join(ROOT, "datasets", "raw", "D16", "au2c00122_si_002.xlsx")
OUT = os.path.join(ROOT, "outputs", "c219", "D16_REFERENCES.csv")


def main():
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    ws = wb["references"]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()

    # 表头是第一行（'1', 'A. Shimada, ...'），之后每行是 (编号, 题录)
    data = []
    for r in rows:
        if r[0] is None or r[1] is None:
            continue
        try:
            idx = int(r[0])
        except (TypeError, ValueError):
            continue
        cite = str(r[1]).strip()
        if not cite:
            continue
        data.append((idx, cite))

    print(f"从 references sheet 提取 {len(data)} 条")
    print()

    # 尝试解析期刊/年/卷/页
    recs = []
    for idx, cite in data:
        m = re.search(r"(\d{4}),?\s*(\d+)?,?\s*([\d\-–]+)?\.?\s*$", cite)
        year = m.group(1) if m else ""
        vol = m.group(2) if m and m.group(2) else ""
        pages = m.group(3) if m and m.group(3) else ""
        # 期刊：倒数第 2 个句号前的片段
        parts = [p.strip() for p in cite.split(".") if p.strip()]
        journal = parts[-2] if len(parts) >= 2 else ""
        # 去掉期刊名里的年份卷页残留
        journal = re.sub(r"\s*\d{4}.*$", "", journal).strip()
        recs.append({"ref": idx, "citation": cite, "journal": journal,
                     "year": year, "volume": vol, "pages": pages})

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with io.open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["ref", "journal", "year", "volume",
                                          "pages", "citation"], quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(recs)

    print(f'{"ref":>4s} {"年":>5s} {"卷":>4s} {"期刊":38s}')
    print("-" * 90)
    for r in recs:
        print(f'{r["ref"]:4d} {r["year"]:>5s} {r["volume"]:>4s} {r["journal"][:36]:38s}')

    # 自检
    chk = list(csv.DictReader(io.open(OUT, encoding="utf-8-sig")))
    print()
    print(f"已写 {OUT}: {len(chk)} 行")
    no_year = [r["ref"] for r in chk if not r["year"]]
    print(f"  未能解析年份: {len(no_year)} 条 {no_year[:10]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
