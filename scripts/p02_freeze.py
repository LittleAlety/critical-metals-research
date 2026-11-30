#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P02 生成 SYSTEM_FREEZE.json（机器可读的冻结决定）。

## 口径卡
1. 量      ：验收检查项与结论
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：计数 / 布尔
5. 来源    ：P02_SYSTEM_SELECTION.md 的实测结论
6. 独立 n  ：1 检查项 = 1 条
7. 阈值    ：见 acceptance_checks
"""
import json
import os

ROOT = r"F:/偷偷做点东西/Critical-Metals-Research-v0.2"
P02 = os.path.join(ROOT, "outputs", "p02")

freeze = {
    "phase": "P02",
    "frozen": False,
    "reason": (
        "两项验收未达标：①关键条件覆盖率不足 80%（D01 结构性缺失温度/相比列，"
        "两源稀释剂均只有密度等代理）；②无阳性对照体系（R06 全为酰胺类，"
        "ΔlogD 中位普遍接近 0，缺少 α≥10 的易分体系）。"
    ),
    "metal_pairs": [
        {
            "role": "primary",
            "pair": "Nd/Dy",
            "S_base": 4.664,
            "rank_base": 1,
            "rank_range_across_12_variants": [1, 3],
            "top3_variants_count": 12,
            "r06_pairs": 78,
            "r06_indep_refs": 26,
            "d01_pairs": 11,
            "d01_median_dlogD": -0.93,
            "r06_median_dlogD": -0.22,
            "cross_source_direction_agrees": True,
            "caveat": "Nd/Dy 非相邻对，分离难度低于 Pr/Nd；工业痛点不及 Pr/Nd",
        },
        {
            "role": "hard_task",
            "pair": "Pr/Nd",
            "S_base": 4.658,
            "rank_base": 2,
            "rank_range_across_12_variants": [1, 4],
            "top3_variants_count": 11,
            "r06_pairs": 65,
            "r06_indep_refs": 23,
            "d01_pairs": 24,
            "d01_median_dlogD": -0.18,
            "r06_median_dlogD": -0.07,
            "caveat": "1 个权重变体跌出前 3；D01 的 24 对属 APPROX_condition 级",
        },
        {
            "role": "positive_control",
            "pair": None,
            "status": "NOT_AVAILABLE",
            "reason": "R06 全为酰胺类，ΔlogD 中位普遍 |Δ|<0.3；无 α≥10 的易分体系",
        },
    ],
    "extractants": [
        {"name": "D2EHPA", "composition_status": "ISOMER_MIXTURE",
         "structure_representation": "PRODUCT_LEVEL",
         "smiles": None,
         "note": "工业品为异构体混合物，不赋予单一 SMILES"},
        {"name": "PC88A / P507", "composition_status": "ISOMER_MIXTURE",
         "structure_representation": "PRODUCT_LEVEL", "smiles": None,
         "note": "同上"},
        {"name": "Cyanex 272", "composition_status": "PROPRIETARY_BLEND",
         "structure_representation": "PRODUCT_LEVEL", "smiles": None,
         "note": "专有组成，不可赋予 SMILES"},
        {"name": "Cyanex 572", "composition_status": "PROPRIETARY_BLEND",
         "structure_representation": "PRODUCT_LEVEL", "smiles": None,
         "note": "同上"},
        {"name": "Cyanex 923", "composition_status": "PROPRIETARY_BLEND",
         "structure_representation": "PRODUCT_LEVEL", "smiles": None,
         "note": "同上"},
        {"name": "TBP", "composition_status": "SINGLE_COMPOUND",
         "structure_representation": "SMILES", "smiles": "CCCCP(=O)(OCCCC)OCCCC",
         "note": "唯一可给单一结构的常用萃取剂"},
    ],
    "acceptance_checks": {
        "min_doi": {"required": 3, "actual": 26, "pass": True},
        "paired_records": {"required": 20, "actual": 78, "pass": True},
        "extractant_systems": {"required": 2, "actual": 5, "pass": True},
        "condition_coverage": {
            "required": 0.80,
            "actual": None,
            "pass": False,
            "detail": "D01 无温度列、无相比列（结构性缺失）；稀释剂两源均只有密度/logP 等代理",
        },
        "positive_control": {
            "required": 1, "actual": 0, "pass": False,
            "detail": "R06 全为酰胺类，无 α≥10 的易分体系",
        },
    },
    "weight_sensitivity": {
        "variants": 12,
        "method": "六项权重各 ×0.5 与 ×1.5，其余按比例归一",
        "top3_counts": {"Nd/Dy": 12, "Pr/Nd": 11, "Sm/Eu": 11,
                        "Nd/Sm": 2, "Eu/Gd": 0},
        "conclusion": "Nd/Dy 是唯一在全部 12 个变体中稳居前 3 的金属对",
    },
    "blockers": [
        {"item": "温度、相比", "reason": "D01/MARIS 数据源不提供这两列；非遗漏"},
        {"item": "稀释剂", "reason": "两源均只有密度/logP/dipole 等溶剂描述符代理，无实际稀释剂名称"},
        {"item": "阳性对照", "reason": "需从 R06 之外的有机磷体系补充"},
        {"item": "商业萃取剂结构", "reason": "Cyanex 系列为专有混合物，无法给 SMILES"},
    ],
    "exploratory_labels": [
        "D01 的 24 个 Pr/Nd 配对（APPROX_condition 级，非严格配对）",
        "任何跨 D01 与 R06 的合并统计（两源无共享配体标识符）",
    ],
    "recommended_route": {
        "primary": "Nd/Dy 作为主体系，接受条件覆盖不足的限制",
        "parallel": "从 P01 的 206 篇 CORE 中补一个有机磷阳性对照（α≥10）",
        "deferred": "Pr/Nd 作为困难任务，待条件覆盖改善后再启动",
    },
}

with open(os.path.join(P02, "SYSTEM_FREEZE.json"), "w", encoding="utf-8", newline="\n") as fh:
    json.dump(freeze, fh, ensure_ascii=False, indent=1)

print("SYSTEM_FREEZE.json 已生成")
print(f"  frozen = {freeze['frozen']}")
for k, v in freeze["acceptance_checks"].items():
    print(f"  {k:22} pass={v['pass']}")
print(f"  blockers: {len(freeze['blockers'])} 项")
