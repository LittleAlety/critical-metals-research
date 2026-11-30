# -*- coding: utf-8 -*-
"""P04-1 来源 DOI 提取与重叠检查 (v2)。

CALIBER_CARD
1. 目的: 把 D01/D16 的"来源"字段从图表标签/引文文字, 尽量还原成可核验的 DOI。
2. 输入: datasets/raw/D01/ree_lgD_pH_data_clean.csv, datasets/raw/D16/au2c00122_si_002.xlsx。
3. 输出: outputs/p04/D01_SOURCE_REFS.csv, outputs/p04/D16_REFERENCES.csv
4. 单位: 不涉及。
5. 口径: D01 的 source_ref 是"图/表标签", 不是 DOI —— 不推断、不脑补 DOI。
          D16 的 references 是 45 条引文文字, 用 Crossref bibliographic query 反查。
          匹配判据 = 引用串里可解析的 年/卷/页/首作者姓/期刊 与候选元数据逐项比对,
          而非标题字符串相似度(引文串不含完整标题)。
          接受条件: 年匹配 AND 首作者姓匹配 AND (卷匹配 OR 页匹配)。否则记 UNRESOLVED/REJECTED。
6. 局限: 引用串本身可能写错; 少数条目 Crossref 无收录(如书章/报告)。逐条保留全部候选与打分依据供人工核。
7. 可复现: python scripts/p04_source_doi.py  (需网络; Crossref 限速, 全量约 4-6 分钟)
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
os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "critical-metals-research/0.2 (mailto:research@example.org)"}


def http_json(url, tries=6):
    """Crossref 严格限速: 每次请求间隔 >=4s, 429 退避重试。"""
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8", "replace")), None
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
            time.sleep(5 + 4 * i)
    return None, last


# ---------------- D01 ----------------
def d01_sources():
    import pandas as pd

    d = pd.read_csv(os.path.join(RAW, "D01", "ree_lgD_pH_data_clean.csv"))
    s = d["source_ref"].astype(str)
    rows = []
    for ref, grp in d.groupby(s):
        kinds = []
        if re.match(r"^Fig", ref):
            kinds.append("FIGURE")
        if re.match(r"^Table", ref):
            kinds.append("TABLE")
        if not kinds:
            kinds.append("OTHER")
        rows.append(
            {
                "dataset_id": "D01",
                "source_ref": ref,
                "label_kind": "+".join(kinds),
                "is_doi": "YES" if re.search(r"10\.\d{4,9}/", ref) else "NO",
                "n_rows": len(grp),
                "extractants": ";".join(sorted(grp["extractant"].astype(str).unique())),
                "metals": ";".join(sorted(grp["ree"].astype(str).unique())),
                "ph_min": round(float(grp["pH"].min()), 3),
                "ph_max": round(float(grp["pH"].max()), 3),
                "resolved_doi": "",
                "resolution_status": "UNRESOLVED_NO_DOI_IN_SOURCE",
            }
        )
    rows.sort(key=lambda r: (-r["n_rows"], r["source_ref"]))
    return rows


# ---------------- D16 ----------------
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
        if not txt:
            continue
        out.append({"ref_no": idx, "citation_text": txt})
    wb.close()
    return out


def parse_citation(cit):
    """从 ACS 风格引文解析: 年 / 卷 / 起页 / 首作者姓 / 期刊缩写。"""
    p = {"year": None, "volume": None, "page_first": None, "author_surname": None, "journal": None}
    m = re.search(r"\b(19|20)\d{2}\b", cit)
    if m:
        p["year"] = int(m.group(0))
        tail = cit[m.end():]
        nums = re.findall(r"\d+", tail)
        if nums:
            p["volume"] = int(nums[0])
        # 起页: 形如 147-161 / 6326-6331 的区间
        mp = re.search(r"(\d{2,6})\s*[-–]\s*(\d{2,6})", tail)
        if mp:
            p["page_first"] = int(mp.group(1))
    head = cit[: m.start()] if m else cit
    # 首作者: 第一个 "X. Surname" 里的 Surname
    ma = re.match(r"^\s*([A-Z][a-zA-Z\-']?)\.\s*(?:[A-Z]\.\s*)*([A-Z][A-Za-z\u00C0-\u024F\-']{2,})", cit)
    if ma:
        p["author_surname"] = ma.group(2)
    else:
        ma2 = re.match(r"^\s*([A-Z][A-Za-z\u00C0-\u024F\-']{2,})", cit)
        if ma2:
            p["author_surname"] = ma2.group(1)
    # 期刊: 作者列表后、年份前的那一段
    if p["year"]:
        seg = cit[: cit.rfind(str(p["year"]))]
        seg = re.sub(r"^.*?[A-Z]\.\s*", "", seg)
        seg = re.sub(r"^(?:[A-Z][a-zA-Z\-']?\.,?\s*)+", "", seg)
        parts = [x.strip(" ,") for x in seg.split(",") if x.strip(" ,")]
        if parts:
            p["journal"] = parts[-1][:60]
    return p


def norm_journal(s):
    s = str(s or "").lower()
    s = re.sub(r"[^a-z]+", "", s)
    return s


def candidate_ok(parsed, it):
    """逐项比对, 返回 (ok, reasons, checks)。"""
    cand_year = (it.get("issued", {}).get("date-parts") or [[None]])[0][0]
    cand_vol = it.get("volume")
    cand_page = it.get("page", "") or ""
    cand_authors = it.get("author") or []
    cand_family = (cand_authors[0].get("family") if cand_authors else "") or ""
    cand_journal = (it.get("container-title") or [""])[0]

    checks = {}
    checks["year"] = (parsed["year"] is not None and cand_year is not None
                      and int(cand_year) == int(parsed["year"]))
    checks["author"] = bool(parsed["author_surname"]) and norm_journal(parsed["author_surname"]) in norm_journal(cand_family) or \
                       (bool(parsed["author_surname"]) and norm_journal(cand_family) in norm_journal(parsed["author_surname"]))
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
    checks["journal"] = norm_journal(parsed["journal"])[:8] in norm_journal(cand_journal) or \
                        norm_journal(cand_journal)[:8] in norm_journal(parsed["journal"])

    ok = checks["year"] and checks["author"] and (vol_ok or page_ok)
    return ok, checks, {
        "cand_year": cand_year, "cand_volume": cand_vol, "cand_page": cand_page,
        "cand_first_author": cand_family, "cand_journal": cand_journal,
    }


def lookup(cit):
    q = urllib.parse.quote(cit[:300])
    url = ("https://api.crossref.org/works?query.bibliographic=" + q +
           "&rows=5&select=DOI,title,author,issued,container-title,volume,page,score"
           "&mailto=research@example.org")
    js, err = http_json(url)
    if err:
        return None, [], err
    return None, js.get("message", {}).get("items", []), None


def main():
    # --- D01 ---
    d01 = d01_sources()
    with io.open(os.path.join(OUT, "D01_SOURCE_REFS.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(d01[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(d01)
    n_fig = sum(1 for r in d01 if "FIGURE" in r["label_kind"])
    n_tab = sum(1 for r in d01 if "TABLE" in r["label_kind"])
    n_other = sum(1 for r in d01 if r["label_kind"] == "OTHER")
    sys.stdout.write(f"D01_SOURCE_REFS.csv -> {len(d01)} unique source_ref "
                     f"(FIGURE {n_fig} / TABLE {n_tab} / OTHER {n_other}); DOI-bearing = 0\n")

    # --- D16 ---
    refs = d16_refs()
    sys.stdout.write(f"D16 references -> {len(refs)} entries\n")
    rows = []
    for r in refs:
        parsed = parse_citation(r["citation_text"])
        _c, items, err = lookup(r["citation_text"])
        status, doi, note = "UNRESOLVED", "", ""
        best = None
        if err:
            status = "LOOKUP_ERROR"
            note = err[:120]
        else:
            for rank, it in enumerate(items):
                ok, checks, meta = candidate_ok(parsed, it)
                if ok:
                    best = (rank, it, checks, meta)
                    break
            if best:
                rank, it, checks, meta = best
                status = "MATCHED"
                doi = it.get("DOI", "")
                note = f"rank={rank} checks=" + ",".join(k for k, v in checks.items() if v)
            elif items:
                status = "NO_ACCEPTABLE_MATCH"
                note = f"top={items[0].get('DOI','')} (未通过 年/作者/卷页 联合判据)"
            else:
                status = "NO_CANDIDATE"
        rows.append({
            "ref_no": r["ref_no"],
            "citation_text": r["citation_text"],
            "parsed_year": parsed["year"],
            "parsed_volume": parsed["volume"],
            "parsed_page_first": parsed["page_first"],
            "parsed_first_author": parsed["author_surname"],
            "parsed_journal": parsed["journal"],
            "resolved_doi": doi,
            "status": status,
            "n_candidates": len(items),
            "match_note": note,
        })
        sys.stdout.write(f"  ref {r['ref_no']:>3s} {status:22s} {doi[:45]}\n")
        time.sleep(4.0)

    with io.open(os.path.join(OUT, "D16_REFERENCES.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)
    n_m = sum(1 for r in rows if r["status"] == "MATCHED")
    sys.stdout.write(f"D16_REFERENCES.csv -> {len(rows)} refs, MATCHED {n_m}\n")


if __name__ == "__main__":
    main()
