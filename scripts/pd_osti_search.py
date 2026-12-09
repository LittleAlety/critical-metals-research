#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_osti_search.py — 在 OSTI.gov 检索 ORNL 作者接受版本
====================================================================
CALIBER_CARD
  C  Context      : 两条 2025 年的高相关候选（Nobley & Jensen 2025；Bawankule & Howarter
                    2025）在出版商处受付费墙限制。ORNL 的文献通常在 OSTI.gov 有
                    作者接受版本（公开可下载），故优先查 OSTI。
  A  Assumption   : OSTI 提供公开 REST/JSON 检索接口，无需认证；
                    论文若被 ORNL 报告过，会带 accepted manuscript 全文链接。
  L  Limitation   : OSTI 覆盖美国政府资助的实验室文献，非 ORNL 的作者可能不在；
                    命中与否都不等于「原文不存在」。
  I  Input        : OSTI API
  B  Bounds       : 只读网络；输出到 PLAN_D/raw/literature/
  E  Expectation  : 检索记录 + 命中清单
  R  Reproduce    : python scripts/pd_osti_search.py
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
CSV_OUT = os.path.join(OUT_DIR, "osti_search_results.csv")
MD_OUT = os.path.join(OUT_DIR, "OSTI_SEARCH.md")
UA = "CriticalMetalsResearch/0.3"

# 目标 DOI 及其标题关键词
TARGETS = [
    {"doi": "10.1080/07366299.2025.2511130",
     "title_kw": "diluents phase modifiers lanthanide actinide extraction",
     "authors": ["Nobley", "Jensen"], "org": "ORNL"},
    {"doi": "10.1016/j.molliq.2025.128619",
     "title_kw": "diluents Hofmeister diglycolamide aggregation",
     "authors": ["Bawankule", "Howarter"], "org": "Purdue"},
]

QUERIES = [
    ("nobley_osti", "Nobley Jensen diluents phase modifiers lanthanide"),
    ("doi_1", "10.1080/07366299.2025.2511130"),
    ("doi_2", "10.1016/j.molliq.2025.128619"),
    ("howarter_dga", "Howarter diglycolamide aggregation diluent"),
    ("phase_modifier_ln", "phase modifiers lanthanide extraction diglycolamide"),
    ("inl_lanthanide_diluent", "lanthanide extraction diluent effect Oak Ridge"),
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


def search(q, n=20):
    """OSTI 检索（公开 API）"""
    params = {"q": q, "rows": str(n), "sort": "released_date desc"}
    url = "https://www.osti.gov/api/v1/records?" + urllib.parse.urlencode(params)
    st, body = get(url)
    if st != 200:
        # 回退到 HTML 搜索页
        url2 = "https://www.osti.gov/search?" + urllib.parse.urlencode({"q": q})
        st2, b2 = get(url2)
        return url, st, url2, st2, b2
    try:
        return url, st, None, None, json.loads(body.decode("utf-8"))
    except Exception:
        return url, st, None, None, None


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    rows = []
    log = []
    seen = set()

    for label, q in QUERIES:
        url, st, url2, st2, data = search(q)
        n = 0
        if st == 200 and isinstance(data, list):
            n = len(data)
            for it in data:
                oid = str(it.get("osti_id", ""))
                if oid in seen:
                    continue
                seen.add(oid)
                title = (it.get("title") or "")[:150]
                doi = it.get("doi", "") or ""
                links = it.get("links", []) or []
                fulltext = ""
                for l in links:
                    if l.get("rel", "").lower() in ("fulltext", "citation_fulltext",
                                                   "osti_published"):
                        fulltext = l.get("href", "") or ""
                rows.append(dict(
                    query_label=label, osti_id=oid, doi=doi, title=title,
                    pub_date=str(it.get("publication_date", ""))[:10],
                    authors="; ".join((it.get("authors", []) or [])[:4]),
                    fulltext_link=fulltext,
                    journal=(it.get("journal_name", "") or "")[:60],
                    note="OSTI 公开 API 检索"))
        elif st2 == 200:
            # HTML 回退：只记命中数与 DOI 出现情况
            html = b2.decode("utf-8", "ignore") if isinstance(b2, bytes) else ""
            hits = set(re.findall(r"10\.\d{4,9}/[^\s\"'<]+", html))
            for d in hits:
                if d in seen:
                    continue
                seen.add(d)
                rows.append(dict(query_label=label, osti_id="", doi=d,
                                 title="(HTML 检索命中)", pub_date="", authors="",
                                 fulltext_link="", journal="",
                                 note="HTML 回退路径提取的 DOI"))
            n = len(hits)
        log.append((label, q, url, st, n))
        print("%-22s API HTTP %s  %2d 条" % (label, st, n))
        time.sleep(1.5)

    fields = ["query_label", "osti_id", "doi", "title", "pub_date", "authors",
              "journal", "fulltext_link", "note"]
    with open(CSV_OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})

    tgt_dois = {t["doi"] for t in TARGETS}
    hit = [r for r in rows if r["doi"] in tgt_dois]
    with_ft = [r for r in rows if r["fulltext_link"]]

    print("\n去重 %d 条；目标 DOI 命中 %d 条；有全文链接 %d 条"
          % (len(rows), len(hit), len(with_ft)))
    for r in hit:
        print("  ★ %s | %s | %s" % (r["doi"], r["title"][:60], r["fulltext_link"] or "无全文链接"))

    with open(MD_OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("# OSTI.gov 检索：ORNL 作者接受版本\n\n")
        f.write("**目的**：查两条 2025 年高相关候选（受出版商付费墙限制）是否在 OSTI.gov "
                "有作者接受版本（公开可下载）。\n\n")
        f.write("**入口**：OSTI 公开 API（`/api/v1/records`），失败时回退 HTML 搜索页。\n\n")
        f.write("## 执行的查询\n\n")
        f.write("| 标签 | 查询串 | API HTTP | 结果 | URL |\n|---|---|---|---|---|\n")
        for label, q, url, st, n in log:
            f.write("| %s | `%s` | %s | %d | `%s` |\n" % (label, q, st, n, url))
        f.write("\n## 目标文献\n\n")
        f.write("| DOI | 标题要点 | 机构 |\n|---|---|---|\n")
        for t in TARGETS:
            f.write("| `%s` | %s | %s |\n" % (t["doi"], t["title_kw"], t["org"]))
        f.write("\n## 结果\n\n")
        f.write("- 去重 **%d** 条；目标 DOI 命中 **%d** 条；带全文链接 **%d** 条\n"
                % (len(rows), len(hit), len(with_ft)))
        if hit:
            f.write("\n### 命中\n\n")
            f.write("| DOI | 标题 | 全文链接 |\n|---|---|---|\n")
            for r in hit:
                f.write("| `%s` | %s | %s |\n" % (r["doi"], r["title"][:60],
                                             r["fulltext_link"] or "—"))
        else:
            f.write("\n**未命中目标 DOI。**\n")
        f.write("\n## 局限\n\n")
        f.write("- OSTI 只覆盖美国政府资助实验室的报告文献，**非 ORNL 的作者可能不在**"
                "（Howarter 在 Purdue）\n")
        f.write("- 未命中**不等于原文不存在**，只等于「该库中没有」\n")
        f.write("- 仍可能有：作者的机构仓储预印本、arXiv/ChemRxiv、会议报告\n")
        f.write("\n---\n")
        f.write("*检索时间：2026-12-03*\n")
        f.write("*脚本：`scripts/pd_osti_search.py`（可重跑）*\n")
        f.write("*CSV：`%s`（%d 行）*\n" % (CSV_OUT, len(rows)))

    print("\n-> %s（%d 行）" % (CSV_OUT, len(rows)))
    print("-> %s" % MD_OUT)


if __name__ == "__main__":
    main()
