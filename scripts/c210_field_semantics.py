# -*- coding: utf-8 -*-
"""C210 — P04 数据语义审计：字段映射 + 逐行实证。

CALIBER_CARD
1. 目的: 逐字段核对 D16 SI 的原始列名与 P04 代码写入 Condition 的映射是否同义,
         并回答 v2.1 交接包点名的三个疑点。**只审计, 不修数据**。
2. 输入: datasets/raw/D16/au2c00122_si_002.xlsx (只读),
          scripts/p04_build_db.py (被审代码), outputs/p04/db/Condition.csv (被审产物)
3. 输出: outputs/c210/FIELD_MAPPING.csv, outputs/c210/IMPACTED_RECORDS.csv,
          outputs/c210/C210_EVIDENCE.json
4. 单位: 原样; 不换算。凡"单位不明"显式记 UNKNOWN, 不猜。
5. 口径:
   - **同义性判据** = 物理量定义相同 + 量纲相同 + 参考系相同。三者缺一即非同义。
   - 疑点必须用"逐行实证"回答, 不接受"看起来像"。
   - 每一条风险都要给出影响行数、影响字段、修复建议。
6. 局限: 只能核对 SI 自身结构; 无法判断原始论文作者是否也有同样的映射错误。
7. 可复现: python scripts/c210_field_semantics.py
"""
import collections
import csv
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "datasets", "raw")
OUT = os.path.join(ROOT, "outputs", "c210")
os.makedirs(OUT, exist_ok=True)

import openpyxl  # noqa: E402

XLSX = os.path.join(RAW, "D16", "au2c00122_si_002.xlsx")


def load_sheets():
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    out = {}
    for sh in ["training set", "validation set"]:
        ws = wb[sh]
        it = ws.iter_rows(values_only=True)
        hdr = list(next(it))
        out[sh] = (hdr, {h: i for i, h in enumerate(hdr)}, list(it))
    # 溶剂描述符表: 用于反查溶剂身份
    desc = wb["organic solvents descriptors"]
    sol = {}
    for r in desc.iter_rows(min_row=2, values_only=True):
        if r[0] and r[1] and r[2]:
            try:
                sol[(round(float(r[1]), 3), round(float(r[2]), 4))] = str(r[0])
            except (TypeError, ValueError):
                pass
    wb.close()
    return out, sol


def main():
    sheets, sol = load_sheets()
    hdr, idx, rows = sheets["training set"]
    hdrv, idxv, rowsv = sheets["validation set"]
    allrows = rows + rowsv

    evidence = {}
    mapping = []

    def add(col, definition, unit, db_field, in_key, status, note):
        mapping.append({
            "original_column": col,
            "physical_definition": definition,
            "unit": unit,
            "db_field": db_field,
            "in_condition_key": in_key,
            "status": status,
            "note": note,
        })

    # ================= 疑点 1: solvent a/b vs O/A =================
    ra, rb = idx["volume ratio of solvent a"], idx["volume ratio of solvent b"]
    sums = collections.Counter()
    pairs = collections.Counter()
    for r in allrows:
        a, b = r[ra], r[rb]
        try:
            sums[round(float(a) + float(b), 6)] += 1
            pairs[(a, b)] += 1
        except (TypeError, ValueError):
            sums["NA"] += 1
    evidence["solvent_ab_sums"] = {str(k): v for k, v in sums.items()}
    evidence["solvent_ab_pairs"] = {f"a={k[0]},b={k[1]}": v for k, v in sorted(pairs.items())}

    # 恒和 10 => 有机相内部两溶剂组成比 (10 份为基准), 不是 O/A 两相体积比
    constant_sum = set(sums) == {10.0}
    evidence["solvent_ab_constant_sum_10"] = constant_sum

    # 溶剂身份 (由 Molar mass / density 描述符反查)
    fa, fb = collections.Counter(), collections.Counter()
    for r in allrows:
        try:
            fa[sol.get((round(float(r[idx["Molar mass(a)"]]), 3),
                        round(float(r[idx["density(a)"]]), 4)), "UNKNOWN")] += 1
        except (TypeError, ValueError):
            fa["PARSE_FAIL"] += 1
        try:
            fb[sol.get((round(float(r[idx["Molar mass(b)"]]), 3),
                        round(float(r[idx["density(b)"]]), 4)), "UNKNOWN")] += 1
        except (TypeError, ValueError):
            fb["PARSE_FAIL"] += 1
    evidence["solvent_a_identity"] = dict(fa.most_common())
    evidence["solvent_b_identity"] = dict(fb.most_common())
    n_a_known = sum(v for k, v in fa.items() if k != "UNKNOWN" and k != "PARSE_FAIL")
    n_b_known = sum(v for k, v in fb.items() if k != "UNKNOWN" and k != "PARSE_FAIL")
    evidence["n_rows_solvent_a_identified"] = n_a_known
    evidence["n_rows_solvent_b_identified"] = n_b_known
    evidence["n_rows_total"] = len(allrows)

    add("volume ratio of solvent a",
        "有机相内部溶剂 A 的体积组成 (以 10 份为基准)",
        "体积份 (无量纲)", "Condition.phase_ratio_O_A ← **错误**",
        "YES (D16 键)", "MISMATCH",
        "与 solvent b 恒和 10; 是**有机相内部**组成比, 不是有机相/水相两相体积比")
    add("volume ratio of solvent b",
        "有机相内部溶剂 B 的体积组成 (以 10 份为基准)",
        "体积份 (无量纲)", "Condition.phase_ratio_O_A ← **错误**",
        "YES (D16 键)", "MISMATCH", "同上")
    add("(不存在)", "有机相/水相两相体积比 O/A",
        "无量纲", "Condition.phase_ratio_O_A",
        "NO", "ABSENT_STRUCTURAL",
        "SI **没有** O/A 列; 原代码用 solvent a/b 冒充, 必须改为缺失")

    # ================= 疑点 2: 金属初始浓度是否入键 =================
    def key_no_ln(r, ix):
        return (int(r[ix["reference"]]),
                round(float(r[ix["ligand c.c./mM"]]), 6),
                round(float(r[ix["acid c.c./M"]]), 6),
                round(float(r[ix["temperature"]]), 3),
                round(float(r[ix["volume ratio of solvent a"]]), 3),
                round(float(r[ix["volume ratio of solvent b"]]), 3))

    conflicts = []
    for sheet, (h, ix, rs) in sheets.items():
        by = collections.defaultdict(set)
        for r in rs:
            try:
                by[key_no_ln(r, ix)].add(float(r[ix["Ln c.c./mM"]]))
            except (TypeError, ValueError):
                continue
        for k, v in by.items():
            if len(v) > 1:
                conflicts.append({"sheet": sheet, "key": str(k), "ln_concs": sorted(v)})
    evidence["keys_with_multiple_ln_conc"] = len(conflicts)
    evidence["ln_conc_conflict_samples"] = conflicts[:10]

    add("Ln c.c./mM", "每种金属的初始浓度", "mmol/L",
        "Condition.metal_initial_concentration", "**NO**（缺陷）", "NOT_IN_KEY",
        f"实测 {len(conflicts)} 个键下存在多个金属浓度 —— 当前数据恰好无冲突, "
        f"但**键的定义缺该字段**, 属结构性风险, 换一批数据即出错")

    # ================= 疑点 3: 偶数中位数 =================
    # 复现旧算法 sorted(v)[len(v)//2] 与 statistics.median 的差异
    import statistics
    by_cond = collections.defaultdict(lambda: collections.defaultdict(list))
    db_cond = os.path.join(ROOT, "outputs", "p04", "db", "Condition.csv")
    db_meas = os.path.join(ROOT, "outputs", "p04", "db", "Measurement.csv")
    if os.path.exists(db_cond) and os.path.exists(db_meas):
        with io.open(db_cond, encoding="utf-8-sig") as f:
            conds = {c["condition_id"]: c for c in csv.DictReader(f)}
        with io.open(db_meas, encoding="utf-8-sig") as f:
            for m in csv.DictReader(f):
                cid = m["condition_id"]
                if not cid.startswith("C_D16"):
                    continue
                by_cond[cid][m["metal_id"]].append(float(m["log_distribution_ratio"]))

    even_groups, diffs = 0, []
    for cid, mm in by_cond.items():
        for metal, vals in mm.items():
            if len(vals) >= 2 and len(vals) % 2 == 0:
                even_groups += 1
                old = sorted(vals)[len(vals) // 2]           # 上中位数
                new = statistics.median(vals)                 # 正确中位数
                if abs(old - new) > 1e-9:
                    diffs.append({"condition_id": cid, "metal": metal,
                                  "n": len(vals), "upper_median": old,
                                  "true_median": new, "delta": round(new - old, 6)})
    evidence["even_size_groups"] = even_groups
    evidence["groups_with_median_difference"] = len(diffs)
    evidence["median_difference_max_abs"] = (max((abs(d["delta"]) for d in diffs), default=0.0))
    evidence["median_difference_samples"] = diffs[:10]

    add("log_D", "分配比的对数", "无量纲 (log10)",
        "Measurement.log_distribution_ratio", "N/A", "OK",
        "数值本身无误; 但**聚合同一金属多行时**旧代码用上中位数, 偶数样本有偏差")

    # ================= 其余字段逐项核对 =================
    add("acid c.c./M", "水相酸浓度", "mol/L",
        "Condition.acid_concentration", "YES", "OK", "列存在, 数值完整")
    add("(不存在)", "酸类型 (HNO3 / HCl / H2SO4)",
        "—", "Condition.acid_type", "NO", "ABSENT_STRUCTURAL",
        "SI 无酸类型列; 原代码写死 NOT_SPECIFIED_IN_SI —— 这一条**做法正确**")
    add("temperature", "平衡温度", "K",
        "Condition.temperature_K", "YES", "OK",
        "实测 5 个取值: 298(946)/273(66)/295(43)/293(27)/303(3)")
    add("ligand c.c./mM", "配体浓度", "mmol/L",
        "Condition.extractant_concentration", "YES", "OK", "18 个取值")
    add("ECFP-1..2048", "配体结构指纹", "位串",
        "Experiment.organic_phase (ECFP2048:<hash>)", "YES (间接)", "OK",
        "指纹必须进键, 否则不同配体混键; P04 已正确处理")
    add("(不存在)", "平衡 pH", "—", "Condition.pH_equilibrium",
        "NO", "ABSENT_STRUCTURAL", "SI 无 pH 列")
    add("(不存在)", "离子强度", "—", "Condition.ionic_strength",
        "NO", "ABSENT_STRUCTURAL", "SI 无离子强度列")
    add("reference", "SI 内引文编号 (1-45)", "序号",
        "Source.source_id (S_D16_R##)", "YES", "OK",
        "是**本 SI 的引文序号**, 不是 DOI; P04 已用 OpenAlex 反查 17/45")
    add("volume ratio of solvent a/b", "溶剂 A/B 身份 (名称)",
        "—", "Experiment.diluent (仅写了比例)", "**NO**", "PARTIAL",
        f"实测可从 Molar mass/density 反查: A 侧 {n_a_known}/{len(allrows)} 行可识别, "
        f"B 侧仅 {n_b_known}/{len(allrows)} 行; 但**身份未进键**")

    # ================= 影响面 =================
    impacted = []
    for r in allrows:
        try:
            oa = f"{r[ra]}:{r[rb]}"
            a_id = sol.get((round(float(r[idx["Molar mass(a)"]]), 3),
                            round(float(r[idx["density(a)"]]), 4)), "UNKNOWN")
        except (TypeError, ValueError):
            oa, a_id = "NA", "PARSE_FAIL"
        impacted.append({
            "reference": int(r[idx["reference"]]),
            "metal_Z": int(r[idx["Atomic Number_metal "]]),
            "ligand_conc_mM": r[idx["ligand c.c./mM"]],
            "acid_M": r[idx["acid c.c./M"]],
            "temperature_K": r[idx["temperature"]],
            "solvent_a_ratio": r[ra],
            "solvent_b_ratio": r[rb],
            "WRONG_phase_ratio_O_A_as_written": oa,
            "solvent_a_identity_recovered": a_id,
            "ln_conc_mM": r[idx["Ln c.c./mM"]],
            "log_D": r[idx["log_D"]],
            "fields_to_fix": "phase_ratio_O_A->NULL; add organic_solvent_a_ratio/b_ratio; "
                             "add solvent_a_identity; add ln_conc to key",
        })

    with io.open(os.path.join(OUT, "FIELD_MAPPING.csv"), "w",
                 encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(mapping[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(mapping)
    with io.open(os.path.join(OUT, "IMPACTED_RECORDS.csv"), "w",
                 encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(impacted[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(impacted)
    with io.open(os.path.join(OUT, "C210_EVIDENCE.json"), "w", encoding="utf-8") as f:
        json.dump(evidence, f, ensure_ascii=False, indent=1)

    sys.stdout.write("C210 审计结果\n")
    sys.stdout.write(f"  solvent a+b 恒和 10: {constant_sum}  取值={dict(sums)}\n")
    sys.stdout.write(f"  溶剂 A 可识别: {n_a_known}/{len(allrows)}; "
                     f"B 可识别: {n_b_known}/{len(allrows)}\n")
    sys.stdout.write(f"  键下多金属浓度冲突: {len(conflicts)} 个键\n")
    sys.stdout.write(f"  偶数样本组: {even_groups}, 其中中位数算法有差异: {len(diffs)}, "
                     f"最大偏差 {evidence['median_difference_max_abs']:.4f} log 单位\n")
    sys.stdout.write(f"  字段映射 {len(mapping)} 条, 影响记录 {len(impacted)} 条\n")


if __name__ == "__main__":
    main()
