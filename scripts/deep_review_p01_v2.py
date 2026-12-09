#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P01 深审抽取（分批 + 增量落盘 + 短超时）。

改进点：
- 每篇超时 20 s（原 45 s 导致 70 篇要跑很久）
- 每 5 篇落一次盘，中断可续跑
- 立即 flush 输出，后台跑也能看进度
"""
import csv
import os
import re
import sys
import time
import urllib.error
import urllib.request

ROOT = r"F:/偷偷做点东西/Critical-Metals-Research-v0.2"
P01 = os.path.join(ROOT, "outputs", "p01")
BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest"
OUT = os.path.join(P01, "DEEP_REVIEW_EXTRACT.csv")

EXTRACTANTS = ["D2EHPA", "PC88A", "P507", "P204", "Cyanex 272", "Cyanex 301",
               "Cyanex 923", "Cyanex 572", "TBP", "TOPO", "TODGA", "T2EHDGA",
               "TEHDGA", "DMDOHEMA", "DOODA", "malonamide", "diglycolamide",
               "Versatic", "naphthenic", "Aliquat 336", "HDEHP", "HEHEHP"]
METALS = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy",
          "Ho", "Er", "Tm", "Yb", "Lu"]


def fetch(pmcid, timeout=20):
    try:
        with urllib.request.urlopen(f"{BASE}/{pmcid}/fullTextXML",
                                    timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception:
        return -1, ""


def strip_tags(x):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x)).strip()


def extract(pmcid):
    code, xml = fetch(pmcid)
    if code != 200 or not xml:
        return {"fetch_code": code, "extract_ok": "NO", "fulltext_chars": 0,
                "abstract": "", "extractant_mentions": "", "metal_mentions": "",
                "d_value_sentences": "", "data_availability_sentence": "",
                "reports_d_values": "NO"}
    txt = strip_tags(xml)
    m = re.search(r"<abstract[^>]*>(.*?)</abstract>", xml, re.S | re.I)
    abstract = strip_tags(m.group(1))[:600] if m else ""
    ex = [w for w in EXTRACTANTS if re.search(re.escape(w), txt, re.I)]
    mt = [w for w in METALS if re.search(r"\b" + w + r"\b", txt)]
    ds = []
    for mm in re.finditer(r"[^.]{0,150}(distribution ratio|distribution coefficient|"
                          r"separation factor)[^.]{0,150}\.", txt, re.I):
        ds.append(mm.group(0).strip()[:280])
        if len(ds) >= 3:
            break
    da = ""
    mm = re.search(r"(data availability|data are available|CC[- ]BY)[^.]{0,180}\.",
                   txt, re.I)
    if mm:
        da = mm.group(0).strip()[:280]
    return {"fetch_code": 200, "extract_ok": "YES", "fulltext_chars": len(txt),
            "abstract": abstract,
            "extractant_mentions": ";".join(ex),
            "metal_mentions": ";".join(mt),
            "d_value_sentences": " || ".join(ds),
            "data_availability_sentence": da,
            "reports_d_values": "YES" if ds else "NO"}


def save(rows):
    if not rows:
        return
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()),
                           quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)


def main():
    src = os.path.join(P01, "P01_CORE_CANDIDATES.csv")
    rows = list(csv.DictReader(open(src, encoding="utf-8")))
    todo = [r for r in rows if r.get("inEPMC") == "Y" and r.get("pmcid")]

    done = {}
    if os.path.exists(OUT):
        for r in csv.DictReader(open(OUT, encoding="utf-8")):
            done[r.get("pmcid", "")] = r
        print(f"续跑：已完成 {len(done)}", flush=True)

    ok = fail = 0
    for i, r in enumerate(todo, 1):
        pm = r["pmcid"]
        if pm in done:
            continue
        e = extract(pm)
        if e["extract_ok"] == "YES":
            ok += 1
        else:
            fail += 1
        done[pm] = {**r, **e}
        if i % 5 == 0:
            save([done[k] for k in done])
            print(f"[{i:3}/{len(todo)}] ok={ok} fail={fail}", flush=True)
        time.sleep(0.2)

    save([done[k] for k in done])
    n_ok = sum(1 for v in done.values() if v.get("extract_ok") == "YES")
    n_d = sum(1 for v in done.values() if v.get("reports_d_values") == "YES")
    print(f"\n完成：{len(done)} 篇，取全文成功 {n_ok}，有 D 值句 {n_d}", flush=True)


if __name__ == "__main__":
    main()
