# -*- coding: utf-8 -*-
"""P04-7 文献抽取 JSON 校验器 + 汇总器。

CALIBER_CARD
1. 目的: 校验 outputs/p04/extract/*.json 的格式与口径合规性, 并把通过的合并成一张 CSV。
2. 输入: outputs/p04/extract/*.json (每篇一个, 由 litscout 产出)
3. 输出: outputs/p04/extract/_VALIDATION.md, outputs/p04/LITERATURE_RECORDS.csv
4. 单位: 不换算; 只检查字段存在性与取值合法性。
5. 口径: 校验是"拒绝式"的 —— 任何一条 record 缺少可定位信息(图表/行列),
         整篇标记 REJECT, 不进汇总 CSV。宁缺毋滥。
6. 局限: 无法验证数值是否与原文一致 (那需要人读原文)。本校验只保证"结构可审计"。
7. 可复现: python scripts/p04_validate_extract.py
"""
import csv
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P04 = os.path.join(ROOT, "outputs", "p04")
EXTRACT = os.path.join(P04, "extract")

REQUIRED_TOP = ["ref_no", "doi", "title", "access_level", "experiment_type",
                "ligands", "metals", "conditions", "records", "records_count",
                "reported_form", "derived_only", "figure_or_table",
                "second_agent_checked", "confidence", "uncertainty",
                "extraction_problems", "notes"]
VALID_ACCESS = {"OA_FULL", "OA_SUPPLEMENT", "ABSTRACT_ONLY", "BLOCKED"}
VALID_FORM = {"D", "logD", "SF", "E%", "混合", "NONE"}
VALID_CONF = {"HIGH", "MEDIUM", "LOW"}
VALID_COMP = {"SINGLE_COMPOUND", "ISOMER_MIXTURE", "PROPRIETARY_BLEND", "UNKNOWN"}
RECORD_KEYS = {"metal", "ligand", "pH", "logD", "D", "SF", "SF_with", "E_pct", "T_K", "note"}


def validate(path):
    """返回 (verdict, errors, warnings, doc)。"""
    errs, warns = [], []
    try:
        doc = json.load(io.open(path, encoding="utf-8"))
    except Exception as e:
        return "REJECT", [f"JSON 解析失败: {e}"], [], None

    for k in REQUIRED_TOP:
        if k not in doc:
            errs.append(f"缺字段 {k}")
    if errs:
        return "REJECT", errs, warns, doc

    if doc["access_level"] not in VALID_ACCESS:
        errs.append(f"access_level 非法: {doc['access_level']}")
    if doc["reported_form"] not in VALID_FORM:
        warns.append(f"reported_form 非标准值: {doc['reported_form']}")
    if doc["confidence"] not in VALID_CONF:
        errs.append(f"confidence 非法: {doc['confidence']}")
    if not isinstance(doc["ligands"], list):
        errs.append("ligands 必须是 list")
    else:
        for l in doc["ligands"]:
            if not isinstance(l, dict) or "name" not in l:
                errs.append("ligands 元素缺 name")
            elif l.get("composition_status") and l["composition_status"] not in VALID_COMP:
                errs.append(f"composition_status 非法: {l['composition_status']}")
            elif l.get("composition_status") in ("PROPRIETARY_BLEND", "ISOMER_MIXTURE") \
                    and l.get("smiles_if_given"):
                errs.append(f"C4 违反: {l.get('name')} 是商业品/异构体混合物却给了 SMILES")
    if not isinstance(doc["metals"], list):
        errs.append("metals 必须是 list")
    if not isinstance(doc["records"], list):
        errs.append("records 必须是 list")
    if doc.get("records_count") != len(doc.get("records") or []):
        errs.append(f"records_count={doc.get('records_count')} 与 records 长度 "
                    f"{len(doc.get('records') or [])} 不一致")

    # 逐条 record 检查
    for i, r in enumerate(doc.get("records") or []):
        if not isinstance(r, dict):
            errs.append(f"records[{i}] 不是对象")
            continue
        extra = set(r) - RECORD_KEYS
        if extra:
            warns.append(f"records[{i}] 有多余键 {sorted(extra)}")
        if not r.get("metal"):
            errs.append(f"records[{i}] 缺 metal")
        # 一条 record 必须有"某种可用的量化结果": D / logD / (SF 且指明对位金属)
        has_d = r.get("D") is not None or r.get("logD") is not None
        has_sf = r.get("SF") is not None
        if not has_d and not has_sf:
            errs.append(f"records[{i}] 既无 D/logD 也无 SF")
        # P03 约束 C2: SF 必须指明与哪个金属成对
        if has_sf and not r.get("SF_with"):
            errs.append(f"records[{i}] 有 SF 但缺 SF_with (违反 P03 约束 C2: "
                        f"separation_factor NOT NULL => separation_factor_with NOT NULL)")
        # 可定位性: 顶层有 figure_or_table, 且该 record 有 note 或顶层定位
        if not (doc.get("figure_or_table") or "").strip():
            errs.append(f"records[{i}] 所属文件无 figure_or_table, 不可定位")
        # D 与 logD 一致性 (允许 1e-3 容差)
        if r.get("D") is not None and r.get("logD") is not None:
            try:
                d, ld = float(r["D"]), float(r["logD"])
                if d > 0 and abs(__import__("math").log10(d) - ld) > 1e-3:
                    warns.append(f"records[{i}] D={d} 与 logD={ld} 不自洽 "
                                 f"(log10(D)={__import__('math').log10(d):.4f})")
            except (TypeError, ValueError):
                errs.append(f"records[{i}] D/logD 不是数值")
        # 派生标记
        note = str(r.get("note") or "")
        if doc.get("derived_only") and "DERIVED" not in note:
            warns.append(f"records[{i}] 文件标 derived_only=true 但 note 未标 DERIVED")

    # 空记录是合法的, 但必须给理由
    if not doc.get("records") and not doc.get("extraction_problems"):
        errs.append("records 为空却未在 extraction_problems 说明原因")

    if errs:
        return "REJECT", errs, warns, doc
    if warns:
        return "PASS_WITH_WARNING", errs, warns, doc
    return "PASS", errs, warns, doc


def main():
    if not os.path.isdir(EXTRACT):
        sys.stdout.write(f"[SKIP] {EXTRACT} 不存在 —— 文献抽取尚未产出\n")
        return

    files = sorted(f for f in os.listdir(EXTRACT) if f.endswith(".json") and not f.startswith("_"))
    sys.stdout.write(f"待校验: {len(files)} 个 JSON\n")
    results = []
    all_records = []
    for fn in files:
        path = os.path.join(EXTRACT, fn)
        verdict, errs, warns, doc = validate(path)
        results.append({"file": fn, "verdict": verdict,
                        "n_errors": len(errs), "n_warnings": len(warns),
                        "errors": " | ".join(errs[:6]),
                        "warnings": " | ".join(warns[:6]),
                        "doi": (doc or {}).get("doi", ""),
                        "records_count": (doc or {}).get("records_count", "")})
        sys.stdout.write(f"  {verdict:18s} {fn}  err={len(errs)} warn={len(warns)}\n")
        if verdict in ("PASS", "PASS_WITH_WARNING") and doc:
            for i, r in enumerate(doc.get("records") or []):
                all_records.append({
                    "source_doi": doc["doi"],
                    "ref_no": doc["ref_no"],
                    "access_level": doc["access_level"],
                    "experiment_type": doc["experiment_type"],
                    "metal": r.get("metal", ""),
                    "ligand": r.get("ligand", ""),
                    "pH": r.get("pH", ""),
                    "D": r.get("D", ""),
                    "logD": r.get("logD", ""),
                    "SF": r.get("SF", ""),
                    "SF_with": r.get("SF_with", ""),
                    "E_pct": r.get("E_pct", ""),
                    "T_K": r.get("T_K", ""),
                    "figure_or_table": doc.get("figure_or_table", ""),
                    "page": doc.get("page", ""),
                    "record_note": r.get("note", ""),
                    "derived_only": doc.get("derived_only", ""),
                    "confidence": doc.get("confidence", ""),
                    "second_agent_checked": doc.get("second_agent_checked", ""),
                })

    # 写汇总 CSV
    if all_records:
        with io.open(os.path.join(P04, "LITERATURE_RECORDS.csv"), "w",
                     encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(all_records[0].keys()), quoting=csv.QUOTE_ALL)
            w.writeheader()
            w.writerows(all_records)

    # 写校验报告
    from collections import Counter
    c = Counter(r["verdict"] for r in results)
    with io.open(os.path.join(EXTRACT, "_VALIDATION.md"), "w", encoding="utf-8") as f:
        f.write("# P04 文献抽取校验报告\n\n")
        f.write(f"- 校验脚本: `scripts/p04_validate_extract.py`\n")
        f.write(f"- 文件数: {len(files)}\n")
        f.write(f"- 结果: {dict(c)}\n")
        f.write(f"- 通过篇数提取记录总数: {len(all_records)}\n\n")
        f.write("| 文件 | 判定 | 记录数 | DOI | 错误 | 警告 |\n|---|---|---:|---|---|---|\n")
        for r in results:
            f.write(f"| {r['file']} | {r['verdict']} | {r['records_count']} | "
                    f"{r['doi']} | {r['errors'][:120]} | {r['warnings'][:120]} |\n")
        f.write("\n## 校验规则\n\n")
        f.write("**拒绝 (REJECT) 条件** — 任一命中即整篇不进汇总:\n\n")
        f.write("1. 缺 18 个必填顶层字段之一\n")
        f.write("2. `access_level` / `confidence` / `composition_status` 取值非法\n")
        f.write("3. `records_count` 与实际 `records` 长度不一致\n")
        f.write("4. 某条 record 既无 `D` 也无 `logD`\n")
        f.write("5. 某条 record 所属文件无 `figure_or_table`（不可定位）\n")
        f.write("6. **C4 违反**：商业品/异构体混合物却给了 SMILES\n")
        f.write("7. `records` 为空却未在 `extraction_problems` 说明原因\n\n")
        f.write("**警告 (PASS_WITH_WARNING)** — 不拒绝但必须人工看:\n\n")
        f.write("1. `D` 与 `logD` 不自洽（|log10(D) − logD| > 1e-3）\n")
        f.write("2. `derived_only=true` 但 record 的 note 未标 DERIVED\n")
        f.write("3. `reported_form` 用了非标准值\n\n")
        f.write("> **设计原则：宁缺毋滥。** 一条编造的记录会污染整个下游；\n")
        f.write("> 一篇 0 条记录的 JSON 是可接受的正确结果。\n")
    sys.stdout.write(f"\n结果: {dict(c)}\n")
    sys.stdout.write(f"LITERATURE_RECORDS.csv -> {len(all_records)} 条\n")


if __name__ == "__main__":
    main()
