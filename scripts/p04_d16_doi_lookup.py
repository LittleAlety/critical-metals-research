# -*- coding: utf-8 -*-
"""P04-1b D16 references -> DOI 反查 (OpenAlex 作者+年 定向检索)。

CALIBER_CARD
1. 目的: 把 D16 SI 的 45 条引文文字还原成可核验 DOI, 以判定"来源可追溯"等级。
2. 输入: datasets/raw/D16/au2c00122_si_002.xlsx 的 references 表 (45 行)。
3. 输出: outputs/p04/D16_REFERENCES.csv
4. 单位: 不涉及。
5. 口径: 检索式 = OpenAlex filter(publication_year=年, raw_author_name.search=首作者姓)。
         这在实测中比 Crossref query.bibliographic 精确得多 (Crossref 对本机 IP 持续 429)。
         判据 = 年匹配 AND 首作者姓匹配 AND (卷匹配 OR 起页匹配)。
         **不单独使用标题相似度** (ACS 引文串不含完整标题)。
         一条引文最多接受 1 个 DOI; 多候选同时通过记 AMBIGUOUS 且不赋 DOI。
6. 局限: 1990 前文献、书章、报告可能本就无 DOI, 记 UNRESOLVED 而非"不存在"。
         全部候选与判据逐条留档供人工复核。
7. 可复现: python scripts/p04_d16_doi_lookup.py  (需网络, 约 2 分钟)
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
RAW = os.path.join(ROOT, "datasets", "raw")
OUT = os.path.join(ROOT, "outputs", "p04")
TARGET = os.path.join(OUT, "D16_REFERENCES.csv")
UA = {"User-Agent": "critical-metals-research/0.2 (mailto:research@example.org)"}
PAUSE = 1.2

FIELDS = ["ref_no", "citation_text", "parsed_year", "parsed_volume", "parsed_page_first",
          "parsed_first_author", "parsed_journal", "resolved_doi", "status", "matched_via",
          "n_candidates", "n_passing", "match_note"]


def get_json(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.loads(r.read().decode("utf-8", "replace")), None
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
            time.sleep(3 + 3 * i)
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
            # 单页文献 (如 "2016, 27, 75.") 没有区间: 第二个数是页
            p["page_first"] = int(nums[1])
        head = cit[: m.start()]
    else:
        head = cit
    # 首作者姓: 跳过 "A. " / "C.-L. " 之类的首字母缩写 (含连字符复姓缩写)
    INIT = r"[A-Z]\.(?:\s*-\s*[A-Z]\.)?"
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


def judge(parsed, w):
    bib = w.get("biblio") or {}
    year = w.get("publication_year")
    vol, fp = bib.get("volume"), bib.get("first_page")
    auth = w.get("authorships") or []
    fam = ""
    if auth:
        dn = str(auth[0]["author"]["display_name"]).replace(".", " ").replace("-", " ").split()
        fam = dn[-1] if dn else ""
    checks = {}
    checks["year"] = parsed["year"] is not None and year is not None and int(year) == int(parsed["year"])
    ps, cf = nz(parsed["author_surname"]), nz(fam)
    checks["author"] = bool(ps) and bool(cf) and (ps == cf or ps in cf or cf in ps)
    vol_ok = False
    if parsed["volume"] is not None and vol:
        try:
            vol_ok = int(str(vol).strip()) == int(parsed["volume"])
        except Exception:
            vol_ok = False
    page_ok = False
    if parsed["page_first"] is not None and fp:
        mp = re.match(r"(\d+)", str(fp).strip())
        if mp:
            page_ok = int(mp.group(1)) == int(parsed["page_first"])
    checks["volume"] = vol_ok
    checks["page"] = page_ok
    checks["journal"] = bool(nz(parsed["journal"])) and (
        nz(parsed["journal"])[:6] in nz(((w.get("primary_location") or {}).get("source") or {}).get("display_name", ""))
    )
    ok = checks["year"] and checks["author"] and (vol_ok or page_ok)
    return ok, checks, f"y{year} v{vol} p{fp} {fam}"


def d16_refs():
    import openpyxl

    wb = openpyxl.load_workbook(os.path.join(RAW, "D16", "au2c00122_si_002.xlsx"), read_only=True)
    ws = wb["references"]
    out = []
    for row in ws.iter_rows(values_only=True):
        if row is None or all(c is None or str(c).strip() == "" for c in row):
            continue
        idx = str(row[0]).strip() if row[0] is not None else ""
        txt = " ".join(str(c).strip() for c in row[1:] if c is not None and str(c).strip())
        if txt:
            out.append({"ref_no": idx, "citation_text": txt})
    wb.close()
    return out


def search(parsed):
    """OpenAlex: 年 + 首作者姓 定向过滤。"""
    if not parsed["year"] or not parsed["author_surname"]:
        return None, "PARSE_INCOMPLETE"
    q = urllib.parse.quote(parsed["author_surname"])
    url = (f"https://api.openalex.org/works?filter=publication_year:{parsed['year']},"
           f"raw_author_name.search:{q}&per-page=50&mailto=research@example.org")
    js, err = get_json(url)
    if err:
        return None, err
    return js.get("results", []), None


def main():
    refs = d16_refs()
    sys.stdout.write(f"D16 references -> {len(refs)} 条\n")
    out = []
    for r in refs:
        cit = r["citation_text"]
        parsed = parse_citation(cit)
        results, err = search(parsed)
        status, doi, note, npass, ncand = "UNRESOLVED", "", "", 0, 0
        if err:
            status, note = "LOOKUP_ERROR", err[:100]
        else:
            ncand = len(results)
            passes = [(i, w, j) for i, w in enumerate(results) for j in [judge(parsed, w)] if j[0]]
            if len(passes) == 1:
                i, w, (ok, checks, meta) = passes[0]
                status, npass = "MATCHED", 1
                doi = (w.get("doi") or "").replace("https://doi.org/", "")
                note = f"rank={i} " + ",".join(k for k, v in checks.items() if v) + " " + meta
            elif len(passes) > 1:
                status, npass = "AMBIGUOUS", len(passes)
                note = "多候选通过: " + ";".join(
                    (w.get("doi") or "").replace("https://doi.org/", "") for _, w, _ in passes)
            elif results:
                status = "NO_ACCEPTABLE_MATCH"
                # 给出最接近的候选, 便于人工核
                cands = []
                for w in results[:3]:
                    bib = w.get("biblio") or {}
                    cands.append(f"{(w.get('doi') or 'None').replace('https://doi.org/','')}"
                                 f"(y{w.get('publication_year')} v{bib.get('volume')} p{bib.get('first_page')})")
                note = "候选: " + "; ".join(cands)
            else:
                status = "NO_CANDIDATE"
        out.append({
            "ref_no": r["ref_no"], "citation_text": cit,
            "parsed_year": parsed["year"], "parsed_volume": parsed["volume"],
            "parsed_page_first": parsed["page_first"],
            "parsed_first_author": parsed["author_surname"], "parsed_journal": parsed["journal"],
            "resolved_doi": doi, "status": status,
            "matched_via": "OPENALEX" if doi else "",
            "n_candidates": ncand, "n_passing": npass, "match_note": note,
        })
        sys.stdout.write(f"  ref {r['ref_no']:>3s} {status:20s} {doi[:42]:42s} | parsed y{parsed['year']} "
                         f"v{parsed['volume']} p{parsed['page_first']} {parsed['author_surname']}\n")
        sys.stdout.flush()
        time.sleep(PAUSE)

    with io.open(TARGET, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, quoting=csv.QUOTE_ALL, extrasaction="ignore")
        w.writeheader()
        for r in out:
            w.writerow({k: r.get(k, "") for k in FIELDS})

    from collections import Counter
    c = Counter(r["status"] for r in out)
    sys.stdout.write(f"\nD16_REFERENCES.csv -> {len(out)} 条, {dict(c)}\n")


if __name__ == "__main__":
    main()
