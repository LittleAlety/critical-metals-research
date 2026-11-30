# -*- coding: utf-8 -*-
"""C213b — 对 OA 候选做真实获取尝试（证明"检索到"≠"拿到"）。

CALIBER_CARD
1. 目的: 把 C213 的 54 条检索命中中**标记 OA 的**真正下载下来, 用与 P04 相同的
         表格/逐金属扫描流程判定"能否抽出数据"。这是"已尝试但未获得"与"没试"的区别。
2. 输入: outputs/c213/TARGETED_DATA_ACQUISITION.csv
3. 输出: outputs/c213/ATTEMPT_LOG.csv, outputs/c213/fulltext/*.xml
4. 单位: 字节 / 字符。
5. 口径:
   - 只有 Europe PMC 有 PMCID 的才能抓 fullTextXML; 其余标 `NO_PMCID`（不是"没有数据"）。
   - 抓下来后跑逐金属扫描: 有逐金属表 -> `HAS_PER_METAL_TABLE`; 否则 `NO_PER_METAL_TABLE`。
   - **有表 ≠ 有 D**: 最终状态还要人工判读, 本脚本只到"有/无逐金属表"这一层。
6. 局限: 单篇 8–64 s, 限 12 篇以免超时。
7. 可复现: python scripts/c213_attempt_fetch.py
"""
import csv
import io
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs", "c213")
FT = os.path.join(OUT, "fulltext")
os.makedirs(FT, exist_ok=True)
UA = {"User-Agent": "critical-metals-research/0.2 (mailto:research@example.org)"}
EPMC_FT = "https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"
EPMC_SRCH = ("https://www.ebi.ac.uk/europepmc/webservices/rest/search?"
             "query=DOI:%22{doi}%22&format=json&resultType=core")
TIMEOUT = 90
MAX_FETCH = 12

ELEMENTS = ["La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy",
            "Ho", "Er", "Tm", "Yb", "Lu", "Y", "Sc"]
EL_CELL = re.compile(r"^\s*(?:" + "|".join(ELEMENTS) + r")\s*(?:\(?\s*(?:III|IV|3\+)?\)?)?\s*$")
NUM = re.compile(r"[-−–]?\d+(?:\.\d+)?")


def get(url, timeout=TIMEOUT, tries=2):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read(), None
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                return None, f"HTTP_{e.code}"
            last = f"HTTP_{e.code}"
        except Exception as e:
            last = f"{type(e).__name__}"
        time.sleep(3 + 3 * i)
    return None, last


def find_pmcid(doi):
    body, err = get(EPMC_SRCH.format(doi=urllib.parse.quote(doi)), timeout=40)
    if err or not body:
        return None, err or "EMPTY"
    try:
        import json
        js = json.loads(body.decode("utf-8", "replace"))
    except Exception as e:
        return None, f"JSON_{type(e).__name__}"
    res = js.get("resultList", {}).get("result", [])
    if not res:
        return None, "NOT_IN_EPMC"
    for r in res:
        if r.get("pmcid"):
            return r["pmcid"], None
    return None, "NO_PMCID"


def scan_per_metal(xml_bytes):
    """返回 (n_tables, n_tables_with_metal, sample_caption)。"""
    from lxml import etree
    try:
        tree = etree.fromstring(xml_bytes)
    except Exception:
        return 0, 0, "PARSE_FAIL"
    n_tab = 0
    n_metal = 0
    sample = ""
    for tw in tree.iter("table-wrap"):
        n_tab += 1
        cap = ""
        c = tw.find("caption")
        if c is not None:
            cap = re.sub(r"\s+", " ", "".join(c.itertext())).strip()[:120]
        rows_txt = []
        for tr in tw.iter("tr"):
            cells = [re.sub(r"\s+", " ", "".join(td.itertext())).strip()
                     for td in tr if td.tag in ("td", "th")]
            if cells:
                rows_txt.append(cells)
        hit = False
        for cells in rows_txt:
            if not cells:
                continue
            if EL_CELL.match(cells[0]) and any(NUM.search(x) for x in cells[1:]):
                hit = True
                break
        if not hit:
            # 横向表: 前两行含元素名
            for cells in rows_txt[:2]:
                for c2 in cells:
                    for part in re.split(r"[/,]| and ", c2):
                        if EL_CELL.match(part.strip()):
                            hit = True
                            break
                    if hit:
                        break
                if hit:
                    break
        if hit:
            n_metal += 1
            if not sample:
                sample = cap
    return n_tab, n_metal, sample


def main():
    rows = list(csv.DictReader(io.open(os.path.join(OUT, "TARGETED_DATA_ACQUISITION.csv"),
                                       encoding="utf-8-sig")))
    # 只挑 OA 且未拥有的
    cand = [r for r in rows if r["is_oa"] == "YES" and r["data_obtained"] != "ALREADY_HAVE"]
    sys.stdout.write(f"OA 候选: {len(cand)} 条, 本次尝试前 {MAX_FETCH} 条\n")

    log = []
    fetched = 0
    for r in cand:
        if fetched >= MAX_FETCH:
            break
        doi = r["doi"]
        pmcid, err = find_pmcid(doi)
        entry = {
            "gap_id": r["gap_id"], "doi": doi, "title": r["title"][:100],
            "year": r["year"], "pmcid": pmcid or "",
            "fetch_status": "", "bytes": 0,
            "n_tables": 0, "n_tables_with_per_metal": 0,
            "table_caption_sample": "",
            "verdict": "",
            "detail": "",
        }
        if err:
            entry["fetch_status"] = "NO_PMCID" if err in ("NO_PMCID", "NOT_IN_EPMC") else "SEARCH_FAIL"
            entry["detail"] = err
            entry["verdict"] = "UNRESOLVED"
            log.append(entry)
            sys.stdout.write(f"  {doi:38s} {entry['fetch_status']:12s} {err}\n")
            sys.stdout.flush()
            continue
        dst = os.path.join(FT, f"{pmcid}.xml")
        if os.path.exists(dst) and os.path.getsize(dst) > 500:
            body = open(dst, "rb").read()
            entry["fetch_status"] = "CACHED"
        else:
            t0 = time.time()
            body, ferr = get(EPMC_FT.format(pmcid=pmcid))
            if ferr or not body or len(body) < 500:
                entry["fetch_status"] = ferr or "TOO_SHORT"
                entry["verdict"] = "UNRESOLVED"
                entry["detail"] = ferr or "empty"
                log.append(entry)
                sys.stdout.write(f"  {doi:38s} FETCH_FAIL   {ferr}\n")
                sys.stdout.flush()
                continue
            with open(dst, "wb") as f:
                f.write(body)
            entry["fetch_status"] = "OK"
            entry["detail"] = f"{time.time()-t0:.1f}s"
            fetched += 1
            time.sleep(1.0)
        entry["bytes"] = len(body)
        n_tab, n_metal, sample = scan_per_metal(body)
        entry["n_tables"] = n_tab
        entry["n_tables_with_per_metal"] = n_metal
        entry["table_caption_sample"] = sample
        if n_metal > 0:
            entry["verdict"] = "HAS_PER_METAL_TABLE_NEEDS_REVIEW"
        elif n_tab > 0:
            entry["verdict"] = "TABLES_BUT_NO_PER_METAL"
        else:
            entry["verdict"] = "NO_TABLE_STRUCTURE"
        log.append(entry)
        sys.stdout.write(f"  {doi:38s} {entry['fetch_status']:12s} {len(body):>9,}B "
                         f"tables={n_tab:>2} per_metal={n_metal:>2}  {entry['verdict']}\n")
        sys.stdout.flush()

    # 未尝试的补齐
    attempted = {e["doi"] for e in log}
    for r in cand:
        if r["doi"] in attempted:
            continue
        log.append({
            "gap_id": r["gap_id"], "doi": r["doi"], "title": r["title"][:100],
            "year": r["year"], "pmcid": "", "fetch_status": "NOT_ATTEMPTED",
            "bytes": 0, "n_tables": 0, "n_tables_with_per_metal": 0,
            "table_caption_sample": "", "verdict": "NOT_ATTEMPTED",
            "detail": f"超出本次 {MAX_FETCH} 篇上限",
        })

    with io.open(os.path.join(OUT, "ATTEMPT_LOG.csv"), "w",
                 encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(log[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(log)

    from collections import Counter
    c = Counter(e["verdict"] for e in log)
    sys.stdout.write(f"\nATTEMPT_LOG.csv -> {len(log)} 条\n")
    sys.stdout.write(f"  判定: {dict(c)}\n")
    sys.stdout.write(f"  实际抓取成功: {fetched} 篇\n")


if __name__ == "__main__":
    main()
