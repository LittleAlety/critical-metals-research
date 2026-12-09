#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P01 DOI 核验器：逐个核验文献库中的 DOI，输出可复算的核验表。

## 口径卡
1. 量      ：DOI 字符串
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：计数；可解析 = Crossref API 200 或 doi.org 200/3xx
5. 来源    ：outputs/p01/LITERATURE_MATRIX.csv + LITERATURE_DATABASE.csv
6. 独立 n  ：1 DOI = 1 条
7. 阈值    ：Crossref 404 且 doi.org 404 ⇒ UNRESOLVABLE

用法: python scripts/verify_dois.py
产出: outputs/p01/DOI_VERIFICATION.csv
"""
import csv
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = r"F:/偷偷做点东西/Critical-Metals-Research-v0.2"
P01 = os.path.join(ROOT, "outputs", "p01")
UA = {"User-Agent": "critical-metals-audit/1.0 (mailto:research@example.org)"}


def crossref(doi):
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/")
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=20) as r:
            j = json.load(r)
        msg = j.get("message", {})
        title = (msg.get("title") or [""])[0]
        return 200, title
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return -1, type(e).__name__


def doi_org(doi):
    url = "https://doi.org/" + doi
    try:
        req = urllib.request.Request(url, headers=UA, method="HEAD")
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return -1


def collect_dois():
    """返回 [(来源文件, 行标识, doi)]"""
    out = []
    # MATRIX
    p = os.path.join(P01, "LITERATURE_MATRIX.csv")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            if not line.startswith("P"):
                continue
            parts = line.rstrip("\n").split(",")
            if len(parts) >= 2 and parts[1].strip().startswith("10."):
                out.append(("LITERATURE_MATRIX.csv", parts[0], parts[1].strip()))
    # DATABASE
    p = os.path.join(P01, "LITERATURE_DATABASE.csv")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as fh:
            for i, row in enumerate(csv.DictReader(fh), 1):
                d = (row.get("doi") or "").strip()
                if d.startswith("10."):
                    out.append(("LITERATURE_DATABASE.csv", f"row{i}", d))
    # 去重（保序）
    seen = set()
    uniq = []
    for src, ident, d in out:
        if d in seen:
            continue
        seen.add(d)
        uniq.append((src, ident, d))
    return uniq


def main():
    items = collect_dois()
    print(f"待核验 DOI: {len(items)}")

    rows = []
    n_ok = n_bad = n_err = 0
    for src, ident, doi in items:
        c, title = crossref(doi)
        if c == 200:
            status, verdict = "CROSSREF_OK", "RESOLVABLE"
            n_ok += 1
        elif c == 404:
            d = doi_org(doi)
            if d in (200, 301, 302, 303, 307, 308):
                status, verdict = f"CROSSREF_404_DOIORG_{d}", "RESOLVABLE"
                n_ok += 1
            else:
                status, verdict = f"CROSSREF_404_DOIORG_{d}", "UNRESOLVABLE"
                n_bad += 1
        else:
            status, verdict = f"CROSSREF_{c}", "UNKNOWN"
            n_err += 1
        rows.append({
            "source_file": src, "id": ident, "doi": doi,
            "crossref_code": c, "title_crossref": title[:80],
            "verdict": verdict, "detail": status,
        })
        time.sleep(0.15)

    out = os.path.join(P01, "DOI_VERIFICATION.csv")
    with open(out, "w", encoding="utf-8", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        wr.writeheader()
        wr.writerows(rows)

    print(f"  RESOLVABLE  : {n_ok}")
    print(f"  UNRESOLVABLE: {n_bad}")
    print(f"  UNKNOWN     : {n_err}")
    print(f"→ {out}")
    if n_bad:
        print("\n不可解析清单：")
        for r in rows:
            if r["verdict"] == "UNRESOLVABLE":
                print(f"  {r['id']:8} {r['doi']:36} {r['title_crossref'][:50]}")


if __name__ == "__main__":
    main()
