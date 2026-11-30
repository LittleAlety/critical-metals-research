#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P01 权威书目重建：从 Crossref 拉取每个 DOI 的官方元数据，建可核验的文献表。

## 为什么这样做
litscout 交的两份 CSV 都因「含逗号字段未加引号」而结构损坏
（表头 30 列，数据行 27–31 列混杂），无法修复、不该猜。
但 **DOI 本身是可核验的**，Crossref 是权威书目来源。
⇒ 用 DOI 反查 Crossref，取官方标题/作者/期刊/年份/类型。
⇒ 每一条都可复算：同一 DOI 任何时候查 Crossref 都得到同一结果。

## 口径卡
1. 量      ：DOI → Crossref 元数据
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：计数
5. 来源    ：DOI_MASTER.csv（37 个）+ LITERATURE_MATRIX.csv 补充
6. 独立 n  ：1 DOI = 1 条
7. 阈值    ：Crossref 200 才算入库；404 剔除并记录

## 关键：不虚构任何字段
- 标题/作者/期刊/年份/卷期页 → Crossref 原始值
- 摘要有无、OA 状态 → Crossref 的 abstract / license 字段
- **「萃取条件」「D 值」等实质数据一律留空**，标 NOT_EXTRACTED
——这些必须读原文才能填，本脚本不产生这些值。

产物：outputs/p01/LITERATURE_VERIFIED.csv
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


def get(doi):
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/")
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=30) as r:
            return 200, json.load(r)["message"]
    except urllib.error.HTTPError as e:
        return e.code, None
    except Exception:
        return -1, None


def collect_dois():
    dois = []
    p = os.path.join(P01, "DOI_MASTER.csv")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                d = (row.get("doi") or "").strip()
                if d.startswith("10."):
                    dois.append((d, row.get("paper_id", ""), row.get("source", "")))
    # 补 MATRIX 中可能漏的
    mp = os.path.join(P01, "LITERATURE_MATRIX.csv")
    if os.path.exists(mp):
        have = {d for d, _, _ in dois}
        for line in open(mp, encoding="utf-8"):
            if line.startswith("P"):
                parts = line.split(",")
                if len(parts) >= 2:
                    d = parts[1].strip()
                    if d.startswith("10.") and d not in have:
                        dois.append((d, parts[0], "LITERATURE_MATRIX.csv"))
    return dois


def norm_date(m):
    for k in ("published-print", "published-online", "issued", "created"):
        v = m.get(k, {}).get("date-parts")
        if v and v[0] and v[0][0]:
            return v[0][0]
    return ""


def main():
    items = collect_dois()
    print(f"待重建: {len(items)} 个 DOI")

    rows = []
    bad = []
    for doi, pid, src in items:
        code, m = get(doi)
        if code != 200 or not m:
            bad.append({"doi": doi, "paper_id": pid, "source": src, "code": code})
            print(f"  ✗ {code:4} {doi}")
            time.sleep(0.4)
            continue
        authors = m.get("author") or []
        astr = "; ".join(
            f"{a.get('family','')} {a.get('given','')[:1]}".strip()
            for a in authors[:8]
        )
        title = (m.get("title") or [""])[0]
        journal = (m.get("container-title") or [""])[0]
        year = norm_date(m)
        typ = m.get("type", "")
        has_abs = "abstract" in m and bool(m["abstract"])
        lic = [l.get("URL", "") for l in (m.get("license") or [])]
        is_oa = any("creativecommons" in x.lower() for x in lic)
        rows.append({
            "paper_id": pid,
            "doi": doi,
            "title": title,
            "authors": astr,
            "journal": journal,
            "year": year,
            "crossref_type": typ,
            "volume": m.get("volume", ""),
            "issue": m.get("issue", ""),
            "page": m.get("page", ""),
            "has_abstract_crossref": "YES" if has_abs else "NO",
            "has_cc_license": "YES" if is_oa else "NO",
            "source_file": src,
            # 以下字段必须读原文才能填 —— 一律不猜
            "extraction_conditions": "NOT_EXTRACTED",
            "d_values": "NOT_EXTRACTED",
            "separation_factors": "NOT_EXTRACTED",
            "mechanism": "NOT_EXTRACTED",
            "limitations": "NOT_EXTRACTED",
            "deep_review_status": "NOT_REVIEWED",
        })
        print(f"  ✓ 200 {doi[:34]:36} {title[:45]}")
        time.sleep(0.4)

    out = os.path.join(P01, "LITERATURE_VERIFIED.csv")
    with open(out, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)

    # 自检：每行列数一致
    chk = list(csv.reader(open(out, encoding="utf-8")))
    lens = {len(r) for r in chk}
    print(f"\n写出 {len(rows)} 行，列数集合={lens}（应为单元素）")
    print(f"剔除（Crossref 非 200）: {len(bad)}")
    for b in bad:
        print(f"  {b['code']:4} {b['doi']}")
    print(f"→ {out}")

    if bad:
        with open(os.path.join(P01, "DOI_REJECTED.csv"), "w",
                  encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=["doi", "paper_id", "source", "code"])
            w.writeheader()
            w.writerows(bad)


if __name__ == "__main__":
    main()
