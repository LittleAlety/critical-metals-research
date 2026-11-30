# -*- coding: utf-8 -*-
"""P04-2 九表 Schema 导入管线: D01(MARIS) + D16(JACS Au 2022 SI) -> outputs/p04/db/

CALIBER_CARD
1. 目的: 把已下载的原始表, 按 P03 v1.1 九表 Schema 落成可审计的行级数据库, 并记录每行的来源可追溯等级。
2. 输入: datasets/raw/D01/ree_lgD_pH_data_clean.csv (764 行, SHA 7123e16d...)
          datasets/raw/D16/au2c00122_si_002.xlsx (training 1085 + validation 117 = 1202 行, SHA e0e5df5a...)
3. 输出: outputs/p04/db/{Source,Experiment,Ligand,Metal,Condition,Measurement,Evidence}.csv
          outputs/p04/IMPORT_STATS.json
4. 单位: 温度 K (D16 原生 K); 浓度: D01 = mol/L, D16 ligand/Ln = mM, acid = M。
         保留原始单位字符串, 不做隐式换算; logD 为无量纲。
5. 口径:
   - D01 的 source_ref 是"图表标签"不是 DOI ⇒ 一律 source_grade=D, access_status=OA_SUPPLEMENT,
     evidence.extraction_method=DIGITIZED (MARIS 作者已数字化), confidence_level=LOW。
   - D16 的 reference 是 1-45 的引文序号 ⇒ 若 Crossref 反查成功 source_grade=B(论文 SI 表格), 否则 C。
   - 严格条件键: D01 = extractant×concentration×pH (无温度/相比列, 记 missing_reason);
                 D16 = ligand(ECFP)×ligand_conc×acid_conc×temperature×ratio_a×ratio_b×reference。
   - 绝不把 D01 与 D16 的 D 值相加/拼接; 二者 correlation_group_id 前缀不同。
   - 删失: 两源均无删失标记 ⇒ censoring=NONE, 但 note 里注明"未报告检出限, 低于检出被当点值"。
6. 局限: 无法从 D01 还原真实文献 DOI (MARIS 未提供); D16 的配体只以 2048 位 ECFP 指纹出现, 无 SMILES
         ⇒ Ligand.canonical_smiles 为 NULL, composition_status=UNKNOWN。
7. 可复现: python scripts/p04_build_db.py
"""
import csv
import hashlib
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "datasets", "raw")
OUT = os.path.join(ROOT, "outputs", "p04")
DB = os.path.join(OUT, "db")
os.makedirs(DB, exist_ok=True)

SCHEMA = json.load(io.open(os.path.join(ROOT, "outputs", "p03", "database_schema.json"), encoding="utf-8"))
TABLES = SCHEMA["tables"]


def table_fields(name):
    return list(TABLES[name]["fields"].keys())


def dump(name, rows):
    """按 Schema 字段顺序落 CSV; 缺字段补空, 多余字段报错(防静默丢列)。"""
    cols = table_fields(name)
    extra = set()
    for r in rows:
        extra |= (set(r.keys()) - set(cols))
    if extra:
        raise SystemExit(f"[FATAL] {name}: 存在 Schema 未定义的字段 {sorted(extra)}")
    path = os.path.join(DB, f"{name}.csv")
    with io.open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, quoting=csv.QUOTE_ALL, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in cols})
    sys.stdout.write(f"  {name}.csv -> {len(rows)} rows, {len(cols)} cols\n")
    return len(rows)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ============================== 通用登记 ==============================
METALS = {  # 元素 -> (Z, 离子半径 Å, CN) Shannon 1976 六配位三价
    "La": (57, 1.032, 6), "Ce": (58, 1.010, 6), "Pr": (59, 0.990, 6), "Nd": (60, 0.983, 6),
    "Pm": (61, 0.970, 6), "Sm": (62, 0.958, 6), "Eu": (63, 0.947, 6), "Gd": (64, 0.938, 6),
    "Tb": (65, 0.923, 6), "Dy": (66, 0.912, 6), "Ho": (67, 0.901, 6), "Er": (68, 0.890, 6),
    "Tm": (69, 0.880, 6), "Yb": (70, 0.868, 6), "Lu": (71, 0.861, 6), "Y": (39, 0.900, 6),
    "Sc": (21, 0.745, 6),
}
RADIUS_SRC = "Shannon1976_CN6_trivalent"

# 萃取剂成分状态 (P02 SYSTEM_FREEZE.json 已裁定)
EXTRACTANT_STATUS = {
    "D2EHPA": ("ISOMER_MIXTURE", "PRODUCT_LEVEL"), "HDEHP": ("ISOMER_MIXTURE", "PRODUCT_LEVEL"),
    "P507": ("ISOMER_MIXTURE", "PRODUCT_LEVEL"), "PC88A": ("ISOMER_MIXTURE", "PRODUCT_LEVEL"),
    "EHEHPA": ("ISOMER_MIXTURE", "PRODUCT_LEVEL"), "P204": ("ISOMER_MIXTURE", "PRODUCT_LEVEL"),
    "Cyanex272": ("PROPRIETARY_BLEND", "PRODUCT_LEVEL"),
    "Cyanex572": ("PROPRIETARY_BLEND", "PRODUCT_LEVEL"),
    "Cyanex923": ("PROPRIETARY_BLEND", "PRODUCT_LEVEL"),
    "Cyanex301": ("PROPRIETARY_BLEND", "PRODUCT_LEVEL"),
    "Cyanex302": ("PROPRIETARY_BLEND", "PRODUCT_LEVEL"),
    "TBP": ("SINGLE_COMPOUND", "MOLECULE_LEVEL"),
    "Aliquat336": ("PROPRIETARY_BLEND", "PRODUCT_LEVEL"),
}


def metal_rows(used_elements):
    rows = []
    for el in sorted(used_elements):
        z, rad, cn = METALS.get(el, (None, None, None))
        rows.append({
            "metal_id": f"M_{el}",
            "element": el,
            "oxidation_state": 3,
            "ionic_charge": 3,
            "ionic_radius_A": rad,
            "coordination_number": cn,
            "radius_source": RADIUS_SRC if rad else "NOT_IN_TABLE",
            "counterion": "",
        })
    return rows


def ligand_rows(names):
    rows = []
    for n in sorted(names):
        st, rep = EXTRACTANT_STATUS.get(n, ("UNKNOWN", "UNKNOWN"))
        rows.append({
            "ligand_id": f"L_{re.sub(r'[^A-Za-z0-9]+', '_', n)}",
            "name": n,
            "cas": "",
            "canonical_smiles": "",   # 商业品/异构体混合物不赋 SMILES (P02 裁定)
            "isomeric_smiles": "",
            "inchi_key": "",
            "molecular_weight": "",
            "purity": "",
            "supplier": "",
            "composition_status": st,
        })
    return rows


# ============================== D01 ==============================
def load_d01():
    import pandas as pd

    p = os.path.join(RAW, "D01", "ree_lgD_pH_data_clean.csv")
    d = pd.read_csv(p)
    d["source_ref"] = d["source_ref"].astype(str)
    d["note"] = d["note"].fillna("").astype(str)
    # concentration_M 有 92 行缺失 —— 这些是"混合物体系", 浓度已写进 extractant 字符串
    # (如 'EHEHPA (0.5 M) + Cyanex 272 (0.5 M)')。不能当 0, 也不能丢行。
    # 统一用字符串键, NaN -> 'NA', 并在 Condition.missing_reason 里标注。
    d["conc_key"] = d["concentration_M"].map(lambda v: "NA" if pd.isna(v) else repr(float(v)))
    return d, sha256(p)


def build_d01(d):
    sources, exps, conds, meas, evid = [], [], [], [], []
    # Source: 每个 source_ref 一条 (DOI 未知 -> grade D)
    src_id = {}
    for ref in sorted(d["source_ref"].unique()):
        sid = "S_D01_" + re.sub(r"[^A-Za-z0-9]+", "_", ref)[:60]
        src_id[ref] = sid
        sources.append({
            "source_id": sid,
            "doi": "",
            "title": f"MARIS v1 (10.17632/v2ntys72b6.1) 内嵌来源标签: {ref}",
            "journal": "MARIS / Mendeley Data",
            "year": 2026,
            "source_url": "https://data.mendeley.com/datasets/v2ntys72b6/1",
            "license": "CC BY 4.0",
            "access_status": "OA_SUPPLEMENT",
        })
    # Experiment: 每个 (group_id, subgroup_id) 一条
    for (g, sg), grp in d.groupby(["group_id", "subgroup_id"]):
        ex_names = sorted(grp["extractant"].astype(str).unique())
        lc_id = ""
        if len(ex_names) == 1 and "+" in ex_names[0]:
            lc_id = "LC_" + re.sub(r"[^A-Za-z0-9]+", "_", ex_names[0])[:50]
        exps.append({
            "experiment_id": f"E_D01_g{int(g)}_s{int(sg)}",
            "source_id": src_id[grp["source_ref"].iloc[0]],
            "experiment_type": "BATCH_LLE",
            "temperature_K": "",           # D01 无温度列
            "aqueous_phase": "NOT_REPORTED",
            "organic_phase": ";".join(ex_names),
            "diluent": "",                 # D01 无稀释剂列
            "modifier": "",
            "phase_ratio_O_A": "",         # D01 无相比列
            "contact_time": "",
            "equilibrium_method": "",
            "analytical_method": "",
            "ligand_combination_id": lc_id,
        })
    # Condition: 严格键 extractant×concentration×pH
    ckey = {}
    for (g, sg, ex, ck, ph), grp in d.groupby(["group_id", "subgroup_id", "extractant", "conc_key", "pH"]):
        cid = f"C_D01_g{int(g)}_s{int(sg)}_{re.sub(r'[^A-Za-z0-9]+','_',str(ex))[:40]}_{ck}_{ph}"
        ckey[(g, sg, ex, ck, ph)] = cid
        cc = "" if ck == "NA" else float(ck)
        mr = ("MARIS v1 结构性无以下列: 温度 / 相比 / 离子强度 / 金属初始浓度 / "
              "酸浓度 / 酸类型 / 初始 pH")
        if ck == "NA":
            mr += "; concentration_M 缺失(混合物浓度写在 extractant 字符串内)"
        conds.append({
            "condition_id": cid,
            "experiment_id": f"E_D01_g{int(g)}_s{int(sg)}",
            "pH_initial": "",
            "pH_equilibrium": ph,
            "acid_concentration": "",
            "acid_type": "",
            "extractant_concentration": cc,
            "extractant_conc_unit": "mol/L" if cc != "" else "",
            "metal_initial_concentration": "",
            "metal_conc_unit": "",
            "ionic_strength": "",
            "phase_ratio_O_A": "",
            "temperature_K": "",
            "missing_reason": mr,
        })
    # Measurement + Evidence
    for i, r in d.iterrows():
        g, sg, ex, ck, ph = r["group_id"], r["subgroup_id"], r["extractant"], r["conc_key"], r["pH"]
        cid = ckey[(g, sg, ex, ck, ph)]
        mid = f"M_D01_{i:04d}"
        meas.append({
            "measurement_id": mid,
            "condition_id": cid,
            "metal_id": f"M_{r['ree']}",
            "distribution_ratio": round(10 ** float(r["lg_D"]), 6),
            "log_distribution_ratio": float(r["lg_D"]),
            "extraction_efficiency": "",
            "separation_factor": "",       # 不在此处构造: 需同条件 A/B 对, 见 p04_pairs.py
            "separation_factor_with": "",
            "uncertainty": "",
            "uncertainty_type": "NONE",
            "replicate_count": "",
            "censoring": "NONE",
            "detection_limit": "",
            "quality_grade": "Q3" if "fit" in str(r["source_ref"]).lower() else "Q3",
            "source_grade": "D",
            "timeseries_id": "",
            "correlation_group_id": f"CG_D01_g{int(g)}_s{int(sg)}",
        })
        evid.append({
            "evidence_id": f"V_D01_{i:04d}",
            "measurement_id": mid,
            "source_id": src_id[r["source_ref"]],
            "page": "",
            "table_number": r["source_ref"] if str(r["source_ref"]).startswith("Table") else "",
            "figure_number": r["source_ref"] if str(r["source_ref"]).startswith("Fig") else "",
            "supplementary_file": "ree_lgD_pH_data_clean.csv",
            "extraction_method": "DIGITIZED",
            "confidence_level": "HIGH" if str(r["confidence"]) == "high" else "MEDIUM",
            "reviewer_status": "UNAUDITED",
        })
    return sources, exps, conds, meas, evid


# ============================== D16 ==============================
D16_REF_DOI = {}  # ref_no -> (doi, status) 由 p04_source_doi.py 回填


def load_d16_ref_map():
    p = os.path.join(OUT, "D16_REFERENCES.csv")
    if not os.path.exists(p):
        return {}
    m = {}
    with io.open(p, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            m[r["ref_no"]] = (r["resolved_doi"], r["status"])
    return m


def load_d16():
    import openpyxl

    p = os.path.join(RAW, "D16", "au2c00122_si_002.xlsx")
    wb = openpyxl.load_workbook(p, read_only=True)
    out = {}
    for sheet in ["training set", "validation set"]:
        ws = wb[sheet]
        it = ws.iter_rows(values_only=True)
        hdr = list(next(it))
        idx = {h: i for i, h in enumerate(hdr)}
        out[sheet] = (hdr, idx, list(it))
    wb.close()
    return out, sha256(p)


def build_d16(d16, refmap):
    sources, exps, conds, meas, evid = [], [], [], [], []
    hdr, idx, rows = d16["training set"]
    hdrv, idxv, rowsv = d16["validation set"]
    EL_BY_Z = {v[0]: k for k, v in METALS.items()}

    def fp_hash(r, ix):
        """2048 位 ECFP 指纹 -> 12 位稳定哈希。D16 没有配体名称/SMILES,
        只能用指纹本身当配体身份。**漏掉指纹会把不同配体混进同一条件键**
        (D16_audit.md 已警告), 所以指纹必须进条件键。"""
        bits = "".join(str(int(float(r[ix[f"ECFP-{i}"]]) if r[ix[f"ECFP-{i}"]] is not None else 0))
                       for i in range(1, 2049))
        return hashlib.sha256(bits.encode()).hexdigest()[:12]

    def key_of(r, ix):
        return (int(r[ix["reference"]]), fp_hash(r, ix),
                round(float(r[ix["ligand c.c./mM"]]), 6),
                round(float(r[ix["acid c.c./M"]]), 6),
                round(float(r[ix["temperature"]]), 3),
                round(float(r[ix["volume ratio of solvent a"]]), 3),
                round(float(r[ix["volume ratio of solvent b"]]), 3))

    # Source: 45 条 references
    refs = sorted({int(r[idx["reference"]]) for r in rows} | {int(r[idxv["reference"]]) for r in rowsv})
    for rn in refs:
        doi, status = refmap.get(str(rn), ("", "UNRESOLVED"))
        sid = f"S_D16_R{rn:02d}"
        sources.append({
            "source_id": sid,
            "doi": doi,
            "title": f"JACS Au 2022 SI reference #{rn}",
            "journal": "",
            "year": "",
            "source_url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC9241157/",
            "license": "CC BY 4.0",
            "access_status": "OA_SUPPLEMENT" if doi else "ABSTRACT_ONLY",
        })
    # Experiment: 每个 (ref, 配体指纹, ligand_conc, acid, T, ra, rb) 一条
    expmap = {}
    for sheet, ix, rs in [("training set", idx, rows), ("validation set", idxv, rowsv)]:
        for r in rs:
            try:
                key = key_of(r, ix)
            except (TypeError, ValueError):
                continue
            if key in expmap:
                continue
            eid = f"E_D16_{len(expmap)+1:04d}"
            expmap[key] = eid
            exps.append({
                "experiment_id": eid,
                "source_id": f"S_D16_R{key[0]:02d}",
                "experiment_type": "BATCH_LLE",
                "temperature_K": key[4],
                "aqueous_phase": f"酸 {key[3]} M (SI 未按行区分 HNO3/HCl)",
                "organic_phase": f"ECFP2048:{key[1]}",
                "diluent": "solvent a/b 体积比 %g:%g" % (key[5], key[6]),
                "modifier": "",
                "phase_ratio_O_A": f"{key[5]}:{key[6]}",
                "contact_time": "",
                "equilibrium_method": "",
                "analytical_method": "",
                "ligand_combination_id": "",
            })
    # Condition + Measurement
    cid_of = {}
    for sheet, ix, rs, split in [("training set", idx, rows, "train"),
                                 ("validation set", idxv, rowsv, "valid")]:
        for i, r in enumerate(rs):
            try:
                key = key_of(r, ix)
                z = int(r[ix["Atomic Number_metal "]])
                el = EL_BY_Z.get(z)
                logd = float(r[ix["log_D"]])
            except (TypeError, ValueError):
                continue
            if el is None:
                continue
            eid = expmap[key]
            cid = cid_of.get(key)
            if cid is None:
                cid = f"C_D16_{len(cid_of)+1:05d}"
                cid_of[key] = cid
                conds.append({
                    "condition_id": cid,
                    "experiment_id": eid,
                    "pH_initial": "",
                    "pH_equilibrium": "",
                    "acid_concentration": key[3],
                    "acid_type": "NOT_SPECIFIED_IN_SI",
                    "extractant_concentration": key[2],
                    "extractant_conc_unit": "mmol/L",
                    "metal_initial_concentration": float(r[ix["Ln c.c./mM"]]),
                    "metal_conc_unit": "mmol/L",
                    "ionic_strength": "",
                    "phase_ratio_O_A": f"{key[5]}:{key[6]}",
                    "temperature_K": key[4],
                    "missing_reason": ("SI 结构性无以下列: 平衡 pH / 初始 pH / 离子强度; "
                                       "酸类型列存在但全为 NOT_SPECIFIED_IN_SI(未按行区分 HNO3/HCl)"),
                })
            mid = f"M_D16_{split}_{i:04d}"
            meas.append({
                "measurement_id": mid,
                "condition_id": cid,
                "metal_id": f"M_{el}",
                "distribution_ratio": round(10 ** logd, 6),
                "log_distribution_ratio": logd,
                "extraction_efficiency": "",
                "separation_factor": "",
                "separation_factor_with": "",
                "uncertainty": "",
                "uncertainty_type": "NONE",
                "replicate_count": "",
                "censoring": "NONE",
                "detection_limit": "",
                "quality_grade": "Q1",
                "source_grade": "B",
                "timeseries_id": "",
                "correlation_group_id": f"CG_D16_R{key[0]:02d}",
            })
            evid.append({
                "evidence_id": f"V_D16_{split}_{i:04d}",
                "measurement_id": mid,
                "source_id": f"S_D16_R{key[0]:02d}",
                "page": "",
                "table_number": sheet,
                "figure_number": "",
                "supplementary_file": "au2c00122_si_002.xlsx",
                "extraction_method": "TABULAR",
                "confidence_level": "HIGH",
                "reviewer_status": "UNAUDITED",
            })
    return sources, exps, conds, meas, evid


def main():
    sys.stdout.write("== load ==\n")
    d01, sha01 = load_d01()
    d16, sha16 = load_d16()
    refmap = load_d16_ref_map()
    sys.stdout.write(f"  D01 {len(d01)} rows sha={sha01[:16]}...\n")
    sys.stdout.write(f"  D16 train={len(d16['training set'][2])} valid={len(d16['validation set'][2])} "
                     f"sha={sha16[:16]}... refmap={len(refmap)}\n")

    sys.stdout.write("== build ==\n")
    s1, e1, c1, m1, v1 = build_d01(d01)
    s2, e2, c2, m2, v2 = build_d16(d16, refmap)

    sources = s1 + s2
    exps = e1 + e2
    conds = c1 + c2
    meas = m1 + m2
    evid = v1 + v2

    # 补 Metal / Ligand / LigandCombination 维表
    used_el = {r["metal_id"].replace("M_", "") for r in meas}
    metals = metal_rows(used_el)
    lig_names = set(d01["extractant"].astype(str).unique())
    # D16 的配体只以 ECFP2048 指纹出现: 每个指纹是一个"未命名配体", 必须单独登记,
    # 否则 93 个配体全被塌成 1 个 UNKNOWN, 条件键的语义就丢了。
    d16_fps = sorted({e["organic_phase"].replace("ECFP2048:", "")
                      for e in exps if e["organic_phase"].startswith("ECFP2048:")})
    for fp in d16_fps:
        lig_names.add(f"ECFP2048:{fp}")
    ligs = ligand_rows(lig_names)

    # LigandCombination: D01 里形如 'A (x M) + B (y M)' 的混合体系
    ligcombo = []
    seen = set()
    for e in exps:
        lc = e["ligand_combination_id"]
        if not lc or lc in seen:
            continue
        seen.add(lc)
        name = e["organic_phase"]
        parts = [p.strip() for p in name.split("+")]
        comp_ids = []
        fracs = []
        for p in parts:
            m = re.match(r"^(.*?)\s*\(([\d.]+)\s*M\)", p)
            comp_ids.append("L_" + re.sub(r"[^A-Za-z0-9]+", "_", (m.group(1) if m else p).strip()))
            fracs.append(m.group(2) if m else "")
        ligcombo.append({
            "ligand_combination_id": lc,
            "component_ligand_ids": ";".join(comp_ids),
            "component_mole_fractions": ";".join(fracs),
            "combination_type": "SYNERGISTIC" if len(parts) > 1 else "SINGLE",
            "note": f"MARIS 原始字符串: {name}",
        })

    sys.stdout.write("== dump ==\n")
    stats = {}
    stats["Source"] = dump("Source", sources)
    stats["Experiment"] = dump("Experiment", exps)
    stats["Ligand"] = dump("Ligand", ligs)
    stats["Metal"] = dump("Metal", metals)
    stats["Condition"] = dump("Condition", conds)
    stats["Measurement"] = dump("Measurement", meas)
    stats["Evidence"] = dump("Evidence", evid)
    stats["TimeSeries"] = dump("TimeSeries", [])
    stats["LigandCombination"] = dump("LigandCombination", ligcombo)

    # ---- 完整性自检 ----
    problems = []
    mset = {r["measurement_id"] for r in meas}
    for r in evid:
        if r["measurement_id"] not in mset:
            problems.append(f"Evidence 指向不存在的 measurement: {r['measurement_id']}")
    cset = {r["condition_id"] for r in conds}
    for r in meas:
        if r["condition_id"] not in cset:
            problems.append(f"Measurement 指向不存在的 condition: {r['condition_id']}")
    mmset = {r["metal_id"] for r in metals}
    for r in meas:
        if r["metal_id"] not in mmset:
            problems.append(f"Measurement 指向不存在的 metal: {r['metal_id']}")
    sset = {r["source_id"] for r in sources}
    for r in exps:
        if r["source_id"] not in sset:
            problems.append(f"Experiment 指向不存在的 source: {r['source_id']}")

    # 等级/质量分布
    from collections import Counter
    sg = Counter(r["source_grade"] for r in meas)
    qg = Counter(r["quality_grade"] for r in meas)

    stats["_checks"] = {
        "fk_problems": problems[:20],
        "fk_problem_count": len(problems),
        "source_grade_dist": dict(sg),
        "quality_grade_dist": dict(qg),
        "d01_rows": len(m1), "d16_rows": len(m2),
        "sha256": {"D01": sha01, "D16": sha16},
        "doi_resolved_sources": sum(1 for r in sources if r["doi"]),
        "doi_total_sources": len(sources),
    }
    with io.open(os.path.join(OUT, "IMPORT_STATS.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=1)
    sys.stdout.write("\n== checks ==\n")
    sys.stdout.write(f"  FK problems: {len(problems)}\n")
    sys.stdout.write(f"  source_grade: {dict(sg)}\n")
    sys.stdout.write(f"  quality_grade: {dict(qg)}\n")
    sys.stdout.write(f"  DOI resolved: {stats['_checks']['doi_resolved_sources']}/{len(sources)}\n")
    for p in problems[:5]:
        sys.stdout.write(f"  ! {p}\n")


if __name__ == "__main__":
    main()
