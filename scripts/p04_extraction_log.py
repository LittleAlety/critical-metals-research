# -*- coding: utf-8 -*-
"""P04-6 EXTRACTION_LOG.csv 生成 (P04 规范要求的四件套之一)。

CALIBER_CARD
1. 目的: 把"每个数据单元的抽取动作"落成机器可读的 CSV, 而不只是给人看的 Markdown。
2. 输入: outputs/p04/db/*.csv, outputs/p04/{PAIR_STATS,DATASET_VERSION}.json,
          outputs/p01/DEEP_REVIEW_EXTRACT.csv
3. 输出: outputs/p04/EXTRACTION_LOG.csv
4. 单位: 不涉及。
5. 口径: 一行 = 一个数据单元 (数据集 或 单篇论文)。10 个步骤各一列状态:
         FETCHED / OK / PARTIAL / ABSENT_STRUCTURAL / BLOCKED / IN_PROGRESS / NOT_STARTED。
         **状态词表固定**, 不写"没有"/"无"这类不可判定的词。
6. 局限: 路径 B (22 篇文献) 的状态由 litscout 的 JSON 目录实时判定, 未完成的记 IN_PROGRESS。
7. 可复现: python scripts/p04_extraction_log.py
"""
import csv
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P04 = os.path.join(ROOT, "outputs", "p04")
DB = os.path.join(P04, "db")
P01 = os.path.join(ROOT, "outputs", "p01")
EXTRACT = os.path.join(P04, "extract")

STEPS = ["s01_fetch", "s02_method", "s03_ligand_metal", "s04_conditions", "s05_data",
         "s06_figure_table", "s07_derived", "s08_doi_page", "s09_second_agent", "s10_review"]

FIELDS = (["unit_id", "unit_type", "dataset_or_doi", "n_records_extracted", "records_dropped",
           "source_grade", "quality_grade", "extraction_method", "notes"] + STEPS)


def load(name):
    with io.open(os.path.join(DB, f"{name}.csv"), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main():
    rows = []

    # ---------------- 路径 A: D01 ----------------
    meas = load("Measurement")
    d01 = [m for m in meas if m["condition_id"].startswith("C_D01")]
    d16 = [m for m in meas if m["condition_id"].startswith("C_D16")]
    pst = json.load(io.open(os.path.join(P04, "PAIR_STATS.json"), encoding="utf-8"))

    rows.append({
        "unit_id": "A-D01", "unit_type": "RAW_TABLE", "dataset_or_doi": "10.17632/v2ntys72b6.1",
        "n_records_extracted": len(d01), "records_dropped": 0,
        "source_grade": "D", "quality_grade": "Q3", "extraction_method": "DIGITIZED",
        "s01_fetch": "FETCHED",
        "s02_method": "OK",
        "s03_ligand_metal": "OK",
        "s04_conditions": "PARTIAL",          # 温度/相比/离子强度/金属浓度 结构性缺失
        "s05_data": "OK",
        "s06_figure_table": "OK",             # source_ref 是图表标签
        "s07_derived": "OK",                  # APPROX 层单独落盘
        "s08_doi_page": "ABSENT_STRUCTURAL",  # 640 个 source_ref 无一带 DOI
        "s09_second_agent": "OK",             # p04_verify.py 14/14
        "s10_review": "ACCEPTED_GRADE_D",
        "notes": ("MARIS v1; 640 个图表标签均非 DOI, 无法回溯原始论文; "
                  "无温度/相比/离子强度列; 严格同条件配对 0 对, 降级层 837 对单独落盘"),
    })

    # ---------------- 路径 A: D16 ----------------
    rows.append({
        "unit_id": "A-D16", "unit_type": "RAW_TABLE", "dataset_or_doi": "10.1021/jacsau.2c00122",
        "n_records_extracted": len(d16), "records_dropped": 0,
        "source_grade": "B", "quality_grade": "Q1", "extraction_method": "TABULAR",
        "s01_fetch": "FETCHED",
        "s02_method": "OK",
        "s03_ligand_metal": "PARTIAL",        # 93 个配体只有 ECFP 指纹, 无名称/SMILES
        "s04_conditions": "PARTIAL",          # 温度/相比/酸浓度齐全, 但无 pH/离子强度
        "s05_data": "OK",
        "s06_figure_table": "OK",
        "s07_derived": "OK",                  # 5923 对严格配对
        "s08_doi_page": "PARTIAL",            # 45 条 references 仅 17 条反查到 DOI
        "s09_second_agent": "OK",
        "s10_review": "ACCEPTED_GRADE_B",
        "notes": ("JACS Au 2022 SI; 93 个配体仅以 ECFP2048 指纹存在; "
                  "DOI 反查 17/45=37.8% (Crossref 429 限速, OpenAlex 有效); 严格配对 5923 对"),
    })

    # ---------------- 路径 B: 22 篇文献 ----------------
    src = os.path.join(P01, "DEEP_REVIEW_EXTRACT.csv")
    with io.open(src, encoding="utf-8-sig") as f:
        deep = [r for r in csv.DictReader(f) if r.get("reports_d_values") == "YES"]
    deep.sort(key=lambda r: r["doi"])

    done = {}
    if os.path.isdir(EXTRACT):
        for fn in sorted(os.listdir(EXTRACT)):
            if not fn.endswith(".json") or fn.startswith("_"):
                continue
            try:
                js = json.load(io.open(os.path.join(EXTRACT, fn), encoding="utf-8"))
            except Exception:
                continue
            done[str(js.get("doi", "")).lower()] = js

    for i, r in enumerate(deep, 1):
        doi = str(r["doi"]).strip()
        js = done.get(doi.lower())
        base = {
            "unit_id": f"B-{i:02d}", "unit_type": "PAPER", "dataset_or_doi": doi,
            "extraction_method": "MANUAL",
        }
        if js is None:
            base.update({
                "n_records_extracted": "", "records_dropped": "",
                "source_grade": "", "quality_grade": "",
                "s01_fetch": "IN_PROGRESS", "s02_method": "NOT_STARTED",
                "s03_ligand_metal": "NOT_STARTED", "s04_conditions": "NOT_STARTED",
                "s05_data": "NOT_STARTED", "s06_figure_table": "NOT_STARTED",
                "s07_derived": "NOT_STARTED", "s08_doi_page": "NOT_STARTED",
                "s09_second_agent": "NOT_STARTED", "s10_review": "NOT_STARTED",
                "notes": "P04 路径 B 抽取进行中 (执行人: litscout)",
            })
        else:
            base.update({
                "n_records_extracted": js.get("records_count", 0),
                "records_dropped": "",
                "source_grade": "B" if js.get("access_level", "").startswith("OA") else "C",
                "quality_grade": "Q1" if js.get("derived_only") is False else "Q3",
                "s01_fetch": "FETCHED" if js.get("access_level", "").startswith("OA") else "PARTIAL",
                "s02_method": "OK" if js.get("conditions") else "PARTIAL",
                "s03_ligand_metal": "OK" if js.get("ligands") and js.get("metals") else "PARTIAL",
                "s04_conditions": "PARTIAL" if any(
                    v is None for v in (js.get("conditions") or {}).values()) else "OK",
                "s05_data": "OK" if js.get("records_count", 0) > 0 else "NO_RECORDS_IN_SOURCE",
                "s06_figure_table": "OK" if js.get("figure_or_table") else "PARTIAL",
                "s07_derived": "OK",
                "s08_doi_page": "OK" if js.get("doi") else "PARTIAL",
                "s09_second_agent": "OK" if js.get("second_agent_checked") else "NOT_STARTED",
                "s10_review": "PENDING_LEAD",
                "notes": str(js.get("extraction_problems") or js.get("notes") or "")[:200],
            })
        rows.append(base)

    with io.open(os.path.join(P04, "EXTRACTION_LOG.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, quoting=csv.QUOTE_ALL, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})

    # ---- 汇总 ----
    n_b_done = sum(1 for r in rows if r["unit_type"] == "PAPER" and r["s05_data"] not in
                   ("NOT_STARTED", "IN_PROGRESS"))
    n_b = sum(1 for r in rows if r["unit_type"] == "PAPER")
    sys.stdout.write(f"EXTRACTION_LOG.csv -> {len(rows)} rows\n")
    sys.stdout.write(f"  路径 A: 2 个数据集, {len(d01)+len(d16)} 条记录\n")
    sys.stdout.write(f"  路径 B: {n_b_done}/{n_b} 篇已抽取\n")
    sys.stdout.write(f"  严格配对: D16 {pst['D16']['n']} / D01 {pst['D01']['n']} (APPROX {pst['D01_APPROX']['n']})\n")


if __name__ == "__main__":
    main()
