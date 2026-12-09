#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g02_mine.py — 从 scihub 下载的论文中定向挖掘与 H01–H17 相关的数据
============================================================================
CALIBER_CARD
  C  Context      : 通过 scihub 获得 4 篇高相关论文（第三相形成、聚集行为、DGA 异构体
                    比较、量子化学洞察）。本脚本在提取文本中定向检索与本项目 8 个 PENDING
                    与 6 个 NOT_IDENTIFIABLE 假说相关的证据段，并输出候选摘录。
  A  Assumption   : 关键词段落检索；每段保留出处行号，便于回原文核对。
  L  Limitation   : 关键词命中不等于证据成立；只做**线索定位**，最终采纳须人工核对原文。
  I  Input        : PLAN_E/g02_papers/*.txt
  B  Bounds       : 只读；输出到 PLAN_E/g02_papers/MINED_EVIDENCE.md
  E  Expectation  : 按假说分组的线索段落
  R  Reproduce    : python scripts/pe_g02_mine.py
"""
import glob
import os
import re

OUT = "PLAN_E/g02_papers/MINED_EVIDENCE.md"

# 假说 -> 检索关键词（大小写不敏感）
HYP = {
    "H02 支化/链长": ["alkyl chain", "branched", "branching", "chain length",
                       "isomer", "symmetric", "asymmetric"],
    "H03 亲脂性 vs 位阻": ["lipophil", "steric", "hydrophobic", "log P"],
    "H04 链长最优区间": ["optimum", "optimal", "chain length", "maximum extraction"],
    "H05 构象预组织": ["preorganiz", "pre-organiz", "conformation", "conformational",
                       "conformers", "geometry", "gauche", "folding"],
    "H06 镧系收缩 vs 应变": ["lanthanide contraction", "contraction", "strain",
                            "elastic", "deformation", "bond length"],
    "H07 平台位置": ["plateau", "break point", "breakpoint", "maximum at",
                     "optimum acidity", "acid concentration"],
    "H08 物种/配位数": ["stoichiometry", "coordination number", "1:2", "1:3",
                        "ML2", "ML3", "ligand number", "solvation number"],
    "H09 Eu/Gd 反转": ["inversion", "reversal", "Gd/Eu", "Eu/Gd", "non-monotonic",
                      "nonmonotonic", "break"],
    "H10 共萃取水": ["solvation", "water extraction", "co-extracted water",
                     "hydration", "hydrated"],
    "H11 阴离子外配位": ["outer sphere", "outersphere", "anion coordination",
                         "nitrate coordination", "anionic ligand", "second shell"],
    "H12 聚集非单调": ["aggregat", "reverse micelle", "micelle", "critical",
                       "monomeric", "dimer", "aggregate"],
    "H13 水相竞争": ["aqueous complex", "competition", "hydrolysis", "water phase",
                     "feed", "loading"],
    "H14 三相/检测限": ["third phase", "third-phase", "phase formation",
                        "detection limit", "sensitivity"],
    "H17 溶解度": ["solubility", "soluble", "insoluble", "precipitat"],
}


def main():
    files = sorted(glob.glob("PLAN_E/g02_papers/*.txt"))
    if not files:
        print("未找到提取文本，先跑 pdf_text_extract.py")
        return 1

    L = []
    A = L.append
    A("# PE-G02 scihub 论文的定向证据挖掘")
    A("")
    A("**方法**：对 scihub 下载论文的文本层做关键词段落检索，定位与 H01–H17 相关的证据线索。")
    A("")
    A("**★ 纪律**：关键词命中**不等于证据成立**。以下仅为**线索定位**，")
    A("采纳前须回原文核对（数据表/图号/条件）。")
    A("")

    stats = {}
    for fp in files:
        base = os.path.basename(fp)[:70]
        lines = []
        for l in open(fp, encoding="utf-8"):
            l = l.rstrip("\n")
            if "\t" in l:
                lines.append(l.split("\t", 1)[1])
            elif l.strip():
                lines.append(l)
        A("## %s" % base)
        A("")
        A("行数 %d" % len(lines))
        A("")
        for hyp, kws in HYP.items():
            hits = []
            for i, l in enumerate(lines):
                low = l.lower()
                if any(k.lower() in low for k in kws):
                    hits.append((i, l))
                if len(hits) >= 4:
                    break
            if hits:
                stats[hyp] = stats.get(hyp, 0) + len(hits)
                A("### %s" % hyp)
                A("")
                for i, l in hits:
                    A("- L%-5d %s" % (i, l[:230]))
                A("")
        A("")

    A("---")
    A("")
    A("## 覆盖统计")
    A("")
    A("| 假说 | 命中段落数 |")
    A("|---|---|")
    for h in HYP:
        A("| %s | %d |" % (h, stats.get(h, 0)))
    A("")
    A("**★ 未命中或命中稀疏的假说**，说明这些论文不提供新证据，")
    A("其 NOT_IDENTIFIABLE 判定维持不变。")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("-> %s（%d 行）" % (OUT, len(L)))
    print("\n覆盖统计：")
    for h in HYP:
        print("  %-28s %d" % (h, stats.get(h, 0)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
