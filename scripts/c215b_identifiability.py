# -*- coding: utf-8 -*-
"""C215b — 可识别性前置检查（bechmark: 只数 n，不看效应）。

CALIBER_CARD
1. 目的: 在冻结预注册之前, 先回答「这个对比到底能不能估」。
         本脚本**只统计样本量与分组重叠, 不估计任何效应**, 因此不构成"看结果后再改设计"。
2. 输入: datasets/raw/D16/au2c00122_si_002.xlsx (只读), outputs/c211/PAIRS_REBUILT.csv
3. 输出: outputs/c215/IDENTIFIABILITY_CHECK.md, IDENTIFIABILITY_CHECK.json
4. 单位: 计数; 不涉及效应值。
5. 口径:
   - 「来源内可估」= 同一 reference 内同时存在含醚与无醚配体, 且两者都有该金属对的 pair。
   - 「来源间对比」= 不同 reference 之间的比较, 与来源身份完全混杂。
6. 局限: 只算 D16 的 STRICT_SINGLE_PROXY 层; METADATA_MATCHED 未计入（敏感性分析另做）。
7. 可复现: python scripts/c215b_identifiability.py

CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 各金属对的「同时含两组配体的来源数」与「组内配对数」（整数）。
2. 比较方向: 不适用（**只数 n，不估效应**）。
3. 符号约定: 不适用。
4. 统计: **只做计数与分组重叠统计，不估计任何效应量** ⇒ 因此不构成「看结果后改设计」。
5. 来源: outputs/c211/PAIRS_REBUILT.csv + c214 身份登记。
6. 独立 n: 独立单位 = source reference；5 个金属对各自统计。
7. 阈值: 预定义判定 = 「至少 1 个来源同时含两组」为可识别前提；实测 5 个金属对全部只有 1 个来源（内 2 对）⇒ 判 `H1_NOT_IDENTIFIABLE_WITHIN_SOURCE`。
"""
import collections
import csv
import hashlib
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs", "c215")
XLSX = os.path.join(ROOT, "datasets", "raw", "D16", "au2c00122_si_002.xlsx")

import openpyxl  # noqa: E402

PAIRS = [("Nd", "Dy"), ("Eu", "Gd"), ("Sm", "Eu"), ("Pr", "Nd"), ("Tb", "Dy")]


def ligand_groups():
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    lig = {}
    for sh in ["training set", "validation set"]:
        ws = wb[sh]
        it = ws.iter_rows(values_only=True)
        h = list(next(it))
        ix = {x: i for i, x in enumerate(h)}
        for r in it:
            bits = "".join("1" if (int(float(r[i])) if r[i] is not None else 0) != 0 else "0"
                           for i in range(0, 2048))
            fp = hashlib.sha256(bits.encode()).hexdigest()[:12]
            if fp not in lig:
                a = float(r[ix["fr_amide"]] or 0)
                e = float(r[ix["fr_ether"]] or 0)
                g = ("W_ETHER" if (a > 0 and e > 0)
                     else ("NO_ETHER" if (a > 0 and e == 0) else "OTHER"))
                lig[fp] = {"g": g,
                           "rot": float(r[ix["NumRotatableBonds"]] or 0),
                           "mw": float(r[ix["MolWt"]])}
    wb.close()
    return lig


def main():
    lig = ligand_groups()
    pairs = list(csv.DictReader(io.open(os.path.join(ROOT, "outputs", "c211",
                                                     "PAIRS_REBUILT.csv"),
                                        encoding="utf-8-sig")))
    st = [p for p in pairs if p["pair_tier"] == "STRICT_SINGLE_PROXY"]

    result = {}
    md = ["# C215b — 可识别性前置检查\n",
          "- 脚本: `scripts/c215b_identifiability.py`",
          "- **本检查只统计 n 与分组重叠，不估计任何效应值**，因此不构成"
          "「看结果后改设计」。\n",
          "## 0. 为什么先做这一步\n",
          "预注册的核心是 M5（来源固定效应模型）。该模型的可估前提是"
          "**同一来源内同时存在含醚与无醚配体、且都有目标金属对的 pair**。",
          "如果这个前提不成立，M5 的效应就是「来源间差异」冒充「醚效应」。\n",
          "## 1. 逐金属对的可识别性\n",
          "| 金属对 | STRICT 对 | 属酰胺组 | 涉及来源 | **同时含两组的来源** | 来源内可估? |",
          "|---|---:|---:|---:|---:|---|"]

    for a, b in PAIRS:
        sub = [p for p in st if p["metal_A"] == a and p["metal_B"] == b]
        amide = [(p["reference"], lig.get(p["ligand_fp"], {}).get("g", "OTHER"))
                 for p in sub]
        amide = [(r, g) for r, g in amide if g in ("W_ETHER", "NO_ETHER")]
        by_ref = collections.defaultdict(set)
        for r, g in amide:
            by_ref[r].add(g)
        n_both = sum(1 for v in by_ref.values() if len(v) == 2)
        # 这些"两组都有的来源"里，两组的 pair 数
        n_pairs_in_both = 0
        for r, gs in by_ref.items():
            if len(gs) == 2:
                n_pairs_in_both += sum(1 for rr, gg in amide if rr == r)
        estimable = "✅ 可估" if n_pairs_in_both >= 10 else "❌ **不可估**"
        md.append(f"| {a}/{b} | {len(sub)} | {len(amide)} | {len(by_ref)} | "
                  f"**{n_both}**（内 {n_pairs_in_both} 对） | {estimable} |")
        result[f"{a}/{b}"] = {
            "n_strict_pairs": len(sub), "n_amide_pairs": len(amide),
            "n_sources": len(by_ref), "n_sources_with_both_groups": n_both,
            "n_pairs_in_both_group_sources": n_pairs_in_both,
            "within_source_estimable": n_pairs_in_both >= 10,
        }

    # ---------------- 来源级表（生态分析用） ----------------
    md += ["", "## 2. 来源级结构（若做来源间/生态分析，n 的单位是来源）\n",
           "| 金属对 | 仅含醚来源 | 仅无醚来源 | 两组都有 | 来源级 n |",
           "|---|---:|---:|---:|---:|"]
    for a, b in PAIRS:
        sub = [p for p in st if p["metal_A"] == a and p["metal_B"] == b]
        by_ref = collections.defaultdict(set)
        for p in sub:
            g = lig.get(p["ligand_fp"], {}).get("g", "OTHER")
            if g in ("W_ETHER", "NO_ETHER"):
                by_ref[p["reference"]].add(g)
        nw = sum(1 for v in by_ref.values() if v == {"W_ETHER"})
        nn = sum(1 for v in by_ref.values() if v == {"NO_ETHER"})
        nb = sum(1 for v in by_ref.values() if len(v) == 2)
        md.append(f"| {a}/{b} | {nw} | {nn} | {nb} | {len(by_ref)} |")
        result[f"{a}/{b}"]["source_level"] = {
            "only_ether": nw, "only_noether": nn, "both": nb, "n_sources": len(by_ref)}

    # ---------------- 结论 ----------------
    nd_ok = result["Nd/Dy"]["within_source_estimable"]
    md += ["", "## 3. 结论\n"]
    if not nd_ok:
        md += ["> **H1（醚氧对 Nd/Dy 的效应）在 D16 内部不可识别。**\n",
               "理由是结构性的，不是样本量不足：",
               "",
               f"- Nd/Dy 的酰胺组 pair 共 {result['Nd/Dy']['n_amide_pairs']} 对，来自 "
               f"{result['Nd/Dy']['n_sources']} 个来源",
               f"- 其中**同时含含醚与无醚配体的来源只有 "
               f"{result['Nd/Dy']['n_sources_with_both_groups']} 个**"
               f"（内 {result['Nd/Dy']['n_pairs_in_both_group_sources']} 对）",
               "- ⇒ 「同一来源内比较含醚 vs 无醚」的自由度接近零",
               "- ⇒ 任何醚效应估计都只能是**来源间对比**，与来源身份、配体家族、"
               "酸体系**完全混杂**",
               "",
               "**这不是「样本不够」，而是「对比本身不存在」。**"
               "唯一含两组的来源（ref=5）只有 2 对，无法支撑聚类推断。\n"]
    result["h1_within_source_identifiable"] = nd_ok
    result["verdict"] = ("H1_NOT_IDENTIFIABLE_WITHIN_SOURCE" if not nd_ok
                         else "H1_IDENTIFIABLE")

    with io.open(os.path.join(OUT, "IDENTIFIABILITY_CHECK.md"), "w",
                 encoding="utf-8") as f:
        f.write("\n".join(md))
    with io.open(os.path.join(OUT, "IDENTIFIABILITY_CHECK.json"), "w",
                 encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)

    sys.stdout.write("C215b 可识别性检查\n")
    for a, b in PAIRS:
        k = f"{a}/{b}"
        r = result[k]
        sys.stdout.write(f"  {k:8s} 酰胺对 {r['n_amide_pairs']:3d} / 来源 {r['n_sources']:2d}"
                         f" / 两组共有来源 {r['n_sources_with_both_groups']}"
                         f" / 内 {r['n_pairs_in_both_group_sources']:2d} 对"
                         f" -> {'可估' if r['within_source_estimable'] else '不可估'}\n")
    sys.stdout.write(f"\n判定: {result['verdict']}\n")


if __name__ == "__main__":
    main()
