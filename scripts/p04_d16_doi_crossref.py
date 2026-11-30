# -*- coding: utf-8 -*-
"""P04-1c 对 OpenAlex 未解析的 D16 引文, 用 Crossref 慢速补查并合并。

CALIBER_CARD
1. 目的: 提高 D16 45 条引文的 DOI 解析率, 以判定"来源可追溯"的真实上限。
2. 输入: outputs/p04/D16_REFERENCES.csv (OpenAlex 结果, 17 MATCHED)
3. 输出: 同名文件 (合并 Crossref 结果)
4. 单位: 不涉及。
5. 口径: 只对 status != MATCHED 的条目查 Crossref (query.bibliographic)。
         判据与 p04_d16_doi_lookup.py 完全一致: 年 AND 首作者姓 AND (卷 OR 起页)。
         **不放松判据** —— 解析率低就如实报低, 不用标题相似度凑数。
6. 局限: Crossref 对本机 IP 限速, 请求间隔 3.5s + 指数退避; 全量约 2-3 分钟。
7. 可复现: python scripts/p04_d16_doi_crossref.py
"""
import csv
import io
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs", "p04")
TARGET = os.path.join(OUT, "D16_REFERENCES.csv")
UA = {"User-Agent": "critical-metals-research/0.2 (mailto:research@example.org)"}
PAUSE = 3.5
INIT = r"[A-Z]\.(?:\s*-\s*[A-Z]\.)?"


def get_json(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=35) as r:
                return json.loads(r.read().decode("utf-8", "replace")), None
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
            time.sleep(8 + 8 * i)
    return None, last


def nz(s):
    return re.sub(r"[^a-z]+", "", str(s or "").lower())


def parse_citation(cit):
    p = {"year": None, "volume": None, "page_first": None, "author_surname": None, "journal": None}
    m = re.search(r"\b(19|20)\d{2}\b", cit)
    if m:
        p["year"] = int(m.group(0))
        tail = cit[m.end():]
        nums = re.findall(r"\d+", tail)
        if nums:
            p["volume"] = int(nums[0])
        mp = re.search(r"(\d{2,6})\s*[-\u2013]\s*(\d{2,6})", tail)
        if mp:
            p["page_first"] = int(mp.group(1))
        elif len(nums) >= 2:
            p["page_first"] = int(nums[1])
        head = cit[: m.start()]
    else:
        head = cit
    ma = re.match(r"^\s*(?:" + INIT + r"\s*)+([A-Z][A-Za-z\u00C0-\u024F\-']{1,})", cit)
    if ma:
        p["author_surname"] = ma.group(1)
    else:
        ma2 = re.match(r"^\s*([A-Z][A-Za-z\u00C0-\u024F\-']{1,})", cit)
        if ma2:
            p["author_surname"] = ma2.group(1)
    parts = [x.strip(" ,") for x in head.rstrip(" ,").split(",") if x.strip(" ,")]
    if parts:
        j = -1
        while abs(j) <= len(parts) and re.match(
                r"^(?:" + INIT + r"\s*)+[A-Z][A-Za-z\u00C0-\u024F\-']+$", parts[j]):
            j -= 1
        if abs(j) <= len(parts):
            p["journal"] = parts[j][:60]
    return p


def judge(parsed, it):
    cand_year = (it.get("issued", {}).get("date-parts") or [[None]])[0][0]
    cand_vol = it.get("volume")
    cand_page = it.get("page", "") or ""
    auth = it.get("author") or []
    fam = (auth[0].get("family") if auth else "") or ""
    checks = {}
    checks["year"] = parsed["year"] is not None and cand_year is not None and int(cand_year) == int(parsed["year"])
    ps, cf = nz(parsed["author_surname"]), nz(fam)
    checks["author"] = bool(ps) and bool(cf) and (ps == cf or ps in cf or cf in ps)
    vol_ok = False
    if parsed["volume"] is not None and cand_vol:
        try:
            vol_ok = int(str(cand_vol).strip()) == int(parsed["volume"])
        except Exception:
            vol_ok = False
    page_ok = False
    if parsed["page_first"] is not None and cand_page:
        mp = re.match(r"(\d+)", str(cand_page).strip())
        if mp:
            page_ok = int(mp.group(1)) == int(parsed["page_first"])
    checks["volume"] = vol_ok
    checks["page"] = page_ok
    ok = checks["year"] and checks["author"] and (vol_ok or page_ok)
    return ok, checks, f"y{cand_year} v{cand_vol} p{cand_page} {fam}"


def main():
    rows = list(csv.DictReader(io.open(TARGET, encoding="utf-8-sig")))
    fields = list(rows[0].keys())
    todo = [r for r in rows if r["status"] != "MATCHED"]
    sys.stdout.write(f"待 Crossref 补查: {len(todo)}/{len(rows)} 条\n")
    by_no = {r["ref_no"]: r for r in rows}
    for r in todo:
        cit = r["citation_text"]
        parsed = parse_citation(cit)
        q = urllib.parse.quote(cit[:250])
        url = ("https://api.crossref.org/works?query.bibliographic=" + q +
               "&rows=6&select=DOI,title,author,issued,container-title,volume,page"
               "&mailto=research@example.org")
        js, err = get_json(url)
        if err:
            r["match_note"] = (r["match_note"] + " || crossref:" + err[:60])[:300]
            sys.stdout.write(f"  ref {r['ref_no']:>3s} CROSSREF_ERROR {err[:40]}\n")
        else:
            items = js.get("message", {}).get("items", [])
            passes = [(i, it, j) for i, it in enumerate(items) for j in [judge(parsed, it)] if j[0]]
            if len(passes) == 1:
                i, it, (ok, checks, meta) = passes[0]
                r["resolved_doi"] = it.get("DOI", "")
                r["status"] = "MATCHED"
                r["matched_via"] = "CROSSREF"
                r["n_candidates"] = len(items)
                r["n_passing"] = 1
                r["match_note"] = f"rank={i} " + ",".join(k for k, v in checks.items() if v) + " " + meta
                sys.stdout.write(f"  ref {r['ref_no']:>3s} MATCHED  {r['resolved_doi']}\n")
            elif len(passes) > 1:
                r["status"] = "AMBIGUOUS"
                r["n_passing"] = len(passes)
                r["match_note"] = ("多候选通过(OA+CR): " +
                                   ";".join(it.get("DOI", "") for _, it, _ in passes))[:300]
                sys.stdout.write(f"  ref {r['ref_no']:>3s} AMBIGUOUS\n")
            else:
                r["n_candidates"] = max(int(r.get("n_candidates") or 0), len(items))
                sys.stdout.write(f"  ref {r['ref_no']:>3s} still {r['status']}\n")
        sys.stdout.flush()
        time.sleep(PAUSE)

    with io.open(TARGET, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, quoting=csv.QUOTE_ALL, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    from collections import Counter
    c = Counter(r["status"] for r in rows)
    sys.stdout.write(f"\n合并后: {dict(c)}\n")


if __name__ == "__main__":
    main()
