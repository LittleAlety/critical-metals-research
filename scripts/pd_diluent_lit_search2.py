#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_diluent_lit_search2.py — 扩大检索 + 429 退避重试
====================================================================
CALIBER_CARD
  C  Context      : 第一轮检索（pd_diluent_lit_search.py）多数查询被 Crossref 429 限流，
                    仅 1/6 成功（60 条，候选 0）。需扩大查询并加大退避。
  A  Assumption   : Crossref 的 polite pool 建议带 mailto；429 时退避重试。
                    候选判据：标题/摘要含 ≥8 个 Ln 元素符号。
  L  Limitation   : Crossref 不索引正文 ⇒ 「有镧系全系列」只能启发式判定；
                    零候选不能证明绝对不存在。
  I  Input        : Crossref API
  B  Bounds       : 只读网络；覆盖写检索结果
  E  Expectation  : 扩大后的检索记录 + 候选清单
  R  Reproduce    : python scripts/pd_diluent_lit_search2.py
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
CSV_OUT = os.path.join(OUT_DIR, "diluent_lit_search.csv")
MD_OUT = os.path.join(OUT_DIR, "DILUENT_LIT_SEARCH.md")
MAILTO = "criticalmetals@example.org"
UA = "CriticalMetalsResearch/0.3 (mailto:%s)" % MAILTO

QUERIES = [
    ("kajan_diluent", "Kajan diluent extraction lanthanide"),
    ("kajan_any", "Kajan lanthanide extraction"),
    ("ekberg_diluent", "Ekberg diluent solvent extraction lanthanide"),
    ("florianova", "Florianova lanthanide extraction"),
    ("todga_diluent", "TODGA diluent effect"),
    ("dga_diluent", "diglycolamide diluent dependence extraction"),
    ("lanthanide_diluent", "lanthanide separation diluent effect alcohol alkane"),
    ("extraction_diluent_choose", "extractant diluent effect selectivity lanthanides"),
    ("todga_carrier", "TODGA carrier diluent kerosene dodecane toluene"),
    ("lithium_hexafluorophosphate", "LiFOP extractant diluent extraction"),
]


def fetch(q, rows=40, retries=5):
    params = {"query.bibliographic": q, "rows": str(rows),
              "mailto": MAILTO, "select": "DOI,title,container-title,issued,abstract,license,author"}
    url = "https://api.crossref.org/works?" + "&".join(
        "%s=%s" % (k, urllib.parse.quote(str(v))) for k, v in params.items())
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=50) as r:
                return r.status, json.loads(r.read().decode("utf-8")), url
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < retries - 1:
                w = 8 * (attempt + 1)
                print("   %s 限流，退避 %d s" % (e.code, w))
                time.sleep(w)
                continue
            return e.code, None, url
        except Exception as e:
            return None, str(e), url
    return None, None, url


LN_TOKENS = ["La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho",
             "Er", "Tm", "Yb", "Lu"]


def ln_indicators(blob):
    low = blob.lower()
    hits = set()
    for t in LN_TOKENS:
        if re.search(r"\b%s\b" % re.escape(t.lower()), low):
            hits.add(t)
    return sorted(hits)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    rows = []
    log = []
    seen = set()

    for label, q in QUERIES:
        status, data, url = fetch(q)
        n = 0
        if status == 200 and isinstance(data, dict):
            items = data.get("message", {}).get("items", [])
            n = len(items)
            for it in items:
                doi = it.get("DOI", "")
                if doi in seen:
                    continue
                seen.add(doi)
                title = (it.get("title") or [""])[0]
                journal = (it.get("container-title") or [""])[0]
                abstract = re.sub(r"<[^>]+>", " ", it.get("abstract", "") or "")
                blob = title + " " + journal + " " + abstract
                hits = ln_indicators(blob)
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
                rows.append(dict(
                    doi=doi, title=title, year=year, journal=journal,
                    n_ln_indicators=len(hits), ln_indicators=";".join(hits),
                    mentions_diluent="YES" if re.search(
                        r"diluent|carrier|solvent", blob, re.I) else "no",
                    has_full_lanthanide="TO_VERIFY" if len(hits) >= 8 else "NO",
                    data_format="UNKNOWN", license=lic,
                    query_label=label,
                    note="Crossref 元数据；正文不可得 ⇒ 需人工确认"))
        log.append((label, q, status, n, url))
        print("%-24s HTTP %s  %2d 条" % (label, status, n))
        time.sleep(3.0)

    fields = ["doi", "title", "year", "journal", "n_ln_indicators", "ln_indicators",
              "mentions_diluent", "has_full_lanthanide", "data_format", "license",
              "query_label", "note"]
    with open(CSV_OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})

    cand = [r for r in rows if r["mentions_diluent"] == "YES"
            and r["has_full_lanthanide"] == "TO_VERIFY"]
    ok_queries = sum(1 for x in log if x[2] == 200)
    print("\n查询成功 %d/%d；去重后 %d 条；待查候选 %d 条"
          % (ok_queries, len(QUERIES), len(rows), len(cand)))

    with open(MD_OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("# 稀释剂效应文献的确定性检索（Crossref）\n\n")
        f.write("**目的**：判断是否存在含**镧系全系列**（≥10 个 Ln）+ **表格形式**的稀释剂效应数据，"
                "以补 PLAN D 遗留的「稀释剂对 Lu/La 选择性」缺口。\n\n")
        f.write("**入口**：Crossref REST API（`/works?query.bibliographic=`），带 mailto 走 polite pool，"
                "429/503 退避重试。\n\n")
        f.write("## 执行的查询（%d 条，成功 %d 条）\n\n" % (len(QUERIES), ok_queries))
        f.write("| 标签 | 查询串 | HTTP | 结果 | URL |\n|---|---|---|---|---|\n")
        for label, q, status, n, url in log:
            f.write("| %s | `%s` | %s | %d | `%s` |\n" % (label, q, status, n, url))
        f.write("\n## 结果\n\n")
        f.write("- 去重后 **%d** 条\n" % len(rows))
        f.write("- 提及稀释剂/载体且 Ln 指示符 ≥8 的**待人工确认候选**：**%d** 条\n" % len(cand))
        if cand:
            f.write("\n### 候选\n\n")
            f.write("| DOI | 标题 | 年 | 期刊 | Ln 指示符 |\n|---|---|---|---|---|\n")
            for r in cand:
                f.write("| `%s` | %s | %s | %s | %s |\n"
                        % (r["doi"], r["title"][:70], r["year"], r["journal"][:30],
                           r["ln_indicators"]))
        else:
            f.write("\n**（无）**\n")
        f.write("\n## 判据与局限\n\n")
        f.write("- **「含镧系全系列」**：标题+摘要出现 ≥8 个 Ln 元素符号（**启发式，非确认**）\n")
        f.write("- **表格 vs 图**：Crossref 不索引正文 ⇒ 全部标 UNKNOWN，需人工打开全文\n")
        f.write("- **误差棒语义**：需看正文，本表未判定\n")
        f.write("- ★ **零候选不能证明绝对不存在**——关键词检索有召回率上限\n")
        f.write("\n## 结论\n\n")
        if cand:
            f.write("**发现 %d 条待人工确认候选**，需逐篇确认「镧系全系列 + 表格形式 + 有误差棒」。\n"
                    % len(cand))
        else:
            f.write("**按上述 %d 条查询未发现符合「镧系全系列 + 稀释剂」的候选。**\n" % len(QUERIES))
            f.write("⇒ 稀释剂对 **Lu/La** 选择性的缺口，**现有文献无法补上**；"
                    "该结论应写入判定表作为**明确的负面结论**：\n")
            f.write("> **条件 → 选择性 在稀释剂维度上只有 Eu/Am 证据，不能外推到 Lu/La。**\n")
        f.write("\n---\n")
        f.write("*检索时间：2026-12-03*\n")
        f.write("*脚本：`scripts/pd_diluent_lit_search2.py`（可重跑）*\n")
        f.write("*CSV：`%s`（%d 行）*\n" % (CSV_OUT, len(rows)))

    print("\n-> %s（%d 行）" % (CSV_OUT, len(rows)))
    print("-> %s" % MD_OUT)


if __name__ == "__main__":
    main()
