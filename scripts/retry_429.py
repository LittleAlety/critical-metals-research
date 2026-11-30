#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P01 补完：对 429 限流的 DOI 慢速重试，合入 LITERATURE_VERIFIED.csv。

## 口径卡
1. 量      ：DOI → Crossref
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：计数
5. 来源    ：DOI_REJECTED.csv（上一轮 429 的）
6. 独立 n  ：1 DOI = 1 条
7. 阈值    ：Crossref 200 才入库，间隔 3 s，最多重试 4 次
"""
import csv
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = r"F:/偷偷做点东西/Critical-Metals-Research-v0.2"
P01 = os.path.join(ROOT, "outputs", "p01")
UA = {"User-Agent": "critical-metals-audit/1.0 (mailto:research@example.org)"}


def get(doi, tries=4):
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/")
    for t in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return 200, json.load(r)["message"]
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(8 * (t + 1))
                continue
            return e.code, None
        except Exception:
            time.sleep(5)
            continue
    return 429, None


def norm_date(m):
    for k in ("published-print", "published-online", "issued", "created"):
        v = m.get(k, {}).get("date-parts")
        if v and v[0] and v[0][0]:
            return v[0][0]
    return ""


def row_of(pid, doi, src, m):
    authors = m.get("author") or []
    astr = "; ".join(f"{a.get('family','')} {a.get('given','')[:1]}".strip()
                     for a in authors[:8])
    lic = [l.get("URL", "") for l in (m.get("license") or [])]
    return {
        "paper_id": pid, "doi": doi,
        "title": (m.get("title") or [""])[0],
        "authors": astr,
        "journal": (m.get("container-title") or [""])[0],
        "year": norm_date(m),
        "crossref_type": m.get("type", ""),
        "volume": m.get("volume", ""), "issue": m.get("issue", ""),
        "page": m.get("page", ""),
        "has_abstract_crossref": "YES" if m.get("abstract") else "NO",
        "has_cc_license": "YES" if any("creativecommons" in x.lower() for x in lic) else "NO",
        "source_file": src,
        "extraction_conditions": "NOT_EXTRACTED",
        "d_values": "NOT_EXTRACTED",
        "separation_factors": "NOT_EXTRACTED",
        "mechanism": "NOT_EXTRACTED",
        "limitations": "NOT_EXTRACTED",
        "deep_review_status": "NOT_REVIEWED",
    }


def main():
    verified = os.path.join(P01, "LITERATURE_VERIFIED.csv")
    rows = list(csv.DictReader(open(verified, encoding="utf-8")))
    have = {r["doi"] for r in rows}
    print(f"已有 {len(rows)} 行")

    rej = os.path.join(P01, "DOI_REJECTED.csv")
    todo = []
    if os.path.exists(rej):
        for r in csv.DictReader(open(rej, encoding="utf-8")):
            if r["doi"] not in have:
                todo.append(r)
    print(f"待重试 {len(todo)} 个")

    still = []
    added = 0
    for r in todo:
        code, m = get(r["doi"])
        if code == 200 and m:
            rows.append(row_of(r.get("paper_id", ""), r["doi"],
                               r.get("source", ""), m))
            added += 1
            print(f"  ✓ {r['doi'][:40]:42} {(m.get('title') or [''])[0][:40]}")
        else:
            still.append({"doi": r["doi"], "paper_id": r.get("paper_id", ""),
                          "source": r.get("source", ""), "code": code})
            print(f"  ✗ {code}  {r['doi']}")
        time.sleep(3)

    rows.sort(key=lambda x: (str(x.get("year") or ""), str(x.get("paper_id") or "")))
    with open(verified, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)

    chk = list(csv.reader(open(verified, encoding="utf-8")))
    print(f"\n最终 {len(rows)} 行（新增 {added}），列数集合={ {len(x) for x in chk} }")
    if still:
        with open(os.path.join(P01, "DOI_REJECTED.csv"), "w",
                  encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=["doi", "paper_id", "source", "code"],
                               quoting=csv.QUOTE_ALL)
            w.writeheader()
            w.writerows(still)
        print(f"仍失败 {len(still)} 个 → DOI_REJECTED.csv")


if __name__ == "__main__":
    main()
