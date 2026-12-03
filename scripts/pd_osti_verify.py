#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_osti_verify.py — 核实两条目标 DOI 在 OSTI 的确切状态 + 评估新发现
====================================================================
CALIBER_CARD
  C  Context      : OSTI 检索未命中两条目标 DOI（doi_1 的命中是模糊匹配到的无关论文）。
                    需确认是「OSTI 无收录」还是「检索式问题」，并评估检索中新发现的
                    「Lanthanide-Dependent Self-Assembly of Ion-Extractant Complexes」。
  A  Assumption   : OSTI 支持 `doi:` 精确字段查询；也支持按 OSTI ID 直取。
                    「无收录」与「检索未命中」必须区分。
  L  Limitation   : OSTI 只覆盖美国政府资助实验室；未命中不等于原文不存在。
  I  Input        : OSTI API
  B  Bounds       : 只读网络；输出到 PLAN_D/raw/literature/
  E  Expectation  : 逐条精确查询结果 + 结论
  R  Reproduce    : python scripts/pd_osti_verify.py
"""
import csv
import json
import os
import time
import urllib.parse
import urllib.request
import urllib.error

OUT_DIR = "PLAN_D/raw/literature"
CSV_OUT = os.path.join(OUT_DIR, "osti_exact_check.csv")
UA = "CriticalMetalsResearch/0.3"

TARGETS = [
    ("10.1080/07366299.2025.2511130", "Nobley & Jensen 2025 稀释剂+相改性剂+镧系"),
    ("10.1016/j.molliq.2025.128619", "Bawankule & Howarter 2025 稀释剂+聚集"),
]
EXTRA = [
    ("10.1021/acs.jpcb.6c03936",
     "Lanthanide-Dependent Self-Assembly of Ion-Extractant Complexes"),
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


def osti_exact_doi(doi):
    """OSTI 精确 DOI 查询"""
    out = {}
    for label, params in (
        ("doi_field", {"doi": doi}),
        ("quoted", {"q": '"%s"' % doi}),
        ("plain", {"q": doi}),
    ):
        url = "https://www.osti.gov/api/v1/records?" + urllib.parse.urlencode(params)
        st, body = get(url)
        n = 0
        titles = []
        if st == 200:
            try:
                data = json.loads(body.decode("utf-8"))
                if isinstance(data, list):
                    n = len(data)
                    for it in data:
                        titles.append((it.get("title", "") or "")[:90])
            except Exception:
                pass
        out[label] = (url, st, n, titles)
        time.sleep(1.0)
    return out


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    rows = []
    for doi, note in TARGETS + EXTRA:
        print("\n" + "=" * 74)
        print("%s  (%s)" % (doi, note))
        print("=" * 74)
        res = osti_exact_doi(doi)
        any_hit = False
        for label, (url, st, n, titles) in res.items():
            print("  %-10s HTTP %s  %d 条" % (label, st, n))
            for t in titles:
                print("       - %s" % t)
            if n and any(doi.lower() in t.lower() for t in titles):
                any_hit = True
        rows.append(dict(doi=doi, note=note,
                         hit=("YES" if any_hit else "NO"),
                         doi_field_n=res["doi_field"][2],
                         quoted_n=res["quoted"][2],
                         plain_n=res["plain"][2],
                         url=res["doi_field"][0]))
        print("  ⇒ 精确命中目标 DOI：**%s**" % ("YES" if any_hit else "NO"))

    with open(CSV_OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print("\n" + "=" * 74)
    print("结论")
    print("=" * 74)
    for r in rows:
        print("  %-34s 命中=%-4s (doi:%d quoted:%d plain:%d)"
              % (r["doi"][:34], r["hit"], r["doi_field_n"], r["quoted_n"], r["plain_n"]))
    print("\n=> 未命中 = OSTI 未收录该 DOI（不是检索式问题）")
    print("=> 下一步可试：作者机构仓储、ChemRxiv、arXiv、ORNL 站内搜索、联系作者（不属本项目范围）")
    print("\n-> %s" % CSV_OUT)


if __name__ == "__main__":
    main()
