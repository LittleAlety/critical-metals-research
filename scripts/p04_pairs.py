# -*- coding: utf-8 -*-
"""P04-3 同条件 A/B 配对与分离因子构造。

CALIBER_CARD
1. 目的: 在"严格同条件"下把两个不同金属的 logD 配成一对, 构造实验分离因子 logα = logD_A - logD_B。
2. 输入: outputs/p04/db/{Condition,Measurement,Metal}.csv
3. 输出: outputs/p04/PAIRS.csv, outputs/p04/PAIR_STATS.json
4. 单位: logD 无量纲; α 无量纲。不做任何跨条件插值。
5. 口径 (P03 约束 C2 的落地):
   - **同一 condition_id 内**才允许配对。D01 的 condition_id 已含 extractant×concentration×pH;
     D16 的 condition_id 已含 reference×ligand_conc×acid_conc×T×ratio_a×ratio_b。
   - **禁止自配对** (A != B)。P03 录入测试 T2 曾因 A==B 假通过。
   - **禁止跨源配对**: correlation_group_id 前缀不同 (CG_D01_ / CG_D16_) 绝不配对。
   - logα 的符号方向 = logD_A - logD_B, A 为分子。**报 α 时必须同时报 A/B 方向**。
6. 局限: D01 无温度/相比列 ⇒ 其"同条件"只是 extractant×conc×pH 级别的同条件,
         同一 condition_id 内不同金属是否真在同一批实验, 源数据未保证。这一层不确定性
         无法在项目内消除, 只能靠 correlation_group_id 与 source_ref 尽量收敛。
7. 可复现: python scripts/p04_pairs.py
"""
import csv
import io
import itertools
import json
import os
import sys
from collections import defaultdict, Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "outputs", "p04", "db")
OUT = os.path.join(ROOT, "outputs", "p04")


def load(name):
    p = os.path.join(DB, f"{name}.csv")
    with io.open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def fnum(v):
    try:
        if v is None or str(v).strip() == "":
            return None
        return float(v)
    except ValueError:
        return None


def main():
    conds = {c["condition_id"]: c for c in load("Condition")}
    meas = load("Measurement")
    exps = {e["experiment_id"]: e for e in load("Experiment")}

    # 按 condition_id 分组 (这是唯一合法的配对单元)
    by_cond = defaultdict(list)
    for m in meas:
        ld = fnum(m["log_distribution_ratio"])
        if ld is None:
            continue
        by_cond[m["condition_id"]].append(m)

    pairs = []
    n_cond_total = len(by_cond)
    n_cond_pairable = 0
    for cid, ms in by_cond.items():
        # 同一 condition 内同一金属可能有多行 (重复记录) -> 先按金属取中位数并记录重复
        by_metal = defaultdict(list)
        for m in ms:
            by_metal[m["metal_id"]].append(fnum(m["log_distribution_ratio"]))
        metals = sorted(by_metal)
        if len(metals) < 2:
            continue
        n_cond_pairable += 1
        med = {k: sorted(v)[len(v) // 2] for k, v in by_metal.items()}
        c = conds[cid]
        exp = exps.get(c["experiment_id"], {})
        for a, b in itertools.combinations(metals, 2):
            assert a != b, "自配对必须被禁止"
            la, lb = med[a], med[b]
            d = la - lb
            pairs.append({
                "pair_id": f"P_{len(pairs)+1:05d}",
                "condition_id": cid,
                "experiment_id": c["experiment_id"],
                "correlation_group_id": ms[0]["correlation_group_id"],
                "metal_A": a.replace("M_", ""),
                "metal_B": b.replace("M_", ""),
                "logD_A": round(la, 6),
                "logD_B": round(lb, 6),
                "log_alpha_A_over_B": round(d, 6),
                "alpha_A_over_B": round(10 ** d, 6) if -30 < d < 30 else "",
                "abs_log_alpha": round(abs(d), 6),
                "n_rows_A": len(by_metal[a]),
                "n_rows_B": len(by_metal[b]),
                "extractant": exp.get("organic_phase", ""),
                "temperature_K": c["temperature_K"],
                "phase_ratio_O_A": c["phase_ratio_O_A"],
                "pH_equilibrium": c["pH_equilibrium"],
                "acid_concentration": c["acid_concentration"],
                "source_grade": ms[0]["source_grade"],
                "quality_grade": ms[0]["quality_grade"],
                "same_condition_key": "extractant x conc x pH" if cid.startswith("C_D01") else
                                      "ref x lig_conc x acid x T x ratio_a x ratio_b",
                "caveat": "" if cid.startswith("C_D16") else
                          "D01 同条件仅到 extractant×conc×pH; 无温度/相比列, 同批实验未获源数据保证",
            })

    with io.open(os.path.join(OUT, "PAIRS.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(pairs[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(pairs)

    # ================= D01 的 APPROX 层 (显式降级, 不与 STRICT 混算) =================
    # 严格层 (含 subgroup_id) 得到 0 对 —— 这是必须如实报告的不利结果:
    # D01 的每个 subgroup 内部只有单一金属的 pH 序列, 同一 subgroup 内不存在两个金属。
    # P02 报告的 11 对 Nd/Dy、24 对 Pr/Nd 用的是降级键 (extractant×conc×pH, 跨 subgroup),
    # 本层把该降级显式命名, 单独落盘, 绝不与严格层合并。
    approx = []
    by_approx = defaultdict(list)
    for m in meas:
        ld = fnum(m["log_distribution_ratio"])
        if ld is None:
            continue
        c = conds[m["condition_id"]]
        if not c["condition_id"].startswith("C_D01"):
            continue
        # 键 = extractant 字符串 × 浓度 × pH。**故意不含 subgroup_id**
        # (含 subgroup 则每个 subgroup 内只有单一金属 -> 0 对)。
        # 这正是 P02 用的降级键, 此处显式复现并单独落盘。
        exp = exps.get(c["experiment_id"], {})
        ex = exp.get("organic_phase", "")
        k = (ex, c["extractant_concentration"], c["extractant_conc_unit"], c["pH_equilibrium"])
        by_approx[k].append(m)
    for k, ms in by_approx.items():
        by_metal = defaultdict(list)
        for m in ms:
            by_metal[m["metal_id"]].append(fnum(m["log_distribution_ratio"]))
        metals = sorted(by_metal)
        if len(metals) < 2:
            continue
        med = {kk: sorted(v)[len(v) // 2] for kk, v in by_metal.items()}
        cgs = sorted({m["correlation_group_id"] for m in ms})
        for a, b in itertools.combinations(metals, 2):
            assert a != b
            d = med[a] - med[b]
            approx.append({
                "pair_id": f"PA_{len(approx)+1:05d}",
                "condition_key": f"ex={k[0]}|conc={k[1]}{k[2]}|pH={k[3]}",
                "correlation_group_ids": ";".join(cgs)[:200],
                "n_correlation_groups": len(cgs),
                "metal_A": a.replace("M_", ""),
                "metal_B": b.replace("M_", ""),
                "logD_A": round(med[a], 6),
                "logD_B": round(med[b], 6),
                "log_alpha_A_over_B": round(d, 6),
                "alpha_A_over_B": round(10 ** d, 6) if -30 < d < 30 else "",
                "abs_log_alpha": round(abs(d), 6),
                "n_rows_A": len(by_metal[a]),
                "n_rows_B": len(by_metal[b]),
                "source_grade": ms[0]["source_grade"],
                "quality_grade": ms[0]["quality_grade"],
                "caveat": ("APPROX_condition: 两金属来自不同 subgroup(不同图表), "
                           "仅萃取剂/浓度/pH 相同; 温度/相比/介质未知。"
                           "不得当作严格同条件配对, 不得与 D16 合并。"),
            })
    if approx:
        with io.open(os.path.join(OUT, "PAIRS_D01_APPROX.csv"), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(approx[0].keys()), quoting=csv.QUOTE_ALL)
            w.writeheader()
            w.writerows(approx)

    # ---- 统计 ----
    def stats(sub):
        if not sub:
            return {"n": 0}
        la = [p["log_alpha_A_over_B"] for p in sub]
        la_sorted = sorted(la)
        return {
            "n": len(sub),
            "n_cond": len({p["condition_id"] for p in sub}),
            "median_log_alpha": round(la_sorted[len(la_sorted) // 2], 4),
            "min_log_alpha": round(min(la), 4),
            "max_log_alpha": round(max(la), 4),
            "n_abs_ge_1": sum(1 for x in la if abs(x) >= 1),
            "n_abs_ge_2": sum(1 for x in la if abs(x) >= 2),
        }

    d01 = [p for p in pairs if p["condition_id"].startswith("C_D01")]
    d16 = [p for p in pairs if p["condition_id"].startswith("C_D16")]

    # 跨源一致性: 对同一金属对, 比较 D01(APPROX) 与 D16(STRICT) 的 logα 中位数与方向
    def pairkey(p):
        return tuple(sorted([p["metal_A"], p["metal_B"]]))

    d01_by = defaultdict(list)
    d16_by = defaultdict(list)
    for p in approx:
        sgn = 1 if p["metal_A"] < p["metal_B"] else -1
        d01_by[pairkey(p)].append(sgn * p["log_alpha_A_over_B"])
    for p in d16:
        sgn = 1 if p["metal_A"] < p["metal_B"] else -1
        d16_by[pairkey(p)].append(sgn * p["log_alpha_A_over_B"])

    common = sorted(set(d01_by) & set(d16_by))
    cross = []
    for k in common:
        a = sorted(d01_by[k])[len(d01_by[k]) // 2]
        b = sorted(d16_by[k])[len(d16_by[k]) // 2]
        cross.append({
            "pair": f"{k[0]}/{k[1]}",
            "n_d01": len(d01_by[k]), "n_d16": len(d16_by[k]),
            "median_log_alpha_d01": round(a, 4),
            "median_log_alpha_d16": round(b, 4),
            "abs_diff": round(abs(a - b), 4),
            "direction_agrees": (a > 0) == (b > 0),
        })
    cross.sort(key=lambda r: -r["abs_diff"])

    out = {
        "total_pairs": len(pairs),
        "n_conditions_total": n_cond_total,
        "n_conditions_pairable": n_cond_pairable,
        "D01": stats(d01),
        "D16": stats(d16),
        "D01_APPROX": {
            "n": len(approx),
            "n_condition_keys": len({p["condition_key"] for p in approx}),
            "n_correlation_groups": sum(p["n_correlation_groups"] for p in approx) if approx else 0,
            "median_log_alpha": (round(sorted(p["log_alpha_A_over_B"] for p in approx)[len(approx) // 2], 4)
                                 if approx else None),
            "n_abs_ge_1": sum(1 for p in approx if p["abs_log_alpha"] >= 1),
            "note": ("D01 严格层 0 对 (每个 subgroup 内只有单一金属); 此层为 P02 所用降级键, "
                     "跨 subgroup 配对, 只作方向性参考, 不进任何严格统计。"),
        },
        "cross_source_common_pairs": len(common),
        "cross_source_direction_agree": sum(1 for r in cross if r["direction_agrees"]),
        "cross_source_top_divergence": cross[:15],
        "n_abs_log_alpha_ge_1_total": sum(1 for p in pairs if p["abs_log_alpha"] >= 1),
        "n_abs_log_alpha_ge_2_total": sum(1 for p in pairs if p["abs_log_alpha"] >= 2),
        "note": ("两源 logα 差异大不是错误, 而是'跨源不可合并'的直接证据: "
                 "同一金属对在不同来源的介质/配体/条件下方向都可能相反。"
                 "因此本表禁止跨源求平均。"),
    }
    with io.open(os.path.join(OUT, "PAIR_STATS.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    sys.stdout.write(f"PAIRS.csv -> {len(pairs)} pairs\n")
    sys.stdout.write(f"  可配对 condition: {n_cond_pairable}/{n_cond_total}\n")
    sys.stdout.write(f"  D01: {out['D01']}\n")
    sys.stdout.write(f"  D16: {out['D16']}\n")
    sys.stdout.write(f"  跨源共同金属对: {len(common)}, 方向一致 {out['cross_source_direction_agree']}/{len(common)}\n")
    for r in cross[:8]:
        sys.stdout.write(f"    {r['pair']:8s} D01={r['median_log_alpha_d01']:+.3f} "
                         f"D16={r['median_log_alpha_d16']:+.3f} Δ={r['abs_diff']:.3f} "
                         f"{'AGREE' if r['direction_agrees'] else 'REVERSED'}\n")


if __name__ == "__main__":
    main()
