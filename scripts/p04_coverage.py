# -*- coding: utf-8 -*-
"""P04-4 SOURCE_COVERAGE.csv + DATASET_VERSION.json 生成。

CALIBER_CARD
1. 目的: 量化每个来源的覆盖度与缺失率, 回答 P04 验收项"A/B 级占比报告"与"缺失率量化"。
2. 输入: outputs/p04/db/*.csv, outputs/p04/PAIR_STATS.json, outputs/p04/RAW_HASH_MANIFEST.csv
3. 输出: outputs/p04/SOURCE_COVERAGE.csv, outputs/p04/MISSINGNESS.csv, outputs/p04/DATASET_VERSION.json
4. 单位: 缺失率 = 该字段为空的行数 / 该来源总行数, 以百分比表示; 不做任何填补。
5. 口径:
   - 覆盖度分三层报: 行级 / 条件级 / 金属对级。**三者不可互相替代**。
   - A/B 级占比按 Measurement 行数计, 不按论文篇数计。
   - "缺失"与"不适用"分开: 源结构性没有该列记 ABSENT_STRUCTURAL, 有列但空值记 MISSING_VALUE。
6. 局限: D01 的 source_grade 全为 D (MARIS 未给来源 DOI), 这不代表数据质量差,
         只代表"无法回溯到原始论文"。数据本身是 Q3(数字化值)。
7. 可复现: python scripts/p04_coverage.py
"""
import csv
import io
import json
import os
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P04 = os.path.join(ROOT, "outputs", "p04")
DB = os.path.join(P04, "db")


def load(name):
    with io.open(os.path.join(DB, f"{name}.csv"), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def is_blank(v):
    if v is None:
        return True
    s = str(v).strip()
    return s == "" or s in PLACEHOLDERS


# 条件字段 -> (中文标签, 在 missing_reason 里用于判定"结构性缺失"的关键词)
COND_FIELDS = [
    ("temperature_K", "温度", ["温度", "temperature"]),
    ("pH_equilibrium", "平衡 pH", ["pH"]),
    ("pH_initial", "初始 pH", ["初始 pH", "pH 列"]),
    ("acid_concentration", "酸浓度", ["酸浓度"]),
    ("acid_type", "酸类型", ["酸类型"]),
    ("extractant_concentration", "萃取剂浓度", ["萃取剂浓度", "concentration_M 缺失"]),
    ("metal_initial_concentration", "金属初始浓度", ["金属初始浓度"]),
    ("ionic_strength", "离子强度", ["离子强度", "ionic"]),
    ("phase_ratio_O_A", "相比 O/A", ["相比", "phase ratio"]),
]

# 占位字符串: 有值但不代表"该条件已知"
PLACEHOLDERS = {"NOT_SPECIFIED_IN_SI", "NOT_REPORTED", "UNKNOWN", "N/A", "NA"}


def main():
    conds = load("Condition")
    meas = load("Measurement")
    exps = load("Experiment")
    sources = load("Source")
    evid = load("Evidence")

    cond_by_id = {c["condition_id"]: c for c in conds}
    exp_by_id = {e["experiment_id"]: e for e in exps}

    # 给每条 measurement 打上来源前缀 (D01 / D16)
    def origin(cid):
        return "D01" if cid.startswith("C_D01") else "D16"

    meas_origin = defaultdict(list)
    for m in meas:
        meas_origin[origin(m["condition_id"])].append(m)

    # ---------- 行级覆盖 ----------
    rows_cov = []
    for ds in ["D01", "D16"]:
        ms = meas_origin.get(ds, [])
        if not ms:
            continue
        rows_cov.append({
            "dataset_id": ds,
            "level": "ROW",
            "metric": "measurement_rows",
            "value": len(ms),
            "denominator": len(ms),
            "pct": 100.0,
            "note": "",
        })
        sg = Counter(m["source_grade"] for m in ms)
        for g in ["A", "B", "C", "D", "E"]:
            if sg.get(g):
                rows_cov.append({
                    "dataset_id": ds, "level": "ROW", "metric": f"source_grade_{g}",
                    "value": sg[g], "denominator": len(ms),
                    "pct": round(100.0 * sg[g] / len(ms), 2), "note": "",
                })
        qg = Counter(m["quality_grade"] for m in ms)
        for g in ["Q1", "Q2", "Q3", "Q4"]:
            if qg.get(g):
                rows_cov.append({
                    "dataset_id": ds, "level": "ROW", "metric": f"quality_grade_{g}",
                    "value": qg[g], "denominator": len(ms),
                    "pct": round(100.0 * qg[g] / len(ms), 2), "note": "",
                })

    # ---------- 条件级覆盖 (缺失率量化) ----------
    miss_rows = []
    for ds in ["D01", "D16"]:
        cids = {c["condition_id"] for c in conds if origin(c["condition_id"]) == ds}
        if not cids:
            continue
        cs = [cond_by_id[c] for c in cids]
        n = len(cs)
        for field, label, keywords in COND_FIELDS:
            blank = sum(1 for c in cs if is_blank(c.get(field)))
            # 结构性缺失: Condition.missing_reason 明确提到该字段缺失
            structural = 0
            for c in cs:
                mr = str(c.get("missing_reason", ""))
                if is_blank(c.get(field)) and any(k in mr for k in keywords):
                    structural += 1
            miss_rows.append({
                "dataset_id": ds,
                "condition_field": field,
                "label_cn": label,
                "n_conditions": n,
                "n_blank": blank,
                "missing_pct": round(100.0 * blank / n, 2),
                "n_structural_absent": structural,
                "n_missing_value": blank - structural,
                "verdict": ("ABSENT_STRUCTURAL" if blank == n and structural == n else
                            ("MISSING_VALUE" if blank > 0 else "PRESENT")),
            })
            rows_cov.append({
                "dataset_id": ds, "level": "CONDITION", "metric": f"present_{field}",
                "value": n - blank, "denominator": n,
                "pct": round(100.0 * (n - blank) / n, 2),
                "note": f"缺失 {blank} 条" + (f" (其中结构性缺失 {structural})" if structural else ""),
            })

    # ---------- 金属对级覆盖 ----------
    pst = json.load(io.open(os.path.join(P04, "PAIR_STATS.json"), encoding="utf-8"))
    rows_cov.append({"dataset_id": "D16", "level": "PAIR", "metric": "strict_pairs",
                     "value": pst["D16"]["n"], "denominator": pst["n_conditions_pairable"],
                     "pct": "", "note": f"可配对条件 {pst['n_conditions_pairable']}/{pst['n_conditions_total']}"})
    rows_cov.append({"dataset_id": "D01", "level": "PAIR", "metric": "strict_pairs",
                     "value": 0, "denominator": len({c["condition_id"] for c in conds
                                                     if c["condition_id"].startswith("C_D01")}),
                     "pct": 0.0, "note": "每个 condition 内只有单一金属, 严格层 0 对"})
    rows_cov.append({"dataset_id": "D01", "level": "PAIR", "metric": "approx_pairs",
                     "value": pst["D01_APPROX"]["n"],
                     "denominator": pst["D01_APPROX"]["n_condition_keys"],
                     "pct": "", "note": "APPROX_condition 降级键, 跨 subgroup, 仅方向参考"})

    # ---------- 来源级覆盖 ----------
    src_rows = []
    by_src = defaultdict(list)
    for m in meas:
        by_src[origin(m["condition_id"])].append(m)
    for ds in ["D01", "D16"]:
        ms = by_src.get(ds, [])
        ex = [e for e in exps if e["experiment_id"].startswith(f"E_{ds}")]
        # Source 表里属于本数据集的条目 (D01 有 640 个图表标签, 但只有 191 个被 Experiment 引用)
        sids = {s["source_id"] for s in sources if s["source_id"].startswith(f"S_{ds}_")}
        s_with_doi = sum(1 for s in sources if s["source_id"] in sids and not is_blank(s["doi"]))
        metals = sorted({m["metal_id"].replace("M_", "") for m in ms})
        src_rows.append({
            "dataset_id": ds,
            "n_sources": len(sids),
            "n_sources_with_doi": s_with_doi,
            "doi_resolution_pct": round(100.0 * s_with_doi / len(sids), 2) if sids else 0.0,
            "n_experiments": len(ex),
            "n_conditions": len({m["condition_id"] for m in ms}),
            "n_measurements": len(ms),
            "n_metals": len(metals),
            "metals": ";".join(metals),
            "logD_min": round(min(float(m["log_distribution_ratio"]) for m in ms), 3),
            "logD_max": round(max(float(m["log_distribution_ratio"]) for m in ms), 3),
        })

    # ---------- 写盘 ----------
    with io.open(os.path.join(P04, "SOURCE_COVERAGE.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_cov[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows_cov)
    with io.open(os.path.join(P04, "MISSINGNESS.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(miss_rows[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(miss_rows)
    with io.open(os.path.join(P04, "SOURCE_SUMMARY.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(src_rows[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(src_rows)

    # ---------- DATASET_VERSION.json ----------
    hashes = list(csv.DictReader(io.open(os.path.join(P04, "RAW_HASH_MANIFEST.csv"), encoding="utf-8-sig")))
    ver = {
        "dataset_version": "P04-v1.0",
        "built_at": "2026-11-30",
        "schema_version": "1.1",
        "schema_tables": 9,
        "raw_files": len(hashes),
        "raw_bytes": sum(int(h["bytes"]) for h in hashes),
        "raw_hashes": {h["path"]: h["sha256"] for h in hashes},
        "tables": {k: int(v) for k, v in
                   json.load(io.open(os.path.join(P04, "IMPORT_STATS.json"), encoding="utf-8")).items()
                   if isinstance(v, int)},
        "source_summary": src_rows,
        "pair_stats": {k: v for k, v in pst.items() if k != "cross_source_top_divergence"},
        "importer": "scripts/p04_build_db.py",
        "verification": "scripts/p04_verify.py",
        "hard_constraints": [
            "D01 与 D16 绝不合并: correlation_group_id 前缀不同, 无共享 original_measurement_id",
            "D01 的 source_grade 恒为 D: MARIS 未提供来源 DOI, 不可回溯到原始论文",
            "D16 的配体只以 ECFP2048 指纹出现: 93 个指纹分别登记为 119 个 Ligand 中的未命名条目",
            "商业萃取剂 (Cyanex 系列/Aliquat 336) 永不赋 SMILES: composition_status=PROPRIETARY_BLEND",
            "删失: 两源均无删失标记, censoring=NONE 但原文可能把低于检出记为点值",
            "严格同条件配对必须同 condition_id 且 A!=B",
        ],
        "known_gaps": [
            "D01 无温度/相比/离子强度/金属初始浓度列 (结构性)",
            "D16 无 pH/离子强度列, 酸类型未按行区分 (结构性)",
            "D16 45 条引文中仅部分可反查到 DOI",
            "D01 640 个 source_ref 无一带 DOI",
        ],
    }
    with io.open(os.path.join(P04, "DATASET_VERSION.json"), "w", encoding="utf-8") as f:
        json.dump(ver, f, ensure_ascii=False, indent=1)

    sys.stdout.write(f"SOURCE_COVERAGE.csv -> {len(rows_cov)} rows\n")
    sys.stdout.write(f"MISSINGNESS.csv -> {len(miss_rows)} rows\n")
    sys.stdout.write(f"SOURCE_SUMMARY.csv -> {len(src_rows)} rows\n")
    sys.stdout.write(f"DATASET_VERSION.json -> {ver['dataset_version']}\n")
    for s in src_rows:
        sys.stdout.write(f"  {s['dataset_id']}: {s['n_sources']} sources, "
                         f"DOI {s['n_sources_with_doi']} ({s['doi_resolution_pct']}%), "
                         f"{s['n_measurements']} meas, {s['n_metals']} metals\n")
    sys.stdout.write("\n缺失率:\n")
    for r in miss_rows:
        sys.stdout.write(f"  {r['dataset_id']:4s} {r['condition_field']:30s} "
                         f"{r['missing_pct']:6.1f}%  {r['verdict']}\n")


if __name__ == "__main__":
    main()
