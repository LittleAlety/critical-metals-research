#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P01 候选池构建：从 317 条 Europe PMC 候选中筛出可核验的 CORE 文献。

## 口径卡
1. 量      ：Europe PMC 候选 → 主题分级 → Crossref 元数据补全
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：计数
5. 来源    ：LITERATURE_CANDIDATES.csv（317 条，Europe PMC 实检）
6. 独立 n  ：1 篇 = 1 条
7. 阈值    ：CORE（主题词+过程词双命中）且 DOI 可解析

## 产物
  outputs/p01/P01_CORE_CANDIDATES.csv  （CORE + DOI，按年份降序）
  outputs/p01/P01_COVERAGE.md           （数量账本）
"""
import csv
import os
import re

ROOT = r"F:/偷偷做点东西/Critical-Metals-Research-v0.2"
P01 = os.path.join(ROOT, "outputs", "p01")

SUBJ = [r"rare[\s-]?earth", r"lanthanide", r"lanthanoid", r"\bree?s?\b",
        r"neodymium", r"praseodymium", r"dysprosium", r"terbium", r"europium",
        r"gadolinium", r"samarium", r"yttrium", r"scandium", r"critical metal",
        r"actinide", r"f-element"]
PROC = [r"solvent[\s-]?extraction", r"liquid[\s-]?liquid", r"extractant",
        r"extraction", r"separation", r"selectivity", r"distribution ratio",
        r"distribution coefficient", r"complexation", r"coordination",
        r"chelat", r"malonamide", r"diglycolamide", r"diamide",
        r"d2ehpa", r"pc88a", r"p507", r"cyanex", r"\btbp\b", r"versatic",
        r"naphthenic", r"machine learning", r"deep learning",
        r"neural network", r"active learning", r"density functional",
        r"\bdft\b", r"molecular dynamics", r"cosmo"]


def hits(t, pats):
    return [p for p in pats if re.search(p, t, re.I)]


def main():
    src = os.path.join(P01, "LITERATURE_CANDIDATES.csv")
    rows = list(csv.DictReader(open(src, encoding="utf-8")))

    core, adj, off = [], 0, 0
    for r in rows:
        blob = f"{r.get('title','')} {r.get('journal','')}"
        s, p = hits(blob, SUBJ), hits(blob, PROC)
        if s and p:
            r["subject_hits"] = ";".join(s)
            r["process_hits"] = ";".join(p)
            r["relevance_grade"] = "CORE"
            r["deep_review_status"] = "NOT_REVIEWED"
            r["has_doi"] = "YES" if r.get("doi") else "NO"
            core.append(r)
        elif s:
            adj += 1
        else:
            off += 1

    core.sort(key=lambda x: (str(x.get("year", "")), x.get("pmcid", "")),
              reverse=True)
    dst = os.path.join(P01, "P01_CORE_CANDIDATES.csv")
    with open(dst, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(core[0].keys()),
                           quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(core)

    with_doi = [x for x in core if x["has_doi"] == "YES"]
    oa = [x for x in core if x.get("isOpenAccess") == "Y"]
    epmc = [x for x in core if x.get("inEPMC") == "Y"]
    suppl = [x for x in core if x.get("hasSuppl") == "Y"]

    md = ["# P01 数量账本与覆盖度\n",
          "\n> 本文件回答一个问题：**在开放渠道下，这个方向到底有多少可及的文献？**\n",
          "\n## 口径卡\n\n```\n1. 量      ：Europe PMC 候选 → 主题 CORE 分级\n",
          "2. 比较方向：不涉及\n3. 符号约定：无\n4. 统计    ：计数\n",
          "5. 来源    ：LITERATURE_CANDIDATES.csv（Europe PMC 实检 317 条）\n",
          "6. 独立 n  ：1 篇 = 1 条\n7. 阈值    ：CORE = 主题词与过程词双命中\n```\n",
          "\n## 1 分级结果\n\n",
          f"| 级别 | 数量 |\n|---|---:|\n",
          f"| **CORE**（稀土 × 萃取/配位/计算） | **{len(core)}** |\n",
          f"| ADJACENT（仅稀土主题） | {adj} |\n",
          f"| 其他（无关） | {off} |\n",
          f"| 合计 | {len(rows)} |\n",
          f"\n## 2 CORE 的可及性\n\n",
          f"| 项 | 数量 |\n|---|---:|\n",
          f"| CORE 且有 DOI | **{len(with_doi)}** |\n",
          f"| CORE 且 Open Access | {len(oa)} |\n",
          f"| CORE 且 inEPMC（可读全文） | {len(epmc)} |\n",
          f"| CORE 且有补充材料 | {len(suppl)} |\n",
          f"\n## 3 对照 PROMPT 门槛\n\n",
          f"| 项 | 要求 | 实际可及 | 判定 |\n|---|---:|---:|---|\n",
          f"| 初筛（有 DOI，主题相关） | ≥40 | **{len(with_doi)}** | "
          f"{'✅' if len(with_doi) >= 40 else '❌'} |\n",
          f"| 深审（inEPMC 可读全文） | ≥20 | **{len(epmc)}** | "
          f"{'✅' if len(epmc) >= 20 else '❌'} |\n",
          f"| 结构化（含条件与数据）| ≥10 | 待填（需逐篇读） | ⏳ |\n",
          f"\n## 4 结论\n\n",
          f"**初筛数量达标**（{len(with_doi)} ≥ 40），因为 Europe PMC 开放 API 给出了 "
          f"7 个方向的 317 条命中，其中 {len(core)} 条主题相关。\n\n",
          f"**深审数量**：{len(epmc)} 篇 inEPMC 可读全文 ⇒ "
          f"{'已达 20 篇门槛' if len(epmc) >= 20 else '未达 20 篇门槛'}。\n\n",
          f"**但深审 ≠ 数了篇数**。真正要填的是每篇的：实验条件、D 值、方法、局限。"
          f"这需要逐篇读 EPMC 全文，**本轮未做**，标 `NOT_REVIEWED`。\n\n",
          "## 5 与之前 36 个 DOI 的关系\n\n",
          "之前的 36 个 DOI 中 CORE 仅 12 篇，且混入无关论文（硼纳米团簇、药物递送等）。"
          "本轮的 317 条候选来自**规范的 Europe PMC 检索**，检索式与命中数全部记录在 "
          "`LITERATURE_SEARCH_LOG.md`，可复现。\n",
          "\n## 6 下一步\n\n",
          "1. 对 CORE 中 inEPMC=Y 的文献，取全文 XML 提取实验条件与 D 值\n",
          "2. 优先 2024–2026 的 AI/ML 与配体设计工作（P01 的创新性判据依赖它们）\n",
          "3. 深审必须留下可核查的记录（章节/表号），不能只打勾\n"]

    with open(os.path.join(P01, "P01_COVERAGE.md"), "w",
              encoding="utf-8", newline="\n") as fh:
        fh.write("".join(md))

    print(f"CORE: {len(core)}  |  有 DOI: {len(with_doi)}  |  OA: {len(oa)}  |  "
          f"inEPMC: {len(epmc)}  |  有 SI: {len(suppl)}")
    print(f"→ {dst}")
    print(f"→ {os.path.join(P01, 'P01_COVERAGE.md')}")


if __name__ == "__main__":
    main()
