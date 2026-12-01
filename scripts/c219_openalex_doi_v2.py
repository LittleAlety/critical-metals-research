# -*- coding: utf-8 -*-
"""用 OpenAlex 按 (年份 + 卷 + 首页) 精确定位 D16 的 45 条题录，并核期刊名。

CALIBER_CARD（zip 7 字段）
1. 量: 每条题录的匹配 DOI + 三项核对结果（年份/卷+首页/期刊名）。
2. 比较方向: 不适用。
3. 符号约定: 不适用。
4. 统计:
   - 检索式: `filter=publication_year:Y,biblio.volume:V,biblio.first_page:P`
     （三者取交集，缩到个位数候选）
   - 接受条件: **年份精确相等** 且 **卷+首页命中** 且 **期刊名归一后与候选来源匹配**
   - 任一不满足 → UNVERIFIED，并写明缺哪项
5. 来源: outputs/c219/D16_REFERENCES.csv + OpenAlex API。
6. 独立 n: 独立单位 = 文献条目（45）。
7. 阈值: 接受条件如上（三项全中）；不接受「仅靠标题相似」。

可复现: python scripts/c219_openalex_doi_v2.py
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
M = "research@example.org"

# 期刊缩写（题录里的）→ 全名关键词
JOURNAL_KEYS = {
    "solvent extr ion exch": ["solvent extraction and ion exchange", "solvent extr. ion exch"],
    "solvent extn ion exch": ["solvent extraction and ion exchange"],
    "sep purif technol": ["separation and purification technology"],
    "sep sci technol": ["separation science and technology"],
    "chem eur j": ["chemistry", "european journal"],
    "chem": ["chemistry"],
    "j radioanal nucl chem": ["journal of radioanalytical and nuclear chemistry"],
    "dalton trans": ["dalton transactions"],
    "chem commun": ["chemical communications"],
    "j am chem soc": ["journal of the american chemical society"],
    "inorg chem": ["inorganic chemistry"],
    "anal sci": ["analytical sciences"],
    "solvent extn ion exch": ["solvent extraction and ion exchange"],
    "hydrometallurgy": ["hydrometallurgy"],
    "radiochim acta": ["radiochimica acta"],
    "j chem technol biotechnol": ["journal of chemical technology"],
    "polyhedron": ["polyhedron"],
    "inorg chim acta": ["inorganica chimica acta"],
}


def parse_cite(cite, year_hint, vol_hint, page_hint):
    """从题录里解析 (年份, 卷, 首页)。优先用已解析的 CSV 列。"""
    year = year_hint.strip()
    vol = vol_hint.strip()
    page = page_hint.strip().split("-")[0].split("–")[0].strip()
    if not year:
        m = re.search(r"\b(19|20)\d{2}\b", cite)
        year = m.group(0) if m else ""
    if not vol:
        m = re.search(r"\b(19|20)\d{2},\s*(\d+)\s*,", cite)
        vol = m.group(2) if m else ""
    if not page:
        m = re.search(r"\b(19|20)\d{2},\s*\d+\s*,\s*([\d]+)", cite)
        page = m.group(1) if m else ""
    return year, vol, page


def journal_ok(expected_key, host):
    h = (host or "").lower()
    if not h:
        return False
    for k in JOURNAL_KEYS.get(expected_key, [expected_key.lower()]):
        if k in h:
            return True
    return False


def fetch(url, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "CMR/1.0 (mailto:%s)" % M})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r), None
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(6 * (k + 1))
                continue
            return None, f"HTTP {e.code}"
        except Exception as e:
            if k == tries - 1:
                return None, type(e).__name__
            time.sleep(3 * (k + 1))
    return None, "RETRIES_EXHAUSTED"


def main():
    rows = list(csv.DictReader(io.open(IN, encoding="utf-8-sig")))
    print(f"待补 DOI: {len(rows)} 条  (OpenAlex, 年份+卷+首页 三键定位)")
    print()

    out = []
    n_ok = n_fail = 0
    for i, r in enumerate(rows, 1):
        cite = r["citation"]
        year, vol, page = parse_cite(cite, r.get("year", ""), r.get("volume", ""), r.get("pages", ""))
        jkey = (r.get("journal", "") or "").strip().lower()

        if not (year and vol and page):
            out.append({**r, "doi": "", "doi_title": "", "doi_year": "",
                        "match_fields": "", "status": "UNVERIFIED:PARSE_FAIL"})
            n_fail += 1
            print(f"[{i:2d}/45] ❌ PARSE_FAIL y={year} v={vol} p={page} | {cite[:40]}")
            continue

        f = "publication_year:%s,biblio.volume:%s,biblio.first_page:%s" % (year, vol, page)
        url = "https://api.openalex.org/works?per-page=10&mailto=" + M + "&filter=" + urllib.parse.quote(f, safe=":,|")
        data, err = fetch(url)
        time.sleep(1.6)

        pick = None
        note = ""
        if data is None:
            note = "API_ERROR:" + str(err)
        else:
            for c in data.get("results", []):
                cy = str(c.get("publication_year") or "")
                b = c.get("biblio") or {}
                cv = str(b.get("volume") or "")
                cp = str(b.get("first_page") or "").strip()
                host = ((c.get("primary_location") or {}).get("source") or {}).get("display_name", "")
                ok_y = (cy == year)
                ok_vp = (cv == vol and cp.split("-")[0] == page)
                ok_j = journal_ok(jkey, host)
                if ok_y and ok_vp and ok_j:
                    pick = (c, host)
                    break
            if pick is None:
                note = "NO_MATCH"

        if pick:
            c, host = pick
            doi = (c.get("doi") or "").replace("https://doi.org/", "")
            out.append({**r, "doi": doi, "doi_title": (c.get("title") or "")[:170],
                        "doi_year": str(c.get("publication_year") or ""),
                        "match_fields": "year+vol+page+journal",
                        "status": "VERIFIED"})
            n_ok += 1
            print(f"[{i:2d}/45] ✅ {doi:40s} {host[:30]:32s} {(c.get('title') or '')[:34]}")
        else:
            out.append({**r, "doi": "", "doi_title": "", "doi_year": "",
                        "match_fields": "", "status": "UNVERIFIED:" + note})
            n_fail += 1
            print(f"[{i:2d}/45] ❌ {note:14s} y{year} v{vol} p{page} | {cite[:34]}")

    cols = ["ref", "doi", "status", "doi_title", "doi_year", "match_fields",
            "year", "journal", "volume", "pages", "citation"]
    with io.open(OUT, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(out)

    print()
    print(f"已写 {OUT}")
    print(f"  VERIFIED  : {n_ok}/45")
    print(f"  UNVERIFIED: {n_fail}/45")
    return 0


if __name__ == "__main__":
    sys.exit(main())
