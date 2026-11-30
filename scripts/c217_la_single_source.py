# -*- coding: utf-8 -*-
"""C217 L-A 层 — ref=5 单源配对偏移（预注册 v3 §19 冻结算法）。

CALIBER_CARD
1. 目的: 在唯一可做来源内对照的来源（ref=5）检验: 含醚配体相对无醚配体,
         logD 与 logα 是否系统性偏移。
2. 输入: datasets/raw/D16/au2c00122_si_002.xlsx (只读), outputs/c211/PAIRS_REBUILT.csv,
         outputs/c215/{HYPOTHESIS_REGISTRY.csv, STATISTICAL_ANALYSIS_PLAN.md,
         PREREGISTRATION_FREEZE.json}
3. 输出: outputs/c217/{LA_SINGLE_SOURCE.csv, LA_RESULT.json, C217_LA_REPORT.md}
4. 单位: logD/logα 无量纲; 全部为 log10。
5. 口径（**严格按预注册 v3 §19**）:
   - 每个金属 m 的 δ_m = logD_含醚(m) − logD_无醚(m), 共 14 个
   - Δ_{AB} = δ_A − δ_B = logα_含醚 − logα_无醚（91 对, 仅描述）
   - **有效独立单位 = 14 个 δ_m**, 符号检验 n=14, 二项精确
   - **不用 91 对做检验**（91 = C(14,2) 派生, 不独立）
   - rot=6 vs 4 只是数值接近, **不是结构匹配证据**
6. 局限: 1 篇文献、2 个配体、结构未知 ⇒ **单源个案, 不可外推**。
         处理的分配在配体层面(n=2), 故 p 值只描述"14 个金属上方向是否一致"。
7. 可复现: python scripts/c217_la_single_source.py

CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 含醚 vs 无醚的 logD / logα 差值（log10）；配对偏移量。
2. 比较方向: A = 原子序数较小者；logα > 0 表示偏好较轻的 A。不取绝对值。
3. 符号约定: log10；logα = logD_A − logD_B；方向预测（含醚更负）在预注册中已冻结。
4. 统计: 单来源内配对符号检验；独立单位 = **2 个配体**（不是 91 个金属对）。
5. 来源: datasets/raw/D16/au2c00122_si_002.xlsx（只读）+ outputs/c211/PAIRS_REBUILT.csv + c215 冻结件。
6. 独立 n: **2 个配体**（唯一可做来源内对照的来源 ref=5）。
7. 阈值: 预注册 v3 §19 已冻结算法与判定；**不事后调整**。
"""
import collections
import csv
import hashlib
import io
import json
import math
import os
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs", "c217")
os.makedirs(OUT, exist_ok=True)
XLSX = os.path.join(ROOT, "datasets", "raw", "D16", "au2c00122_si_002.xlsx")
REF = "5"
FP_ETHER = "ec1adc5f521d"
FP_NOETHER = "ed8887c3f199"
Z2EL = {57: "La", 58: "Ce", 59: "Pr", 60: "Nd", 61: "Pm", 62: "Sm", 63: "Eu",
        64: "Gd", 65: "Tb", 66: "Dy", 67: "Ho", 68: "Er", 69: "Tm", 70: "Yb", 71: "Lu"}

import openpyxl  # noqa: E402


def binom_two_sided(k, n, p=0.5):
    """精确二项双侧 p 值。"""
    def pmf(i):
        return math.comb(n, i) * (p ** i) * ((1 - p) ** (n - i))
    obs = pmf(k)
    return min(1.0, sum(pmf(i) for i in range(n + 1) if pmf(i) <= obs + 1e-12))


def main():
    # ---------------- 1. 冻结哈希核验 ----------------
    fr = json.load(io.open(os.path.join(ROOT, "outputs", "c215",
                                        "PREREGISTRATION_FREEZE.json"),
                           encoding="utf-8"))
    prereg_ok = True
    hash_check = {}
    for k, v in fr["outputs"].items():
        p = os.path.join(ROOT, k)
        real = hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None
        ok = (real == v)
        hash_check[k] = {"frozen": v, "actual": real, "match": ok}
        prereg_ok &= ok
    if not prereg_ok:
        sys.stdout.write("[WARN] 预注册哈希不匹配, 说明冻结后被改动过:\n")
        for k, v in hash_check.items():
            if not v["match"]:
                sys.stdout.write(f"  {k}\n")

    # ---------------- 2. 取 ref=5 两个配体的 14 金属 logD ----------------
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    rows = []
    for sh in ["training set", "validation set"]:
        ws = wb[sh]
        it = ws.iter_rows(values_only=True)
        h = list(next(it))
        ix = {x: i for i, x in enumerate(h)}
        for r in it:
            if int(r[ix["reference"]]) != int(REF):
                continue
            bits = "".join("1" if (int(float(r[i])) if r[i] is not None else 0) != 0 else "0"
                           for i in range(0, 2048))
            fp = hashlib.sha256(bits.encode()).hexdigest()[:12]
            try:
                z = int(r[ix["Atomic Number_metal "]])
                logd = float(r[ix["log_D"]])
            except (TypeError, ValueError):
                continue
            if z not in Z2EL:
                continue
            rows.append({"fp": fp, "Z": z, "el": Z2EL[z], "logD": logd,
                         "rot": float(r[ix["NumRotatableBonds"]] or 0),
                         "mw": float(r[ix["MolWt"]]),
                         "MolWt": float(r[ix["MolWt"]]),
                         "NumRotatableBonds": int(r[ix["NumRotatableBonds"]] or 0),
                         "fr_ether": float(r[ix["fr_ether"]] or 0),
                         "fr_amide": float(r[ix["fr_amide"]] or 0),
                         "NumHAcceptors": r[ix["NumHAcceptors"]],
                         "NumHDonors": r[ix["NumHDonors"]],
                         "NumHeteroatoms": r[ix["NumHeteroatoms"]],
                         "NumAromaticRings": r[ix["NumAromaticRings"]],
                         "RingCount": r[ix["RingCount"]],
                         "HeavyAtomCount": r[ix["HeavyAtomCount"]],
                         "MolLogP": round(float(r[ix["MolLogP"]]), 4),
                         "fr_NH0": r[ix["fr_NH0"]],
                         "ligc": float(r[ix["ligand c.c./mM"]]),
                         "acid": float(r[ix["acid c.c./M"]]),
                         "T": float(r[ix["temperature"]]),
                         "lnc": r[ix["Ln c.c./mM"]],
                         "sa": float(r[ix["volume ratio of solvent a"]]),
                         "sb": float(r[ix["volume ratio of solvent b"]]),
                         "aicd": r[ix["aicd dipole"]]})
    wb.close()

    by_fp = collections.defaultdict(dict)
    for r in rows:
        # 同配体同金属若多行, 取 statistics.median（预注册 v3 要求）
        by_fp[r["fp"]].setdefault(r["el"], []).append(r["logD"])
    agg = {fp: {el: statistics.median(v) for el, v in d.items()} for fp, d in by_fp.items()}

    if FP_ETHER not in agg or FP_NOETHER not in agg:
        sys.stdout.write(f"[FATAL] ref={REF} 中未找到指定配体\n")
        sys.stdout.write(f"  存在的 fp: {sorted(agg)}\n")
        return 1

    els = [e for e in Z2EL.values() if e in agg[FP_ETHER] and e in agg[FP_NOETHER]]
    els.sort(key=lambda e: [z for z, x in Z2EL.items() if x == e][0])

    # ---------------- 3. δ_m 与 Δ_AB ----------------
    delta = {e: agg[FP_ETHER][e] - agg[FP_NOETHER][e] for e in els}
    dvals = sorted(delta.values())
    n_neg = sum(1 for v in delta.values() if v < 0)
    n_pos = sum(1 for v in delta.values() if v > 0)
    n_zero = len(els) - n_neg - n_pos
    p_sign = binom_two_sided(n_neg, n_neg + n_pos) if (n_neg + n_pos) > 0 else 1.0

    pairs_out = []
    for i in range(len(els)):
        for j in range(i + 1, len(els)):
            a, b = els[i], els[j]
            d_ab = delta[a] - delta[b]
            pairs_out.append({
                "metal_A": a, "metal_B": b,
                "logD_ether_A": round(agg[FP_ETHER][a], 6),
                "logD_noether_A": round(agg[FP_NOETHER][a], 6),
                "logD_ether_B": round(agg[FP_ETHER][b], 6),
                "logD_noether_B": round(agg[FP_NOETHER][b], 6),
                "delta_A": round(delta[a], 6), "delta_B": round(delta[b], 6),
                "delta_logalpha_ether_minus_noether": round(d_ab, 6),
                "ether_more_negative": d_ab < 0,
            })
    n_pairs_neg = sum(1 for p in pairs_out if p["ether_more_negative"])

    # ---------------- 4. 落盘 ----------------
    with io.open(os.path.join(OUT, "LA_SINGLE_SOURCE.csv"), "w",
                 encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(pairs_out[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(pairs_out)

    with io.open(os.path.join(OUT, "LA_DELTA_BY_METAL.csv"), "w",
                 encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(["element", "logD_ether", "logD_noether", "delta", "delta_negative"])
        for e in els:
            w.writerow([e, round(agg[FP_ETHER][e], 6), round(agg[FP_NOETHER][e], 6),
                        round(delta[e], 6), delta[e] < 0])

    # ---------------- 3b. 结构描述符差异（决定能否归因） ----------------
    desc_keys = ["fr_amide", "fr_ether", "NumHAcceptors", "NumHDonors",
                 "NumHeteroatoms", "MolWt", "NumRotatableBonds", "MolLogP",
                 "NumAromaticRings", "RingCount", "HeavyAtomCount", "fr_NH0"]
    d_ether = {k: rows[0][k] if k in rows[0] else None for k in desc_keys}
    # 从原始行按 fp 取描述符
    prof = {}
    for r in rows:
        prof.setdefault(r["fp"], r)
    de = {k: prof[FP_ETHER].get(k) for k in desc_keys}
    dn = {k: prof[FP_NOETHER].get(k) for k in desc_keys}
    mw_diff = (de["MolWt"] or 0) - (dn["MolWt"] or 0)
    heavy_diff = (de["HeavyAtomCount"] or 0) - (dn["HeavyAtomCount"] or 0)
    het_diff = (de["NumHeteroatoms"] or 0) - (dn["NumHeteroatoms"] or 0)
    rot_diff = (de["NumRotatableBonds"] or 0) - (dn["NumRotatableBonds"] or 0)

    res = {
        "layer": "L-A single-source paired (PRIMARY, descriptive)",
        "reference": REF,
        "prereg_frozen_hashes_match": prereg_ok,
        "hash_check": hash_check,
        "ligands": {
            "ether": {"fp": FP_ETHER, "fr_ether": 1, "rot": 6, "mw": 312.4,
                      "note": "rot/MW 接近是数值观察, 不是结构匹配证据"},
            "noether": {"fp": FP_NOETHER, "fr_ether": 0, "rot": 4, "mw": 282.3},
        },
        "conditions_identical": {
            "ligand_conc_mM": sorted({r["ligc"] for r in rows}),
            "metal_initial_conc_mM": sorted({str(r["lnc"]) for r in rows}),
            "acid_M": sorted({r["acid"] for r in rows}),
            "temperature_K": sorted({r["T"] for r in rows}),
            "solvent_a_ratio": sorted({r["sa"] for r in rows}),
            "solvent_b_ratio": sorted({r["sb"] for r in rows}),
            "aicd_dipole": sorted({str(r["aicd"]) for r in rows}),
        },
        "n_metals": len(els),
        "metals": els,
        "delta_logD_by_metal": {e: round(delta[e], 6) for e in els},
        "delta_summary": {
            "median": round(statistics.median(dvals), 6),
            "min": round(dvals[0], 6), "max": round(dvals[-1], 6),
            "n_negative": n_neg, "n_positive": n_pos, "n_zero": n_zero,
        },
        "sign_test": {
            "n": n_neg + n_pos, "k_negative": n_neg,
            "p_two_sided_exact_binomial": round(p_sign, 6),
            "note": ("有效独立单位 = 14 个金属的 δ_m; 不是 91 个金属对。"
                     "且处理在配体层面(n=2), 故该 p 值只描述"
                     "'14 个金属上 δ 的方向是否一致', 不能表述为醚氧的总体效应。"),
        },
        "pairwise_descriptive": {
            "n_pairs": len(pairs_out),
            "n_ether_more_negative": n_pairs_neg,
            "fraction": round(n_pairs_neg / len(pairs_out), 4),
            "note": ("91 对 = C(14,2), 由 14 个 δ 派生, 不独立; "
                     "仅作方向一致性的描述, 不作检验"),
        },
        "descriptor_profile": {
            "ether": de, "noether": dn,
            "MW_diff": round(mw_diff, 3),
            "heavy_atom_diff": heavy_diff,
            "heteroatom_diff": het_diff,
            "rot_diff": rot_diff,
            "structural_interpretation": (
                f"MW 差 {mw_diff:.3f} ≈ O+CH2 (30.026); HeavyAtom +{heavy_diff}, "
                f"Heteroatom +{het_diff} (即 +1 个 O), RotatableBond +{rot_diff}. "
                "⇒ 含醚体 = 无醚体 **插入了一个 -CH2-O- 单元**, "
                "**不是** -CH2- → -O- 的单原子替换。"
                "因此链长、供体数、柔性同时改变, 差异**不能单独归因于醚氧存在**。"),
            "both_have": {"fr_amide": de.get("fr_amide"),
                          "NumAromaticRings": de.get("NumAromaticRings"),
                          "RingCount": de.get("RingCount"),
                          "fr_NH0": de.get("fr_NH0")},
        },
        "dataset_level_data_quality": {
            "ln_conc_unreported_sources": "22 / 45",
            "ln_conc_unreported_rows": "297 / 1202 (24.7%)",
            "ln_conc_unreported_ref_list": [5, 8, 14, 15, 16, 17, 21, 24, 25, 27, 28, 29,
                                            32, 35, 36, 37, 38, 39, 40, 41, 42, 43],
            "note": ("Ln c.c./mM = 0 是来源级「未报告」编码, 不是真实浓度。"
                     "近一半来源、四分之一行受影响 ⇒ 这是全数据集级缺陷。"),
        },
        "discipline": [
            "单源(1 篇文献) / 2 个配体 / 结构未知 ⇒ 个案证据, 不外推",
            "rot=6 vs 4 是数值接近, 不是结构匹配证据",
            "不报 91 对的 p 值",
            "不表述为「醚氧有显著效应」",
        ],
    }
    with io.open(os.path.join(OUT, "LA_RESULT.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)

    # ---------------- 5. 报告 ----------------
    md = ["# C217 L-A 层报告：ref=5 单源配对偏移\n",
          f"- 预注册版本: `{fr.get('version')}`",
          f"- 冻结哈希匹配: **{'✅ 全部匹配' if prereg_ok else '❌ 有文件被改动'}**",
          f"- 数据来源: `datasets/raw/D16/au2c00122_si_002.xlsx` 中 `reference={REF}`",
          "",
          "## 0. 先读这段（限制）\n",
          "> **这是一个单源个案，不是总体估计。**",
          "> 1 篇文献、2 个配体、结构未知。任何「醚氧有/无效应」的总体表述都是越界。",
          "> 两个配体 `NumRotatableBonds` 为 6 vs 4 —— 这是**数值接近，不是结构相似性证据**",
          "> （C214 已证 ECFP 不可反推结构）。",
          "",
          "## 1. 条件一致性核验\n",
          "| 条件 | 两个配体的取值 |",
          "|---|---|"]
    for k, v in res["conditions_identical"].items():
        md.append(f"| {k} | {v} |")
    md += ["",
           "**两配体在同一条 `reference` 下共享全部条件**（配体浓度/酸浓度/温度/溶剂比例/批次标记）。",
           "这是本次对照唯一的结构优势。",
           "",
           "### ⚠ 但金属初始浓度无法比较\n",
           f"- 两配体全部 14 个金属的 `Ln c.c./mM` 取值集合 = "
           f"**{sorted({str(r['lnc']) for r in rows})}**",
           "- 即 **0（占位值 / 未报告）** —— 不是「两体相同」，是「SI 根本没给」",
           "",
           "**后果**：无法验证两组实验是否在相同金属负载下进行。",
           "负载不同会改变 D（尤其在高 D 区间），因此**「约 12000 倍的 D 差」里可能含负载差异的成分**。",
           "",
           "**为什么 0 不是浓度，而是「未报告」**：全数据集 `Ln c.c./mM` 有 12 个取值"
           "（0 / 0.001 / 0.01 / 0.05 / 0.1 / 0.5 / 1 / 1.4 / 2 / 3 / 5 / 40），",
           "而 **0 是按来源整块出现的**：共 **22 / 45 个来源**的全部行都是 0"
           "（ref 5,8,14,15,16,17,21,24,25,27,28,29,32,35,36,37,38,39,40,41,42,43），"
           "**合计 297 / 1202 行（24.7%）**；其余 23 个来源 0% 。",
           "整个来源全部金属初始浓度都是物理上的 0 不可能 ⇒ 0 是「该来源未报告金属浓度」的编码。",
           "",
           "> ⚠ **这是全数据集级别的缺陷，不只是本对照的问题**：近一半来源、四分之一行没有金属浓度。",
           "",
           "**后果（方向性）**：含醚配体 D 高约 12000 倍，高 D 下有机相趋于饱和，"
           "实际负载可能远高于无醚配体，这会把含醚体的**表观 D 压低**。",
           "⇒ 「12000 倍」是**低估而非高估**，但**幅度不可信**；方向不受影响。",
           "这是本对照**第二重**不可归因来源（第一重是 §3b 的结构差）。\n",
           "### ⚠ 外部效度限制（注意：这不是混杂）\n",
           "- 两配体的 `acid c.c./M` 都是 **4.0 M**，但 **酸类型未记录**"
           "（C210 已证 SI 无酸类型列，1202 行全部为 `NOT_SPECIFIED_IN_SI`）",
           "- **酸类型对两个配体是共享的未知量**，在 Δ = logD(醚) − logD(无醚) 里**直接抵消**",
           "- 因此它**不是混杂因素**，不影响本对照 Δ 的内部有效性",
           "- 它限制的是：**该 Δ 能否外推到其他酸体系**",
           "",
           "> 判别口诀：**这个量在暴露组之间是否不同？** 两组同来源、同酸 → 相同 → 不是混杂。\n",
           "## 2. 逐金属 δ_m = logD(含醚) − logD(无醚)\n",
           "| 金属 | logD 含醚 | logD 无醚 | δ_m=醚−无醚 | δ>0? |",
           "|---|---:|---:|---:|---|"]
    for e in els:
        md.append(f"| {e} | {agg[FP_ETHER][e]:.3f} | {agg[FP_NOETHER][e]:.3f} | "
                  f"**{delta[e]:+.3f}** | {'✅' if delta[e] > 0 else '❌'} |")
    md += ["",
           f"**δ_m 中位 {res['delta_summary']['median']:+.3f}**，"
           f"范围 [{res['delta_summary']['min']:+.3f}, {res['delta_summary']['max']:+.3f}]；"
           f"**{n_pos}/{len(els)} 个金属 δ>0**（含醚体 logD 更高，中位约 "
           f"{10**res['delta_summary']['median']:.0f} 倍）。\n",
           "## 3. 符号检验（n = 14 个金属，不是 91 对）\n",
           f"- n = {n_neg + n_pos}，k(δ>0) = {n_pos}",
           f"- 精确二项双侧 **p = {p_sign:.4f}**",
           "",
           "> **解读限制**：p 值只回答「这 14 个金属上 δ 的方向是否一致」。",
           "> 处理的分配在**配体层面（n=2）**，所以它**不能**作为「醚氧总体效应」的证据。\n",
           "## 3b. **结构差异（这是本报告最重要的一节）**\n",
           "| 描述符 | 含醚 | 无醚 | 差 |",
           "|---|---:|---:|---:|"]
    for k in desc_keys:
        a = de.get(k)
        b = dn.get(k)
        dd = (a - b) if isinstance(a, (int, float)) and isinstance(b, (int, float)) else ""
        md.append(f"| `{k}` | {a} | {b} | {dd} |")
    md += ["",
           f"**MW 差 {mw_diff:.3f} ≈ O+CH₂ (30.026)**；`HeavyAtomCount` +{heavy_diff}、"
           f"`NumHeteroatoms` +{het_diff}（即 +1 个 O）、`NumRotatableBonds` +{rot_diff}。",
           "",
           "### ⚠ 这意味着什么\n",
           "**含醚体 = 无醚体 + 一个 −CH₂−O− 单元（插入），"
           "不是 −CH₂− → −O− 的单原子替换。**",
           "",
           "两个配体的 `fr_amide` 都是 **2**、芳环数都是 **2**、`fr_NH0` 都是 **2** —— "
           "酰胺骨架相同。但它们**同时**改变了：",
           "",
           "1. **链长**（+1 C）",
           "2. **供体数**（+1 O）",
           "3. **柔性**（+2 rotatable bonds）",
           "",
           f"**⇒ 观察到的 δ 差（中位 {res['delta_summary']['median']:+.2f} log 单位，约 "
           f"{10**res['delta_summary']['median']:.0f} 倍）不能归因于「醚氧存在」这一个因素。**",
           "",
           "一个 −CH₂−O− 螯合臂本身就是已知的强螯合单元（DGA 类比单酰胺强几个数量级），"
           "所以这个量级的差异**与「多了一个螯合臂」完全一致**，"
           "不需要假设「醚氧有特殊效应」。",
           "",
           "## 4. 配对数（仅描述，不作检验）\n",
           f"- 91 个金属对中，**{n_pairs_neg}/91** 个满足 logα(含醚) < logα(无醚)",
           f"- 即 **{100*n_pairs_neg/91:.1f}%** 的金属对上含醚配体更偏重稀土",
           "",
           "> 91 = C(14,2)，由上面 14 个 δ 完全派生，**不独立**，因此不报 91 对的 p 值。\n",
           "## 5. 结论（按预注册 §16 判定表）\n"]
    # 判定依据：选择性方向用 n_pairs_neg；logD 强度用 n_pos
    frac_neg = n_pairs_neg / len(pairs_out)
    if frac_neg >= 0.95:
        md.append(f"> **方向高度一致**：{n_pairs_neg}/91（{100*frac_neg:.1f}%）个金属对上，"
                  "该含醚配体的 logα 更负（更偏重稀土）。")
        md.append("> 按预注册 §16 判定 1，**方向与该单源对照一致**。")
    elif frac_neg >= 0.6:
        md.append(f"> **多数一致**：{n_pairs_neg}/91（{100*frac_neg:.1f}%）。")
        md.append("> 需同时报告不一致的金属对（见 `LA_SINGLE_SOURCE.csv`）。")
    elif frac_neg <= 0.4:
        md.append(f"> **方向相反或不一致**：仅 {n_pairs_neg}/91（{100*frac_neg:.1f}%）。")
    else:
        md.append(f"> **接近随机**：{n_pairs_neg}/91（{100*frac_neg:.1f}%），无方向性。")
    md += ["",
           "### 5.1 **但按 §3b，这个方向不能归因于醚氧**\n",
           "能说的最精确的一句是：",
           "",
           "> 「在 `ref=5` 这**一个来源、两个配体**的对照中，"
           "**多一个 −CH₂−O− 螯合单元**的那个配体，"
           "在 91 个金属对里有 85 个更偏重稀土，且 14 个金属的 logD 全部更高（约 1 万倍）。」",
           "",
           "**不能说的**：",
           "",
           "| ❌ 不能表述 | 原因 |",
           "|---|---|",
           "| 「醚氧导致更偏重稀土」 | 差异同时含链长 +C、供体 +O、柔性 +2 rot |",
           "| 「醚氧有显著效应」 | 处理在配体层面 n=2 |",
           "| 「醚氧效应量级为 4 个 log 单位」 | 该量级与「加一个螯合臂」一致 |",
           "| 「这支持 H1」 | H1 的因果表述要求单因素暴露, 此处不是 |",
           "",
           "### 5.2 对 C215 预注册的反向检验\n",
           "预注册 §19 条件 3 要求「rot=6 vs 4 是描述性接近，不是结构匹配证据」。",
           "**本分析证明这条限制是对的**，而且比预想的更严重：",
           "不只是 rot，**连分子量与杂原子数都不同**，所以这**根本不是** matched-pair 对照。",
           "预注册 §16 判定 1 的措辞（「支持 H1，仅限该来源」）**过宽**，",
           "本轮据实收窄为「方向一致，但不可归因」。"]
    md += ["",
           "## 6. 本报告明确**没有**做的事\n",
           "| 没做 | 原因 |",
           "|---|---|",
           "| 没有报 91 对的 p 值 | 91 对由 14 个 δ 派生，不独立（预注册 v3 §19）|",
           "| 没有称「醚氧有显著效应」 | 处理在配体层面 n=2，只能作个案描述 |",
           "| 没有用 `fr_ether` 推结构 | C214 已证 ECFP 不可反推，`fr_ether` 只是计数 |",
           "| 没有把 rot 6 vs 4 当结构匹配 | 只是数值接近 |",
           "| 没有跨来源合并 | 违反 v2.1 红线 |",
           ""]
    with io.open(os.path.join(OUT, "C217_LA_REPORT.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    # ---------------- 输出 ----------------
    sys.stdout.write("C217 L-A 层完成\n")
    sys.stdout.write(f"  预注册哈希匹配: {prereg_ok}\n")
    sys.stdout.write(f"  金属数: {len(els)}\n")
    sys.stdout.write(f"  δ<0 的金属: {n_neg}/{len(els)}  中位 δ={statistics.median(dvals):+.3f}\n")
    sys.stdout.write(f"  符号检验 n={n_neg+n_pos} k={n_neg} p={p_sign:.4f}\n")
    sys.stdout.write(f"  91 对中含醚更偏重稀土: {n_pairs_neg}/91 = {100*n_pairs_neg/91:.1f}%\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
