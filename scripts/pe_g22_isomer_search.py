#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g22_isomer_search.py — 检索「同一取代基集合、不同分配」的 DGA 配体对（H01 的外部证据扩展）
=====================================================================================
CALIBER_CARD
  C  Context      : H01（两端酰胺取代基分布均衡有利重稀土选择性）的
                    `new_data_required` 是「**matched N substitution arrangements**」。
                    **★ 本轮的首要目标不是再取一篇文献，而是先盘点「已取得的文献里
                    到底有多少个这种配体对」** —— 因为 Stamberga 2020 的 15 个配体中
                    **只有 3/9/10 一个真正的同集合三点序列**。
                    本脚本做两件事：
                    ①**结构化盘点**：把每个已取得文献的配体按「取代基集合」分组，
                      找出所有真正的 matched 组；
                    ②**检索**：用 Crossref 按「unsymmetrical diglycolamide / isomer
                      diglycolamide」等词检索候选文献（带 mailto、429/503 退避）。
  A  Assumption   : ①「matched」= 两臂的取代基集合（多重集）相同；
                    ②Stamberga 的 Table 1 的臂写法可直接用于分组。
  L  Limitation   : ①Crossref 检索是关键词级，不保证命中含配体对的文献；
                    ②本项目已有的 Kolesar 2024 表也含 16 个 DGA，可一并盘点。
  I  Input        : PLAN_E/g12_stamberga2020/stamberga2020_table1_15_DGA.csv
                    + PLAN_E/g09_kolesar2024/kolesar2024_table1_DGA_matrix.csv
  B  Bounds       : 只读；输出盘点 + 候选清单
  E  Expectation  : 所有已取得文献中 matched 组的完整清单
  R  Reproduce    : python scripts/pe_g22_isomer_search.py
"""
import csv
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict

OUT_DIR = "PLAN_E/g22_isomer_pairs"
MAIL = "research-bot@example.org"


def group_by_set(rows, arms_fn):
    """按两臂取代基的多重集分组"""
    g = defaultdict(list)
    for r in rows:
        key = tuple(sorted(arms_fn(r)))
        g[key].append(r)
    return g


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # ---------- ① Stamberga 2020 ----------
    S = list(csv.DictReader(open(
        "PLAN_E/g12_stamberga2020/stamberga2020_table1_15_DGA.csv",
        encoding="utf-8-sig")))
    g = group_by_set(S, lambda r: [r["N_N_substituent"],
                                   r["Nprime_Nprime_substituent"]])
    print("=" * 92)
    print("【①】Stamberga 2020：15 个配体按「取代基集合」分组")
    print("=" * 92)
    matched = []
    for k, v in sorted(g.items()):
        if len(v) > 1:
            matched.append((k, v))
            print("  ★ MATCHED 组（%d 个配体）: %s" % (len(v), k))
            for r in v:
                print("       配体%-3s [%s] | [%s]  SF_Sm/La=%-5s D_Nd=%-8s "
                      "D_Sm=%-8s D_La=%s"
                      % (r["no"], r["N_N_substituent"], r["Nprime_Nprime_substituent"],
                         r["SF_Sm_La"], r["D_Nd"], r["D_Sm"], r["D_La"]))
    print("\n  ⇒ 真正的 matched 组：%d 个" % len(matched))

    # ---------- ② Kolesar 2024 ----------
    kp = "PLAN_E/g09_kolesar2024/kolesar2024_table1_DGA_matrix.csv"
    if os.path.exists(kp):
        K = list(csv.DictReader(open(kp, encoding="utf-8-sig")))
        print("\n" + "=" * 92)
        print("【②】Kolesar 2024：16 个 DGA 按取代基分组")
        print("=" * 92)
        print("  列名: %s" % list(K[0].keys()))
        for r in K[:20]:
            print("   %s" % {k: v for k, v in r.items()})

    # ---------- ③ Crossref 检索 ----------
    print("\n" + "=" * 92)
    print("【③】Crossref 检索候选文献")
    print("=" * 92)
    QUERIES = [
        "unsymmetrical diglycolamide lanthanide separation isomer",
        "diglycolamide isomer structure property relationship lanthanide",
        "N,N'-disubstituted diglycolamide lanthanide extraction regiosomer",
        "diglycolamide ligand synthesis distribution substitution lanthanide",
    ]
    seen = {}
    for q in QUERIES:
        url = ("https://api.crossref.org/works?query.bibliographic=" +
               urllib.parse.quote(q) +
               "&rows=20&select=DOI,title,container-title,issued,author" +
               "&mailto=" + MAIL)
        for attempt in range(4):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "DSH-research/1.0 (mailto:%s)" % MAIL})
                with urllib.request.urlopen(req, timeout=45) as r:
                    data = json.load(r)
                break
            except urllib.error.HTTPError as e:
                if e.code in (429, 503) and attempt < 3:
                    time.sleep(2 ** (attempt + 1))
                    continue
                print("  [检索失败] %s → HTTP %s" % (q[:40], e))
                data = None
            except Exception as e:
                print("  [检索异常] %s → %s" % (q[:40], e))
                data = None
            if data is None:
                break
        if not data:
            continue
        items = data.get("message", {}).get("items", [])
        print("\n  查询「%s」→ %d 条" % (q[:52], len(items)))
        for it in items:
            doi = it.get("DOI", "")
            ttl = (it.get("title") or [""])[0]
            jrn = (it.get("container-title") or [""])[0]
            yr = (it.get("issued", {}).get("date-parts") or [[None]])[0][0]
            if doi in seen:
                continue
            seen[doi] = (ttl, jrn, yr, q)
            print("    %-38s %-28s %s" % (doi[:38], (jrn or "")[:28], yr))
            print("       %s" % ttl[:120])

    fp = os.path.join(OUT_DIR, "crossref_candidates.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["doi", "title", "journal", "year", "query"])
        for doi, (ttl, jrn, yr, q) in sorted(seen.items(),
                                              key=lambda kv: -(kv[1][2] or 0)):
            w.writerow([doi, ttl, jrn, yr, q])
    print("\n-> %s（%d 条候选）" % (fp, len(seen)))

    fp2 = os.path.join(OUT_DIR, "matched_groups_inventory.csv")
    with open(fp2, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["source", "set_key", "n_ligands", "ligand_nos",
                    "SF_Sm_La", "D_Nd", "note"])
        for k, v in matched:
            w.writerow(["Stamberga2020", " | ".join(k), len(v),
                        ",".join(r["no"] for r in v),
                        ",".join(r["SF_Sm_La"] for r in v),
                        ",".join(r["D_Nd"] for r in v),
                        "★ 真正的同集合多点序列"])
    print("-> %s" % fp2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
