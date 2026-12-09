#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_diluent_top_candidates.py — 核实检索出的高相关候选文献
====================================================================
CALIBER_CARD
  C  Context      : Crossref 检索（285 条）中出现两条标题直接命中的候选：
                    ①「The Effect of Diluents and Phase Modifiers on Lanthanide(III)」
                    ②「Influence of diluents and Hofmeister series on diglycolamide」
                    若含镧系全系列 + 表格形式，即可补上「稀释剂对 Lu/La 选择性」缺口。
  A  Assumption   : 用 Crossref 单条 DOI 查询取完整元数据（含摘要、许可、作者）；
                    再探 PMC / Europe PMC 判断全文可得性。
  L  Limitation   : 摘要不含数据表 ⇒ 「是否表格形式/镧系全系列」仍需人工看正文。
  I  Input        : Crossref + PMC + Europe PMC
  B  Bounds       : 只读网络；输出候选核实表
  E  Expectation  : 每条候选的完整元数据 + 全文可得性判定
  R  Reproduce    : python scripts/pd_diluent_top_candidates.py
"""
import csv
import json
import os
import re
import time
import urllib.parse
import urllib.request
import urllib.error

OUT_DIR = "PLAN_D/raw/literature"
CSV_OUT = os.path.join(OUT_DIR, "diluent_candidates_check.csv")
MAILTO = "criticalmetals@example.org"
UA = "CriticalMetalsResearch/0.3 (mailto:%s)" % MAILTO

CANDS = [
    ("10.1080/07366299.2025.2511130",
     "The Effect of Diluents and Phase Modifiers on Lanthanide(III)"),
    ("10.1016/j.molliq.2025.128619",
     "Influence of diluents and Hofmeister series on diglycolamide"),
    ("10.1039/d1ra07534a",
     "Effect of diluent on the extraction of Eu(III)/Am(III) with TODGA (已知基准)"),
    ("10.1524/ract.2006.94.8.469",
     "Ln nitrate stability constants (非萃取剂研究，预期无关)"),
    ("10.1080/10610278.2013.833335",
     "Role of organic diluent on actinide ion extraction (锕系)"),
]


def get(url, timeout=45):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""
    except Exception as e:
        return None, str(e).encode()


def crossref(doi):
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi)
    st, body = get(url)
    if st != 200:
        return url, st, None
    try:
        return url, st, json.loads(body.decode("utf-8"))["message"]
    except Exception:
        return url, st, None


def open_access(doi):
    """探测 PMC / Europe PMC 的可得性"""
    res = {}
    q = urllib.parse.quote('DOI:"%s"' % doi, safe="")
    u = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=%s&format=json" % q
    st, body = get(u)
    res["europepmc_http"] = st
    res["pmcid"] = ""
    res["pmc_fulltext_http"] = ""
    if st == 200:
        try:
            d = json.loads(body.decode("utf-8"))
            items = d.get("resultList", {}).get("result", [])
            if items:
                res["pmcid"] = items[0].get("pmcid", "")
                res["europepmc_title"] = items[0].get("title", "")
        except Exception:
            pass
    if res["pmcid"]:
        u2 = ("https://www.ebi.ac.uk/europepmc/webservices/rest/%s/fullTextXML"
              % res["pmcid"])
        st2, body2 = get(u2)
        res["pmc_fulltext_http"] = st2
        res["pmc_fulltext_bytes"] = len(body2) if st2 == 200 else 0
    return res


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    rows = []
    for doi, expect in CANDS:
        url, st, m = crossref(doi)
        title = journal = year = lic = abstract = ""
        authors = ""
        if m:
            title = (m.get("title") or [""])[0]
            journal = (m.get("container-title") or [""])[0]
            dp = m.get("issued", {}).get("date-parts")
            if dp and dp[0]:
                year = str(dp[0][0])
            abstract = re.sub(r"<[^>]+>", " ", m.get("abstract", "") or "")
            abstract = re.sub(r"\s+", " ", abstract).strip()
            for l in m.get("license", []) or []:
                u = l.get("URL", "")
                if "creativecommons" in u:
                    lic = u.rstrip("/").split("/")[-1]
                    break
            authors = "; ".join(
                "%s %s" % (a.get("given", ""), a.get("family", ""))
                for a in (m.get("author") or [])[:4])
        oa = open_access(doi)
        print("%-34s Crossref %s | EuropePMC %s | PMC全文 %s"
              % (doi[:34], st, oa.get("europepmc_http"), oa.get("pmc_fulltext_http")))
        time.sleep(1.5)
        rows.append(dict(
            doi=doi, expected=expect, title=title, journal=journal, year=year,
            authors=authors, license=lic,
            crossref_http=st, crossref_url=url,
            europepmc_http=oa.get("europepmc_http"), pmcid=oa.get("pmcid", ""),
            pmc_fulltext_http=oa.get("pmc_fulltext_http", ""),
            pmc_fulltext_bytes=oa.get("pmc_fulltext_bytes", 0),
            abstract=abstract[:400],
            full_lanthanide="TO_VERIFY", data_format="TO_VERIFY",
            uncertainty="TO_VERIFY"))

    fields = list(rows[0].keys())
    with open(CSV_OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print("\n-> %s（%d 行）" % (CSV_OUT, len(rows)))

    print("\n" + "=" * 78)
    print("逐条摘要（供人工判定）")
    print("=" * 78)
    for r in rows:
        print("\n%s" % r["doi"])
        print("  标题: %s" % r["title"][:90])
        print("  期刊: %s (%s)  许可: %s" % (r["journal"][:40], r["year"], r["license"] or "-"))
        print("  作者: %s" % r["authors"][:80])
        print("  PMC: %s  全文 HTTP: %s (%s bytes)"
              % (r["pmcid"] or "无", r["pmc_fulltext_http"], r["pmc_fulltext_bytes"]))
        if r["abstract"]:
            print("  摘要: %s" % r["abstract"][:260])
        else:
            print("  摘要: （Crossref 无摘要）")


if __name__ == "__main__":
    main()
