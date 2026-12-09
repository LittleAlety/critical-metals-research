# -*- coding: utf-8 -*-
"""P04-12 抓取全部 51 篇可取全文的 CORE 文献 (不止 22 篇)。

CALIBER_CARD
1. 目的: 满足 P04 PROMPT「逐篇精读 51 篇可取全文的 CORE 文献」的字面要求 ——
         22 篇只是 P01 标了 reports_d_values=YES 的, 另外 33 篇也要实际打开确认。
2. 输入: outputs/p01/DEEP_REVIEW_EXTRACT.csv (55 行, 其中 51 行有 PMCID)
3. 输出: outputs/p04/fulltext/<PMCID>.xml, outputs/p04/FULLTEXT_FETCH_ALL.csv
4. 单位: 字符/字节。
5. 口径: 已缓存且 >500 B 则跳过; 4xx 不重试; 超时重试 3 次。**不绕付费墙**。
6. 局限: Europe PMC 单篇 8–64 s, 29 篇约 10–15 分钟。
7. 可复现: python scripts/p04_fetch_all_core.py
"""
import csv
import io
import os
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P04 = os.path.join(ROOT, "outputs", "p04")
FT = os.path.join(P04, "fulltext")
P01 = os.path.join(ROOT, "outputs", "p01")
os.makedirs(FT, exist_ok=True)
UA = {"User-Agent": "critical-metals-research/0.2 (mailto:research@example.org)"}
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"
TIMEOUT = 90


def fetch(pmcid, dst, tries=3):
    last = ""
    for i in range(tries):
        t0 = time.time()
        try:
            req = urllib.request.Request(EPMC.format(pmcid=pmcid), headers=UA)
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                body = r.read()
            dt = time.time() - t0
            if len(body) < 500:
                last = f"TOO_SHORT({len(body)}B)"
                time.sleep(3)
                continue
            with open(dst, "wb") as f:
                f.write(body)
            return True, len(body), "OK", f"{dt:.1f}s"
        except urllib.error.HTTPError as e:
            last = f"HTTP_{e.code}"
            if e.code in (403, 404):
                return False, 0, last, "no retry on 4xx"
            time.sleep(4 + 4 * i)
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
            time.sleep(4 + 4 * i)
    return False, 0, "FAILED", last[:120]


def main():
    with io.open(os.path.join(P01, "DEEP_REVIEW_EXTRACT.csv"), encoding="utf-8-sig") as f:
        deep = list(csv.DictReader(f))
    deep = [r for r in deep if (r.get("pmcid") or "").strip()]
    sys.stdout.write(f"CORE 文献中有 PMCID 的: {len(deep)} 篇\n")

    rows = []
    n_new = n_cached = n_fail = 0
    for i, r in enumerate(deep, 1):
        pmcid = r["pmcid"].strip()
        doi = (r.get("doi") or "").strip()
        dst = os.path.join(FT, f"{pmcid}.xml")
        if os.path.exists(dst) and os.path.getsize(dst) > 500:
            n_cached += 1
            rows.append({"pmcid": pmcid, "doi": doi,
                         "reports_d_values": r.get("reports_d_values", ""),
                         "relevance_grade": r.get("relevance_grade", ""),
                         "bytes": os.path.getsize(dst), "status": "CACHED", "detail": ""})
            continue
        ok, n, status, detail = fetch(pmcid, dst)
        if ok:
            n_new += 1
        else:
            n_fail += 1
        rows.append({"pmcid": pmcid, "doi": doi,
                     "reports_d_values": r.get("reports_d_values", ""),
                     "relevance_grade": r.get("relevance_grade", ""),
                     "bytes": n if ok else 0, "status": status, "detail": detail})
        sys.stdout.write(f"  {i:>2}/{len(deep)} {status:9s} {pmcid}  {n:>8,} B  {detail}\n")
        sys.stdout.flush()
        time.sleep(0.8)

    with io.open(os.path.join(P04, "FULLTEXT_FETCH_ALL.csv"), "w",
                 encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)

    from collections import Counter
    c = Counter(r["status"] for r in rows)
    tot = sum(r["bytes"] for r in rows)
    sys.stdout.write(f"\n新增 {n_new}, 缓存 {n_cached}, 失败 {n_fail}\n")
    sys.stdout.write(f"FULLTEXT_FETCH_ALL.csv -> {len(rows)} 篇, {dict(c)}, 共 {tot:,} B\n")


if __name__ == "__main__":
    main()
