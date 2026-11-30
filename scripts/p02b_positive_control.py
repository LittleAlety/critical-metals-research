#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P02-补：从 P01 的 206 篇 CORE 中筛出报告 α≥10 的有机磷体系，作为阳性对照。

## 背景
P02 判 frozen=false 的两条原因之一是「无阳性对照」——R06 全为酰胺类，
12 个金属对的 ΔlogD 中位普遍 |Δ|<0.3，没有 α≥10 的易分体系。

## 口径卡
1. 量      ：P01_CORE_CANDIDATES.csv 的标题/摘要 + 全文（若 inEPMC=Y）
2. 比较方向：不涉及
3. 符号约定：α = D_A/D_B（原文定义优先，抽取时保留原文上下文）
4. 统计    ：计数
5. 来源    ：Europe PMC 全文（开放）+ P01 候选池
6. 独立 n  ：1 篇 = 1 条
7. 阈值    ：α ≥ 10 才算「易分」阳性对照候选

## 纪律
- **只抽取原文明确写出 α/SF 数值的句子**，不推算
- 保留原文句子与出处（pmcid + 章节）
- 抽不到就写 NOT_FOUND，不猜

产物：outputs/p02/POSITIVE_CONTROL_SEARCH.csv / .md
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
P02 = os.path.join(ROOT, "outputs", "p02")
BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest"

# 有机磷相关萃取剂（阳性对照优先找这类，因为已知 α 很大）
ORGANOPHOSPHORUS = ["D2EHPA", "P204", "PC88A", "P507", "HEH(EHP)", "EHEHPA",
                    "Cyanex 272", "Cyanex 301", "Cyanex 572", "HDEHP",
                    "bis(2-ethylhexyl)phosphoric", "di(2-ethylhexyl)phosphoric",
                    "2-ethylhexyl phosphonic", "organophosphorus",
                    "organophosphoric", "phosphonic acid", "phosphoric acid"]


def fetch_xml(pmcid, timeout=12):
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


# 抓 SF/α 的句子，并把数字提出来
SF_PAT = re.compile(
    r"[^.]{0,180}(?:"
    r"separation factor|separation factors|\bSF\b|"
    r"α\s*=|alpha\s*=|β\s*=|selectivity"
    r")[^.]{0,180}\.", re.I)
NUM_PAT = re.compile(r"(?:SF|α|alpha|separation factor)[^0-9]{0,40}(\d+(?:\.\d+)?)", re.I)


def find_high_sf(text):
    """返回 [(number, sentence)]，只保留 ≥10 的"""
    hits = []
    for m in SF_PAT.finditer(text):
        s = m.group(0).strip()
        nums = [float(x) for x in NUM_PAT.findall(s)]
        for n in nums:
            if n >= 10:
                hits.append((n, s[:260]))
                break
    return hits


def main():
    os.makedirs(P02, exist_ok=True)
    cand = os.path.join(P01, "P01_CORE_CANDIDATES.csv")
    rows = list(csv.DictReader(open(cand, encoding="utf-8")))
    todo = [r for r in rows if r.get("inEPMC") == "Y" and r.get("pmcid")]
    print(f"CORE 中 inEPMC=Y: {len(todo)} 篇 → 搜索 α≥10", flush=True)

    dst = os.path.join(P02, "POSITIVE_CONTROL_SEARCH.csv")
    done = {}
    if os.path.exists(dst):
        for x in csv.DictReader(open(dst, encoding="utf-8")):
            done[x["pmcid"]] = x
        print(f"续跑：已完成 {len(done)}", flush=True)

    out = list(done.values())
    n_op = sum(1 for x in done.values() if x.get("is_organophosphorus") == "YES")
    for i, r in enumerate(todo, 1):
        if r["pmcid"] in done:
            continue
        code, xml = fetch_xml(r["pmcid"])
        if code != 200 or not xml:
            out.append({**r, "fetch_code": code, "is_organophosphorus": "NO",
                        "has_sf_ge_10": "NO", "max_sf": "", "sf_sentences": ""})
            time.sleep(0.3)
            continue
        txt = strip_tags(xml)
        op = any(re.search(re.escape(w), txt, re.I) for w in ORGANOPHOSPHORUS)
        if op:
            n_op += 1
        hits = find_high_sf(txt)
        maxsf = max((h[0] for h in hits), default=None)
        out.append({
            **r,
            "fetch_code": 200,
            "is_organophosphorus": "YES" if op else "NO",
            "has_sf_ge_10": "YES" if hits else "NO",
            "max_sf": maxsf if maxsf is not None else "",
            "sf_sentences": " || ".join(s for _, s in hits[:3]),
        })
        if i % 3 == 0:
            with open(dst, "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(out[0].keys()), quoting=csv.QUOTE_ALL)
                w.writeheader()
                w.writerows(out)
            print(f"  [{i}/{len(todo)}] 有机磷 {n_op}  有 α>=10 "
                  f"{sum(1 for x in out if x['has_sf_ge_10']=='YES')}", flush=True)
        time.sleep(0.3)

    with open(dst, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(out)

    n_sf = sum(1 for x in out if x["has_sf_ge_10"] == "YES")
    both = sum(1 for x in out if x["has_sf_ge_10"] == "YES"
               and x["is_organophosphorus"] == "YES")
    print(f"\n结果：{len(out)} 篇取全文，{n_op} 篇有机磷，"
          f"{n_sf} 篇有 α≥10 句，{both} 篇两者都是")

    # 报告
    L = ["# P02 补：阳性对照搜索（α≥10 的易分体系）\n",
         "\n> 目的：解决 P02 判 `frozen=false` 的第二条原因（无阳性对照）。\n",
         "\n## 口径卡\n\n```\n1. 量      ：CORE 文献全文（Europe PMC 开放）\n",
         "2. 比较方向：不涉及\n3. 符号约定：α = D_A/D_B（原文定义优先）\n",
         "4. 统计    ：计数\n5. 来源    ：P01_CORE_CANDIDATES.csv 中 inEPMC=Y\n",
         "6. 独立 n  ：1 篇 = 1 条\n7. 阈值    ：α ≥ 10\n```\n",
         "\n## 结果\n\n",
         f"| 项 | 数量 |\n|---|---:|\n",
         f"| 尝试取全文 | {len(todo)} |\n",
         f"| 成功取到 | {sum(1 for x in out if x['fetch_code']==200)} |\n",
         f"| 提到有机磷萃取剂 | {n_op} |\n",
         f"| **报告 α≥10** | **{n_sf}** |\n",
         f"| **两者都是（最佳阳性对照候选）** | **{both}** |\n"]

    best = [x for x in out if x["has_sf_ge_10"] == "YES"]
    if best:
        L.append("\n## 报告 α≥10 的文献\n\n")
        L.append("| 年份 | DOI | 最大 α | 有机磷 | 原句（截断）|\n")
        L.append("|---|---|---:|---|---|\n")
        for x in sorted(best, key=lambda y: -float(y["max_sf"] or 0))[:15]:
            L.append(f"| {x['year']} | `{x['doi'][:34]}` | {x['max_sf']} | "
                     f"{x['is_organophosphorus']} | "
                     f"{x['sf_sentences'][:110].replace('|','/')} |\n")
    else:
        L.append("\n**未找到报告 α≥10 的文献。**\n")

    L.append("\n## 判读\n\n")
    if both > 0:
        L.append(f"**找到 {both} 篇「有机磷 + α≥10」的候选，可用于补 P02 的阳性对照缺口。**\n")
    elif n_sf > 0:
        L.append(f"有 {n_sf} 篇报告 α≥10，但都不是有机磷体系。**需人工判断是否可用作阳性对照。**\n")
    else:
        L.append("**未找到。P02 的阳性对照缺口仍然存在。**\n")
        L.append("\n可能的解释：\n\n")
        L.append("1. 本项目的 CORE 池以 2024–2026 的 AI/新配体工作为主，"
                 "这类论文通常报告 logD 与模型指标，**不报告大 α**\n")
        L.append("2. 经典的有机磷大 α 数据多在 1980–2010 的工艺论文里，"
                 "而那批文献**未被 Europe PMC 收录**（它在 PubMed 体系内，偏生物医学）\n")
        L.append("3. **⇒ 这是通道限制，不是「不存在」**\n")

    L.append("\n## 局限\n\n")
    L.append("- 只用正则抓「separation factor / α = / SF」附近的数字，"
             "**可能漏掉用 β、S 或其他符号表达的 α**\n")
    L.append("- 抓到的数字**未经原文表格核对**，可能有误读（如把浓度比当 α）\n")
    L.append("- 未覆盖非 EPMC 的文献\n")

    with open(os.path.join(P02, "POSITIVE_CONTROL_SEARCH.md"), "w",
              encoding="utf-8", newline="\n") as fh:
        fh.write("".join(L))
    print(f"→ {dst}")
    print(f"→ {os.path.join(P02, 'POSITIVE_CONTROL_SEARCH.md')}")


if __name__ == "__main__":
    main()
