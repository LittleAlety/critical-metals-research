#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P01 DOI 最终核验：区分「不存在(404)」与「存在但被拦截(403/401/406)」。

## 口径卡
1. 量      ：DOI 字符串
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：计数
5. 来源    ：LITERATURE_MATRIX.csv + LITERATURE_DATABASE.csv
6. 独立 n  ：1 DOI = 1 条
7. 阈值    ：
   - Crossref 200            → EXISTS_CONFIRMED
   - doi.org 3xx/200         → EXISTS_CONFIRMED
   - doi.org 401/403/406     → EXISTS_BUT_BLOCKED（DOI 注册了，出版社拦机器人）
   - Crossref 404 且 doi.org 404 → NOT_FOUND  ← 唯一判定为「不存在」的情况
   - 其他                    → UNKNOWN

关键：403 不等于「DOI 假」。doi.org 会先解析 DOI，解析成功才去跳转目标站；
返回 403 说明 **DOI 本身有效**，只是目标出版社拒绝了这个 UA。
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
UA = {"User-Agent": "Mozilla/5.0 (compatible; critical-metals-audit/1.0)"}


def crossref(doi):
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/")
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=25) as r:
            j = json.load(r)
        return 200, (j.get("message", {}).get("title") or [""])[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception:
        return -1, ""


def doi_org(doi, method="GET"):
    url = "https://doi.org/" + doi
    try:
        req = urllib.request.Request(url, headers=UA, method=method)
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return -1


def collect():
    out = []
    p = os.path.join(P01, "LITERATURE_MATRIX.csv")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            if not line.startswith("P"):
                continue
            parts = line.rstrip("\n").split(",")
            if len(parts) >= 2 and parts[1].strip().startswith("10."):
                out.append(("MATRIX", parts[0], parts[1].strip()))
    p = os.path.join(P01, "LITERATURE_DATABASE.csv")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as fh:
            for i, row in enumerate(csv.DictReader(fh), 1):
                d = (row.get("doi") or "").strip()
                if d.startswith("10."):
                    out.append(("DATABASE", f"row{i}", d))
    seen, uniq = set(), []
    for s, i, d in out:
        if d.lower() in seen:
            continue
        seen.add(d.lower())
        uniq.append((s, i, d))
    return uniq


def main():
    items = collect()
    print(f"待核验: {len(items)}")
    rows = []
    for src, ident, doi in items:
        c, title = crossref(doi)
        if c == 200:
            verdict, detail = "EXISTS_CONFIRMED", "crossref:200"
        elif c == 404:
            d = doi_org(doi)
            if d in (200, 301, 302, 303, 307, 308):
                verdict, detail = "EXISTS_CONFIRMED", f"crossref:404 doi.org:{d}"
            elif d in (401, 403, 406):
                verdict, detail = "EXISTS_BUT_BLOCKED", f"crossref:404 doi.org:{d}"
            elif d == 404:
                verdict, detail = "NOT_FOUND", "crossref:404 doi.org:404"
            else:
                verdict, detail = "UNKNOWN", f"crossref:404 doi.org:{d}"
        elif c == 429:
            d = doi_org(doi)
            if d in (200, 301, 302, 303, 307, 308):
                verdict, detail = "EXISTS_CONFIRMED", f"crossref:429 doi.org:{d}"
            elif d in (401, 403, 406):
                verdict, detail = "EXISTS_BUT_BLOCKED", f"crossref:429 doi.org:{d}"
            elif d == 404:
                verdict, detail = "NOT_FOUND", "crossref:429 doi.org:404"
            else:
                verdict, detail = "UNKNOWN", f"crossref:429 doi.org:{d}"
        else:
            verdict, detail = "UNKNOWN", f"crossref:{c}"
        rows.append({"source": src, "id": ident, "doi": doi,
                     "crossref_code": c, "title": title[:90],
                     "verdict": verdict, "detail": detail})
        time.sleep(0.5)

    from collections import Counter
    c = Counter(r["verdict"] for r in rows)
    print(f"  EXISTS_CONFIRMED   : {c['EXISTS_CONFIRMED']}")
    print(f"  EXISTS_BUT_BLOCKED : {c['EXISTS_BUT_BLOCKED']}")
    print(f"  NOT_FOUND          : {c['NOT_FOUND']}")
    print(f"  UNKNOWN            : {c['UNKNOWN']}")

    out = os.path.join(P01, "DOI_VERIFICATION.csv")
    with open(out, "w", encoding="utf-8", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        wr.writeheader()
        wr.writerows(rows)
    print(f"→ {out}")

    nf = [r for r in rows if r["verdict"] == "NOT_FOUND"]
    if nf:
        print("\n**NOT_FOUND（必须处理）**：")
        for r in nf:
            print(f"  {r['id']:8} {r['doi']:38} {r['title'][:50]}")
    unk = [r for r in rows if r["verdict"] == "UNKNOWN"]
    if unk:
        print("\nUNKNOWN（需人工看）：")
        for r in unk:
            print(f"  {r['id']:8} {r['doi']:38} {r['detail']}")


if __name__ == "__main__":
    main()
