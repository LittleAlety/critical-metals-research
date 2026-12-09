# -*- coding: utf-8 -*-
"""把 DATA_TEMPLATE.csv 里的 `#` 注释迁出到 README，并重建合法 CSV。

CALIBER_CARD
1. 目的: `outputs/c218/DATA_TEMPLATE.csv` 原为「两行表头 + 大量 `#` 注释 + 1 行示例」,
         不是合法 CSV（`csv` 解析后表头只有 1 列, 与示例行 50 列不符）。
         本脚本把它重建为「单行表头 50 列 + 1 行示例」, 注释迁到 `DATA_TEMPLATE_README.md`。
2. 输入: outputs/c218/_csv_repair_backup/DATA_TEMPLATE.csv.orig（原件）
3. 输出: outputs/c218/DATA_TEMPLATE.csv（合法 CSV）, outputs/c218/DATA_TEMPLATE_README.md
4. 单位: 不涉及。
5. 口径:
   - 原表头分为两段（25 + 26 项, 其中第一段末项为空串）→ 合并为 50 列
   - **不改任何列名、不改示例值**
   - `#` 开头的行为注释, **全部迁出**, 不在 CSV 里保留
6. 局限: 示例行的数值是示意值（`record_status=EXAMPLE_DO_NOT_USE`）, 不是实测数据。
7. 可复现: python scripts/c218_fix_data_template.py
"""
import csv
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C218 = os.path.join(ROOT, "outputs", "c218")
ORIG = os.path.join(C218, "_csv_repair_backup", "DATA_TEMPLATE.csv.orig")
OUT = os.path.join(C218, "DATA_TEMPLATE.csv")
README = os.path.join(C218, "DATA_TEMPLATE_README.md")


def main():
    src = ORIG if os.path.exists(ORIG) else OUT
    lines = io.open(src, encoding="utf-8-sig").read().splitlines()

    data, notes = [], []
    for ln in lines:
        if ln.startswith("#"):
            notes.append(ln.lstrip("#").rstrip())
        elif ln.strip():
            data.append(ln)

    # data[0], data[1] 是两段表头; data[2] 是示例行
    h1 = [x for x in next(csv.reader([data[0]])) if x != ""]
    h2 = next(csv.reader([data[1]]))
    ex = next(csv.reader([data[2]]))
    hdr = h1 + h2
    assert len(hdr) == len(ex), f"表头 {len(hdr)} 列 != 示例 {len(ex)} 列"

    # 示例行标记为不可用
    if "record_status" in hdr:
        ex[hdr.index("record_status")] = "EXAMPLE_DO_NOT_USE"

    with io.open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(hdr)
        w.writerow(ex)

    # 自检
    rows = list(csv.reader(io.open(OUT, encoding="utf-8-sig")))
    hh = len(rows[0])
    bad = [i for i, r in enumerate(rows[1:], 2) if len(r) != hh]
    assert not bad, f"落盘后仍有 {len(bad)} 行错位"

    md = [
        "# C218 数据录入模板 — 字段说明",
        "",
        "> 这些说明原先以 `#` 开头写在 `DATA_TEMPLATE.csv` 里，导致该文件不是合法 CSV。",
        "> 已迁到本文件。",
        "",
        "## 文件状态",
        "",
        f"- `DATA_TEMPLATE.csv` — **合法 CSV**：单行表头 **{hh} 列** + 1 行示例"
        "（示例行 `record_status=EXAMPLE_DO_NOT_USE`）",
        "- 本文件 — 字段定义与派生公式",
        "",
        "## 字段说明（原文）",
        "",
        "```",
    ] + [n for n in notes] + ["```", ""]
    io.open(README, "w", encoding="utf-8").write("\n".join(md))

    print(f"重建 {os.path.relpath(OUT, ROOT)}: {hh} 列 + 1 示例行, 0 错位")
    print(f"迁出 {len(notes)} 行注释到 {os.path.relpath(README, ROOT)}")


if __name__ == "__main__":
    main()
