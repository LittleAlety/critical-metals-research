# -*- coding: utf-8 -*-
"""C215 — 预注册：把探索性观察冻结成可证伪的确认性检验。

CALIBER_CARD
1. 目的: 在任何新统计之前冻结假设、方向、终点、统计单位、对照、排除规则与反证标准,
         防止继续换阈值/特征/分组追显著（W34 假说购物的直接教训）。
2. 输入: datasets/raw/D16/au2c00122_si_002.xlsx (只读),
         outputs/c211/PAIRS_REBUILT.csv, outputs/c214/LIGAND_IDENTITY_REGISTRY.csv,
         outputs/c210/*, outputs/c213/*
3. 输出: outputs/c215/{HYPOTHESIS_REGISTRY.csv, STATISTICAL_ANALYSIS_PLAN.md,
         SPLIT_MANIFEST.json, GROUP_BALANCE.csv, PREREGISTRATION_FREEZE.json}
4. 单位: logα 无量纲; MW g/mol; rot 可旋转键数。
5. 口径:
   - **暴露定义用 SI 自带的 RDKit 描述符**: `fr_amide>0` 判酰胺, `fr_ether>0` 判含醚。
     不使用 ECFP 反推结构（C214 已证 ECFP 不足以唯一标识分子, 9/93 组跨分子量）。
   - **方向在预注册时钉死**: A/B 按原子序数升序（轻/重）, 不得因结果翻转。
   - **统计单位 = 来源（reference）**, 不是 pair row。派生配对不构成独立样本。
   - **主分析限定在共有来源内**（含醚/无醚都出现的 reference）, 否则是跨源比较。
6. 局限: 含醚组 rot 中位 24 vs 无醚 7.5 —— **柔性严重不平衡**; 共有来源仅 4 个。
         这是 H_ether 的**根本可识别性限制**, 预注册必须把它写进反证标准而不是绕过。
7. 可复现: python scripts/c215_preregister.py

CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 冻结的假设条款数（12 项）；不产生测量量。
2. 比较方向: 主终点方向在冻结时即固定（含醚 → 偏好重稀土，logα 更负）；不因结果调整。
3. 符号约定: log10；logα = logD_A − logD_B，A = 原子序数较小者。
4. 统计: 冻结统计单位（来源）、切分（L3 leave-reference-out）、多重检验策略；不做随机 5-fold 主结论。
5. 来源: D16 xlsx（SHA e0e5df5a89f72496...）+ C211 配对 + C214 身份；冻结产出哈希。
6. 独立 n: 独立单位 = source reference（31）；各层 n 分别标注。
7. 阈值: 显著性水平、效应量阈值、排除规则**全部在看结果前冻结**；任何修改须记录理由与时间。
"""
import collections
import csv
import hashlib
import io
import json
import os
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs", "c215")
os.makedirs(OUT, exist_ok=True)
XLSX = os.path.join(ROOT, "datasets", "raw", "D16", "au2c00122_si_002.xlsx")

import openpyxl  # noqa: E402


def load_ligand_classes():
    """按 ECFP 类别聚合 SI 的 RDKit 描述符，得到暴露分组。"""
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    lig = {}
    for sh in ["training set", "validation set"]:
        ws = wb[sh]
        it = ws.iter_rows(values_only=True)
        hdr = list(next(it))
        ix = {h: i for i, h in enumerate(hdr)}
        for r in it:
            bits = "".join("1" if (int(float(r[i])) if r[i] is not None else 0) != 0 else "0"
                           for i in range(0, 2048))
            fp = hashlib.sha256(bits.encode()).hexdigest()[:12]
            if fp not in lig:
                lig[fp] = {
                    "fp": fp,
                    "fr_amide": float(r[ix["fr_amide"]] or 0),
                    "fr_ether": float(r[ix["fr_ether"]] or 0),
                    "fr_phos_acid": float(r[ix["fr_phos_acid"]] or 0),
                    "MolWt": float(r[ix["MolWt"]]),
                    "rot": float(r[ix["NumRotatableBonds"]] or 0),
                    "n_rows": 0, "refs": set(),
                }
            lig[fp]["n_rows"] += 1
            try:
                lig[fp]["refs"].add(int(r[ix["reference"]]))
            except (TypeError, ValueError):
                pass
    wb.close()
    for v in lig.values():
        if v["fr_phos_acid"] > 0:
            v["group"] = "PHOSPHORUS"
        elif v["fr_amide"] > 0 and v["fr_ether"] > 0:
            v["group"] = "AMIDE_WITH_ETHER"
        elif v["fr_amide"] > 0 and v["fr_ether"] == 0:
            v["group"] = "AMIDE_NO_ETHER"
        elif v["fr_amide"] == 0 and v["fr_ether"] > 0:
            v["group"] = "NONAMIDE_WITH_ETHER"
        else:
            v["group"] = "OTHER"
    return lig


def main():
    lig = load_ligand_classes()

    # ---------------- 1. 分组与平衡 ----------------
    groups = collections.Counter(v["group"] for v in lig.values())
    rows_by = collections.Counter()
    for v in lig.values():
        rows_by[v["group"]] += v["n_rows"]

    A = [v for v in lig.values() if v["group"] == "AMIDE_WITH_ETHER"]
    B = [v for v in lig.values() if v["group"] == "AMIDE_NO_ETHER"]

    def summ(g, k):
        x = sorted(v[k] for v in g)
        return {"n": len(x), "median": round(statistics.median(x), 2),
                "min": round(x[0], 2), "max": round(x[-1], 2)}

    refs_a = set().union(*[v["refs"] for v in A]) if A else set()
    refs_b = set().union(*[v["refs"] for v in B]) if B else set()
    shared_refs = sorted(refs_a & refs_b)

    balance = []
    for g, name in [(A, "AMIDE_WITH_ETHER"), (B, "AMIDE_NO_ETHER")]:
        for k in ["MolWt", "rot", "fr_amide", "fr_ether"]:
            s = summ(g, k)
            balance.append({"group": name, "variable": k, **s,
                            "n_rows": sum(v["n_rows"] for v in g),
                            "n_refs": len(set().union(*[v["refs"] for v in g])) if g else 0})
    with io.open(os.path.join(OUT, "GROUP_BALANCE.csv"), "w",
                 encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(balance[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(balance)

    # 不平衡比率（用于反证标准的量化门槛）
    rot_a = statistics.median([v["rot"] for v in A]) if A else 0
    rot_b = statistics.median([v["rot"] for v in B]) if B else 0
    mw_a = statistics.median([v["MolWt"] for v in A]) if A else 0
    mw_b = statistics.median([v["MolWt"] for v in B]) if B else 0

    # ---------------- 2. 假设登记表 ----------------
    H = [
        {
            "hypothesis_id": "H1", "role": "PRIMARY_BUT_NOT_IDENTIFIABLE",
            "statement": ("在 O 给体酰胺内, 含醚氧配体的 Nd/Dy 选择性与无醚配体不同; "
                          "方向预测: 含醚 → 重稀土优先 (logα(Nd/Dy) 更负)。"
                          "**C215b 前置检查已判定: 该对比在 D16 内部不可识别** —— "
                          "Nd/Dy 的 18 个酰胺来源中仅 1 个同时含两组(内 2 对), "
                          "来源内自由度近零"),
            "exposure": "fr_ether > 0 (SI 自带 RDKit 描述符)",
            "outcome": "signed logα(Nd/Dy), A=Nd(轻) B=Dy(重), 方向固定",
            "cluster_unit": "reference (来源)",
            "primary_contrast": "AMIDE_WITH_ETHER vs AMIDE_NO_ETHER",
            "confounders_prespecified": ["NumRotatableBonds", "MolWt", "reference(固定效应)"],
            "test": "来源内置换检验 + 聚类 bootstrap（按 reference 重抽）",
            "falsification": ("若在控制 NumRotatableBonds 后, 醚系数 95% CI 跨 0, "
                              "或在 ≥3 个共有来源内方向不一致 → 报告「不可识别」, "
                              "不得改称有/无效应"),
            "status": ("NOT_IDENTIFIABLE_INTERNAL (C215b): 唯一含两组来源 ref=5 仅 2 对。"
                       "降级方案 H1-eco 见 SAP §6.2，标 EXPLORATORY，不作确认性结论"),
        },
        {
            "hypothesis_id": "H2", "role": "SECONDARY",
            "statement": "醚氧数目 (1 vs ≥2) 与 Nd/Dy 选择性单调相关",
            "exposure": "fr_ether 的取值层级",
            "outcome": "signed logα(Nd/Dy)",
            "cluster_unit": "reference",
            "primary_contrast": "fr_ether 层级间对比",
            "confounders_prespecified": ["NumRotatableBonds", "MolWt"],
            "test": "趋势检验（层级作为有序变量）",
            "falsification": ("若 fr_ether≥2 的配体类别数 < 5, 或某层级无可配对数据 "
                              "→ 记 NOT_TESTABLE, 不得报「无效应」"),
            "status": "FROZEN",
        },
        {
            "hypothesis_id": "H3", "role": "SECONDARY / CONFOUND AUDIT",
            "statement": "H1 的醚效应可由柔性 (NumRotatableBonds) 或分子量解释",
            "exposure": "NumRotatableBonds, MolWt",
            "outcome": "signed logα(Nd/Dy)",
            "cluster_unit": "reference",
            "primary_contrast": "柔性/分子量分层后的醚效应",
            "confounders_prespecified": [],
            "test": "与 H1 同模型, 比较含/不含协变量的系数变化",
            "falsification": ("若醚系数在加入柔性后变化 >50% 或失去显著性 "
                              "→ H1 降级为「与柔性不可分离」"),
            "status": "FROZEN",
        },
        {
            "hypothesis_id": "H4", "role": "SECONDARY / SOURCE HETEROGENEITY",
            "statement": ("Nd/Dy 的 logα 方向在来源间不一致 (C211 实测 23 来源 11 正 : 9 负); "
                          "跨来源合并中位数不代表任一来源"),
            "exposure": "reference",
            "outcome": "来源内 logα 中位数",
            "cluster_unit": "reference",
            "primary_contrast": "来源内 vs 跨来源",
            "confounders_prespecified": ["酸浓度", "配体浓度", "温度"],
            "test": "I² 异质性 + 来源内方向符号计数",
            "falsification": "若 I² < 25% 且方向符号一致率 >90% → 撤回本假设",
            "status": "FROZEN",
        },
        {
            "hypothesis_id": "H5", "role": "OUT_OF_SCOPE_THIS_ROUND",
            "statement": "混合进料下的竞争效应与单金属 proxy 有可量化差异",
            "exposure": "single vs mixed",
            "outcome": "ΔS_comp",
            "cluster_unit": "reference",
            "primary_contrast": "—",
            "confounders_prespecified": [],
            "test": "—",
            "falsification": "—",
            "status": ("NOT_TESTABLE: CRST single_mixed_matches = 0 条 (C212), "
                       "D16 无同瓶混合证据 (C211 STRICT_MIXTURE=0)"),
        },
    ]
    hcols = ["hypothesis_id", "role", "statement", "exposure", "outcome", "cluster_unit",
             "primary_contrast", "confounders_prespecified", "test", "falsification",
             "status"]
    with io.open(os.path.join(OUT, "HYPOTHESIS_REGISTRY.csv"), "w",
                 encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=hcols, quoting=csv.QUOTE_ALL)
        w.writeheader()
        for h in H:
            row = dict(h)
            row["confounders_prespecified"] = ";".join(h["confounders_prespecified"])
            w.writerow(row)

    # ---------------- 3. SPLIT_MANIFEST ----------------
    pairs = list(csv.DictReader(io.open(os.path.join(ROOT, "outputs", "c211",
                                                     "PAIRS_REBUILT.csv"),
                                        encoding="utf-8-sig")))
    all_refs = sorted({p["reference"] for p in pairs})
    strict_refs = sorted({p["reference"] for p in pairs
                          if p["pair_tier"] == "STRICT_SINGLE_PROXY"})
    split = {
        "frozen_at": "2026-11-30",
        "frozen_by": "Lead (C215 pre-registration)",
        "principle": ("主证据 = 来源留出 (leave-reference-out), **不使用随机拆分**。"
                      "随机拆分只作对照, 不作泛化主结论 (v2.1 架构 §5)。"),
        "levels": {
            "L1_within_series_interpolation": "同一实验系列内插值, 仅描述用",
            "L2_leave_condition_out": "按 condition_id 整组留出",
            "L3_leave_reference_out": "**主证据**: 按 reference 整组留出",
            "L4_leave_ligand_class_out": "按 ECFP 类别留出（近似 scaffold 留出）",
            "L5_external": "冻结外部来源（当前无独立外部集, 见 C213）",
        },
        "primary_split": "L3_leave_reference_out",
        "n_references_total": len(all_refs),
        "n_references_strict_tier": len(strict_refs),
        "reference_list_total": all_refs,
        "reference_list_strict": strict_refs,
        "shared_references_ether_vs_noether": shared_refs,
        "n_shared_references": len(shared_refs),
        "random_split_allowed": False,
        "random_split_note": ("若报告随机拆分结果, 必须同时报告来源留出结果; "
                              "单独报告随机拆分 = 违反本预注册"),
        "author_train_valid_split_note": (
            "D16 自带 training/validation 划分**不得**当外部验证: "
            "C211 实测 1,088/6,170 对 (17.6%) 跨该划分 (N-2')。"
            "如需分组, 必须按 reference 重新分组。"),
        "exclusions_frozen": [
            "pair_tier == INVALID (100 对): 同键同金属残余重复, 条件不可判定",
            "pair_tier == METADATA_MATCHED 仅用于敏感性分析, 不进主分析",
            "fr_ether 与 fr_amide 均缺失的配体类别 (OTHER 18 类)",
            "PHOSPHORUS / NONAMIDE_WITH_ETHER 不进 H1 主分析",
        ],
        "multiple_testing": {
            "primary_family": ["H1"],
            "secondary_family": ["H2", "H3", "H4"],
            "correction": "Holm-Bonferroni, α=0.05, 在 secondary family 内校正",
            "report_all_attempts": True,
            "denominator_note": "所有尝试（含失败的）都必须计入分母并报告",
        },
        "uncertainty": {
            "method": "cluster bootstrap, 以 reference 为重抽单位, B=2000",
            "small_cluster_rule": ("若某来源的 pair 数 < 3, 该来源在来源内分析中标记 "
                                   "UNESTIMABLE, 不用点估计冒充"),
        },
        "sequence_hash": hashlib.sha256(
            ("|".join(map(str, all_refs)) + "|" + "|".join(map(str, shared_refs))).encode()
        ).hexdigest(),
    }
    with io.open(os.path.join(OUT, "SPLIT_MANIFEST.json"), "w", encoding="utf-8") as f:
        json.dump(split, f, ensure_ascii=False, indent=1)

    # ---------------- 4. 冻结哈希 ----------------
    def sha(p):
        return hashlib.sha256(open(p, "rb").read()).hexdigest()

    freeze = {
        "frozen_at": "2026-11-30",
        "inputs": {
            "datasets/raw/D16/au2c00122_si_002.xlsx": sha(XLSX),
            "outputs/c211/PAIRS_REBUILT.csv": sha(os.path.join(ROOT, "outputs", "c211",
                                                               "PAIRS_REBUILT.csv")),
            "outputs/c214/LIGAND_IDENTITY_REGISTRY.csv": sha(
                os.path.join(ROOT, "outputs", "c214", "LIGAND_IDENTITY_REGISTRY.csv")),
        },
        "outputs": {
            "outputs/c215/HYPOTHESIS_REGISTRY.csv": None,
            "outputs/c215/SPLIT_MANIFEST.json": None,
            "outputs/c215/GROUP_BALANCE.csv": None,
            "outputs/c215/STATISTICAL_ANALYSIS_PLAN.md": None,
        },
        "group_sizes": {
            "n_ecfp_classes": len(lig),
            "by_group": dict(groups),
            "rows_by_group": dict(rows_by),
        },
        "identifiability_warning": (
            f"含醚酰胺 {len(A)} 类 / 无醚 {len(B)} 类; "
            f"但 NumRotatableBonds 中位 {rot_a:.1f} vs {rot_b:.1f}, "
            f"MolWt 中位 {mw_a:.1f} vs {mw_b:.1f}; "
            f"共有来源仅 {len(shared_refs)} 个 ({shared_refs})。"
            "⇒ H1 的因果解释力受柔性混杂限制, 预注册已把这一点写入反证标准。"),
    }
    for k in freeze["outputs"]:
        p = os.path.join(ROOT, k)
        freeze["outputs"][k] = sha(p) if os.path.exists(p) else "PENDING"

    # 写入 C215b 的可识别性判定（这一步不估计效应，只登记"能不能估"）
    idq = os.path.join(OUT, "IDENTIFIABILITY_CHECK.json")
    if os.path.exists(idq):
        idj = json.load(io.open(idq, encoding="utf-8"))
        freeze["identifiability_verdict"] = idj.get("verdict")
        freeze["identifiability_detail"] = {
            k: {"n_amide_pairs": v["n_amide_pairs"],
                "n_sources": v["n_sources"],
                "n_sources_with_both_groups": v["n_sources_with_both_groups"],
                "n_pairs_in_both_group_sources": v["n_pairs_in_both_group_sources"],
                "within_source_estimable": v["within_source_estimable"]}
            for k, v in idj.items() if isinstance(v, dict) and "n_amide_pairs" in v
        }
    else:
        freeze["identifiability_verdict"] = "PENDING: 先运行 c215b_identifiability.py"

    with io.open(os.path.join(OUT, "PREREGISTRATION_FREEZE.json"), "w",
                 encoding="utf-8") as f:
        json.dump(freeze, f, ensure_ascii=False, indent=1)

    sys.stdout.write("C215 预注册完成\n")
    sys.stdout.write(f"  ECFP 类别 {len(lig)}: {dict(groups)}\n")
    sys.stdout.write(f"  行数分布: {dict(rows_by)}\n")
    sys.stdout.write(f"  含醚酰胺 {len(A)} 类  MW中位 {mw_a:.1f} rot中位 {rot_a:.1f}\n")
    sys.stdout.write(f"  无醚酰胺 {len(B)} 类  MW中位 {mw_b:.1f} rot中位 {rot_b:.1f}\n")
    sys.stdout.write(f"  共有来源 {len(shared_refs)}: {shared_refs}\n")
    sys.stdout.write(f"  假设 {len(H)} 条, primary = H1\n")
    sys.stdout.write(f"  主拆分 = L3_leave_reference_out, 随机拆分禁用\n")


if __name__ == "__main__":
    main()
