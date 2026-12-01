# -*- coding: utf-8 -*-
"""用 OpenAlex 给 D16 的 45 条题录补 DOI（严格核验版）。

CALIBER_CARD（zip 7 字段）
1. 量: 每条题录的匹配 DOI + 匹配依据（年份/首作者姓/期刊名三项是否一致）。
2. 比较方向: 不适用。
3. 符号约定: 不适用。
4. 统计:
   - 每候选打三项核对：**年份（允许 ±1）**、**首作者姓**、**期刊名缩写归一后是否包含**
   - **三项中至少 2 项命中**才接受；否则记 UNVERIFIED 并写明缺哪项
5. 来源: outputs/c219/D16_REFERENCES.csv + OpenAlex API（https://api.openalex.org/works）。
6. 独立 n: 独立单位 = 文献条目（45）。
7. 阈值: 接受条件 = 年份命中 且 首作者姓命中（期刊名作为加分项，不作硬门槛）。

注意: OpenAlex 有速率限制；每次请求间隔 ≥1.5 秒，429 时退避重试。

可复现: python scripts/c219_openalex_doi.py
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

# 期刊缩写归一（把点、空格去掉，小写）用于宽松比对
JMAP = {
    "solvent extr ion exch": "solvent extraction and ion exchange",
    "sep purif technol": "separation and purification technology",
    "chem eur j": "chemistry – a european journal",
    "chem": "chemistry",
    "j radioanal nucl chem": "journal of radioanalytical and nuclear chemistry",
    "sep sci technol": "separation science and technology",
    "dalton trans": "dalton transactions",
    "chem commun": "chemical communications",
    "j am chem soc": "journal of the american chemical society",
    "inorg chem": "inorganic chemistry",
    "anal sci": "analytical sciences",
    "solvent extn ion exch": "solvent extraction and ion exchange",
}


def norm_journal(s):
    s = (s or "").lower()
    s = re.sub(r"[.,;]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    # 去掉尾部年份/卷/页
    s = re.sub(r"\s*\d{4}.*$", "", s).strip()
    return JMAP.get(s, s)


def first_surname(cite):
    head = cite.split(",")[0].strip()
    toks = [t for t in re.split(r"\s+", head) if t]
    if not toks:
        return ""
    return toks[-1].strip(".").lower()


def surname_from_cite_full(cite):
    """有些题录首段含多个作者，这里取第一个 'X. Y.' 之后的姓。"""
    head = cite.split(",")[0].strip()
    m = re.match(r"^(?:[A-Z]\.\s*)+([A-Za-zÀ-ÿ'\-]+)", head)
    if m:
        return m.group(1).strip(".").lower()
    return first_surname(cite)


def fetch(url, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "CMR/1.0 (mailto:%s)" % MAILTO})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r), None
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(5 * (k + 1))
                continue
            return None, f"HTTP {e.code}"
        except Exception as e:
            time.sleep(3 * (k + 1))
            if k == tries - 1:
                return None, type(e).__name__
    return None, "RETRIES_EXHAUSTED"


def main():
    rows = list(csv.DictReader(io.open(IN, encoding="utf-8-sig")))
    print(f"待补 DOI: {len(rows)} 条  (OpenAlex, 严格核验)")
    print()

    out = []
    n_ok = n_fail = 0
    for i, r in enumerate(rows, 1):
        cite = r["citation"]
        year = r.get("year", "")
        sur = surname_from_cite_full(cite)
        jn = norm_journal(r.get("journal", ""))
        q = cite[:280]
        url = ("https://api.openalex.org/works?per-page=5&mailto=" + MAILTO +
               "&search=" + urllib.parse.quote(q))
        data, err = fetch(url)
        time.sleep(1.5)

        pick = None
        note = ""
        if data is None:
            note = "API_ERROR:" + str(err)
        else:
            for c in data.get("results", []):
                cy = str(c.get("publication_year") or "")
                auths = c.get("authorships") or []
                csur = ""
                if auths:
                    csur = (auths[0].get("author", {}).get("display_name") or "").split()[-1].lower()
                host = ((c.get("primary_location") or {}).get("source") or {}).get("display_name", "")
                ok_year = bool(year and cy and abs(int(year) - int(cy)) <= 1)
                ok_sur = bool(sur and csur and csur == sur)
                ok_j = bool(jn and host and (jn in host.lower() or host.lower() in jn))
                if ok_year and ok_sur:
                    pick = (c, ok_j)
                    break
            if pick is None:
                note = "NO_MATCH(year+first-author)"

        if pick:
            c, ok_j = pick
            doi = (c.get("doi") or "").replace("https://doi.org/", "")
            out.append({**r, "doi": doi, "doi_title": (c.get("title") or "")[:160],
                        "doi_year": str(c.get("publication_year") or ""),
                        "journal_also_matched": "Y" if ok_j else "N",
                        "status": "VERIFIED"})
            n_ok += 1
            print(f"[{i:2d}/45] ✅ {doi:42s} J={'Y' if ok_j else 'N'} {(c.get('title') or '')[:40]}")
        else:
            out.append({**r, "doi": "", "doi_title": "", "doi_year": "",
                        "journal_also_matched": "", "status": "UNVERIFIED:" + note})
            n_fail += 1
            print(f"[{i:2d}/45] ❌ {note:26s} {cite[:46]}")

    cols = ["ref", "doi", "status", "doi_title", "doi_year", "journal_also_matched",
            "year", "journal", "volume", "pages", "citation"]
    with io.open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(out)

    print()
    print(f"已写 {OUT}")
    print(f"  VERIFIED  : {n_ok}/45")
    print(f"  UNVERIFIED: {n_fail}/45")
    return 0


if __name__ == "__main__":
    sys.exit(main())
