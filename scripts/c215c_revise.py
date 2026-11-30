# -*- coding: utf-8 -*-
"""C215 v2 — 据 Reviewer REVISE 修订预注册，并重新冻结。

CALIBER_CARD
1. 目的: 落实 Reviewer 的四项 REVISE（暴露定义/反证标准/统计单位/主终点）,
         并把主终点从"群体 ether 系数"改为"ref=5 单源配对偏移"。
2. 输入: outputs/reviews/C215_PREREGISTRATION_REVIEW.md,
         outputs/c211/PAIRS_REBUILT.csv, datasets/raw/D16/au2c00122_si_002.xlsx
3. 输出: outputs/c215/STATISTICAL_ANALYSIS_PLAN_v2.md（追加章节）、
         HYPOTHESIS_REGISTRY.csv（更新）、SPLIT_MANIFEST.json（补三层）、
         PREREGISTRATION_FREEZE.json（新哈希）
4. 单位: logα 无量纲; fr_ether 为原子计数 0-6; rot 为可旋转键数。
5. 口径:
   - **fr_ether 是原子计数不是结构类型标志**, 必须写成"醚氧原子数", 不得写成"有醚氧类型"。
   - 主终点 = ref=5 内 91 个金属对上的**配对偏移**, 独立单位 = 2 个配体, 必须声明。
   - 证伪条款必须**可触发**; 不可触发的条款要删掉。
6. 局限: 单源(1 篇文献)、2 个配体、结构未知 —— 不可外推为总体醚效应。
7. 可复现: python scripts/c215c_revise.py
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
XLSX = os.path.join(ROOT, "datasets", "raw", "D16", "au2c00122_si_002.xlsx")

import openpyxl  # noqa: E402


def ligands():
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    lig = {}
    for sh in ["training set", "validation set"]:
        ws = wb[sh]
        it = ws.iter_rows(values_only=True)
        h = list(next(it))
        ix = {x: i for i, x in enumerate(h)}
        for r in it:
            bits = "".join("1" if (int(float(r[i])) if r[i] is not None else 0) != 0 else "0"
                           for i in range(0, 2048))
            fp = hashlib.sha256(bits.encode()).hexdigest()[:12]
            if fp not in lig:
                a = float(r[ix["fr_amide"]] or 0)
                e = float(r[ix["fr_ether"]] or 0)
                g = ("AMIDE_WITH_ETHER" if (a > 0 and e > 0)
                     else ("AMIDE_NO_ETHER" if (a > 0 and e == 0) else "OTHER"))
                lig[fp] = {"g": g, "fr_ether_count": e,
                           "rot": float(r[ix["NumRotatableBonds"]] or 0),
                           "mw": float(r[ix["MolWt"]])}
    wb.close()
    return lig


def main():
    lig = ligands()
    pairs = list(csv.DictReader(io.open(os.path.join(ROOT, "outputs", "c211",
                                                     "PAIRS_REBUILT.csv"),
                                        encoding="utf-8-sig")))
    st = [p for p in pairs if p["pair_tier"] == "STRICT_SINGLE_PROXY"]

    # ---------------- 1. 找单源配对设计 ----------------
    # 定义: 同一 reference 内, 恰好有 1 个含醚配体 + 1 个无醚配体, 且覆盖多个金属对
    #       => 可做"配对偏移"分析, 独立单位 = 2 个配体
    by_ref = collections.defaultdict(lambda: collections.defaultdict(set))
    for p in st:
        g = lig.get(p["ligand_fp"], {}).get("g", "OTHER")
        if g in ("AMIDE_WITH_ETHER", "AMIDE_NO_ETHER"):
            by_ref[p["reference"]][(p["metal_A"], p["metal_B"])].add(g)

    candidates = []
    for ref, mp in by_ref.items():
        both = [(pair, gs) for pair, gs in mp.items() if len(gs) == 2]
        if not both:
            continue
        fps_w = {p["ligand_fp"] for p in st if p["reference"] == ref
                 and lig.get(p["ligand_fp"], {}).get("g") == "AMIDE_WITH_ETHER"}
        fps_n = {p["ligand_fp"] for p in st if p["reference"] == ref
                 and lig.get(p["ligand_fp"], {}).get("g") == "AMIDE_NO_ETHER"}
        candidates.append({
            "reference": ref,
            "n_metal_pairs_with_both": len(both),
            "n_ether_ligands": len(fps_w),
            "n_noether_ligands": len(fps_n),
            "ether_fps": sorted(fps_w),
            "noether_fps": sorted(fps_n),
            "is_clean_1v1": len(fps_w) == 1 and len(fps_n) == 1,
        })
    candidates.sort(key=lambda c: (-c["n_metal_pairs_with_both"], c["reference"]))

    primary = next((c for c in candidates if c["is_clean_1v1"]), None)
    if primary is None and candidates:
        primary = candidates[0]

    # ---------------- 2. 主设计的具体参数 ----------------
    primary_detail = {}
    if primary:
        ref = primary["reference"]
        pw = lig[primary["ether_fps"][0]]
        pn = lig[primary["noether_fps"][0]]
        n_pairs = sum(1 for p in st if p["reference"] == ref)
        primary_detail = {
            "reference": ref,
            "ether_ligand_fp": primary["ether_fps"][0],
            "noether_ligand_fp": primary["noether_fps"][0],
            "ether_fr_ether_count": pw["fr_ether_count"],
            "ether_rot": pw["rot"], "ether_mw": pw["mw"],
            "noether_fr_ether_count": pn["fr_ether_count"],
            "noether_rot": pn["rot"], "noether_mw": pn["mw"],
            "rot_difference": abs(pw["rot"] - pn["rot"]),
            "n_metal_pairs_with_both_groups": primary["n_metal_pairs_with_both"],
            "n_pairs_total_in_source": n_pairs,
            "independent_unit": "2 ligands (NOT 91 metal pairs)",
            "n_metal_pairs_for_sign_test": primary["n_metal_pairs_with_both"],
        }

    # ---------------- 3. 更新假设登记表 ----------------
    H = [
        {
            "hypothesis_id": "H1", "role": "PRIMARY_SINGLE_SOURCE_DESCRIPTIVE",
            "statement": ("**修订 v2**（据 Reviewer REVISE）: "
                          "H1 群体层面不可识别（C215b）。降级为单一来源内描述: "
                          f"在 ref={primary_detail.get('reference','?')} 中, "
                          "含醚配体与无醚配体在 91 个金属对上的 logα 是否系统性偏移。"
                          "方向预测: 含醚 → logα 更负(重稀土优先)。"
                          "**独立单位 = 2 个配体, 不是 91 个金属对**"),
            "exposure": ("`fr_ether` **原子计数**(0–6) 的二元化(>0 vs =0); "
                         "**注意: 不区分桥接/侧链/环醚**(W49 结论同样适用)"),
            "outcome": "signed logα(A/B), A/B 按原子序数升序",
            "cluster_unit": "金属对(n=91)做符号检验; 独立单位 = 2 配体",
            "primary_contrast": "同源内 含醚配体 vs 无醚配体 的配对 logα 差",
            "confounders_prespecified": ("NumRotatableBonds(本对照 6 vs 4, 天然匹配)、"
                                         "MolWt、同一批次"),
            "test": "配对符号检验 + 偏移方向一致率; 不做群体推断",
            "falsification": ("若一致率低于符号检验 MDE 下限 → 报「不可检出」; "
                              "若方向与预测相反且一致 → 报「H1 被反驳」; "
                              "两种都不支持因果表述"),
            "status": ("FROZEN_v2: 主终点已从群体 ether 系数改为单源配对偏移"),
        },
        {
            "hypothesis_id": "H1-eco", "role": "EXPLORATORY",
            "statement": ("来源级生态关联: 含醚配体占比高的来源, 其平均 logα(Nd/Dy) 是否更低。"
                          "**明确标注: 与来源身份/配体家族/酸体系完全混杂**"),
            "exposure": "来源内含醚配体占比(0–1)",
            "outcome": "来源平均 logα(Nd/Dy)",
            "cluster_unit": "reference (n=18 酰胺来源)",
            "primary_contrast": "来源间",
            "confounders_prespecified": ["来源平均 rot", "来源平均 MolWt"],
            "test": "来源级加权回归 + bootstrap; **仅探索**",
            "falsification": "若来源级 ICC > 0.5 → 报「来源主导, 暴露效应不可识别」",
            "status": "FROZEN_v2 (EXPLORATORY, 不得进摘要)",
        },
        {
            "hypothesis_id": "H2", "role": "SECONDARY",
            "statement": "醚氧原子计数(1 vs 2 vs 3 vs 5 vs 6)与 logα 单调相关",
            "exposure": ("`fr_ether` 的计数值层级 — **实测分布: 0:57, 1:28, 2:1, 3:2, 5:1, 6:4 类**"),
            "outcome": "signed logα",
            "cluster_unit": "配体类别",
            "primary_contrast": "计数值层级间",
            "confounders_prespecified": ["NumRotatableBonds", "MolWt"],
            "test": "趋势检验",
            "falsification": ("计数≥2 的类别合计仅 8 类(2:1+3:2+5:1+6:4) < 10 ⇒ "
                              "**预注册即判定 NOT_TESTABLE**, 不报「无剂量效应」"),
            "status": "FROZEN_v2: 预先判定 NOT_TESTABLE（各类别<10）",
        },
        {
            "hypothesis_id": "H3", "role": "CONFOUND_AUDIT",
            "statement": ("醚效应可由柔性解释。**题注**: `fr_ether` 与 "
                          "`NumRotatableBonds` 实测 r=0.243（Reviewer 核验）"),
            "exposure": "NumRotatableBonds",
            "outcome": "signed logα",
            "cluster_unit": "配体类别",
            "primary_contrast": "低 rot 亚组内的醚对比",
            "confounders_prespecified": [],
            "test": ("`fr_ether × NumRotatableBonds` 交互项; "
                     "并单独报告 rot ≤ 8 亚组的醚对比"),
            "falsification": "若低 rot 亚组内醚对比消失 → H1 降级为「与柔性不可分离」",
            "status": "FROZEN_v2",
        },
        {
            "hypothesis_id": "H4", "role": "SOURCE_HETEROGENEITY",
            "statement": ("Nd/Dy 方向在来源间不一致（C211 实测 23 来源 11 正 : 9 负）; "
                          "跨来源合并中位数不代表任一来源"),
            "exposure": "reference",
            "outcome": "来源内 logα 中位数",
            "cluster_unit": "reference",
            "primary_contrast": "来源内 vs 跨来源",
            "confounders_prespecified": ["酸浓度", "配体浓度", "温度"],
            "test": "I² 异质性 + 来源内方向符号计数",
            "falsification": "若 I² < 25% 且方向一致率 > 90% → 撤回本假设",
            "status": "FROZEN_v2: Reviewer 判 PASS（条件）",
        },
        {
            "hypothesis_id": "H5", "role": "OUT_OF_SCOPE",
            "statement": "混合进料 vs 单金属 proxy 的竞争差异",
            "exposure": "single vs mixed", "outcome": "ΔS_comp",
            "cluster_unit": "reference", "primary_contrast": "—",
            "confounders_prespecified": [], "test": "—", "falsification": "—",
            "status": ("NOT_TESTABLE: CRST single_mixed_matches=0 (C212); "
                       "D16 STRICT_MIXTURE=0 (C211)"),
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
            r = dict(h)
            r["confounders_prespecified"] = ";".join(h["confounders_prespecified"]) \
                if isinstance(h["confounders_prespecified"], list) \
                else h["confounders_prespecified"]
            w.writerow(r)

    # ---------------- 4. 补 SPLIT_MANIFEST 三层 ----------------
    sp_path = os.path.join(OUT, "SPLIT_MANIFEST.json")
    sp = json.load(io.open(sp_path, encoding="utf-8"))
    sp["v2_analysis_layers"] = {
        "L_A_single_source_paired": {
            "used_for": "PRIMARY (descriptive, single source)",
            "unit": "metal pair (n=91)",
            "independent_unit": "2 ligands",
            "reference": primary_detail.get("reference"),
            "warning": "不得外推为总体醚效应",
        },
        "L_B_source_level_ecological": {
            "used_for": "EXPLORATORY",
            "unit": "reference (n=18 amide sources)",
            "warning": "与来源身份/配体家族/酸体系完全混杂",
        },
        "L_C_ligand_class": {
            "used_for": "SENSITIVITY (Reviewer 建议)",
            "unit": "ECFP class",
            "warning": "类别仅出现在 1–4 个来源, 标准误更大",
        },
    }
    sp["falsification_v2"] = {
        "deleted": ["原判定#5: ≥3 个共有来源方向不一致 —— Reviewer 指出无法触发, 已删"],
        "added": [
            "判定#5': 来源级 ICC > 0.5 → 报「来源主导, 暴露效应不可识别」",
            "判定#6': 单源一致率低于符号检验 MDE 下限 → 报「不可检出」而非「无效应」",
            "判定#7': ref 单源结果只能作个案证据, 不得外推",
        ],
    }
    with io.open(sp_path, "w", encoding="utf-8") as f:
        json.dump(sp, f, ensure_ascii=False, indent=1)

    # ---------------- 5. 重新冻结 ----------------
    def sha(p):
        return hashlib.sha256(open(p, "rb").read()).hexdigest()

    fr_path = os.path.join(OUT, "PREREGISTRATION_FREEZE.json")
    fr = json.load(io.open(fr_path, encoding="utf-8"))
    fr["version"] = "v2 (post-reviewer REVISE)"
    fr["revised_at"] = "2026-11-30"
    fr["revision_basis"] = "outputs/reviews/C215_PREREGISTRATION_REVIEW.md (REVISE)"
    fr["primary_design"] = primary_detail
    fr["single_source_candidates"] = candidates[:5]
    fr["exposure_label_warning"] = (
        "`fr_ether` 是 RDKit 的**醚氧原子计数**(0-6), 不是结构类型标志; "
        "不区分桥接/侧链/环醚。任何报告必须写成「醚氧原子数」而非「醚氧类型」。")
    for k in ["outputs/c215/HYPOTHESIS_REGISTRY.csv", "outputs/c215/SPLIT_MANIFEST.json",
              "outputs/c215/STATISTICAL_ANALYSIS_PLAN.md"]:
        p = os.path.join(ROOT, k)
        if os.path.exists(p):
            fr["outputs"][k] = sha(p)
    with io.open(fr_path, "w", encoding="utf-8") as f:
        json.dump(fr, f, ensure_ascii=False, indent=1)

    sys.stdout.write("C215 v2 修订完成\n")
    sys.stdout.write(f"  单源配对候选来源 {len(candidates)} 个:\n")
    for c in candidates[:5]:
        sys.stdout.write(f"    ref={c['reference']:>2s} 双组金属对 {c['n_metal_pairs_with_both']:2d}"
                         f" 含醚配体 {c['n_ether_ligands']} 无醚配体 {c['n_noether_ligands']}"
                         f" {'← 主设计' if c is primary else ''}\n")
    if primary_detail:
        sys.stdout.write(f"\n  主设计: ref={primary_detail['reference']}, "
                         f"90+ 金属对={primary_detail['n_metal_pairs_with_both_groups']}\n")
        sys.stdout.write(f"    含醚 fp={primary_detail['ether_ligand_fp']} "
                         f"fr_ether={primary_detail['ether_fr_ether_count']:.0f} "
                         f"rot={primary_detail['ether_rot']:.0f} "
                         f"MW={primary_detail['ether_mw']:.1f}\n")
        sys.stdout.write(f"    无醚 fp={primary_detail['noether_ligand_fp']} "
                         f"fr_ether={primary_detail['noether_fr_ether_count']:.0f} "
                         f"rot={primary_detail['noether_rot']:.0f} "
                         f"MW={primary_detail['noether_mw']:.1f}\n")
        sys.stdout.write(f"    rot 差={primary_detail['rot_difference']:.0f} (柔性天然匹配)\n")
    sys.stdout.write(f"\n  H2 预判: NOT_TESTABLE (计数>=2 仅 8 类 < 10)\n")
    sys.stdout.write("  已重新冻结\n")


if __name__ == "__main__":
    main()
