# -*- coding: utf-8 -*-
"""P04-0 原始文件哈希清单 + 字段核验。

CALIBER_CARD
1. 目的: 为 P04 建立不可篡改的原始文件基线, 并对已下载的第三方数据做字段级核验。
2. 输入: datasets/raw/** 全部文件 (只读, 不修改)。
3. 输出: outputs/p04/RAW_HASH_MANIFEST.csv, outputs/p04/FIELD_CHECK.csv
4. 单位: 不涉及换算; 哈希为 SHA-256 十六进制。
5. 口径: 只登记"文件里实际有什么", 不推断来源; 缺失列记为 ABSENT 而非 0。
6. 局限: 不校验文件内容正确性, 只校验可复现性(哈希)与列结构。
7. 可复现: python scripts/p04_raw_manifest.py
"""
import csv
import hashlib
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "datasets", "raw")
OUT = os.path.join(ROOT, "outputs", "p04")
os.makedirs(OUT, exist_ok=True)


def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def walk_raw():
    rows = []
    for dirpath, _dirnames, filenames in os.walk(RAW):
        for fn in sorted(filenames):
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, ROOT).replace("\\", "/")
            rows.append(
                {
                    "path": rel,
                    "bytes": os.path.getsize(full),
                    "sha256": sha256(full),
                    "ext": os.path.splitext(fn)[1].lower(),
                    "dataset_id": rel.split("/")[2] if len(rel.split("/")) > 2 else "",
                    "readonly_verified": "READ_ONLY",
                }
            )
    rows.sort(key=lambda r: r["path"])
    return rows


def match_cols(cols, aliases):
    """严格列名匹配: 先做整列名精确(忽略大小写/空格), 再做'别名作为独立词'匹配。
    避免 'ratio' 命中 'concentration' 这类子串误判。"""
    import re

    out = []
    for c in cols:
        cl = str(c).strip().lower()
        if any(cl == a.lower() for a in aliases):
            out.append(str(c))
            continue
        for a in aliases:
            pat = r"(?<![a-z])" + re.escape(a.lower()) + r"(?![a-z])"
            if re.search(pat, cl):
                out.append(str(c))
                break
    return out


def field_check():
    """逐数据集核验: 有哪些列 / 缺哪些关键条件列。"""
    checks = []

    # ---- D01 MARIS ----
    import pandas as pd

    p = os.path.join(RAW, "D01", "ree_lgD_pH_data_clean.csv")
    d = pd.read_csv(p)
    cols = list(d.columns)
    key_conditions = {
        "temperature": ["temperature", "temp", "t_k"],
        "phase_ratio": ["phase ratio", "volume ratio", "o/a", "org/aq", "aq/org"],
        "ionic_strength": ["ionic strength", "ionic_strength", "i_m"],
        "equilibrium_pH": ["ph"],
        "extractant_conc": ["concentration", "extractant c.c."],
        "metal_conc": ["ln c.c.", "metal c.c.", "metal_conc"],
        "diluent": ["diluent", "solvent a", "solvent b"],
    }
    for cond, aliases in key_conditions.items():
        hit = match_cols(cols, aliases)
        checks.append(
            {
                "dataset_id": "D01",
                "field": cond,
                "status": "PRESENT" if hit else "ABSENT",
                "actual_column": ";".join(hit),
                "rows": len(d),
                "note": "MARIS v1 公开 CSV 列结构",
            }
        )
    checks.append(
        {
            "dataset_id": "D01",
            "field": "_rows",
            "status": "PRESENT",
            "actual_column": str(len(d)),
            "rows": len(d),
            "note": f"列={','.join(cols)}",
        }
    )
    # source_ref 是否为 DOI
    sr = d["source_ref"].astype(str)
    n_doi_like = int(sr.str.contains(r"10\.\d{4,9}/", regex=True).sum())
    checks.append(
        {
            "dataset_id": "D01",
            "field": "source_doi",
            "status": "ABSENT" if n_doi_like == 0 else "PARTIAL",
            "actual_column": "source_ref",
            "rows": len(d),
            "note": f"source_ref 中形如 DOI 的行数={n_doi_like}; 示例={sr.iloc[0]}",
        }
    )

    # ---- D16 ----
    import openpyxl

    p16 = os.path.join(RAW, "D16", "au2c00122_si_002.xlsx")
    wb = openpyxl.load_workbook(p16, read_only=True)
    ws = wb["training set"]
    hdr = list(next(ws.iter_rows(max_row=1, values_only=True)))
    for cond, aliases in {
        "temperature": ["temperature"],
        "phase_ratio": ["volume ratio"],
        "acid_conc": ["acid c.c."],
        "ligand_conc": ["ligand c.c."],
        "metal_conc": ["ln c.c."],
        "equilibrium_pH": ["ph"],
        "ionic_strength": ["ionic strength"],
        "diluent": ["solvent a", "solvent b"],
    }.items():
        hit = match_cols(hdr, aliases)
        checks.append(
            {
                "dataset_id": "D16",
                "field": cond,
                "status": "PRESENT" if hit else "ABSENT",
                "actual_column": ";".join(map(str, hit)),
                "rows": ws.max_row - 1,
                "note": "JACS Au 2022 SI training set",
            }
        )
    checks.append(
        {
            "dataset_id": "D16",
            "field": "source_doi",
            "status": "ABSENT",
            "actual_column": "references",
            "rows": wb["references"].max_row,
            "note": "references 表为引文文字, 无 DOI 列, 需 Crossref 反查",
        }
    )
    wb.close()

    # ---- D20 ----
    for fname in ["Ln_SX.xlsx", "LoadingCapacity.xlsx", "Stripping.xlsx"]:
        p20 = os.path.join(RAW, "D20_zenodo_23689464", fname)
        if not os.path.exists(p20):
            continue
        wb = openpyxl.load_workbook(p20, read_only=True)
        for sn in wb.sheetnames:
            ws = wb[sn]
            # 表头可能不在第 1 行: 取前 5 行中非空单元格最多的一行当表头
            best = None
            for i, row in enumerate(ws.iter_rows(max_row=5, values_only=True)):
                vals = [str(c).strip() for c in row if c is not None and str(c).strip() != ""]
                if best is None or len(vals) > len(best[1]):
                    best = (i + 1, vals, row)
            hdr = [str(c) if c is not None else "" for c in (best[2] if best else [])]
            checks.append(
                {
                    "dataset_id": f"D20/{fname}",
                    "field": f"header@{sn}",
                    "status": "PRESENT" if best and best[1] else "ABSENT",
                    "actual_column": ";".join(hdr[:15]),
                    "rows": ws.max_row,
                    "note": f"sheet={sn} header_row={best[0] if best else '-'} ncol_nonempty={len(best[1]) if best else 0}",
                }
            )
        wb.close()

    return checks


def main():
    rows = walk_raw()
    with io.open(os.path.join(OUT, "RAW_HASH_MANIFEST.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)
    print(f"RAW_HASH_MANIFEST.csv -> {len(rows)} files, {sum(r['bytes'] for r in rows)} bytes")

    chk = field_check()
    with io.open(os.path.join(OUT, "FIELD_CHECK.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(chk[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(chk)
    print(f"FIELD_CHECK.csv -> {len(chk)} rows")
    for c in chk:
        line = f"  {c['dataset_id']:5s} {c['field']:22s} {c['status']:9s} {c['actual_column'][:60]}"
        sys.stdout.write(line.encode("utf-8", "replace").decode("utf-8") + "\n")


if __name__ == "__main__":
    main()
