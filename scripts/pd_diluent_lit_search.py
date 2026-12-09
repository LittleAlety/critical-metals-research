#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_diluent_lit_search.py — 稀释剂效应文献的确定性检索（Crossref）
=====================================================================
CALIBER_CARD
  C  Context      : PLAN D 遗留缺口之一是「稀释剂对 Lu/La 选择性」——Kajan 2021 只有
                    Eu/Am。本脚本用 Crossref API（无需付费墙）确定性检索，判断是否存在
                    含镧系全系列 + 表格形式的稀释剂效应数据。
  A  Assumption   : Crossref REST API 返回 JSON，含 DOI/标题/期刊/年份/许可；
                    摘要与正文不可得，故「是否含镧系全系列」只能靠标题+摘要启发式判定，
                    并明确标为「待人工确认」。
  L  Limitation   : Crossref 不索引正文内容 ⇒ 判定为「疑似」而非「确认」；
                    关键词检索有召回率上限，零结果不能证明绝对不存在。
  I  Input        : Crossref API（https://api.crossref.org/works）
  B  Bounds       : 只读网络；输出到 PLAN_D/raw/literature/
  E  Expectation  : diluent_lit_search.csv + 检索过程记录
  R  Reproduce    : python scripts/pd_diluent_lit_search.py
"""
import os
import csv
import json
import re
import time
import urllib.request
import urllib.error

OUT_DIR = "PLAN_D/raw/literature"
CSV_OUT = os.path.join(OUT_DIR, "diluent_lit_search.csv")
MD_OUT = os.path.join(OUT_DIR, "DILUENT_LIT_SEARCH.md")
UA = "CriticalMetalsResearch/0.3 (research script; mailto:research@example.org)"

QUERIES = [
    ("kajan_all", {"query.author": "Kajan", "rows": "30"}),
    ("ekberg_all", {"query.author": "Ekberg", "rows": "30"}),
    ("diluent_dga", {"query.bibliographic": "diluent effect diglycolamide extraction",
                     "rows": "30"}),
    ("todga_diluent", {"query.bibliographic": "TODGA diluent lanthanide separation",
                       "rows": "30"}),
    ("diglycolamide_diluent", {"query.bibliographic":
                               "N,N,N',N'-tetraoctyl diglycolamide diluent",
                               "rows": "30"}),
    ("diluent_acidity_ln", {"query.bibliographic":
                            "solvent extraction lanthanide diluent acidity dependence",
                            "rows": "30"}),
]

LN_TOKENS = ["lanthanide", "rare earth", "La", "Ce", "Pr", "Nd", "Sm", "Eu",
             "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]


def fetch(params, retries=3):
    url = "https://api.crossref.org/works?" + "&".join(
        "%s=%s" % (k, urllib.parse.quote(str(v))) for k, v in params.items())
    last = None
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=45) as r:
                data = json.loads(r.read().decode("utf-8"))
                return r.status, data, url
        except urllib.error.HTTPError as e:
            last = e.code
            if e.code == 429 and attempt < retries - 1:
                wait = 5 * (attempt + 1)
                print("   429 限流，等待 %d s 后重试…" % wait)
                time.sleep(wait)
                continue
            return e.code, None, url
        except Exception as e:
            return None, str(e), url
    return last, None, url


def classify(item):
    title = (item.get("title") or [""])[0]
    container = (item.get("container-title") or [""])[0]
    abstract = item.get("abstract", "") or ""
    blob = (title + " " + container + " " + abstract).lower()
    ln_hits = sorted({t for t in LN_TOKENS
                      if re.search(r"\b%s\b" % re.escape(t.lower()), blob)})
    has_diluent = bool(re.search(r"diluent|solvent|extractant|medium", blob))
    return title, container, ln_hits, has_diluent


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    rows = []
    log = []
    seen = set()

    for label, params in QUERIES:
        status, data, url = fetch(params)
        n = 0
        if status == 200 and isinstance(data, dict):
            items = data.get("message", {}).get("items", [])
            n = len(items)
            for it in items:
                doi = it.get("DOI", "")
                if doi in seen:
                    continue
                seen.add(doi)
                title, container, ln_hits, has_diluent = classify(it)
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
                    doi=doi, title=title, year=year, journal=container,
                    n_ln_indicators=len(ln_hits),
                    ln_indicators=";".join(ln_hits),
                    mentions_diluent="YES" if has_diluent else "no",
                    has_full_lanthanide="TO_VERIFY" if len(ln_hits) >= 8 else "NO",
                    data_format="UNKNOWN",
                    license=lic,
                    note="Crossref 元数据；正文内容不可得 ⇒ 判定为待人工确认"))
        else:
            log.append((label, url, status, "失败/异常"))
        log.append((label, url, status, "%d 条" % n))
        print("%-22s HTTP %s  %d 条" % (label, status, n))
        time.sleep(0.7)

    fields = ["doi", "title", "year", "journal", "n_ln_indicators", "ln_indicators",
              "mentions_diluent", "has_full_lanthanide", "data_format", "license", "note"]
    with open(CSV_OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})

    cand = [r for r in rows if r["mentions_diluent"] == "YES"
            and r["has_full_lanthanide"] == "TO_VERIFY"]
    print("\n去重后 %d 条；其中提及稀释剂且 Ln 指示符 ≥8 的待查候选 %d 条"
          % (len(rows), len(cand)))

    with open(MD_OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("# 稀释剂效应文献的确定性检索（Crossref）\n\n")
        f.write("**目的**：判断是否存在含**镧系全系列**（≥10 个 Ln）+ **表格形式**的"
                "稀释剂效应数据，以补 PLAN D 遗留的「稀释剂对 Lu/La 选择性」缺口。\n\n")
        f.write("**检索入口**：Crossref REST API（无需付费墙或注册）\n\n")
        f.write("## 执行的查询\n\n")
        f.write("| 标签 | HTTP | 结果 | URL |\n|---|---|---|---|\n")
        for label, url, status, note in log:
            f.write("| %s | %s | %s | `%s` |\n" % (label, status, note, url))
        f.write("\n## 结果\n\n")
        f.write("- 去重后 **%d** 条\n" % len(rows))
        f.write("- 提及稀释剂/溶剂且 Ln 指示符 ≥8 的**待人工确认候选**：**%d** 条\n" % len(cand))
        f.write("\n### 候选（需人工确认是否有镧系全系列 + 表格形式）\n\n")
        if cand:
            f.write("| DOI | 标题 | 年 | 期刊 | Ln 指示符 |\n|---|---|---|---|---|\n")
            for r in cand:
                f.write("| `%s` | %s | %s | %s | %s |\n"
                        % (r["doi"], r["title"][:70], r["year"], r["journal"][:30],
                           r["ln_indicators"]))
        else:
            f.write("**（无）**\n")
        f.write("\n## 判据与局限\n\n")
        f.write("- **有镧系全系列**：标题/摘要中出现 ≥8 个 Ln 元素符号（**仅为启发式**）\n")
        f.write("- **表格形式 vs 图**：Crossref 不索引正文，**全部标 UNKNOWN，需人工确认**\n")
        f.write("- **误差棒语义**：需看正文，本表未判定\n")
        f.write("- ★ **零结果不能证明绝对不存在**——关键词检索有召回率上限\n")
        f.write("\n## 结论\n\n")
        if cand:
            f.write("**发现 %d 条待人工确认的候选**，见上表。\n" % len(cand))
            f.write("⇒ 需逐篇打开全文确认「镧系全系列 + 表格形式 + 有误差棒」，"
                    "才能判断该缺口是否可补。\n")
        else:
            f.write("**按上述查询未发现符合「镧系全系列 + 稀释剂」的候选。**\n")
            f.write("⇒ 稀释剂对 **Lu/La** 选择性的缺口，**现有文献无法补上**；"
                    "若此结论经更广检索仍成立，应写入判定表作为**明确的负面结论**："
                    "**条件 → 选择性 在稀释剂维度上只有 Eu/Am 证据，不能外推到 Lu/La。**\n")
        f.write("\n---\n")
        f.write("*检索时间：2026-12-03*\n")
        f.write("*脚本：`scripts/pd_diluent_lit_search.py`（可重跑）*\n")
        f.write("*CSV：`%s`*\n" % CSV_OUT)

    print("\n-> %s（%d 行）" % (CSV_OUT, len(rows)))
    print("-> %s" % MD_OUT)


if __name__ == "__main__":
    import urllib.parse
    main()
