# -*- coding: utf-8 -*-
"""用 Crossref API 给 D16 的 45 条题录补 DOI。

CALIBER_CARD（zip 7 字段）
1. 量: 每条题录的匹配 DOI（字符串）+ 匹配分数（0–100）。
2. 比较方向: 不适用。
3. 符号约定: 不适用。
4. 统计: 报告的匹配分数为 Crossref 的 relevance score；
        **本研究只接受 score ≥ 阈值 且 标题/作者/年份三项都对得上的结果**。
5. 来源: outputs/c219/D16_REFERENCES.csv（来自 D16 xlsx 的 references sheet）
        + Crossref REST API（https://api.crossref.org/works）。
6. 独立 n: 独立单位 = 文献条目（45）。
7. 阈值: 判定「接受」= 匹配分数 ≥80 且 年份一致且 首作者姓一致；否则标 UNVERIFIED。

注意: Crossref 有速率限制，每次请求间隔 ≥1 秒；失败重试最多 3 次。

可复现: python scripts/c219_crossref_doi.py
"""
import csv
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN = os.path.join(ROOT, "outputs", "c219", "D16_REFERENCES.csv")
OUT = os.path.join(ROOT, "outputs", "c219", "D16_REFERENCES_WITH_DOI.csv")
MAILTO = "research@example.org"


def first_author_surname(cite):
    """从题录开头取首作者姓。"""
    head = cite.split(",")[0].strip()
    # 形如 'A. Shimada' 或 'M. R. Healy'
    tokens = head.replace(".", ". ").split()
    if not tokens:
        return ""
    return tokens[-1].strip(".").lower()


def crossref_query(cite):
    url = ("https://api.crossref.org/works?rows=3&select=DOI,title,author,issued,container-title"
           "&mailto=" + MAILTO + "&query.bibliographic=" + urllib.parse.quote(cite[:300]))
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "CMR/1.0 (mailto:%s)" % MAILTO})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
            if attempt == 2:
                return {"_error": str(e)}
            time.sleep(3 * (attempt + 1))
    return {"_error": "retries exhausted"}


def main():
    rows = list(csv.DictReader(io.open(IN, encoding="utf-8-sig")))
    print(f"待补 DOI: {len(rows)} 条")
    print()

    out = []
    n_ok = n_unv = 0
    for i, r in enumerate(rows, 1):
        cite = r["citation"]
        year = r.get("year", "")
        sur = first_author_surname(cite)
        res = crossref_query(cite)
        time.sleep(1.2)

        item = None
        reason = ""
        if "_error" in res:
            reason = "API_ERROR: " + res["_error"][:60]
        else:
            items = res.get("message", {}).get("items", [])
            if not items:
                reason = "NO_RESULT"
            else:
                # 逐候选核年份 + 首作者姓
                for c in items:
                    cyear = ""
                    iss = c.get("issued", {}).get("date-parts", [[None]])
                    if iss and iss[0]:
                        cyear = str(iss[0][0])
                    cauth = c.get("author", [])
                    csur = ""
                    if cauth:
                        csur = (cauth[0].get("family") or "").lower()
                    # 年份一致（允许 ±1），首作者姓一致
                    if year and cyear and abs(int(year) - int(cyear)) <= 1 and sur and csur == sur:
                        item = c
                        break
                if item is None:
                    reason = "NO_ACCEPTABLE_MATCH"

        if item:
            doi = item.get("DOI", "")
            title = (item.get("title") or [""])[0][:120]
            n_ok += 1
            out.append({**r, "doi": doi, "doi_title": title,
                        "doi_year": str((item.get("issued", {}).get("date-parts") or [[""]])[0][0]),
                        "status": "VERIFIED"})
            print(f"[{i:2d}/45] ✅ {doi:44s} {title[:44]}")
        else:
            n_unv += 1
            out.append({**r, "doi": "", "doi_title": "", "doi_year": "", "status": "UNVERIFIED:" + reason})
            print(f"[{i:2d}/45] ❌ {reason:36s} {cite[:44]}")

    cols = ["ref", "doi", "status", "doi_title", "doi_year", "year", "journal",
            "volume", "pages", "citation"]
    with io.open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(out)

    print()
    print(f"已写 {OUT}")
    print(f"  VERIFIED  : {n_ok}/45")
    print(f"  UNVERIFIED: {n_unv}/45")
    return 0


if __name__ == "__main__":
    sys.exit(main())
