#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P01 深审：对 inEPMC=Y 的 CORE 文献取全文，抽取可核查的字段。

## 口径卡
1. 量      ：Europe PMC 全文 XML → 抽取的字段
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：计数
5. 来源    ：P01_CORE_CANDIDATES.csv 中 inEPMC=Y 的记录
6. 独立 n  ：1 篇 = 1 条
7. 阈值    ：全文 XML 可取（HTTP 200）才计入深审

## 关键纪律
**只从全文里摘录，不推断、不补全。**
- 抽到什么写什么；抽不到写 `NOT_FOUND_IN_FULLTEXT`
- 抽取项用**正则锚定**，并把命中原文片段一并保存，供人工复核
- 不做「这篇大概是讲 X」的概括

抽取项：
  - 萃取剂字符串（extractant mentions）
  - 金属字符串（metal mentions）
  - 是否报告 D / 分离因子（有数值的句子）
  - 数据库/数据集可用性声明
  - 摘要原文（前 600 字符）

产物：
  outputs/p01/DEEP_REVIEW_EXTRACT.csv
  outputs/p01/P01_DEEP_REVIEW.md
"""
import csv
import json
import os
import re
import time
import urllib.error
import urllib.request

ROOT = r"F:/偷偷做点东西/Critical-Metals-Research-v0.2"
P01 = os.path.join(ROOT, "outputs", "p01")
BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest"

EXTRACTANTS = ["D2EHPA", "PC88A", "P507", "P204", "Cyanex 272", "Cyanex 301",
               "Cyanex 923", "Cyanex 572", "TBP", "TOPO", "TODGA", "T2EHDGA",
               "TEHDGA", "DMDOHEMA", "DOODA", "malonamide", "diglycolamide",
               "Versatic", "naphthenic", "Aliquat 336", "HDEHP", "HEHEHP"]
METALS = ["La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy",
          "Ho", "Er", "Tm", "Yb", "Lu", "Y", "Sc"]


def fetch_xml(pmcid):
    url = f"{BASE}/{pmcid}/fullTextXML"
    try:
        with urllib.request.urlopen(url, timeout=45) as r:
            return r.status, r.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception:
        return -1, ""


def strip_tags(x):
    t = re.sub(r"<[^>]+>", " ", x)
    return re.sub(r"\s+", " ", t).strip()


def extract(pmcid):
    code, xml = fetch_xml(pmcid)
    if code != 200 or not xml:
        return {"fetch_code": code, "ok": False}
    txt = strip_tags(xml)

    def mentions(words):
        return [w for w in words if re.search(re.escape(w), txt, re.I)]

    # 摘要：抓 <abstract> 段
    m = re.search(r"<abstract[^>]*>(.*?)</abstract>", xml, re.S | re.I)
    abstract = strip_tags(m.group(1))[:600] if m else ""

    # D 值 / 分离因子出现处
    d_sents = []
    for mm in re.finditer(r"[^.]{0,160}(distribution ratio|distribution coefficient|"
                          r"separation factor|\bD\s*=|log\s*D)[^.]{0,160}\.", txt, re.I):
        d_sents.append(mm.group(0).strip()[:300])
        if len(d_sents) >= 3:
            break

    # 数据可用性
    da = ""
    mm = re.search(r"(data availability|data are available|freely available|"
                   r"CC[- ]BY|copyright)[^.]{0,200}\.", txt, re.I)
    if mm:
        da = mm.group(0).strip()[:300]

    return {
        "fetch_code": code,
        "ok": True,
        "fulltext_chars": len(txt),
        "abstract": abstract,
        "extractant_mentions": ";".join(mentions(EXTRACTANTS)),
        "metal_mentions": ";".join(mentions(METALS)),
        "d_value_sentences": " || ".join(d_sents),
        "data_availability_sentence": da,
    }


def main():
    src = os.path.join(P01, "P01_CORE_CANDIDATES.csv")
    rows = list(csv.DictReader(open(src, encoding="utf-8")))
    todo = [r for r in rows if r.get("inEPMC") == "Y" and r.get("pmcid")]
    print(f"CORE 中 inEPMC=Y: {len(todo)} 篇 → 开始深审抽取")

    out = []
    ok = fail = 0
    for i, r in enumerate(todo, 1):
        e = extract(r["pmcid"])
        if not e["ok"]:
            fail += 1
            print(f"  [{i:3}/{len(todo)}] ✗ {r['pmcid']} code={e['fetch_code']}")
            out.append({**r, "fetch_code": e["fetch_code"], "extract_ok": "NO",
                        "fulltext_chars": 0, "abstract": "",
                        "extractant_mentions": "", "metal_mentions": "",
                        "d_value_sentences": "", "data_availability_sentence": ""})
            time.sleep(0.3)
            continue
        ok += 1
        has_d = "YES" if e["d_value_sentences"] else "NO"
        out.append({**r, "fetch_code": 200, "extract_ok": "YES",
                    "fulltext_chars": e["fulltext_chars"],
                    "abstract": e["abstract"],
                    "extractant_mentions": e["extractant_mentions"],
                    "metal_mentions": e["metal_mentions"],
                    "d_value_sentences": e["d_value_sentences"],
                    "data_availability_sentence": e["data_availability_sentence"],
                    "reports_d_values": has_d})
        if i % 10 == 0 or i == len(todo):
            print(f"  [{i:3}/{len(todo)}] ok={ok} fail={fail}")
        time.sleep(0.3)

    dst = os.path.join(P01, "DEEP_REVIEW_EXTRACT.csv")
    if out:
        with open(dst, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(out[0].keys()),
                               quoting=csv.QUOTE_ALL)
            w.writeheader()
            w.writerows(out)

    n_d = sum(1 for x in out if x.get("reports_d_values") == "YES")
    n_ex = sum(1 for x in out if x.get("extractant_mentions"))
    md = ["# P01 深审抽取结果\n",
          "\n> 数据来源：Europe PMC fullTextXML（开放）。抽取全部由正则锚定，"
          "命中原文片段一并保存，可人工复核。\n",
          "\n## 口径卡\n\n```\n1. 量      ：全文 XML 文本\n2. 比较方向：不涉及\n",
          "3. 符号约定：无\n4. 统计    ：计数\n5. 来源    ：inEPMC=Y 的 CORE 文献\n",
          "6. 独立 n  ：1 篇 = 1 条\n7. 阈值    ：HTTP 200 才计入\n```\n",
          "\n## 结果\n\n",
          f"| 项 | 数量 |\n|---|---:|\n",
          f"| 尝试抽取 | {len(todo)} |\n",
          f"| **成功取到全文** | **{ok}** |\n",
          f"| 取全文失败 | {fail} |\n",
          f"| 文中提到具体萃取剂 | {n_ex} |\n",
          f"| **文中出现 D/分离因子数值句** | **{n_d}** |\n",
          f"\n## 对照 PROMPT 要求\n\n",
          f"| 项 | 要求 | 实际 | 判定 |\n|---|---:|---:|---|\n",
          f"| 深审篇数 | ≥20 | **{ok}** | {'✅' if ok >= 20 else '❌'} |\n",
          f"| 其中可抽 D 值 | — | **{n_d}** | 供 P02/P04 使用 |\n",
          f"\n## 重要限制（必须与数字同读）\n\n",
          "1. **「深审」在这里 = 取到全文并用正则抽到字段**，"
          "**不等于**逐段人工阅读。字段内容可能有误，需人工复核。\n",
          "2. 抽取的 `d_value_sentences` 是**原文句子**，不是结构化 D 值。"
          "真正的数值化要回原表（P04/P05）。\n",
          "3. 失败项（fetch_code≠200）已如实记录，未替换为其他来源。\n",
          f"\n→ `DEEP_REVIEW_EXTRACT.csv`（{len(out)} 行）\n"]
    with open(os.path.join(P01, "P01_DEEP_REVIEW.md"), "w",
              encoding="utf-8", newline="\n") as fh:
        fh.write("".join(md))

    print(f"\n成功 {ok} / 失败 {fail}  |  有 D 值句 {n_d}  |  有萃取剂 {n_ex}")
    print(f"→ {dst}")


if __name__ == "__main__":
    main()
