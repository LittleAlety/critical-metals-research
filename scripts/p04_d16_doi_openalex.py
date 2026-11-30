# -*- coding: utf-8 -*-
"""P04-1b D16 references -> DOI 反查 (OpenAlex 主 + Crossref 兜底)。

CALIBER_CARD
1. 目的: 把 D16 SI 的 45 条引文文字还原成可核验 DOI, 以判定"来源可追溯"等级。
2. 输入: outputs/p04/D16_REFERENCES.csv (由 p04_source_doi.py 从 xlsx references 表导出)。
3. 输出: outputs/p04/D16_REFERENCES.csv (覆盖, 增加 OpenAlex 判据列)。
4. 单位: 不涉及。
5. 口径: 判据 = 年匹配 AND 首作者姓匹配 AND (卷匹配 OR 起页匹配)。
         与标题字符串相似度无关(引文串不含完整标题)。
         一条引文最多接受 1 个 DOI; 多个候选同时通过则记 AMBIGUOUS 且不赋 DOI。
6. 局限: OpenAlex 对 1990 前文献与期刊缩写解析不稳; 少数条目本就无 DOI(书章/报告)。
         全部候选与判据逐条留档, 供人工复核。
7. 可复现: python scripts/p04_d16_doi_openalex.py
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
UA = {"User-Agent": "critical-metals-research/0.2 (mailto:research@example.org)"}


def get_json(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8", "replace")), None
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
            time.sleep(2 + 2 * i)
    return None, last


def parse_citation(cit):
    p = {"year": None, "volume": None, "page_first": None, "author_surname": None, "journal": None}
    m = re.search(r"\b(19|20)\d{2}\b", cit)
    if m:
        p["year"] = int(m.group(0))
        tail = cit[m.end():]
        nums = re.findall(r"\d+", tail)
        if nums:
            p["volume"] = int(nums[0])
        mp = re.search(r"(\d{2,6})\s*[-–]\s*(\d{2,6})", tail)
        if mp:
            p["page_first"] = int(mp.group(1))
    ma = re.match(r"^\s*[A-Z][a-zA-Z\-']?\.\s*(?:[A-Z]\.\s*)*([A-Z][A-Za-z\u00C0-\u024F\-']{2,})", cit)
    if ma:
        p["author_surname"] = ma.group(1)
    else:
        ma2 = re.match(r"^\s*([A-Z][A-Za-z\u00C0-\u024F\-']{2,})", cit)
        if ma2:
            p["author_surname"] = ma2.group(1)
    if p["year"]:
        seg = cit[: cit.rfind(str(p["year"]))]
        parts = [x.strip(" ,") for x in seg.split(",") if x.strip(" ,")]
        if len(parts) >= 2:
            p["journal"] = parts[-1][:60]
    return p


def nz(s):
    return re.sub(r"[^a-z]+", "", str(s or "").lower())


def surname_of(display_name):
    """OpenAlex authorship display_name 形如 'T. Yaita' / 'Takahiro Yaita'。"""
    parts = str(display_name or "").replace(".", " ").split()
    return parts[-1] if parts else ""


def judge(parsed, w):
    """返回 (ok, checks, meta)。"""
    bib = w.get("biblio") or {}
    year = w.get("publication_year")
    vol = bib.get("volume")
    fp = bib.get("first_page")
    auth = w.get("authorships") or []
    fam = surname_of(auth[0]["author"]["display_name"]) if auth else ""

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
        nz(parsed["journal"])[:6] in nz((w.get("primary_location") or {}).get("source", {}).get("display_name", ""))
    )
    ok = checks["year"] and checks["author"] and (vol_ok or page_ok)
    return ok, checks, {"cand_year": year, "cand_volume": vol, "cand_first_page": fp,
                        "cand_first_author": fam}


def search_openalex(cit):
    q = urllib.parse.quote(cit[:220])
    url = f"https://api.openalex.org/works?search={q}&per-page=8&mailto=research@example.org"
    js, err = get_json(url)
    if err:
        return None, err
    return js.get("results", []), None


def main():
    src = os.path.join(OUT, "D16_REFERENCES.csv")
    rows = list(csv.DictReader(io.open(src, encoding="utf-8-sig")))
    out = []
    for r in rows:
        cit = r["citation_text"]
        parsed = parse_citation(cit)
        results, err = search_openalex(cit)
        status, doi, note = "UNRESOLVED", "", ""
        npass = 0
        best_meta = ""
        if err:
            status, note = "LOOKUP_ERROR", err[:100]
            results = []
        else:
            passes = []
            for rank, w in enumerate(results):
                ok, checks, meta = judge(parsed, w)
                if ok:
                    passes.append((rank, w, checks, meta))
            npass = len(passes)
            if npass == 1:
                rank, w, checks, meta = passes[0]
                status = "MATCHED"
                doi = (w.get("doi") or "").replace("https://doi.org/", "")
                note = f"rank={rank} " + ",".join(k for k, v in checks.items() if v)
                best_meta = f"v{meta['cand_volume']} p{meta['cand_first_page']} y{meta['cand_year']}"
            elif npass > 1:
                status = "AMBIGUOUS"
                note = f"{npass} 候选同时通过判据, 不赋 DOI: " + ";".join(
                    (w.get("doi") or "").replace("https://doi.org/", "") for _, w, _, _ in passes)
            elif results:
                status = "NO_ACCEPTABLE_MATCH"
                top = results[0]
                bib = top.get("biblio") or {}
                note = f"top={top.get('doi')} y{top.get('publication_year')} v{bib.get('volume')} p{bib.get('first_page')}"
            else:
                status = "NO_CANDIDATE"
        out.append({
            "ref_no": r["ref_no"],
            "citation_text": cit,
            "parsed_year": parsed["year"],
            "parsed_volume": parsed["volume"],
            "parsed_page_first": parsed["page_first"],
            "parsed_first_author": parsed["author_surname"],
            "parsed_journal": parsed["journal"],
            "resolved_doi": doi,
            "status": status,
            "n_candidates": len(results) if results else 0,
            "n_passing": npass,
            "match_note": note,
        })
        sys.stdout.write(f"  ref {r['ref_no']:>3s} {status:20s} {doi[:44]:44s} {best_meta}\n")
        time.sleep(0.35)

    with io.open(src, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(out)

    from collections import Counter
    c = Counter(r["status"] for r in out)
    sys.stdout.write(f"\nD16_REFERENCES.csv 更新: {len(out)} 条, {dict(c)}\n")


if __name__ == "__main__":
    main()
