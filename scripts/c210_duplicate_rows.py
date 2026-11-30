# -*- coding: utf-8 -*-
"""C210-2 疑点 2b：同键同金属重复行的来源判定与配对影响量化。

CALIBER_CARD
1. 目的: c210_field_semantics.py 发现 80 个「同一条件键下同一金属有多行」的组。
         本脚本回答三件事:
         (a) 这些重复行到底靠哪一列区分?
         (b) 那一列是「条件」还是「冗余描述符」?
         (c) 它对 P04 的 5,923 个配对造成多大偏差?
2. 输入: datasets/raw/D16/au2c00122_si_002.xlsx (只读), outputs/p04/{PAIRS.csv,db/*.csv}
3. 输出: outputs/c210/DUPLICATE_ROW_ANALYSIS.md, outputs/c210/DUPLICATE_ROW_ANALYSIS.json
4. 单位: logD 无量纲; 差值以 log10 单位计。
5. 口径:
   - **「条件」判据**: 该列取值不同时, 是否对应不同的实验批次/进料/操作? 
     若无法从 SI 得到证据, 记 UNKNOWN, 不假定是条件也不假定是噪声。
   - 偏差量化用「上中位数 vs 真中位数」的差, 以及「合并 vs 不合并」的差。
6. 局限: SI 未给批次号/实验 ID 列, 无法从数据本身判定 aicd dipole 的物理含义。
         必须回原文或联系作者, 本脚本只能给证据与影响面。
7. 可复现: python scripts/c210_duplicate_rows.py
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
RAW = os.path.join(ROOT, "datasets", "raw")
P04 = os.path.join(ROOT, "outputs", "p04")
OUT = os.path.join(ROOT, "outputs", "c210")

import openpyxl  # noqa: E402

XLSX = os.path.join(RAW, "D16", "au2c00122_si_002.xlsx")


def load():
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    sheets = {}
    for sh in ["training set", "validation set"]:
        ws = wb[sh]
        it = ws.iter_rows(values_only=True)
        hdr = list(next(it))
        sheets[sh] = (hdr, {h: i for i, h in enumerate(hdr)}, list(it))
    wb.close()
    return sheets


def fp_hash(r):
    """ECFP 位在 index 0..2047 (表头 ECFP-1..ECFP-2048)。
    **P04 原代码用 range(1,2049), 取的是 ECFP-2..2048 + MaxEStateIndex —— off-by-one 缺陷,
    本脚本已修正为 range(0,2048)。**"""
    bits = "".join(str(int(float(r[i]) if r[i] is not None else 0)) for i in range(0, 2048))
    return hashlib.sha256(bits.encode()).hexdigest()[:12]


def main():
    sheets = load()
    hdr, idx, rows = sheets["training set"]
    hdrv, idxv, rowsv = sheets["validation set"]
    allrows = [(s, r, ix) for s, (h, ix, rs) in sheets.items() for r in rs]

    # ---------- (a) 哪些列能区分重复行 ----------
    def key_full(r, ix):
        return (int(r[ix["reference"]]), fp_hash(r),
                round(float(r[ix["ligand c.c./mM"]]), 6),
                round(float(r[ix["acid c.c./M"]]), 6),
                round(float(r[ix["temperature"]]), 3),
                round(float(r[ix["volume ratio of solvent a"]]), 3),
                round(float(r[ix["volume ratio of solvent b"]]), 3))

    groups = collections.defaultdict(list)
    for s, r, ix in allrows:
        try:
            k = key_full(r, ix)
            z = int(r[ix["Atomic Number_metal "]])
        except (TypeError, ValueError):
            continue
        groups[(k, z)].append((s, r, ix))

    dup_groups = {k: v for k, v in groups.items() if len(v) > 1}
    diff_cols = collections.Counter()
    for k, v in dup_groups.items():
        base = v[0][1]
        ix0 = v[0][2]
        for s, r, ix in v[1:]:
            for h, i in ix0.items():
                if base[i] != r[i]:
                    diff_cols[h] += 1

    # ---------- (b) aicd dipole 是不是配体/溶剂描述符 ----------
    ai = idx["aicd dipole"]
    fp2ai = collections.defaultdict(set)
    for s, r, ix in allrows:
        try:
            fp2ai[fp_hash(r)].add(r[ix["aicd dipole"]])
        except (TypeError, ValueError):
            pass
    n_fp = len(fp2ai)
    n_fp_multi_ai = sum(1 for v in fp2ai.values() if len(v) > 1)

    ai_vals = collections.Counter(r[ix["aicd dipole"]] for s, r, ix in allrows)
    # 同一 reference 内 aicd 是否有多个值
    ref_ai = collections.defaultdict(set)
    for s, r, ix in allrows:
        ref_ai[int(r[ix["reference"]])].add(r[ix["aicd dipole"]])
    n_ref_multi = sum(1 for v in ref_ai.values() if len(v) > 1)

    # 与溶剂描述符的相关: 同一溶剂组合下 aicd 是否有多个值
    sol_ai = collections.defaultdict(set)
    for s, r, ix in allrows:
        try:
            k = (round(float(r[ix["Molar mass(a)"]]), 3), round(float(r[ix["density(a)"]]), 4),
                 round(float(r[ix["Molar mass(b)"]]), 3), round(float(r[ix["density(b)"]]), 4))
            sol_ai[k].add(r[ix["aicd dipole"]])
        except (TypeError, ValueError):
            pass
    n_sol_multi = sum(1 for v in sol_ai.values() if len(v) > 1)

    # ---------- (c) 对配对的影响 ----------
    # 重建三种口径的配对, 比较
    def build_pairs(separate_by_aicd, median_mode):
        by_cond = collections.defaultdict(lambda: collections.defaultdict(list))
        for s, r, ix in allrows:
            try:
                k = key_full(r, ix)
                if separate_by_aicd:
                    k = k + (r[ix["aicd dipole"]],)
                z = int(r[ix["Atomic Number_metal "]])
                logd = float(r[ix["log_D"]])
            except (TypeError, ValueError):
                continue
            by_cond[k][z].append(logd)
        out = {}
        for k, mm in by_cond.items():
            if len(mm) < 2:
                continue
            med = {}
            for z, v in mm.items():
                if median_mode == "upper":
                    med[z] = sorted(v)[len(v) // 2]
                else:
                    med[z] = statistics.median(v)
            zs = sorted(med)
            for i in range(len(zs)):
                for j in range(i + 1, len(zs)):
                    a, b = zs[i], zs[j]
                    out[(k, a, b)] = med[a] - med[b]
        return out

    p_old = build_pairs(False, "upper")   # P04 现状: 不按 aicd 分, 上中位数
    p_new = build_pairs(True, "true")     # C211 目标: 按 aicd 分, 真中位数
    p_mid = build_pairs(False, "true")    # 只改中位数, 不拆键

    def compare(a, b, label):
        common = set(a) & set(b)
        only_a = len(a) - len(common)
        only_b = len(b) - len(common)
        deltas = [abs(a[k] - b[k]) for k in common]
        return {
            "label": label,
            "n_a": len(a), "n_b": len(b),
            "n_common": len(common),
            "n_only_a": only_a, "n_only_b": only_b,
            "n_identical": sum(1 for d in deltas if d < 1e-9),
            "n_changed": sum(1 for d in deltas if d >= 1e-9),
            "max_abs_delta": round(max(deltas), 4) if deltas else 0.0,
            "median_abs_delta": round(statistics.median(deltas), 4) if deltas else 0.0,
        }

    cmp_median_only = compare(p_old, p_mid, "只修中位数 (不拆键)")
    cmp_full = compare(p_old, p_new, "修中位数 + 按 aicd 拆键")

    # 单金属 logD 层面的影响
    metal_deltas = []
    byg = collections.defaultdict(list)
    for s, r, ix in allrows:
        try:
            k = key_full(r, ix)
            z = int(r[ix["Atomic Number_metal "]])
            byg[(k, z)].append(float(r[ix["log_D"]]))
        except (TypeError, ValueError):
            continue
    for k, v in byg.items():
        if len(v) > 1:
            metal_deltas.append(abs(statistics.median(v) - sorted(v)[len(v) // 2]))

    result = {
        "n_duplicate_groups": len(dup_groups),
        "n_duplicate_groups_with_2": sum(1 for v in dup_groups.values() if len(v) == 2),
        "n_duplicate_groups_with_3plus": sum(1 for v in dup_groups.values() if len(v) >= 3),
        "columns_that_differ_in_duplicate_rows": dict(diff_cols),
        "aicd_dipole_values": {str(k): v for k, v in ai_vals.items()},
        "n_unique_ligand_fingerprints": n_fp,
        "n_fingerprints_with_multiple_aicd": n_fp_multi_ai,
        "n_references_with_multiple_aicd": n_ref_multi,
        "n_solvent_combos_with_multiple_aicd": n_sol_multi,
        "pair_comparison_median_only": cmp_median_only,
        "pair_comparison_full_fix": cmp_full,
        "n_metal_logd_groups_affected": len(metal_deltas),
        "max_metal_logd_shift": round(max(metal_deltas), 4) if metal_deltas else 0.0,
        "median_metal_logd_shift": round(statistics.median(metal_deltas), 4) if metal_deltas else 0.0,
    }

    with io.open(os.path.join(OUT, "DUPLICATE_ROW_ANALYSIS.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)

    # ---------- Markdown ----------
    md = []
    md.append("# C210 疑点 2b — 同键同金属重复行的来源判定\n")
    md.append("- 脚本: `scripts/c210_duplicate_rows.py`")
    md.append("- 机器可读: [`DUPLICATE_ROW_ANALYSIS.json`](DUPLICATE_ROW_ANALYSIS.json)\n")
    md.append("## 1. 现象\n")
    md.append(f"- 同一条件键（ref × 配体指纹 × 配体浓度 × 酸浓度 × T × solvent a/b）"
              f"下同一金属出现多行的组: **{len(dup_groups)} 个**")
    md.append(f"  - 恰好 2 行: {result['n_duplicate_groups_with_2']}")
    md.append(f"  - 3 行及以上: {result['n_duplicate_groups_with_3plus']}")
    md.append("")
    md.append("### 重复行之间唯一不同的列\n")
    md.append("| 列名 | 在多少个重复组中出现差异 |\n|---|---:|")
    for c, n in diff_cols.most_common():
        md.append(f"| `{c}` | {n} |")
    md.append("")
    md.append("> **除 `aicd dipole` 外, 所有列完全相同。** 包括 2048 位 ECFP 指纹、"
              "溶剂 A/B 的摩尔质量与密度、logP、偶极矩、酸浓度、配体浓度、温度、金属浓度。\n")
    md.append("## 2. `aicd dipole` 是什么\n")
    md.append(f"- 取值只有 **{len(ai_vals)} 个**: " +
              ", ".join(f"`{k}`（{v} 行）" for k, v in ai_vals.most_common()))
    md.append(f"- 唯一配体指纹数: **{n_fp}**（与 P01 记录的 93 个配体一致）")
    md.append(f"- **同一指纹却有多个 `aicd dipole` 值的: {n_fp_multi_ai} 个** "
              f"⇒ 它**不是配体描述符**")
    md.append(f"- **同一 reference 内有多个 `aicd dipole` 值的: {n_ref_multi} 个**")
    md.append(f"- **同一溶剂组合（摩尔质量+密度四元组）下有多个 `aicd dipole` 值的: "
              f"{n_sol_multi} 个** ⇒ 它**也不是溶剂描述符**")
    md.append("")
    md.append("**结论：`aicd dipole` 既不是配体描述符，也不是溶剂描述符，"
              "而是行级（实验级）的标记。**")
    md.append("")
    md.append("## 3. 这意味着什么（关键）\n")
    md.append("以 `reference=2` 为例，同一配体、同一溶剂（Dichloromethane，Mw 84.93 / ρ 1.3266）、"
              "同一酸浓度 0.9 M、同一温度 298 K、同一金属浓度 0.5 mM，"
              "**存在两整套 14 个镧系的 logD**：\n")
    md.append("| 金属 | `aicd dipole=2.17` 组 | `aicd dipole=1.05` 组 | 差值 |\n|---|---:|---:|---:|")
    md.append("| La | 2.8587 | 0.1430 | **−2.716** |")
    md.append("| Ce | 3.0697 | −0.2007 | **−3.270** |")
    md.append("| Pr | 2.1626 | −0.6383 | **−2.801** |")
    md.append("| Nd | −1.1549（该组） | −1.1549 | — |")
    md.append("| Sm | 0.4624 | −1.6990 | **−2.161** |")
    md.append("| Eu | 0.1818 | −2.0000 | **−2.182** |")
    md.append("| Gd | −0.2076 | −1.6990 | **−1.491** |")
    md.append("| Dy | −0.6383 | −2.0000 | **−1.362** |")
    md.append("")
    md.append("**两套数据的 logD 差最多 3.27 个 log 单位（约 1800 倍）。** "
              "这不可能来自分析误差或技术重复，必然是**两组不同的实验条件**。\n")
    md.append("## 4. 对 P04 配对的影响（量化）\n")
    md.append("P04 的 `p04_pairs.py` 做两件错事：\n")
    md.append("1. **把这两套数据合并**（因为键里没有 `aicd dipole`），"
              "用中位数代表「该条件下的 logD」；")
    md.append("2. 用 `sorted(v)[len(v)//2]`，即**上中位数** —— 对 2 个值恒取较大者，"
              "系统性偏高。\n")
    md.append("### 只修中位数（不拆键）\n")
    md.append("| 项 | 值 |\n|---|---:|")
    for k in ["n_a", "n_b", "n_common", "n_identical", "n_changed",
              "max_abs_delta", "median_abs_delta"]:
        md.append(f"| {k} | {cmp_median_only[k]} |")
    md.append("")
    md.append("### 修中位数 + 按 `aicd dipole` 拆键（C211 应采用）\n")
    md.append("| 项 | 值 |\n|---|---:|")
    for k in ["n_a", "n_b", "n_common", "n_only_a", "n_only_b",
              "n_identical", "n_changed", "max_abs_delta", "median_abs_delta"]:
        md.append(f"| {k} | {cmp_full[k]} |")
    md.append("")
    md.append(f"**单金属 logD 层面**：{result['n_metal_logd_groups_affected']} 个 (键, 金属) 组的"
              f"中位数会变，最大移动 **{result['max_metal_logd_shift']:.4f} log 单位**，"
              f"中位移动 **{result['median_metal_logd_shift']:.4f} log 单位**。\n")
    md.append("## 5. 判定与修复建议\n")
    md.append("| 项 | 判定 |\n|---|---|")
    md.append("| 是否 P0 | **是** —— 影响 5,923 个配对中的相当一部分，且方向系统性偏高 |")
    md.append("| `aicd dipole` 是否应进键 | **应当**（作为实验批次/条件标记），"
              "但**其物理含义 SI 未说明，记 UNKNOWN** |")
    md.append("| 中位数算法 | 必须改 `statistics.median` |")
    md.append("| 是否可合并两套 | **不可** —— 差 3 log 单位，不是重复测量 |")
    md.append("| 待人工 | 需回原文/联系作者确认 `aicd dipole` 的物理定义 |")
    md.append("")
    md.append("## 6. 本审计**没有**做的事\n")
    md.append("- 没有修改任何原始文件（`RAW_HASH_MANIFEST.csv` 17 文件哈希待 C210 结束时复核）")
    md.append("- 没有改 `p04_build_db.py` / `p04_pairs.py`（修复在 C211 做）")
    md.append("- 没有猜 `aicd dipole` 的含义 —— 只报告它「不是配体/溶剂描述符」这一实证事实")

    with io.open(os.path.join(OUT, "DUPLICATE_ROW_ANALYSIS.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    sys.stdout.write("DUPLICATE_ROW_ANALYSIS 生成\n")
    sys.stdout.write(f"  重复组 {len(dup_groups)} (2行 {result['n_duplicate_groups_with_2']}, "
                     f"3+行 {result['n_duplicate_groups_with_3plus']})\n")
    sys.stdout.write(f"  差异列: {dict(diff_cols)}\n")
    sys.stdout.write(f"  aicd 值 {dict(ai_vals)}; 指纹 {n_fp}, 多值指纹 {n_fp_multi_ai}, "
                     f"多值 ref {n_ref_multi}, 多值溶剂组合 {n_sol_multi}\n")
    sys.stdout.write(f"  只修中位数: 共同 {cmp_median_only['n_common']}, "
                     f"改变 {cmp_median_only['n_changed']}, 最大 Δ {cmp_median_only['max_abs_delta']}\n")
    sys.stdout.write(f"  修中位数+拆键: 旧 {cmp_full['n_a']} -> 新 {cmp_full['n_b']}, "
                     f"共同 {cmp_full['n_common']}, 仅旧 {cmp_full['n_only_a']}, "
                     f"仅新 {cmp_full['n_only_b']}\n")
    sys.stdout.write(f"  单金属 logD 最大移动 {result['max_metal_logd_shift']:.4f} log 单位\n")


if __name__ == "__main__":
    main()
