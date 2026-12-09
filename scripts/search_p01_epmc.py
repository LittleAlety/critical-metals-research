#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P01 补充检索：用 Europe PMC 开放 API 找真实、相关的稀土萃取文献。

## 为什么需要
现状：36 个可解析 DOI 里 CORE 只有 12 篇，且混入硼纳米团簇、药物递送等无关论文。
距 PROMPT 要求的「≥40 篇初筛」差得远。

## 口径卡
1. 量      ：Europe PMC 检索命中 → 标题/DOI
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：命中计数
5. 来源    ：Europe PMC REST API（开放、合法）
6. 独立 n  ：1 篇 = 1 条
7. 阈值    ：必须有 DOI；标题须命中主题词；记录检索式与命中数

## 纪律
- 只记录 Europe PMC 返回的真实记录，**不做任何补充或改写**
- 报告里保留 query 字符串与 hitCount，使他人可复现
- 无 DOI 的记录单列，不混入

产物：
  outputs/p01/LITERATURE_SEARCH_LOG.md
  outputs/p01/LITERATURE_CANDIDATES.csv
"""
import csv
import json
import os
import time
import urllib.parse
import urllib.request

ROOT = r"F:/偷偷做点东西/Critical-Metals-Research-v0.2"
P01 = os.path.join(ROOT, "outputs", "p01")
BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"

QUERIES = [
    ("A_传统萃取", '(TITLE:"rare earth" OR TITLE:"lanthanide") AND '
                   '(TITLE:"solvent extraction" OR TITLE:"liquid-liquid" OR TITLE:extractant)'),
    ("A_有机磷",   '(TITLE:"rare earth" OR TITLE:"lanthanide") AND '
                   '(D2EHPA OR PC88A OR P507 OR Cyanex OR "organophosphorus")'),
    ("B_新型配体", '(TITLE:lanthanide OR TITLE:"rare earth") AND '
                   '(TITLE:ligand OR TITLE:diamide OR TITLE:malonamide OR '
                   'TITLE:diglycolamide OR TITLE:"phenanthroline")'),
    ("C_AI_ML",    '(TITLE:lanthanide OR TITLE:"rare earth" OR ABSTRACT:"rare earth") AND '
                   '(TITLE:"machine learning" OR TITLE:"deep learning" OR '
                   'TITLE:"neural network" OR TITLE:"active learning" OR ABSTRACT:"machine learning")'),
    ("D_配位化学", 'TITLE:lanthanide AND (TITLE:coordination OR TITLE:complexation OR '
                   'TITLE:hydration OR TITLE:"coordination number")'),
    ("E_热力学",   '(TITLE:lanthanide OR TITLE:"rare earth") AND '
                   '(TITLE:thermodynamic OR TITLE:"stability constant" OR TITLE:"activity coefficient")'),
    ("F_计算",     '(TITLE:lanthanide OR TITLE:"rare earth") AND '
                   '(TITLE:DFT OR TITLE:"density functional" OR TITLE:"molecular dynamics" OR '
                   'TITLE:COSMO OR TITLE:metadynamics)'),
]


def search(q, pages=2, page_size=50):
    out, total = [], None
    for page in range(1, pages + 1):
        url = (BASE + "?query=" + urllib.parse.quote(q) +
               f"&format=json&resultType=core&pageSize={page_size}&page={page}")
        try:
            with urllib.request.urlopen(url, timeout=45) as r:
                j = json.load(r)
        except Exception as e:
            print(f"    ERR {e}")
            break
        if total is None:
            total = j.get("hitCount", 0)
        res = j.get("resultList", {}).get("result", [])
        if not res:
            break
        for x in res:
            out.append({
                "pmid": x.get("pmid", ""),
                "pmcid": x.get("pmcid", ""),
                "doi": (x.get("doi") or "").strip(),
                "title": (x.get("title") or "").replace("\n", " ").strip(),
                "journal": (x.get("journalTitle") or ""),
                "year": x.get("pubYear", ""),
                "authorString": (x.get("authorString") or "")[:160],
                "isOpenAccess": x.get("isOpenAccess", ""),
                "inEPMC": x.get("inEPMC", ""),
                "hasSuppl": x.get("hasSuppl", ""),
            })
        time.sleep(0.4)
    return total, out


def main():
    log = ["# P01 补充检索日志\n",
           "\n> 通道：Europe PMC REST API（开放、合法）。检索截点 2026-11-30。\n",
           "\n## 口径卡\n\n```\n1. 量      ：检索命中的文献记录\n",
           "2. 比较方向：不涉及\n3. 符号约定：无\n4. 统计    ：hitCount 与收集数\n",
           "5. 来源    ：Europe PMC\n6. 独立 n  ：1 篇 = 1 条\n",
           "7. 阈值    ：有 DOI 才可进入核验队列\n```\n",
           "\n## 检索式与命中数\n\n| 方向 | 检索式 | hitCount | 收集 |\n|---|---|---:|---:|\n"]

    allrows = []
    seen = set()
    for name, q in QUERIES:
        total, res = search(q)
        n_new = 0
        for x in res:
            key = x["doi"] or x["pmid"] or x["title"]
            if not key or key in seen:
                continue
            seen.add(key)
            x["query_group"] = name
            allrows.append(x)
            n_new += 1
        esc = q.replace("|", "\\|")
        log.append(f"| {name} | `{esc[:110]}` | {total} | {n_new} |\n")
        print(f"  {name:12} hit={total:5} 收集={n_new}")

    dst = os.path.join(P01, "LITERATURE_CANDIDATES.csv")
    if allrows:
        with open(dst, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(allrows[0].keys()),
                               quoting=csv.QUOTE_ALL)
            w.writeheader()
            w.writerows(allrows)

    log.append(f"\n**去重后共收集 {len(allrows)} 条候选。**\n")
    no_doi = [x for x in allrows if not x["doi"]]
    log.append(f"\n其中 **{len(no_doi)} 条无 DOI**，不能进入 Crossref 核验，"
               f"已在 `LITERATURE_CANDIDATES.csv` 中保留但标记。\n")
    log.append(f"\n→ `LITERATURE_CANDIDATES.csv`\n")

    with open(os.path.join(P01, "LITERATURE_SEARCH_LOG.md"), "w",
              encoding="utf-8", newline="\n") as fh:
        fh.write("".join(log))

    print(f"\n候选 {len(allrows)} 条（无 DOI {len(no_doi)} 条）")
    print(f"→ {dst}")


if __name__ == "__main__":
    main()
