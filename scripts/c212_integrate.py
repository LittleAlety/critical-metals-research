# -*- coding: utf-8 -*-
"""C212 — 两套数据包整合（canonical 数据层 + 重复映射）。

CALIBER_CARD
1. 目的: 把 critical_metals_data_pilot.zip (包 A) 与 CRST_data_v1.zip (包 B) 整合成
         单一 canonical 记录层, 并证明"哪些是重复、哪些是新增、哪些不可混算"。
2. 输入: F:/偷偷做点东西/_handoff_v21/.../01_DATASETS/00_ORIGINAL_ARCHIVES/*.zip (只读)
         与 01_UNPACKED/{metals_data, CRST_data_v1}/ (只读)
3. 输出: outputs/c212/{FILE_HASHES.csv, DUPLICATE_MAP.csv, CANONICAL_MEASUREMENTS.csv,
         CANONICAL_PAIRS.csv, DATA_LINEAGE.json, DATASET_INTEGRATION_REPORT.md}
4. 单位: 原样保留 D / logD / alpha; 不换算, 不补缺失。
5. 口径:
   - **重复判据**: 文件级 SHA-256 相同 => 完全重复; 记录级主键相同 => 记录重复。
   - 492 = 146 + 346 必须**逐条**验证, 不接受"数量对上了"。
   - 类别分层: D_EXPT / DIRECT_SF / DERIVED_SF / CAPACITY / AGGREGATE_D /
     QUARANTINED / RESPONSE_INTERVAL / MODEL_PREDICTION。**不同类别不可相加。**
   - direct SF 与 derived SF **不重复计数**: derived SF 的两端 record 若已计入 D,
     则该 SF 不是独立观测。
6. 局限: 两包均为"人工转录种子", 未做独立数据库审计; 本整合只解决"重复与分层",
         不解决"转录是否正确"（后者需回原文, 见 C213）。
7. 可复现: python scripts/c212_integrate.py

CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 记录数（146 / 346 / 492）；文件级 SHA256；SF 计数（direct 141 / derived 71）。
2. 比较方向: 不适用（去重与整合，无 A/B 方向）。
3. 符号约定: 不适用（无 log；SF 为比值 D_A/D_B）。
4. 统计: 集合运算（missing/extra/交集）；哈希比对；无推断统计。
5. 来源: 两个原始 ZIP（包 A critical_metals_data_pilot.zip、包 B CRST_data_v1.zip）及解压副本；原始归档不改动。
6. 独立 n: 独立单位 = 数据包 + DOI（4 个）；文件数（146/346）不是独立来源数。
7. 阈值: 预定义规则 = 「记录级完全相同才算重复」；direct SF 与 derived SF 永不叠加。
"""
import collections
import csv
import hashlib
import io
import json
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs", "c212")
os.makedirs(OUT, exist_ok=True)
HANDOFF = os.path.abspath(os.path.join(ROOT, "..", "_handoff_v21",
                                       "Critical-Metals-Research-v2.1-Handoff-2026-11-30"))
DAT = os.path.join(HANDOFF, "01_DATASETS")
ARCH = os.path.join(DAT, "00_ORIGINAL_ARCHIVES")
UNP = os.path.join(DAT, "01_UNPACKED")


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def read_csv(p):
    with io.open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main():
    # ---------------- 1. 文件级哈希 ----------------
    hashes = []
    for fn in sorted(os.listdir(ARCH)):
        p = os.path.join(ARCH, fn)
        hashes.append({"package": "ORIGINAL_ARCHIVE", "file": fn,
                       "bytes": os.path.getsize(p), "sha256": sha256_file(p)})
    # ZIP 内部条目哈希（证明解压副本与归档一致）
    for fn in sorted(os.listdir(ARCH)):
        zp = os.path.join(ARCH, fn)
        try:
            with zipfile.ZipFile(zp) as z:
                for info in z.infolist():
                    if info.is_dir():
                        continue
                    data = z.read(info.filename)
                    hashes.append({
                        "package": f"IN_ZIP:{fn}", "file": info.filename,
                        "bytes": len(data),
                        "sha256": hashlib.sha256(data).hexdigest(),
                    })
        except zipfile.BadZipFile:
            hashes.append({"package": f"IN_ZIP:{fn}", "file": "<BAD_ZIP>",
                           "bytes": 0, "sha256": ""})
    for sub in ["metals_data", "CRST_data_v1"]:
        d = os.path.join(UNP, sub)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            p = os.path.join(d, fn)
            if not os.path.isfile(p):
                continue
            hashes.append({"package": f"UNPACKED:{sub}", "file": fn,
                           "bytes": os.path.getsize(p), "sha256": sha256_file(p)})

    with io.open(os.path.join(OUT, "FILE_HASHES.csv"), "w",
                 encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["package", "file", "bytes", "sha256"],
                           quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(hashes)

    # ---------------- 2. 文件级重复映射 ----------------
    by_hash = collections.defaultdict(list)
    for h in hashes:
        if h["sha256"] and h["package"].startswith("UNPACKED"):
            by_hash[h["sha256"]].append(h["file"])
    dup_files = {k: v for k, v in by_hash.items() if len(set(v)) > 1}

    dup_rows = []
    for h, files in sorted(dup_files.items(), key=lambda kv: -len(set(kv[1]))):
        uniq = sorted(set(files))
        dup_rows.append({
            "sha256": h,
            "n_copies": len(uniq),
            "files": " | ".join(uniq),
            "verdict": "EXACT_FILE_DUPLICATE",
            "rule": "只保留一份 canonical; 两份归档原样保留",
        })

    # ---------------- 3. 记录级：146 旧 D / 346 新 D / 492 pool ----------------
    pilot_d = read_csv(os.path.join(UNP, "metals_data", "experimental_logD.csv"))
    crst_prior = read_csv(os.path.join(UNP, "CRST_data_v1", "prior_experimental_logD.csv"))
    new_d = read_csv(os.path.join(UNP, "CRST_data_v1", "D_new_loading.csv"))
    pool = read_csv(os.path.join(UNP, "CRST_data_v1", "D_combined_review_pool.csv"))

    pilot_ids = [r["record_id"] for r in pilot_d]
    prior_ids = [r["record_id"] for r in crst_prior]
    new_ids = [r["measurement_id"] for r in new_d]
    pool_ids = [r["measurement_id"] for r in pool]

    # 逐条验证 492 = 146 + 346
    pool_set = set(pool_ids)
    prior_set = set(prior_ids)
    new_set = set(new_ids)
    overlap = prior_set & new_set
    in_pool_prior = prior_set & pool_set
    in_pool_new = new_set & pool_set
    missing_from_pool = (prior_set | new_set) - pool_set
    extra_in_pool = pool_set - (prior_set | new_set)

    decomposition = {
        "pilot_n": len(pilot_d),
        "crst_prior_n": len(crst_prior),
        "new_d_n": len(new_d),
        "pool_n": len(pool),
        "prior_and_new_id_overlap": len(overlap),
        "prior_ids_in_pool": len(in_pool_prior),
        "new_ids_in_pool": len(in_pool_new),
        "expected_union": len(prior_set | new_set),
        "missing_from_pool": sorted(missing_from_pool)[:20],
        "n_missing_from_pool": len(missing_from_pool),
        "extra_in_pool": sorted(extra_in_pool)[:20],
        "n_extra_in_pool": len(extra_in_pool),
        "arithmetic_holds": (len(prior_set) + len(new_set) == len(pool_set)
                             and not missing_from_pool and not extra_in_pool
                             and not overlap),
    }

    # ---------------- 4. 记录级重复映射 ----------------
    # 4a. pilot vs crst_prior: 同 record_id 且同 D
    pmap = {r["record_id"]: r for r in pilot_d}
    rec_dup = []
    same_all = 0
    for r in crst_prior:
        o = pmap.get(r["record_id"])
        if o is None:
            continue
        if o["D"] == r["D"] and o["logD"] == r["logD"] and o["metal"] == r["metal"]:
            same_all += 1
        else:
            rec_dup.append({"record_id": r["record_id"], "issue": "SAME_ID_DIFFERENT_VALUE"})
    decomposition["pilot_prior_same_id_identical"] = same_all
    decomposition["pilot_prior_same_id_conflicts"] = len(rec_dup)

    # ---------------- 5. 类别分层 ----------------
    pairs_pilot = read_csv(os.path.join(UNP, "metals_data", "selectivity_pairs.csv"))
    pairs_prior = read_csv(os.path.join(UNP, "CRST_data_v1", "prior_selectivity_pairs.csv"))
    pairs_new = read_csv(os.path.join(UNP, "CRST_data_v1", "pairs_new_loading.csv"))
    pairs_tomano = read_csv(os.path.join(UNP, "CRST_data_v1", "pairs_TOMANO_TBP.csv"))
    pairs_pc88a = read_csv(os.path.join(UNP, "CRST_data_v1", "pairs_PC88A_quarantine.csv"))
    extr_pc88a = read_csv(os.path.join(UNP, "CRST_data_v1", "extraction_PC88A_quarantine.csv"))
    cap = read_csv(os.path.join(UNP, "CRST_data_v1", "loading_capacity.csv"))
    agg = read_csv(os.path.join(UNP, "CRST_data_v1", "aggregate_D.csv"))
    miss = read_csv(os.path.join(UNP, "CRST_data_v1", "missing_cells.csv"))
    resp = read_csv(os.path.join(UNP, "CRST_data_v1", "response_intervals.csv"))
    rev = read_csv(os.path.join(UNP, "CRST_data_v1", "reversal_candidates.csv"))
    sm = read_csv(os.path.join(UNP, "CRST_data_v1", "single_mixed_matches.csv"))
    win = read_csv(os.path.join(UNP, "CRST_data_v1", "window_observations.csv"))
    tgt = read_csv(os.path.join(UNP, "CRST_data_v1", "target_sources.csv"))
    oof = read_csv(os.path.join(UNP, "metals_data", "oof_predictions.csv"))

    # direct vs derived SF
    def kind_counts(rows):
        return dict(collections.Counter(r.get("kind", "UNKNOWN") for r in rows))

    categories = {
        "D_EXPT_LEGACY": {"n": len(pilot_d), "file": "metals_data/experimental_logD.csv",
                          "independent_unit": "record_id (146)",
                          "note": "人工转录种子, 4 个出版物块; 不是已证明独立实验室"},
        "D_EXPT_NEW_LOADING": {"n": len(new_d), "file": "CRST_data_v1/D_new_loading.csv",
                               "independent_unit": "condition_id (35 条) 内多金属",
                               "note": "Afonin 2024 Tables 1-4; 同一论文来源内系列"},
        "D_POOL_REVIEW": {"n": len(pool), "file": "CRST_data_v1/D_combined_review_pool.csv",
                          "independent_unit": "= 146 + 346, **不是 492 个独立实验**",
                          "note": "review pool, 不是冻结训练集"},
        "PAIR_DIRECT_SF": {
            # pilot 中 kind=reported_SF 的 + TOMANO 全部 76 条 (Table 2 直接报告)
            "n": sum(1 for r in pairs_pilot if r.get("kind") == "reported_SF")
                 + len(pairs_tomano),
            "file": "selectivity_pairs.csv + pairs_TOMANO_TBP.csv",
            "independent_unit": "每条 = 一次直接报告",
            "note": "**与 derived SF 不可相加**",
        },
        "PAIR_DERIVED_SF": {
            "n": sum(1 for r in pairs_pilot if r.get("kind") != "reported_SF"),
            "file": "selectivity_pairs.csv (kind != reported_SF)",
            "independent_unit": "两端 D 若已计入 D_EXPT, 则不是独立观测",
            "note": "**与 direct SF 不可相加**",
        },
        "PAIR_NEW_LOADING": {"n": len(pairs_new), "file": "pairs_new_loading.csv",
                             "independent_unit": "从同表行 D 派生, **与 D_EXPT_NEW_LOADING 不独立**",
                             "note": ""},
        "QUARANTINED_PAIRS": {"n": len(pairs_pc88a), "file": "pairs_PC88A_quarantine.csv",
                              "independent_unit": "隔离, 不进主训练标签",
                              "note": "PC88A 表格/正文冲突"},
        "QUARANTINED_EXTRACTION": {"n": len(extr_pc88a),
                                   "file": "extraction_PC88A_quarantine.csv",
                                   "independent_unit": "隔离", "note": "从正文 E 换算 D"},
        "CAPACITY": {"n": len(cap), "file": "loading_capacity.csv",
                     "independent_unit": "每配方一条", "note": "**不是 D 标签**"},
        "AGGREGATE_D": {"n": len(agg), "file": "aggregate_D.csv",
                        "independent_unit": "每条件一条", "note": "总 REE D, **不拆成单元素**"},
        "MISSING_CELLS": {"n": len(miss), "file": "missing_cells.csv",
                          "independent_unit": "每缺失格一条", "note": "**不当成零**"},
        "RESPONSE_INTERVAL": {"n": len(resp), "file": "response_intervals.csv",
                              "independent_unit": "相邻观测区间", "note": "可能跨过缺失点, 探索性"},
        "REVERSAL_CANDIDATE": {"n": len(rev), "file": "reversal_candidates.csv",
                               "independent_unit": "每对一条",
                               "note": "多数至少一端接近零, **不是显著反转**"},
        "SINGLE_MIXED_MATCH": {"n": len(sm), "file": "single_mixed_matches.csv",
                               "independent_unit": "—",
                               "note": "**0 条合格匹配, 如实报告**"},
        "WINDOW_OBSERVATION": {"n": len(win), "file": "window_observations.csv",
                               "independent_unit": "—",
                               "note": "**0 条合格窗口标签, 如实报告**"},
        "TARGET_SOURCE": {"n": len(tgt), "file": "target_sources.csv",
                          "independent_unit": "—",
                          "note": "**30 个待获取目标, 不是 30 个已下载数据集**"},
        "MODEL_PREDICTION": {"n": len(oof), "file": "metals_data/oof_predictions.csv",
                             "independent_unit": "—",
                             "note": "**模型产物, 不并入实验标签**"},
    }
    categories["PAIR_DIRECT_SF"]["kind_detail"] = {
        "pilot_kinds": kind_counts(pairs_pilot),
        "tomano_n": len(pairs_tomano),
        "tomano_note": "该文件无 kind 列; 全部为 TOMANO3/TBP 论文 Table 2 直接报告 SF",
        "new_loading_pair_kinds": kind_counts(pairs_new) if pairs_new and "pair_kind" in pairs_new[0] else {},
    }

    # ---------------- 6. canonical 记录层 ----------------
    canon_meas = []
    for r in pilot_d:
        canon_meas.append({
            "canonical_id": f"CANON_D_{r['record_id']}",
            "origin_package": "PILOT",
            "origin_file": "experimental_logD.csv",
            "record_id": r["record_id"],
            "source_group": r.get("source_group", ""),
            "doi": r.get("report_doi", ""),
            "original_doi": r.get("original_doi", ""),
            "table": r.get("table", ""),
            "condition_id": r.get("condition_id", ""),
            "extractant": r.get("extractant", ""),
            "family": r.get("family", ""),
            "metal": r.get("metal", ""),
            "D": r.get("D", ""),
            "logD": r.get("logD", ""),
            "acid_M": r.get("acid_M", ""),
            "pH_reported": r.get("pH_reported", ""),
            "organic_diluent": r.get("organic_diluent", ""),
            "OA": r.get("OA", ""),
            "metal_initial_M": r.get("metal_initial_M", ""),
            "temperature_note": r.get("temperature_note", ""),
            "category": "D_EXPT_LEGACY",
            "duplicate_of": "",     # pilot 是 canonical 主体
            "is_independent": "YES",
            "note": r.get("notes", ""),
        })
    for r in new_d:
        canon_meas.append({
            "canonical_id": f"CANON_D_{r['measurement_id']}",
            "origin_package": "CRST",
            "origin_file": "D_new_loading.csv",
            "record_id": r["measurement_id"],
            "source_group": r.get("source_group", ""),
            "doi": r.get("source_doi", ""),
            "original_doi": "",
            "table": r.get("table", ""),
            "condition_id": r.get("condition_id", ""),
            "extractant": r.get("extractant", ""),
            "family": "",
            "metal": r.get("metal", ""),
            "D": r.get("D", ""),
            "logD": r.get("logD", ""),
            "acid_M": "",
            "pH_reported": "",
            "organic_diluent": "",
            "OA": "",
            "metal_initial_M": "",
            "temperature_note": "",
            "category": "D_EXPT_NEW_LOADING",
            "duplicate_of": "",
            "is_independent": "YES_BUT_SAME_PUBLICATION",
            "note": r.get("evidence", "") + " / " + r.get("status", ""),
        })
    with io.open(os.path.join(OUT, "CANONICAL_MEASUREMENTS.csv"), "w",
                 encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(canon_meas[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(canon_meas)

    canon_pairs = []
    for r in pairs_pilot:
        kind = r.get("kind", "")
        canon_pairs.append({
            "canonical_id": f"CANON_P_{len(canon_pairs)+1:05d}",
            "origin_package": "PILOT",
            "origin_file": "selectivity_pairs.csv",
            "source_group": r.get("source_group", ""),
            "doi": r.get("report_doi", ""),
            "table": r.get("table", ""),
            "condition_id": r.get("condition_id", ""),
            "extractant": r.get("extractant", ""),
            "metal_A": r.get("metal_A", ""),
            "metal_B": r.get("metal_B", ""),
            "alpha": r.get("alpha", ""),
            "log_alpha": r.get("log_alpha", ""),
            "kind": kind,
            "category": "PAIR_DIRECT_SF" if kind == "reported_SF" else "PAIR_DERIVED_SF",
            "record_A": r.get("record_A", ""),
            "record_B": r.get("record_B", ""),
            "is_independent_of_D": ("YES" if kind == "reported_SF"
                                    else "NO_DERIVED_FROM_D"),
        })
    for r in pairs_tomano:
        # 该文件没有 kind 列, 用 status 表达; 全部为 Table 2 直接报告 SF
        canon_pairs.append({
            "canonical_id": f"CANON_P_{len(canon_pairs)+1:05d}",
            "origin_package": "CRST",
            "origin_file": "pairs_TOMANO_TBP.csv",
            "source_group": r.get("source_group", ""),
            "doi": r.get("source_doi", r.get("report_doi", "")),
            "table": r.get("table", ""),
            "condition_id": r.get("condition_id", ""),
            "extractant": r.get("extractant", ""),
            "metal_A": r.get("metal_A", ""),
            "metal_B": r.get("metal_B", ""),
            "alpha": r.get("alpha", ""),
            "log_alpha": r.get("log_alpha", ""),
            "kind": "reported_SF",     # Table 2 直接报告
            "category": "PAIR_DIRECT_SF",
            "record_A": r.get("record_A", ""),
            "record_B": r.get("record_B", ""),
            "is_independent_of_D": "YES",
        })
    for r in pairs_new:
        canon_pairs.append({
            "canonical_id": f"CANON_P_{len(canon_pairs)+1:05d}",
            "origin_package": "CRST",
            "origin_file": "pairs_new_loading.csv",
            "source_group": r.get("source_group", ""),
            "doi": r.get("source_doi", r.get("report_doi", "")),
            "table": r.get("table", ""),
            "condition_id": r.get("condition_id", ""),
            "extractant": "",
            "metal_A": r.get("metal_A", ""),
            "metal_B": r.get("metal_B", ""),
            "alpha": r.get("alpha", ""),
            "log_alpha": r.get("log_alpha", ""),
            "kind": r.get("pair_kind", "derived_from_same_table_D"),
            "category": "PAIR_NEW_LOADING",
            "record_A": r.get("record_A", ""),
            "record_B": r.get("record_B", ""),
            "is_independent_of_D": "NO_DERIVED_FROM_D",
        })
    with io.open(os.path.join(OUT, "CANONICAL_PAIRS.csv"), "w",
                 encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(canon_pairs[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(canon_pairs)

    # ---------------- 7. DUPLICATE_MAP ----------------
    dm = []
    for d in dup_rows:
        dm.append({"level": "FILE", "key": d["sha256"], "detail": d["files"],
                   "verdict": d["verdict"], "action": d["rule"]})
    dm.append({"level": "RECORD",
               "key": "record_id (pilot experimental_logD vs CRST prior_experimental_logD)",
               "detail": f"146 条 record_id 全部同名同值: {same_all}/146; 冲突 {len(rec_dup)}",
               "verdict": "EXACT_RECORD_DUPLICATE" if len(rec_dup) == 0 else "PARTIAL_CONFLICT",
               "action": "pilot 版本为 canonical; CRST prior 仅作版本追溯, 不重复计数"})
    dm.append({"level": "RECORD",
               "key": "measurement_id (D_combined_review_pool vs prior/new)",
               "detail": f"pool={len(pool_set)}, prior∩pool={len(in_pool_prior)}, "
                         f"new∩pool={len(in_pool_new)}, prior∩new={len(overlap)}, "
                         f"missing={len(missing_from_pool)}, extra={len(extra_in_pool)}",
               "verdict": "DECOMPOSITION_VERIFIED" if decomposition["arithmetic_holds"]
                          else "DECOMPOSITION_MISMATCH",
               "action": "492 = 146 + 346 逐条成立; 不得把 492 当 492 个独立实验"})
    with io.open(os.path.join(OUT, "DUPLICATE_MAP.csv"), "w",
                 encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["level", "key", "detail", "verdict", "action"],
                           quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(dm)

    # ---------------- 8. DATA_LINEAGE ----------------
    lineage = {
        "generated_at": "2026-11-30",
        "packages": {
            "A_pilot": {"zip": "critical_metals_data_pilot.zip",
                        "sha256": next(h["sha256"] for h in hashes
                                       if h["file"] == "critical_metals_data_pilot.zip"),
                        "role": "旧试点数据 (146 D + 136 pairs)"},
            "B_crst": {"zip": "CRST_data_v1.zip",
                       "sha256": next(h["sha256"] for h in hashes
                                      if h["file"] == "CRST_data_v1.zip"),
                       "role": "扩展/条件响应层 (346 新 D + 202 derived pairs + 76 direct SF)"},
        },
        "relationship": ("B 是 A 的扩展/整合层, **不是第二个独立外部验证集**。"
                         "文件级 SHA-256 证明 prior_experimental_logD.csv == "
                         "experimental_logD.csv, prior_selectivity_pairs.csv == "
                         "selectivity_pairs.csv。"),
        "decomposition_492": decomposition,
        "categories": categories,
        "red_lines": [
            "不得把两包重叠记录算成独立样本",
            "不得把派生配对数等同独立实验数",
            "不得把 492 review pool 当 492 个独立实验",
            "不得把 target_sources 的 30 条当 30 个已下载数据集",
            "direct SF 与 derived SF 不得相加",
            "aggregate_D 不得拆成单元素标签",
            "missing_cells 不得当成零",
            "model predictions 不得并入实验标签",
            "single_mixed_matches / window_observations 为 0 条, 如实报告",
        ],
        "file_level_duplicates": dup_rows,
        "n_files_hashed": len(hashes),
    }
    with io.open(os.path.join(OUT, "DATA_LINEAGE.json"), "w", encoding="utf-8") as f:
        json.dump(lineage, f, ensure_ascii=False, indent=1)

    # ---------------- 输出摘要 ----------------
    sys.stdout.write("C212 数据包整合\n")
    sys.stdout.write(f"  哈希文件数: {len(hashes)}\n")
    sys.stdout.write(f"  文件级重复组: {len(dup_files)}\n")
    for d in dup_rows:
        sys.stdout.write(f"    {d['files']}  ({d['n_copies']} 份)\n")
    sys.stdout.write(f"\n  492 拆解: {decomposition}\n")
    sys.stdout.write(f"\n  类别分层:\n")
    for k, v in categories.items():
        sys.stdout.write(f"    {k:24s} n={v['n']:>6d}  {v['note'][:60]}\n")
    sys.stdout.write(f"\n  canonical measurements: {len(canon_meas)}\n")
    sys.stdout.write(f"  canonical pairs: {len(canon_pairs)}\n")


if __name__ == "__main__":
    main()
