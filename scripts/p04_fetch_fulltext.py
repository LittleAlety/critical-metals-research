# -*- coding: utf-8 -*-
"""P04-8 文献全文抓取器 (带磁盘缓存, 可断点续跑)。

CALIBER_CARD
1. 目的: 把 P01 已确认 OA 的 CORE 文献全文抓到本地缓存, 供逐篇抽取, 避免重复慢请求。
2. 输入: outputs/p01/DEEP_REVIEW_EXTRACT.csv (reports_d_values=="YES" 的 22 篇)
3. 输出: outputs/p04/fulltext/<PMCID>.xml 或 .txt, outputs/p04/FULLTEXT_FETCH.csv
4. 单位: 字符数。
5. 口径: 只抓 Europe PMC 官方 API; 已缓存且非空则跳过。403/超时/空内容如实记录, 不重试超过 3 次。
6. 局限: Europe PMC fullTextXML 实测单篇最长 56 s; 批量需时较长, 故缓存 + 续跑。
7. 可复现: python scripts/p04_fetch_fulltext.py [--limit N]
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
    """下载并直接写盘。返回 (ok, nbytes, status, detail)。"""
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
    limit = None
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])

    with io.open(os.path.join(P01, "DEEP_REVIEW_EXTRACT.csv"), encoding="utf-8-sig") as f:
        deep = [r for r in csv.DictReader(f) if r.get("reports_d_values") == "YES"]
    deep.sort(key=lambda r: r["doi"])

    rows = []
    for i, r in enumerate(deep, 1):
        pmcid = (r.get("pmcid") or "").strip()
        doi = (r.get("doi") or "").strip()
        dst = os.path.join(FT, f"{pmcid or 'NO_PMCID_' + str(i)}.xml")
        if pmcid and os.path.exists(dst) and os.path.getsize(dst) > 500:
            rows.append({"ref_no": f"R{i:02d}", "doi": doi, "pmcid": pmcid,
                         "bytes": os.path.getsize(dst), "status": "CACHED",
                         "detail": "already on disk", "file": os.path.basename(dst)})
            sys.stdout.write(f"  R{i:02d} CACHED   {pmcid}  {os.path.getsize(dst):>8,} B\n")
            continue
        if not pmcid:
            rows.append({"ref_no": f"R{i:02d}", "doi": doi, "pmcid": "",
                         "bytes": 0, "status": "NO_PMCID", "detail": "P01 未记录 PMCID",
                         "file": ""})
            sys.stdout.write(f"  R{i:02d} NO_PMCID {doi}\n")
            continue
        ok, n, status, detail = fetch(pmcid, dst)
        rows.append({"ref_no": f"R{i:02d}", "doi": doi, "pmcid": pmcid,
                     "bytes": n if ok else 0, "status": status,
                     "detail": detail, "file": os.path.basename(dst) if ok else ""})
        sys.stdout.write(f"  R{i:02d} {status:9s} {pmcid}  {n:>8,} B  {detail}\n")
        sys.stdout.flush()
        if limit and i >= limit:
            sys.stdout.write(f"  (--limit {limit} 已达, 停止)\n")
            break
        time.sleep(1.0)

    with io.open(os.path.join(P04, "FULLTEXT_FETCH.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)

    from collections import Counter
    c = Counter(r["status"] for r in rows)
    tot = sum(r["bytes"] for r in rows)
    sys.stdout.write(f"\nFULLTEXT_FETCH.csv -> {len(rows)} 篇, {dict(c)}, 共 {tot:,} B\n")


if __name__ == "__main__":
    main()
