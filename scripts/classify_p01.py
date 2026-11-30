#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P01 主题相关性筛选：把「DOI 真实」和「与本研究相关」分开。

## 为什么必须做
DOI 可解析只证明论文存在，不证明它跟稀土萃取有关。
实测发现库里混入了：硼纳米团簇、MOF 非线性光学、药物递送、参与式建模等。

## 口径卡
1. 量      ：标题 + 期刊名 + Crossref 类型的文本
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：关键词命中计数
5. 来源    ：outputs/p01/LITERATURE_VERIFIED.csv
6. 独立 n  ：1 DOI = 1 条
7. 阈值    ：见下（明确写死，可复算）

## 分级（三级）
- **CORE**：标题/期刊含稀土/镧系 或 关键金属，**且**含萃取/分离/配位/计算/ML 之一
- **ADJACENT**：含稀土/镧系/关键金属，但无萃取分离词（如纯配位化学、纯机器学习方法）
- **OFF_TOPIC**：两者都不满足

产物：outputs/p01/LITERATURE_CLASSIFIED.csv
"""
import csv
import os
import re

ROOT = r"F:/偷偷做点东西/Critical-Metals-Research-v0.2"
P01 = os.path.join(ROOT, "outputs", "p01")

# 主题词（不区分大小写）
SUBJ = [
    r"rare[\s-]?earth", r"lanthanide", r"lanthanoid", r"\bln\(iii\)", r"\brees?\b",
    r"neodymium", r"praseodymium", r"dysprosium", r"terbium", r"europium",
    r"gadolinium", r"samarium", r"yttrium", r"scandium", r"critical metal",
    r"f-element", r"\bf-element", r"actinide",
]
PROC = [
    r"solvent[\s-]?extraction", r"liquid[\s-]?liquid", r"extractant", r"extraction",
    r"separation", r"separations", r"selectivity", r"distribution ratio",
    r"distribution coefficient", r"complexation", r"coordination", r"chelat",
    r"malonamide", r"diglycolamide", r"diamide", r"d2ehpa", r"pc88a", r"p507",
    r"cyanex", r"tbp\b", r"versatic", r"naphthenic",
    r"machine learning", r"deep learning", r"neural network", r"active learning",
    r"density functional", r"\bdft\b", r"molecular dynamics", r"cosmo",
]


def hits(text, pats):
    return [p for p in pats if re.search(p, text, re.I)]


def main():
    src = os.path.join(P01, "LITERATURE_VERIFIED.csv")
    rows = list(csv.DictReader(open(src, encoding="utf-8")))
    print(f"输入 {len(rows)} 行")

    out = []
    for r in rows:
        blob = f"{r.get('title','')} {r.get('journal','')}"
        s = hits(blob, SUBJ)
        p = hits(blob, PROC)
        if s and p:
            grade = "CORE"
        elif s:
            grade = "ADJACENT"
        elif p:
            grade = "METHOD_ONLY"   # 只有方法词，无稀土主题
        else:
            grade = "OFF_TOPIC"
        r2 = dict(r)
        r2["subject_hits"] = ";".join(s)
        r2["process_hits"] = ";".join(p)
        r2["relevance_grade"] = grade
        out.append(r2)

    from collections import Counter
    c = Counter(x["relevance_grade"] for x in out)
    print("分级：", dict(c))

    dst = os.path.join(P01, "LITERATURE_CLASSIFIED.csv")
    with open(dst, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(out)

    print(f"\n→ {dst}")
    print("\n=== OFF_TOPIC（应剔除）===")
    for x in out:
        if x["relevance_grade"] == "OFF_TOPIC":
            print(f"  {x['doi'][:38]:40} {x['title'][:52]}")
    print("\n=== CORE ===")
    for x in out:
        if x["relevance_grade"] == "CORE":
            print(f"  {x['doi'][:38]:40} {x['title'][:52]}")


if __name__ == "__main__":
    main()
