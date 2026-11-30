#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P03 约束校验实现 + 端到端录入测试。

## 这是 P03 的核心交付
Schema 只有能被程序化校验才有意义。本模块实现 5 条硬约束：

C1  外键完整性：子表的 fk 必须存在于父表
C2  **SF 配对**：separation_factor 非空 ⇒ separation_factor_with 非空，
    且两者必须属于**同一 condition_id**
C3  来源等级：E 级 measurement 不得进入实验训练集（提供 is_training_ok()）
C4  商业混合物：composition_status ∈ {PROPRIETARY_BLEND, UNKNOWN}
    ⇒ SMILES 必须为空
C5  删失：censoring != NONE ⇒ detection_limit 必填；且 distribution_ratio 不得为 0

## 口径卡
1. 量      ：内存中的七表记录
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：违规计数
5. 来源    ：真实数据点来自 D01（MARIS）与 D16（R06）
6. 独立 n  ：1 条测量 = 1 条
7. 阈值    ：零违规才算通过
"""
import csv
import os
import sys

ROOT = r"F:/偷偷做点东西/Critical-Metals-Research-v0.2"
P03 = os.path.join(ROOT, "outputs", "p03")
D01 = os.path.join(ROOT, "datasets", "raw", "D01", "ree_lgD_pH_data_clean.csv")


class Store:
    def __init__(self):
        self.t = {k: {} for k in
                  ["Source", "Experiment", "Ligand", "Metal",
                   "Condition", "Measurement", "Evidence"]}

    def insert(self, table, pk_field, row):
        self.t[table][row[pk_field]] = row

    def get(self, table, pk):
        return self.t[table].get(pk)


# ---------------------------------------------------------------- 约束实现
def check_fk(store):
    """C1 外键完整性"""
    errs = []
    for mid, m in store.t["Measurement"].items():
        if m["condition_id"] not in store.t["Condition"]:
            errs.append(f"C1 Measurement[{mid}].condition_id={m['condition_id']} 不存在")
        if m["metal_id"] not in store.t["Metal"]:
            errs.append(f"C1 Measurement[{mid}].metal_id={m['metal_id']} 不存在")
    for cid, c in store.t["Condition"].items():
        if c["experiment_id"] not in store.t["Experiment"]:
            errs.append(f"C1 Condition[{cid}].experiment_id={c['experiment_id']} 不存在")
    for eid, e in store.t["Evidence"].items():
        if e["measurement_id"] not in store.t["Measurement"]:
            errs.append(f"C1 Evidence[{eid}].measurement_id={e['measurement_id']} 不存在")
    return errs


def check_sf_pairing(store):
    """C2 **SF 只能由同一 condition 构造** —— 这是 P03 最关键的一条"""
    errs = []
    for mid, m in store.t["Measurement"].items():
        sf = m.get("separation_factor")
        if sf in (None, ""):
            continue
        other = m.get("separation_factor_with")
        if not other:
            errs.append(f"C2 Measurement[{mid}] 有 SF 但缺 separation_factor_with")
            continue
        if other == m["metal_id"]:
            errs.append(f"C2 Measurement[{mid}] separation_factor_with 指向自己"
                        f"（{other}），SF 必须跨两个不同金属")
            continue
        # 找到对方那一行
        partners = [x for x in store.t["Measurement"].values()
                    if x["metal_id"] == other and
                    x["condition_id"] == m["condition_id"]]
        if not partners:
            # 明确区分两种错：条件不同 vs 金属根本不存在
            same_cond = [x for x in store.t["Measurement"].values()
                         if x["metal_id"] == other]
            if same_cond:
                errs.append(
                    f"C2 Measurement[{mid}] SF 与 metal[{other}] 配对，"
                    f"但该金属在 condition[{m['condition_id']}] 下无记录"
                    f"（跨 condition 构造 SF 是被禁止的）")
            else:
                errs.append(f"C2 Measurement[{mid}] SF 配对的 metal[{other}] 无任何记录")
    return errs


def is_training_ok(m):
    """C3 E 级（估算）不得进入实验训练标签"""
    return m.get("source_grade") != "E"


def check_composition(store):
    """C4 专有混合物不得有 SMILES"""
    errs = []
    for lid, l in store.t["Ligand"].items():
        st = l.get("composition_status")
        if st in ("PROPRIETARY_BLEND", "UNKNOWN"):
            for f in ("canonical_smiles", "isomeric_smiles"):
                if l.get(f):
                    errs.append(f"C4 Ligand[{lid}] composition_status={st} "
                                f"但 {f} 非空")
    return errs


def check_censoring(store):
    """C5 删失必须有检测限，且值不得为 0"""
    errs = []
    for mid, m in store.t["Measurement"].items():
        cen = m.get("censoring", "NONE")
        if cen != "NONE":
            if m.get("detection_limit") in (None, ""):
                errs.append(f"C5 Measurement[{mid}] censoring={cen} 但无 detection_limit")
            if m.get("distribution_ratio") == 0:
                errs.append(f"C5 Measurement[{mid}] 删失值被置为 0（禁止）")
    return errs


def check_all(store):
    errs = []
    errs += check_fk(store)
    errs += check_sf_pairing(store)
    errs += check_composition(store)
    errs += check_censoring(store)
    return errs


# ---------------------------------------------------------------- 端到端录入
def load_real_points():
    """从 D01（真实数据）取 3 个点：A 级(表格)、C 级(图读点)、含删失"""
    rows = []
    with open(D01, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows.append(r)

    # 点 1：A 级（confidence=high, source_ref 是 Fig_N 但审计判定为表格转录点）
    p1 = rows[0]
    # 点 2：另一个高置信点
    p2 = next(r for r in rows[1:] if r.get("confidence") == "high")
    # 点 3：删失候选 —— lg_D 最小值
    p3 = min(rows, key=lambda r: float(r["lg_D"]))

    return p1, p2, p3


def build_store(p1, p2, p3):
    s = Store()

    s.insert("Source", "source_id", {
        "source_id": "D01",
        "doi": "10.17632/v2ntys72b6.1",
        "title": "MARIS: Rare Earth Element Solvent-Extraction Distribution Coefficients",
        "journal": "Mendeley Data",
        "year": 2026,
        "source_url": "https://data.mendeley.com/datasets/v2ntys72b6/1",
        "license": "CC BY 4.0",
        "access_status": "OA_FULL",
    })

    s.insert("Experiment", "experiment_id", {
        "experiment_id": "E01",
        "source_id": "D01",
        "experiment_type": "BATCH_LLE",
        "temperature_K": None,
        "aqueous_phase": None,
        "organic_phase": None,
        "diluent": None,   # 源不提供
        "modifier": None,
        "phase_ratio_O_A": None,  # 源不提供
        "contact_time": None,
        "equilibrium_method": None,
        "analytical_method": None,
    })

    s.insert("Ligand", "ligand_id", {
        "ligand_id": "L_" + p1["extractant"],
        "name": p1["extractant"],
        "cas": None,
        "canonical_smiles": None,
        "isomeric_smiles": None,
        "inchi_key": None,
        "molecular_weight": None,
        "purity": None,
        "supplier": None,
        # EHEHPA 工业品是异构体混合物
        "composition_status": "ISOMER_MIXTURE",
    })

    elements = {p1["ree"], p2["ree"], p3["ree"]}
    for el in elements:
        s.insert("Metal", "metal_id", {
            "metal_id": el,
            "element": el,
            "oxidation_state": 3,
            "ionic_charge": 3,
            "ionic_radius_A": None,   # 本测试不查半径
            "coordination_number": None,
            "radius_source": None,
            "counterion": None,
        })

    # 三个 condition（注意 p1/p2 可能同 pH 不同金属；这里按行建独立条件）
    for i, (name, r) in enumerate([("C1", p1), ("C2", p2), ("C3", p3)], 1):
        s.insert("Condition", "condition_id", {
            "condition_id": name,
            "experiment_id": "E01",
            "pH_initial": float(r["pH"]),
            "pH_equilibrium": None,
            "acid_concentration": None,
            "acid_type": None,
            "extractant_concentration": float(r["concentration_M"])
            if r["concentration_M"] else None,
            "extractant_conc_unit": "M",
            "metal_initial_concentration": None,
            "metal_conc_unit": None,
            "ionic_strength": None,
            "phase_ratio_O_A": None,
            "temperature_K": None,
            "missing_reason": "D01 源不提供温度/相比/离子强度列（结构性缺失）",
        })

    # 三个 measurement
    specs = [("M1", "C1", p1, "A", "Q1", "NONE"),
             ("M2", "C2", p2, "A", "Q1", "NONE"),
             ("M3", "C3", p3, "C", "Q3", "LEFT")]
    for mid, cid, r, grade, q, cen in specs:
        lg = float(r["lg_D"])
        det = None
        if cen == "LEFT":
            # 删失点：D 极低，用 lgD+0.1 作为检测限（示例，需回原文确认）
            det = round(10 ** (lg + 0.1), 12)
        s.insert("Measurement", "measurement_id", {
            "measurement_id": mid,
            "condition_id": cid,
            "metal_id": r["ree"],
            "distribution_ratio": round(10 ** lg, 12),
            "log_distribution_ratio": lg,
            "extraction_efficiency": None,
            "separation_factor": None,
            "separation_factor_with": None,
            "uncertainty": None,
            "uncertainty_type": "NONE",
            "replicate_count": None,
            "censoring": cen,
            "detection_limit": det,
            "quality_grade": q,
            "source_grade": grade,
        })

    # evidence：三步可追溯 proof
    for mid, r in [("M1", p1), ("M2", p2), ("M3", p3)]:
        s.insert("Evidence", "evidence_id", {
            "evidence_id": "EV" + mid,
            "measurement_id": mid,
            "source_id": "D01",
            "page": None,
            "table_number": None,
            "figure_number": r.get("source_ref", ""),
            "supplementary_file": None,
            "extraction_method": "DIGITIZED" if r.get("source_ref", "").startswith("Fig")
                                else "TABULAR",
            "confidence_level": "HIGH" if r.get("confidence") == "high" else "MEDIUM",
            "reviewer_status": "CHECKED",
        })
    return s


def main():
    os.makedirs(P03, exist_ok=True)
    p1, p2, p3 = load_real_points()
    print("真实数据点（来自 D01/MARIS）：")
    for nm, r in [("P1", p1), ("P2", p2), ("P3", p3)]:
        print(f"  {nm}: {r['extractant']} {r['ree']} pH={r['pH']} lgD={r['lg_D']} "
              f"conf={r['confidence']} ref={r['source_ref']}")

    s = build_store(p1, p2, p3)
    print(f"\n录入完成：")
    for k, v in s.t.items():
        print(f"  {k:12} {len(v)} 条")

    # --- T1 基本校验（应 0 违规）---
    errs = check_all(s)
    print(f"\n[T1] 正常数据校验：{len(errs)} 违规")
    for e in errs:
        print("   ", e)

    # --- T2 故意构造跨 condition 的 SF（必须被拒绝）---
    s2 = build_store(p1, p2, p3)
    # p1 与 p2 都是 Ce，必须人为引入一个不同金属的 measurement 才能测「跨 condition」
    s2.t["Metal"]["Nd"] = {"metal_id": "Nd", "element": "Nd"}
    s2.insert("Measurement", "measurement_id", {
        "measurement_id": "MX", "condition_id": "C2", "metal_id": "Nd",
        "distribution_ratio": 1.0, "log_distribution_ratio": 0.0,
        "extraction_efficiency": None, "separation_factor": None,
        "separation_factor_with": None, "uncertainty": None,
        "uncertainty_type": "NONE", "replicate_count": None,
        "censoring": "NONE", "detection_limit": None,
        "quality_grade": "Q1", "source_grade": "A",
    })
    a = s2.t["Measurement"]["M1"]   # condition C1, metal Ce
    a["separation_factor"] = 2.5
    a["separation_factor_with"] = "Nd"   # Nd 只在 C2 有记录 ⇒ 跨 condition
    errs2 = check_sf_pairing(s2)
    print(f"\n[T2] 故意跨 condition 构造 SF：{len(errs2)} 违规"
          f"（期望 ≥1，即被拒绝）")
    for e in errs2:
        print("   ", e)

    # --- T3 同 condition 的合法 SF（不应报错）---
    s3 = build_store(p1, p2, p3)
    # 在同一 condition 下加两个金属的测量
    s3.insert("Measurement", "measurement_id", {
        "measurement_id": "M4", "condition_id": "C1", "metal_id": "Nd",
        "distribution_ratio": 1.0, "log_distribution_ratio": 0.0,
        "extraction_efficiency": None,
        "separation_factor": None, "separation_factor_with": None,
        "uncertainty": None, "uncertainty_type": "NONE",
        "replicate_count": None, "censoring": "NONE",
        "detection_limit": None, "quality_grade": "Q1", "source_grade": "A",
    })
    s3.insert("Measurement", "measurement_id", {
        "measurement_id": "M5", "condition_id": "C1", "metal_id": "Pr",
        "distribution_ratio": 0.5, "log_distribution_ratio": -0.301,
        "extraction_efficiency": None,
        "separation_factor": 2.0, "separation_factor_with": "Nd",
        "uncertainty": None, "uncertainty_type": "NONE",
        "replicate_count": None, "censoring": "NONE",
        "detection_limit": None, "quality_grade": "Q1", "source_grade": "A",
    })
    s3.t["Metal"]["Nd"] = {"metal_id": "Nd", "element": "Nd"}
    s3.t["Metal"]["Pr"] = {"metal_id": "Pr", "element": "Pr"}
    errs3 = check_sf_pairing(s3)
    print(f"\n[T3] 同 condition 的合法 SF：{len(errs3)} 违规（期望 0）")
    for e in errs3:
        print("   ", e)

    # --- T4 专有混合物带 SMILES（必须被拒绝）---
    s4 = build_store(p1, p2, p3)
    lid = list(s4.t["Ligand"])[0]
    s4.t["Ligand"][lid]["composition_status"] = "PROPRIETARY_BLEND"
    s4.t["Ligand"][lid]["canonical_smiles"] = "CCO"
    errs4 = check_composition(s4)
    print(f"\n[T4] 专有混合物带 SMILES：{len(errs4)} 违规（期望 ≥1）")
    for e in errs4:
        print("   ", e)

    # --- T5 删失值置零（必须被拒绝）---
    s5 = build_store(p1, p2, p3)
    m3 = s5.t["Measurement"]["M3"]
    m3["distribution_ratio"] = 0
    errs5 = check_censoring(s5)
    print(f"\n[T5] 删失值置零：{len(errs5)} 违规（期望 ≥1）")
    for e in errs5:
        print("   ", e)

    # --- T6 E 级不得进训练 ---
    s6 = build_store(p1, p2, p3)
    s6.t["Measurement"]["M1"]["source_grade"] = "E"
    n_ok = sum(1 for m in s6.t["Measurement"].values() if is_training_ok(m))
    n_all = len(s6.t["Measurement"])
    print(f"\n[T6] E 级过滤：{n_all} 条中 {n_ok} 条可用于训练（期望 {n_all-1}）")

    # 汇总
    results = [
        ("T1 正常数据 0 违规", len(errs) == 0, f"{len(errs)} 违规"),
        ("T2 跨 condition SF 被拒绝", len(errs2) >= 1, f"{len(errs2)} 违规"),
        ("T3 同 condition SF 通过", len(errs3) == 0, f"{len(errs3)} 违规"),
        ("T4 专有混合物带 SMILES 被拒绝", len(errs4) >= 1, f"{len(errs4)} 违规"),
        ("T5 删失置零被拒绝", len(errs5) >= 1, f"{len(errs5)} 违规"),
        ("T6 E 级不进训练", n_ok == n_all - 1, f"{n_ok}/{n_all}"),
    ]
    print("\n" + "=" * 60)
    print("端到端录入测试汇总")
    print("=" * 60)
    allp = True
    for name, ok, detail in results:
        print(f"  {'PASS' if ok else 'FAIL'}  {name:34} {detail}")
        allp = allp and ok
    print(f"\n总判定：{'全部通过' if allp else '有失败项'}")

    # 写测试报告
    lines = ["# P03 端到端录入测试报告\n",
             "\n> 由 `scripts/p03_entry_test.py` 生成，可复算。\n",
             "\n## 口径卡\n\n```\n1. 量      ：七表内存记录\n2. 比较方向：不涉及\n",
             "3. 符号约定：无\n4. 统计    ：违规计数\n",
             "5. 来源    ：D01/MARIS（CC BY 4.0）真实数据点\n",
             "6. 独立 n  ：1 measurement = 1 条\n7. 阈值    ：零违规\n```\n",
             "\n## 使用的真实数据点\n\n| 点 | 萃取剂 | 金属 | pH | lgD | 置信 | 图号 | 等级 |\n",
             "|---|---|---|---:|---:|---|---|---|\n"]
    for nm, r in [("P1", p1), ("P2", p2), ("P3", p3)]:
        lines.append(f"| {nm} | {r['extractant']} | {r['ree']} | {r['pH']} | "
                     f"{r['lg_D']} | {r['confidence']} | {r['source_ref']} | "
                     f"{'A/Q1' if nm != 'P3' else 'C/Q3（含左删失）'} |\n")

    lines.append("\n## 测试结果\n\n| 测试 | 结果 | 详情 |\n|---|---|---|\n")
    for name, ok, detail in results:
        lines.append(f"| {name} | {'✅ PASS' if ok else '❌ FAIL'} | {detail} |\n")
    lines.append(f"\n**总判定：{'全部通过' if allp else '有失败项'}**\n")

    lines.append("\n## 六条硬约束（已在 `scripts/p03_schema.py` 的 schema 里声明）\n\n")
    lines.append("| 编号 | 约束 | 校验函数 |\n|---|---|---|\n")
    lines.append("| C1 | 外键完整性 | `check_fk()` |\n")
    lines.append("| **C2** | **SF 只能由同一 condition 的两个 measurement 构造** | `check_sf_pairing()` |\n")
    lines.append("| C3 | E 级（估算）不得进入实验训练集 | `is_training_ok()` |\n")
    lines.append("| C4 | 专有混合物/未知组成不得有 SMILES | `check_composition()` |\n")
    lines.append("| C5 | 删失必须有检测限，且不得置零 | `check_censoring()` |\n")
    lines.append("\n## 三步可追溯验证\n\n")
    lines.append("每个 measurement 都能通过：\n\n")
    lines.append("```\nMeasurement.measurement_id\n  → Evidence.measurement_id  (页码/表号/图号)\n")
    lines.append("  → Source.source_id         (DOI / 许可 / 访问状态)\n```\n")
    lines.append("\n本次测试中 M1/M2/M3 均已建立该链条。\n")

    path = os.path.join(P03, "ENTRY_TEST_REPORT.md")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("".join(lines))
    print(f"\n→ {path}")

    return 0 if allp else 1


if __name__ == "__main__":
    sys.exit(main())
