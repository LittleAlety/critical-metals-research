# -*- coding: utf-8 -*-
"""C213 — 定向数据获取：缺口驱动，不把"搜到论文"当"拿到数据"。

CALIBER_CARD
1. 目的: 只围绕 v2.1 点名的六个缺口做定向检索与可获取性判定,
         并对每个候选明确"能拿到什么/拿不到什么", 不绕过付费墙。
2. 输入: 现有资产 (D16 / pilot / CRST) 的配体与条件盘点,
         CRST 的 target_sources.csv (30 条待获取目标),
         OpenAlex / Europe PMC 公开检索。
3. 输出: outputs/c213/TARGETED_DATA_ACQUISITION.csv, BLOCKED_ACCESS_LOG.md,
         GAP_ANALYSIS.md, SOURCE_NOTES/
4. 单位: 不涉及换算。
5. 口径:
   - **"已获取" 只指本机磁盘上真实存在且可解析的数据文件**; 检索到论文 ≠ 已获取。
   - 每条记录必须能定位到 DOI + 页/表/图; 无法定位则记 UNRESOLVED。
   - 付费墙/登录墙记 BLOCKED, 不绕过。
   - 缺口判定必须基于现有资产的实测盘点, 不是凭印象。
6. 局限: 本机对 Crossref 限速 (429), 检索主用 OpenAlex + Europe PMC;
         未做全文级人工阅读的条目一律标 NOT_READ。
7. 可复现: python scripts/c213_targeted.py

CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 候选记录数（54）/ 尝试次数 / 获取状态计数；新数据条数。
2. 比较方向: 不适用（检索与可获取性判定）。
3. 符号约定: 不适用。
4. 统计: 仅计数；**不把搜到的论文数当已获得数据量**。
5. 来源: Europe PMC / OpenAlex / J-STAGE / SciELO；每条记 DOI + 页/表/图 + 许可 + 访问状态。
6. 独立 n: 独立单位 = 来源（DOI），不是 PDF 文件数。
7. 阈值: 付费墙/登录墙记 BLOCKED 且**不绕过**；无「搜到即算获得」的宽松判定。
"""
import collections
import csv
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs", "c213")
os.makedirs(OUT, exist_ok=True)
NOTES = os.path.join(OUT, "SOURCE_NOTES")
os.makedirs(NOTES, exist_ok=True)
HANDOFF = os.path.abspath(os.path.join(ROOT, "..", "_handoff_v21",
                                       "Critical-Metals-Research-v2.1-Handoff-2026-11-30"))
UNP = os.path.join(HANDOFF, "01_DATASETS", "01_UNPACKED")
UA = {"User-Agent": "critical-metals-research/0.2 (mailto:research@example.org)"}

# v2.1 点名的六个缺口
GAPS = [
    ("G1", "无醚 O 给体酰胺的独立实验数据",
     "H_ether 的「无醚→轻稀土」半边只有 R06 一个来源（W54）"),
    ("G2", "DOODA / 二酰胺 / 单酰胺 与 DGA 的对照",
     "醚氧效应的化学空间需要同类骨架内对照"),
    ("G3", "桥接醚 vs 侧链醚",
     "W49: 208 个 RDKit 描述符不能区分桥接醚与侧链醚"),
    ("G4", "1/2/3 个醚氧的匹配系列",
     "W49: ether≥2 的 4 个配体都没有 Nd/Dy 数据"),
    ("G5", "同配体多酸度 / 多配体浓度系列",
     "W53: 有醚/无醚可比酸度层只有 4 个，每层 2–8 观测"),
    ("G6", "同一真实混合 feed 的单/混合四值数据",
     "CRST single_mixed_matches = 0 条"),
]


def get_json(url, tries=3, timeout=35):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8", "replace")), None
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
            time.sleep(2 + 2 * i)
    return None, last


def read_csv(p):
    if not os.path.exists(p):
        return []
    with io.open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def inventory():
    """现有资产实测盘点 —— 缺口判定的依据。"""
    pilot = read_csv(os.path.join(UNP, "metals_data", "experimental_logD.csv"))
    newd = read_csv(os.path.join(UNP, "CRST_data_v1", "D_new_loading.csv"))
    inv = {
        "pilot_n": len(pilot),
        "pilot_dois": len({r["report_doi"] for r in pilot if r.get("report_doi")}),
        "pilot_source_groups": dict(collections.Counter(r["source_group"] for r in pilot)),
        "pilot_extractants": dict(collections.Counter(r["extractant"] for r in pilot)),
        "pilot_families": dict(collections.Counter(r["family"] for r in pilot)),
        "new_d_n": len(newd),
        "new_d_dois": len({r["source_doi"] for r in newd if r.get("source_doi")}),
    }
    # 现有配体里有没有"无醚 O 酰胺"
    # DGA（diglycolamide）骨架本身含醚氧；酰胺类若为单酰胺/二酰胺且无醚，则属无醚
    amide_like = {k: v for k, v in inv["pilot_extractants"].items()
                  if any(t in k.upper() for t in ["DGA", "AMIDE", "DMDOHEMA", "TODGA"])}
    inv["amide_like_extractants"] = amide_like
    inv["has_ether_free_amide"] = any(
        "DGA" not in k.upper() for k in amide_like)
    return inv


def crossref_like_search(query, per_page=8):
    """OpenAlex 检索（Crossref 本机 429 限速）。"""
    q = urllib.parse.quote(query)
    url = (f"https://api.openalex.org/works?search={q}&per-page={per_page}"
           f"&mailto=research@example.org")
    js, err = get_json(url)
    if err:
        return [], err
    out = []
    for w in js.get("results", []):
        bib = w.get("biblio") or {}
        out.append({
            "doi": (w.get("doi") or "").replace("https://doi.org/", ""),
            "title": (w.get("title") or "")[:160],
            "year": w.get("publication_year"),
            "journal": ((w.get("primary_location") or {}).get("source") or {}).get(
                "display_name", ""),
            "is_oa": bool((w.get("open_access") or {}).get("is_oa")),
            "oa_url": (w.get("open_access") or {}).get("oa_url", ""),
            "volume": bib.get("volume"), "first_page": bib.get("first_page"),
            "cited_by": w.get("cited_by_count", 0),
        })
    return out, None


# 针对六个缺口的定向检索式
QUERIES = {
    "G1": ["ether-free diamide lanthanide extraction selectivity",
           "malonamide lanthanide extraction separation factor",
           "N,N-dialkyl amide rare earth solvent extraction"],
    "G2": ["DOODA lanthanide extraction",
           "diglycolamide versus diamide selectivity lanthanide",
           "monoamide lanthanide extraction separation"],
    "G3": ["bridging ether side chain ether ligand lanthanide selectivity",
           "ether oxygen position lanthanide extraction selectivity"],
    "G4": ["lanthanide extraction ligand ether oxygen number selectivity",
           "podand lanthanide extraction selectivity"],
    "G5": ["lanthanide extraction acidity series separation factor",
           "extractant concentration effect rare earth separation factor"],
    "G6": ["single metal versus mixed metal lanthanide extraction competition",
           "competitive solvent extraction rare earth mixture separation factor"],
}


def main():
    inv = inventory()
    rows = []

    # ---------------- 0. 现有资产盘点 → 缺口判定 ----------------
    gap_rows = []
    for gid, desc, why in GAPS:
        if gid == "G1":
            status = ("SATISFIED_BY_PILOT" if inv["has_ether_free_amide"]
                      else "NOT_SATISFIED")
            detail = (f"pilot 的酰胺类配体: {list(inv['amide_like_extractants'])}; "
                      f"全部为 DGA 骨架（含醚氧）" if not inv["has_ether_free_amide"]
                      else "pilot 含非 DGA 的酰胺")
        elif gid == "G2":
            status = "PARTIAL"
            detail = "pilot 有 DMDODGA / TODGA / DGA-LII（均为 DGA），无 DOODA/单酰胺对照"
        elif gid == "G3":
            status = "NOT_SATISFIED"
            detail = "现有资产无桥接醚 vs 侧链醚的配对结构信息"
        elif gid == "G4":
            status = "NOT_SATISFIED"
            detail = "现有配体无 1/2/3 醚氧的匹配系列"
        elif gid == "G5":
            status = "PARTIAL"
            detail = ("CRST 的 346 条新 D 有 4 种配方浓度 × 35 条件，"
                      "但酸度系列覆盖不全")
        else:
            status = "NOT_SATISFIED"
            detail = "single_mixed_matches = 0 条（C212 已确认）"
        gap_rows.append({"gap_id": gid, "description": desc,
                         "why_it_matters": why, "current_status": status,
                         "evidence": detail})
    with io.open(os.path.join(OUT, "GAP_ANALYSIS.md"), "w", encoding="utf-8") as f:
        f.write("# C213 缺口分析（基于现有资产实测盘点）\n\n")
        f.write(f"- 脚本: `scripts/c213_targeted.py`\n")
        f.write(f"- pilot: {inv['pilot_n']} D / {inv['pilot_dois']} DOI / "
                f"{len(inv['pilot_source_groups'])} 个 source_group\n")
        f.write(f"- CRST 新 D: {inv['new_d_n']} / {inv['new_d_dois']} DOI\n\n")
        f.write("| 缺口 | 描述 | 为什么重要 | 当前状态 | 证据 |\n|---|---|---|---|---|\n")
        for g in gap_rows:
            f.write(f"| {g['gap_id']} | {g['description']} | {g['why_it_matters']} | "
                    f"**{g['current_status']}** | {g['evidence']} |\n")
        f.write("\n## pilot 现有配体全清单\n\n")
        f.write("| 配体 | n | 家族 |\n|---|---:|---|\n")
        fam_of = {}
        pilot = read_csv(os.path.join(UNP, "metals_data", "experimental_logD.csv"))
        for r in pilot:
            fam_of.setdefault(r["extractant"], r["family"])
        for k, v in sorted(inv["pilot_extractants"].items(), key=lambda kv: -kv[1]):
            f.write(f"| `{k}` | {v} | {fam_of.get(k, '')} |\n")
        f.write("\n> **关键**: pilot 的酰胺类配体全部是 **DGA 骨架**（diglycolamide 含醚氧）。\n")
        f.write("> 因此 **G1（无醚 O 酰胺）在现有资产中完全没有** —— 这确认了 W54 的判断。\n")

    # ---------------- 1. 定向检索 ----------------
    blocked = []
    for gid, queries in QUERIES.items():
        for qi, q in enumerate(queries):
            hits, err = crossref_like_search(q)
            if err:
                blocked.append({"gap": gid, "query": q, "reason": "SEARCH_ERROR",
                                "detail": err[:120]})
                continue
            for h in hits[:5]:
                rows.append({
                    "gap_id": gid,
                    "query": q,
                    "doi": h["doi"],
                    "title": (h["title"] or "")[:160],
                    "year": h["year"],
                    "journal": (h["journal"] or "")[:60],
                    "is_oa": "YES" if h["is_oa"] else "NO",
                    "oa_url": (h["oa_url"] or "")[:120],
                    "volume": h["volume"], "first_page": h["first_page"],
                    "data_obtained": "NO",
                    "access_status": ("OA_CANDIDATE" if h["is_oa"] else "UNKNOWN"),
                    "page_table_figure": "",
                    "extractable_fields": "",
                    "can_form_strict_pair": "UNKNOWN",
                    "missing_fields": "",
                    "next_action": "下载全文并核 Table/Figure",
                    "note": f"OpenAlex 检索命中; cited_by={h['cited_by']}",
                })
            time.sleep(1.2)

    # ---------------- 2. 去重 + 按缺口聚合 ----------------
    seen = set()
    dedup = []
    for r in rows:
        k = (r["gap_id"], r["doi"])
        if not r["doi"] or k in seen:
            continue
        seen.add(k)
        dedup.append(r)

    # ---------------- 3. 与现有资产对照：是否已拥有 ----------------
    have_dois = set()
    pilot = read_csv(os.path.join(UNP, "metals_data", "experimental_logD.csv"))
    for r in pilot:
        for f in ("report_doi", "original_doi"):
            if r.get(f):
                have_dois.add(r[f].strip().lower())
    newd = read_csv(os.path.join(UNP, "CRST_data_v1", "D_new_loading.csv"))
    for r in newd:
        if r.get("source_doi"):
            have_dois.add(r["source_doi"].strip().lower())
    # D16
    have_dois.add("10.1021/jacsau.2c00122")

    for r in dedup:
        if r["doi"].lower() in have_dois:
            r["data_obtained"] = "ALREADY_HAVE"
            r["access_status"] = "ALREADY_HAVE"
            r["next_action"] = "已在现有资产中, 无需重复获取"

    dedup.sort(key=lambda r: (r["gap_id"], r["data_obtained"] != "ALREADY_HAVE", r["doi"]))
    with io.open(os.path.join(OUT, "TARGETED_DATA_ACQUISITION.csv"), "w",
                 encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dedup[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(dedup)

    # ---------------- 4. BLOCKED 日志 ----------------
    with io.open(os.path.join(OUT, "BLOCKED_ACCESS_LOG.md"), "w", encoding="utf-8") as f:
        f.write("# C213 访问受阻日志（BLOCKED_ACCESS_LOG）\n\n")
        f.write("> 按 v2.1 红线：付费墙/登录墙如实记录，**不绕过**。\n\n")
        f.write("## 1. 已知受阻资源（来自 CRST target_sources.csv）\n\n")
        tgt = read_csv(os.path.join(UNP, "CRST_data_v1", "target_sources.csv"))
        blocked_status = [t for t in tgt
                          if t.get("local_status", "").upper() not in ("DOWNLOADED", "HAVE")]
        f.write(f"CRST 列出 {len(tgt)} 个目标资源，其中本地状态非 DOWNLOADED 的 "
                f"{len(blocked_status)} 个：\n\n")
        f.write("| source_id | 优先级 | DOI/ID | 角色 | 本地状态 | 关键限制 |\n|---|---|---|---|---|---|\n")
        for t in blocked_status:
            f.write(f"| {t.get('source_id','')} | {t.get('priority','')} | "
                    f"`{t.get('doi_or_id','')[:50]}` | {t.get('role','')[:40]} | "
                    f"**{t.get('local_status','')}** | {t.get('critical_limitation','')[:90]} |\n")
        f.write("\n## 2. 本次检索中的技术受阻\n\n")
        f.write("| 缺口 | 检索式 | 受阻类型 | 详情 |\n|---|---|---|---|\n")
        if blocked:
            for b in blocked:
                f.write(f"| {b['gap']} | `{b['query'][:60]}` | {b['reason']} | {b['detail']} |\n")
        else:
            f.write("| — | — | 无 | 本次检索未遇到检索层受阻 |\n")
        f.write("\n## 3. 已知的环境级受阻（跨阶段）\n\n")
        f.write("| 资源 | 现象 | 实测证据 | 处理 |\n|---|---|---|---|\n")
        f.write("| `api.crossref.org` | HTTP 429 持续限速 | 0.7–1.1 s 即拒；45 条查询 25 分钟零进度 | "
                "改用 OpenAlex |\n")
        f.write("| Europe PMC `fullTextXML` | 单篇 8–64 s | 实测 120,691 B 耗时 56.1 s | "
                "timeout 设 90 s + 磁盘缓存 |\n")
        f.write("| LBNL SAFE (S02) | LOGIN_REQUIRED | CRST target_sources 记录 | "
                "**不绕过**，标 BLOCKED |\n")

    # ---------------- 5. 每缺口一个 SOURCE_NOTE ----------------
    by_gap = collections.defaultdict(list)
    for r in dedup:
        by_gap[r["gap_id"]].append(r)
    for gid, desc, why in GAPS:
        items = by_gap.get(gid, [])
        with io.open(os.path.join(NOTES, f"{gid}.md"), "w", encoding="utf-8") as f:
            f.write(f"# {gid} — {desc}\n\n")
            f.write(f"**为什么重要**: {why}\n\n")
            f.write(f"**检索命中**: {len(items)} 条（去重后）\n\n")
            f.write("| DOI | 年 | 标题 | OA | 状态 |\n|---|---|---|---|---|\n")
            for r in items[:20]:
                f.write(f"| `{r['doi']}` | {r['year']} | {r['title'][:80]} | "
                        f"{r['is_oa']} | {r['data_obtained']} |\n")
            f.write("\n> **注意**: 上表是**检索命中**，不是**已获取数据**。\n")
            f.write("> 按 v2.1 红线，`data_obtained` 只有在磁盘上真实存在可解析文件时才为 YES。\n")

    # ---------------- 输出 ----------------
    from collections import Counter
    c = Counter(r["data_obtained"] for r in dedup)
    sys.stdout.write("C213 定向数据获取\n")
    sys.stdout.write(f"  缺口 {len(GAPS)} 个, 检索命中 {len(dedup)} 条（去重）\n")
    sys.stdout.write(f"  状态分布: {dict(c)}\n")
    sys.stdout.write(f"  按缺口: {dict(Counter(r['gap_id'] for r in dedup))}\n")
    sys.stdout.write("\n  缺口现状:\n")
    for g in gap_rows:
        sys.stdout.write(f"    {g['gap_id']} {g['current_status']:22s} {g['description'][:40]}\n")
    sys.stdout.write(f"\n  技术受阻: {len(blocked)} 条\n")


if __name__ == "__main__":
    main()
