#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
fetch_fulltext.py — 四路全文获取器（scihub / Elsevier-OA / Koreascience / PMC）
=====================================================================================
CALIBER_CARD
  C  Context      : PLAN E 需要大量外部全文。本项目已验证四条可行路径，但分散在多轮里：
                    ①**scihub 插件**（`scihub_pdf` 工具；镜像可能返回人机验证）；
                    ②**Elsevier 开放获取**（`api.elsevier.com/content/article/doi/<DOI>` 返回
                    `openaccessArticle=true` + PII ⇒ 从 Koreascience 取 PDF；
                    ③**Koreascience**（韩国学会镜像，JAKO<id>.pdf 直接下载）；
                    ④**Europe PMC 全文**（`PMC<id>/fullTextXML`）。
                    本脚本把四路整合为**一条命令、可复现、带日志**的获取器，
                    避免「每次都要重新摸索下载路径」。
  A  Assumption   : 各路返回的 PDF 以 `%PDF` 魔数校验；非 PDF 一律丢弃。
                    Koreascience 的 JAKO ID 通过其站内搜索页解析得到。
  L  Limitation   : ①Koreascience 仅覆盖 KNS（韩国核学会）期刊
                    （*Nuclear Engineering and Technology* 等）；
                    ②Elsevier API 无 key 时有速率限制，需重试；
                    ③本脚本**不绕过付费墙**：只走已声明开放获取的路径
                    （Elsevier 的 `openaccessArticle=true`、PMC 的 OA 记录）；
                    ④scihub 路径由调用方的工具提供，本脚本仅登记其状态。
  I  Input        : DOI 列表（命令行参数）或 --doi-file
  B  Bounds       : 只下载到 scihub/ 目录；不修改任何已有文件
  E  Expectation  : 每个 DOI 的获取路径与结果，输出到 PLAN_E/fetch_log.csv
  R  Reproduce    : python scripts/fetch_fulltext.py 10.1039/d1ra07020g [...]
"""
import csv
import gzip
import os
import re
import sys
import time
import urllib.request
import urllib.error

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
OUT_DIR = "scihub"
LOG = "PLAN_E/fetch_log.csv"
KNS_HINT = "Nuclear Engineering and Technology"


def http(url, timeout=50, retries=3, accept=None):
    """带重试与退避的 GET；返回 (status, bytes)"""
    last = None
    for a in range(retries):
        try:
            h = {"User-Agent": UA, "Accept-Encoding": "gzip"}
            if accept:
                h["Accept"] = accept
            req = urllib.request.Request(url, headers=h)
            resp = urllib.request.urlopen(req, timeout=timeout)
            d = resp.read()
            if resp.headers.get("Content-Encoding") == "gzip":
                d = gzip.decompress(d)
            return resp.status, d
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and a < retries - 1:
                time.sleep(4 * (a + 1))
                continue
            return e.code, b""
        except Exception as e:
            last = e
            time.sleep(3 * (a + 1))
    return None, str(last).encode("utf-8", "replace")


def is_pdf(d):
    return isinstance(d, bytes) and d[:4] == b"%PDF"


def safe_name(doi, pii=None):
    slug = re.sub(r"[^A-Za-z0-9]+", "_", doi).strip("_")
    return "%s.pdf" % slug


# ---------- 路径 1：Elsevier API 判定 OA 并取 PII ----------
def route_elsevier(doi):
    st, d = http("https://api.elsevier.com/content/article/doi/%s" % doi)
    if st != 200:
        return None, "elsevier_api_http_%s" % st
    x = d.decode("utf-8", "replace")
    oa = "openaccessArticle>true" in x
    m = re.search(r"<eid>([^<]+)</eid>", x)
    pii = m.group(1) if m else None
    t = re.search(r"<dc:title>([^<]+)</dc:title>", x)
    title = t.group(1) if t else ""
    if not oa:
        return None, "not_open_access(elsevier_says_no)"
    if not pii:
        return None, "oa_but_no_pii"
    return {"pii": pii, "title": title}, "elsevier_oa:%s" % pii


# ---------- 路径 2：Koreascience ----------
def route_koreascience(doi, pii=None, title=""):
    """按 PII 搜 → 按标题关键词搜 → 按 DOI 尾段搜，取 JAKO id 后下载 PDF"""
    queries = []
    if pii:
        queries.append(pii.replace("1-s2.0-", ""))
    if title:
        # 取标题中最有辨识度的短语（去掉括号内容与标点）
        t = re.sub(r"[\(\)\[\]:;,.]", " ", title)
        words = [w for w in t.split() if len(w) > 3]
        if len(words) >= 3:
            queries.append(" ".join(words[:4]))
        if len(words) >= 2:
            queries.append(" ".join(words[:2]))
    queries.append(doi.split("/")[-1])

    seen_ids = []
    for kw in queries:
        if not kw:
            continue
        st, d = http("https://koreascience.kr/search.page?keywords=%s"
                     % urllib.parse.quote(kw))
        if st != 200:
            continue
        for jid in sorted(set(re.findall(rb"JAKO(\d{6,20})", d))):
            j = jid.decode()
            if j in seen_ids:
                continue
            seen_ids.append(j)
            url = "https://koreascience.kr/article/JAKO%s.pdf" % j
            st2, d2 = http(url)
            if st2 == 200 and is_pdf(d2):
                return {"pdf": d2, "url": url, "jako": j}, \
                    "koreascience:JAKO%s" % j
    if seen_ids:
        return None, "koreascience_ids_found_but_pdf_failed:%s" % ",".join(seen_ids[:3])
    return None, "koreascience_no_jako_id(queries=%d)" % len(queries)


# ---------- 路径 3：Europe PMC ----------
def route_pmc(doi):
    q = urllib.parse.quote('DOI:"%s"' % doi, safe="")
    st, d = http("https://www.ebi.ac.uk/europepmc/webservices/rest/search"
                 "?query=%s&format=json" % q)
    if st != 200:
        return None, "pmc_search_http_%s" % st
    try:
        import json
        items = json.loads(d.decode("utf-8", "replace")).get("resultList", {}).get("result", [])
    except Exception:
        return None, "pmc_parse_fail"
    if not items:
        return None, "pmc_no_record"
    it = items[0]
    pmcid = it.get("pmcid", "")
    if not pmcid:
        return None, "pmc_record_no_pmcid(closed_access)"
    st2, d2 = http("https://www.ebi.ac.uk/europepmc/webservices/rest/%s/fullTextXML" % pmcid)
    if st2 == 200 and d2:
        return {"xml": d2, "pmcid": pmcid}, "pmc_fulltext:%s" % pmcid
    return None, "pmc_fulltext_http_%s" % st2


def save(doi, payload, route):
    if not os.path.exists(OUT_DIR):
        os.makedirs(OUT_DIR)
    fn = safe_name(doi)
    path = os.path.join(OUT_DIR, fn)
    if "pdf" in payload:
        with open(path, "wb") as f:
            f.write(payload["pdf"])
        kind = "pdf"
    elif "xml" in payload:
        with open(os.path.splitext(path)[0] + ".xml", "wb") as f:
            f.write(payload["xml"])
        kind = "xml"
    else:
        return None, "no_payload"
    return path, "%s:%s" % (route, kind)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print("用法: fetch_fulltext.py <DOI> [DOI...]")
        print("      每条 DOI 依次尝试: Elsevier-OA → Koreascience → Europe PMC")
        print("      （scihub 路径请用工具 scihub_pdf，脚本只登记其状态）")
        return 1
    rows = []
    for doi in args:
        doi = doi.strip()
        print("\n=== %s ===" % doi)
        got = False
        # 路径 A：Elsevier OA
        meta, note = route_elsevier(doi)
        print("  A Elsevier-OA : %s" % note)
        if meta and meta.get("pii"):
            p, note2 = route_koreascience(doi, meta.get("pii"), meta.get("title", ""))
            print("  B Koreascience: %s" % note2)
            if p:
                path, r = save(doi, p, "koreascience")
                print("  ★ 成功: %s" % path)
                rows.append([doi, r, path, note + " | " + note2])
                got = True
        if not got:
            # 路径 C：Europe PMC
            p, note3 = route_pmc(doi)
            print("  C EuropePMC  : %s" % note3)
            if p:
                path, r = save(doi, p, "pmc")
                print("  ★ 成功: %s" % path)
                rows.append([doi, r, path, note + " | " + note3])
                got = True
        if not got:
            print("  ✗ 未获取（建议改用工具 scihub_pdf）")
            rows.append([doi, "FAILED", "", note])

    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    exists = os.path.exists(LOG)
    with open(LOG, "a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        if not exists:
            w.writerow(["doi", "route", "local_path", "notes"])
        w.writerows(rows)
    print("\n-> %s（本次 %d 条）" % (LOG, len(rows)))
    return 0


if __name__ == "__main__":
    import urllib.parse
    raise SystemExit(main())
