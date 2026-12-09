#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P03 数据结构：七表 Schema + 来源等级 + SF 配对校验 + 端到端录入测试。

## 口径卡
1. 量      ：实验数据的关系结构（来源→实验→条件→测量→证据）
2. 比较方向：不涉及
3. 符号约定：ΔlogD = logD(轻) − logD(重)
4. 统计    ：无（本阶段是结构设计 + 约束校验）
5. 来源    ：真实数据点取自 datasets/raw/D01（MARIS, CC BY 4.0）与 D16（R06）
6. 独立 n  ：1 measurement = 1 条；1 condition = 1 个配对边界
7. 阈值    ：SF 只能由同一 condition_id 下两个 measurement 构造

## 关键约束（P03 PROMPT 硬要求）
- 七表：Source / Experiment / Ligand / Metal / Condition / Measurement / Evidence
- A–E 五级来源等级；E 级（估算）绝不进入实验训练标签
- **separation_factor 必须能程序化校验**：跨 condition 构造必须被拒绝
- 3 个真实数据点端到端录入（A/B/C 级或含删失各一）
- raw/ 零修改（用哈希证明）

产物：
  outputs/p03/database_schema.json
  outputs/p03/data_dictionary.md
  outputs/p03/schema.py            （可复用的约束校验实现）
  outputs/p03/entry_test.py        （端到端录入测试）
  outputs/p03/ENTRY_TEST_REPORT.md
  outputs/p03/SCHEMA_DESIGN_RATIONALE.md
  outputs/p03/RAW_INTEGRITY.md
"""
import csv
import hashlib
import json
import os

ROOT = r"F:/偷偷做点东西/Critical-Metals-Research-v0.2"
P03 = os.path.join(ROOT, "outputs", "p03")
D01 = os.path.join(ROOT, "datasets", "raw", "D01", "ree_lgD_pH_data_clean.csv")
D16 = os.path.join(ROOT, "datasets", "raw", "D16", "au2c00122_si_002.xlsx")

SCHEMA = {
    "version": "1.0",
    "phase": "P03",
    "tables": {
        "Source": {
            "pk": "source_id",
            "fields": {
                "source_id": {"type": "TEXT", "note": "主键，如 D01 / D16 / DOI"},
                "doi": {"type": "TEXT", "nullable": True},
                "title": {"type": "TEXT"},
                "journal": {"type": "TEXT", "nullable": True},
                "year": {"type": "INTEGER", "nullable": True},
                "source_url": {"type": "TEXT", "nullable": True},
                "license": {"type": "TEXT", "nullable": True,
                            "note": "如 CC BY 4.0 / 未声明"},
                "access_status": {"type": "ENUM",
                                  "values": ["OA_FULL", "OA_SUPPLEMENT",
                                             "ABSTRACT_ONLY", "BLOCKED_PAYWALL",
                                             "BLOCKED_JS", "BLOCKED_CF"]},
            },
        },
        "Experiment": {
            "pk": "experiment_id",
            "fk": {"source_id": "Source.source_id"},
            "fields": {
                "experiment_id": {"type": "TEXT"},
                "source_id": {"type": "TEXT"},
                "experiment_type": {"type": "ENUM",
                                    "values": ["BATCH_LLE", "COLUMN", "SOLID_PHASE",
                                               "MEMBRANE", "OTHER"]},
                "temperature_K": {"type": "REAL", "nullable": True},
                "aqueous_phase": {"type": "TEXT", "nullable": True},
                "organic_phase": {"type": "TEXT", "nullable": True},
                "diluent": {"type": "TEXT", "nullable": True,
                            "note": "商业混合物须标 PRODUCT_LEVEL"},
                "modifier": {"type": "TEXT", "nullable": True},
                "phase_ratio_O_A": {"type": "TEXT", "nullable": True,
                                    "note": "保留原文写法，如 1:1 / 10:0"},
                "contact_time": {"type": "TEXT", "nullable": True,
                                 "note": "保留原文单位"},
                "equilibrium_method": {"type": "TEXT", "nullable": True},
                "analytical_method": {"type": "TEXT", "nullable": True},
            },
        },
        "Ligand": {
            "pk": "ligand_id",
            "fields": {
                "ligand_id": {"type": "TEXT"},
                "name": {"type": "TEXT"},
                "cas": {"type": "TEXT", "nullable": True},
                "canonical_smiles": {"type": "TEXT", "nullable": True},
                "isomeric_smiles": {"type": "TEXT", "nullable": True},
                "inchi_key": {"type": "TEXT", "nullable": True},
                "molecular_weight": {"type": "REAL", "nullable": True},
                "purity": {"type": "TEXT", "nullable": True},
                "supplier": {"type": "TEXT", "nullable": True},
                "composition_status": {"type": "ENUM",
                                       "values": ["SINGLE_COMPOUND",
                                                  "ISOMER_MIXTURE",
                                                  "PROPRIETARY_BLEND",
                                                  "UNKNOWN"]},
            },
            "constraint": (
                "composition_status in (PROPRIETARY_BLEND, UNKNOWN) "
                "=> canonical_smiles / isomeric_smiles MUST be NULL"
            ),
        },
        "Metal": {
            "pk": "metal_id",
            "fields": {
                "metal_id": {"type": "TEXT"},
                "element": {"type": "TEXT"},
                "oxidation_state": {"type": "INTEGER", "nullable": True},
                "ionic_charge": {"type": "INTEGER", "nullable": True},
                "ionic_radius_A": {"type": "REAL", "nullable": True},
                "coordination_number": {"type": "INTEGER", "nullable": True},
                "radius_source": {"type": "TEXT", "nullable": True,
                                  "note": "必须可追溯，如 Shannon 1976 CN=VIII"},
                "counterion": {"type": "TEXT", "nullable": True},
            },
        },
        "Condition": {
            "pk": "condition_id",
            "fk": {"experiment_id": "Experiment.experiment_id"},
            "fields": {
                "condition_id": {"type": "TEXT"},
                "experiment_id": {"type": "TEXT"},
                "pH_initial": {"type": "REAL", "nullable": True},
                "pH_equilibrium": {"type": "REAL", "nullable": True},
                "acid_concentration": {"type": "REAL", "nullable": True},
                "acid_type": {"type": "TEXT", "nullable": True},
                "extractant_concentration": {"type": "REAL", "nullable": True},
                "extractant_conc_unit": {"type": "TEXT", "nullable": True},
                "metal_initial_concentration": {"type": "REAL", "nullable": True},
                "metal_conc_unit": {"type": "TEXT", "nullable": True},
                "ionic_strength": {"type": "REAL", "nullable": True},
                "phase_ratio_O_A": {"type": "TEXT", "nullable": True},
                "temperature_K": {"type": "REAL", "nullable": True},
                "missing_reason": {"type": "TEXT", "nullable": True,
                                   "note": "缺失字段的原因，如'源不提供温度列'"},
            },
        },
        "Measurement": {
            "pk": "measurement_id",
            "fk": {"condition_id": "Condition.condition_id",
                   "metal_id": "Metal.metal_id"},
            "fields": {
                "measurement_id": {"type": "TEXT"},
                "condition_id": {"type": "TEXT"},
                "metal_id": {"type": "TEXT"},
                "distribution_ratio": {"type": "REAL", "nullable": True},
                "log_distribution_ratio": {"type": "REAL", "nullable": True},
                "extraction_efficiency": {"type": "REAL", "nullable": True},
                "separation_factor": {"type": "REAL", "nullable": True},
                "separation_factor_with": {"type": "TEXT", "nullable": True,
                                           "note": "与哪个 metal_id 配对；SF 非空时必须填"},
                "uncertainty": {"type": "REAL", "nullable": True},
                "uncertainty_type": {"type": "ENUM",
                                     "values": ["SD", "STDERR", "CI95", "NONE"]},
                "replicate_count": {"type": "INTEGER", "nullable": True},
                "censoring": {"type": "ENUM",
                              "values": ["NONE", "LEFT", "RIGHT"]},
                "detection_limit": {"type": "REAL", "nullable": True},
                "quality_grade": {"type": "ENUM", "values": ["Q1", "Q2", "Q3", "Q4"]},
                "source_grade": {"type": "ENUM", "values": ["A", "B", "C", "D", "E"]},
            },
            "constraint": (
                "separation_factor NOT NULL => separation_factor_with NOT NULL "
                "AND the two measurements MUST share the same condition_id"
            ),
        },
        "Evidence": {
            "pk": "evidence_id",
            "fk": {"measurement_id": "Measurement.measurement_id",
                   "source_id": "Source.source_id"},
            "fields": {
                "evidence_id": {"type": "TEXT"},
                "measurement_id": {"type": "TEXT"},
                "source_id": {"type": "TEXT"},
                "page": {"type": "TEXT", "nullable": True},
                "table_number": {"type": "TEXT", "nullable": True},
                "figure_number": {"type": "TEXT", "nullable": True},
                "supplementary_file": {"type": "TEXT", "nullable": True},
                "extraction_method": {"type": "ENUM",
                                      "values": ["MANUAL", "OCR", "DIGITIZED", "TABULAR"]},
                "confidence_level": {"type": "ENUM",
                                     "values": ["HIGH", "MEDIUM", "LOW"]},
                "reviewer_status": {"type": "ENUM",
                                    "values": ["UNAUDITED", "CHECKED", "DISPUTED"]},
            },
        },
    },
    "source_grades": {
        "A": "原始论文表格，实验条件完整",
        "B": "原始补充信息中的数据",
        "C": "图表数字化（必须记录数字化误差）",
        "D": "二次引用或整理（仅辅助，除非回溯到原始来源）",
        "E": "模型估算或理论推算——**绝不进入实验训练标签**",
    },
    "quality_grades": {
        "Q1": "原始实验值，关键条件完整",
        "Q2": "原始实验值，存在少量缺失",
        "Q3": "图表数字化值",
        "Q4": "二次来源或估算值",
    },
}


def write_schema():
    with open(os.path.join(P03, "database_schema.json"), "w",
              encoding="utf-8", newline="\n") as fh:
        json.dump(SCHEMA, fh, ensure_ascii=False, indent=1)
    print(f"database_schema.json: {len(SCHEMA['tables'])} 表")


if __name__ == "__main__":
    os.makedirs(P03, exist_ok=True)
    write_schema()
