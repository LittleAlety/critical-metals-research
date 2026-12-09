#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g01_lit_search.py — PE-G01/PE-G03：外部数据源的确定性检索与可获得性核实
============================================================================
CALIBER_CARD
  C  Context      : PLAN E 的 PE-G01/02/03/04/05 需要外部数据源。经网页检索发现
                    若干高相关候选（TOOEDGA 三相研究、DMDODGA vs TODGA 酸依赖、
                    TMDGA 硝酸根晶体结构、Nd 动力学解释）。
                    本脚本用 Crossref + Europe PMC 确定性核实每个候选的
                    DOI / 期刊 / 年份 / 是否开放获取 / 是否含全镧系 / 数据形式。
  A  Assumption   : Crossref 元数据 + Europe PMC 全文可得性；「含镧系全系列」
                    以标题/摘要中 Ln 元素符号数启发式判定，并标注待人工确认。
  L  Limitation   : Crossref 不索引正文 ⇒ 数据形式与镧系覆盖只能启发式判定；
                    零命中不能证明不存在。
  I  Input        : Crossref API + Europe PMC REST
  B  Bounds       : 只读网络；输出到 PLAN_E/g01_lit_search/
  E  Expectation  : 候选清单 + 可得性判定 + 去重
  R  Reproduce    : python scripts/pe_g01_lit_search.py
"""
import csv
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import urllib.error

OUT_DIR = "PLAN_E/g01_lit_search"
MAILTO = "criticalmetals@example.org"
UA = "CriticalMetalsResearch/0.3 (mailto:%s)" % MAILTO

# 候选（由网页检索得到，DOI 待 Crossref 确认或反查）
QUERIES = [
    ("third_phase_dga", "diglycolamide aggregation third phase formation lanthanide americium"),
    ("ether_dga", "diglycolamide ether bonds aggregation third phase extraction"),
    ("dmdodga_vs_todga", "DMDODGA TODGA extraction chromatographic acid dependence"),
    ("tmdga_crystal", "tetramethyl diglycolamide nitrate complexes lanthanides crystal structure"),
    ("dga_kinetics", "kinetic interpretation extractant acid neodymium extraction diglycolamide"),
    ("asym_dga_selectivity", "asymmetric diglycolamide selectivity lanthanide separation factor"),
    ("dga_solubility", "diglycolamide solubility water third phase critical concentration"),
    ("gdox_outer_sphere", "outer sphere complexation diglycolamide lanthanide nitrate anion"),
    ("europium_gadolinium_inversion", "europium gadolinium separation factor inversion solvent extraction"),
    ("dga_water_extraction", "diglycolamide water extraction back extraction strip nitric acid"),
]

LN = ["La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho",
      "Er", "Tm", "Yb", "Lu"]
KEYWORDS = ["diglycolamide", "dga", "todga", "dmdodga", "extraction", "third phase",
            "aggregation", "lanthanide", "selectivity", "separation factor"]


def get(url, timeout=20, retries=2):
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < retries - 1:
                time.sleep(8 * (attempt + 1))
                continue
            return e.code, b""
        except Exception:
            return None, b""
    return None, b""


def crossref(q, rows=40):
    params = {"query.bibliographic": q, "rows": str(rows), "mailto": MAILTO}
    url = "https://api.crossref.org/works?" + urllib.parse.urlencode(params)
    st, body = get(url)
    if st != 200:
        return url, st, []
    try:
        return url, st, json.loads(body.decode("utf-8")).get("message", {}).get("items", [])
    except Exception:
        return url, st, []


def europepmc(doi):
    q = urllib.parse.quote('DOI:"%s"' % doi, safe="")
    url = ("https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=%s&format=json" % q)
    st, body = get(url)
    if st != 200:
        return st, "", 0, ""
    try:
        items = json.loads(body.decode("utf-8")).get("resultList", {}).get("result", [])
        if not items:
            return st, "", 0, ""
        it = items[0]
        pmcid = it.get("pmcid", "")
        ft_http, ft_bytes = "", 0
        if pmcid:
            u2 = ("https://www.ebi.ac.uk/europepmc/webservices/rest/%s/fullTextXML" % pmcid)
            s2, b2 = get(u2)
            ft_http = s2
            ft_bytes = len(b2) if s2 == 200 else 0
        return st, pmcid, ft_bytes, it.get("isOpenAccess", "N")
    except Exception:
        return st, "", 0, ""


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    crossref_only = "--crossref-only" in sys.argv
    rows = []
    log = []
    seen = set()

    for label, q in QUERIES:
        url, st, items = crossref(q)
        n = 0
        for it in items:
            doi = it.get("DOI", "")
            if doi in seen:
                continue
            seen.add(doi)
            title = (it.get("title") or [""])[0]
            journal = (it.get("container-title") or [""])[0]
            abstract = re.sub(r"<[^>]+>", " ", it.get("abstract", "") or "")
            blob = (title + " " + journal + " " + abstract)
            low = blob.lower()
            ln_hits = sorted({t for t in LN
                              if re.search(r"\b%s\b" % re.escape(t.lower()), low)})
            kw = sorted({k for k in KEYWORDS if k in low})
            year = ""
            dp = it.get("issued", {}).get("date-parts")
            if dp and dp[0]:
                year = str(dp[0][0])
            lic = ""
            for l in it.get("license", []) or []:
                u = l.get("URL", "")
                if "creativecommons" in u:
                    lic = u.rstrip("/").split("/")[-1]
                    break
            n += 1
            rows.append(dict(
                query_label=label, doi=doi, title=title, journal=journal, year=year,
                n_ln_indicators=len(ln_hits), ln_indicators=";".join(ln_hits),
                keywords=";".join(kw), license=lic,
                has_full_lanthanide="TO_VERIFY" if len(ln_hits) >= 8 else "NO",
                data_format="UNKNOWN", open_access="UNKNOWN",
                pmcid="", pmc_fulltext_bytes=0, note="Crossref 命中，待 Europe PMC 核实"))
        log.append((label, q, st, n))
        print("%-24s HTTP %s  %2d 条" % (label, st, n))
        time.sleep(2.5)

    # 只对高相关候选做 Europe PMC 可得性核实（避免过多请求）
    cand = [r for r in rows if len(r["ln_indicators"].split(";")) >= 6
            or r["has_full_lanthanide"] == "TO_VERIFY"
            or "third phase" in r["title"].lower()
            or "aggregation" in r["title"].lower()
            or "diglycolamide" in r["title"].lower()]
    print("\n对 %d 条候选做 Europe PMC 可得性核实…" % len(cand))
    for r in (cand if not crossref_only else []):
        st, pmcid, ftb, oa = europepmc(r["doi"])
        r["pmcid"] = pmcid
        r["pmc_fulltext_bytes"] = ftb
        r["open_access"] = "YES" if ftb else ("OA_flag=%s" % oa)
        r["data_format"] = "TABLE_LIKELY" if ftb else "UNKNOWN"
        time.sleep(1.2)

    fields = ["query_label", "doi", "title", "journal", "year", "n_ln_indicators",
              "ln_indicators", "keywords", "has_full_lanthanide", "data_format",
              "open_access", "pmcid", "pmc_fulltext_bytes", "license", "note"]
    csvp = os.path.join(OUT_DIR, "PE_G01_candidates.csv")
    with open(csvp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})

    oa = [r for r in rows if r["pmc_fulltext_bytes"]]
    oa_ln = [r for r in oa if r["has_full_lanthanide"] == "TO_VERIFY"]
    print("\n去重 %d 条；有 PMC 全文 %d 条；其中 Ln≥8 的 %d 条"
          % (len(rows), len(oa), len(oa_ln)))

    mdp = os.path.join(OUT_DIR, "PE_G01_README.md")
    with open(mdp, "w", encoding="utf-8", newline="\n") as f:
        f.write("# PE-G01 外部数据源检索结果\n\n")
        f.write("**检索入口**：Crossref（带 mailto）+ Europe PMC\n")
        f.write("**脚本**：`scripts/pe_g01_lit_search.py`（可重跑）\n\n")
        f.write("## 执行的查询\n\n| 标签 | 查询串 | HTTP | 命中 |\n|---|---|---|---|\n")
        for label, q, st, n in log:
            f.write("| %s | `%s` | %s | %d |\n" % (label, q, st, n))
        f.write("\n## 结果\n\n")
        f.write("- 去重 **%d** 条\n" % len(rows))
        f.write("- **有 PMC 全文可取：%d 条**\n" % len(oa))
        f.write("- 其中 Ln 指示符 ≥8（疑似全镧系）：**%d 条**\n\n" % len(oa_ln))
        if oa:
            f.write("### 可直接获取全文的候选\n\n")
            f.write("| DOI | 标题 | 期刊 | 年 | Ln 指示符 | 字节 |\n")
            f.write("|---|---|---|---|---|---|\n")
            for r in oa:
                f.write("| `%s` | %s | %s | %s | %s | %d |\n"
                        % (r["doi"], r["title"][:58], r["journal"][:28], r["year"],
                           r["ln_indicators"][:30], r["pmc_fulltext_bytes"]))
        f.write("\n## 局限\n\n")
        f.write("- 「含镧系全系列」为**启发式**（标题/摘要 Ln 符号数），需人工确认\n")
        f.write("- 「表格形式 vs 图」需看正文，全部标 UNKNOWN\n")
        f.write("- 零命中不证明不存在\n")
    print("\n-> %s（%d 行）" % (csvp, len(rows)))
    print("-> %s" % mdp)


if __name__ == "__main__":
    main()
