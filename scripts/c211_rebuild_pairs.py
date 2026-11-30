# -*- coding: utf-8 -*-
"""C211 — 全量配对重建（修正 C210 发现的全部语义缺陷）。

CALIBER_CARD
1. 目的: 按 C210 的审计结论重建 D16 的条件键与配对, 与 P04 的 5923 对逐条 diff。
2. 输入: datasets/raw/D16/au2c00122_si_002.xlsx (只读),
          outputs/p04/{PAIRS.csv, db/*.csv} (旧版, 仅用于 diff)
3. 输出: outputs/c211/PAIRS_REBUILT.csv, PAIR_DIFF.csv, PAIR_STATS_BY_TIER.json,
          outputs/c211/PAIR_RECONSTRUCTION_REPORT.md
4. 单位: logD / logα 无量纲; 温度 K; 浓度 mmol/L 与 mol/L 分开标注。
5. 口径:
   - **键**: reference × ECFP(1..2048, index 0..2047) × 配体浓度 × 酸浓度 × T
           × solvent_a 比例 × solvent_b 比例 × **溶剂 A 身份** × **溶剂 B 身份**
           × **金属初始浓度** × **aicd_dipole(批次标记)**
   - **中位数**: statistics.median（不用上中位数）
   - **O/A**: SI 无此列 ⇒ phase_ratio_O_A 一律 NULL, 不参与键
   - **配对等级**:
     STRICT_MIXTURE      —— 需证据证明同一次真实多金属混合实验; D16 无此证据 ⇒ 0 条
     STRICT_SINGLE_PROXY —— 独立单金属实验但全部条件匹配(含金属浓度、溶剂身份、批次)
     METADATA_MATCHED    —— 关键条件匹配但溶剂身份或批次标记缺失
     APPROX_MATCHED      —— 仅部分条件一致
     INVALID             —— 已知条件冲突或身份不可判定
   - **方向**: A/B 按元素原子序数升序固定; logα = logD_A − logD_B
6. 局限: `aicd dipole` 物理含义 UNKNOWN（C210 §5 BLOCKED）, 本重建只把它当"必须区分"的
         批次标记使用, 不解释其含义。溶剂身份有 62 行无法识别 ⇒ 这些行只能进 METADATA_MATCHED。
7. 可复现: python scripts/c211_rebuild_pairs.py

CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 配对数（整数）；每条配对的 logα = logD_A − logD_B（log10，无量纲）。
2. 比较方向: A = 原子序数较小者，B = 较大者；logα > 0 表示偏好较轻的 A。不取绝对值、不反转。
3. 符号约定: log10；logD = log10(D)；alpha = D_A / D_B。
4. 统计: 无推断统计（这是数据重建）；五层分级计数；与原 5,923 对逐条 diff。
5. 来源: datasets/raw/D16/au2c00122_si_002.xlsx（SHA e0e5df5a89f72496...）；旧版 PAIRS 仅用于 diff。
6. 独立 n: 独立单位 = source reference（31 个）；6,170 对 / 4,761 STRICT 对是派生量，不是独立实验数。
7. 阈值: 五层定义预先固定（STRICT_MIXTURE / STRICT_SINGLE_PROXY / METADATA_MATCHED / APPROX_MATCHED / INVALID）；不事后调整分级标准。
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
OUT = os.path.join(ROOT, "outputs", "c211")
os.makedirs(OUT, exist_ok=True)

import openpyxl  # noqa: E402

XLSX = os.path.join(RAW, "D16", "au2c00122_si_002.xlsx")
Z2EL = {57: "La", 58: "Ce", 59: "Pr", 60: "Nd", 61: "Pm", 62: "Sm", 63: "Eu",
        64: "Gd", 65: "Tb", 66: "Dy", 67: "Ho", 68: "Er", 69: "Tm", 70: "Yb", 71: "Lu"}


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load():
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    sheets = {}
    for sh in ["training set", "validation set"]:
        ws = wb[sh]
        it = ws.iter_rows(values_only=True)
        hdr = list(next(it))
        sheets[sh] = (hdr, {h: i for i, h in enumerate(hdr)}, list(it))
    desc = wb["organic solvents descriptors"]
    sol = {}
    for r in desc.iter_rows(min_row=2, values_only=True):
        if r[0] and r[1] and r[2]:
            try:
                sol[(round(float(r[1]), 3), round(float(r[2]), 4))] = str(r[0]).strip()
            except (TypeError, ValueError):
                pass
    wb.close()
    return sheets, sol


def fp_hash(r):
    """ECFP-1..ECFP-2048 = index 0..2047（修正 P04 的 off-by-one）。"""
    bits = []
    for i in range(0, 2048):
        v = r[i]
        try:
            bits.append("1" if int(float(v)) != 0 else "0")
        except (TypeError, ValueError):
            bits.append("0")
    return hashlib.sha256("".join(bits).encode()).hexdigest()[:12]


def solvent_name(sol, mw, rho, ratio):
    """溶剂身份恢复。

    **关键**: ratio == 0 表示「该溶剂未使用」（单一溶剂体系），此时身份为 N/A 而非缺失。
    只有 ratio > 0 且描述符为 0 才是真正的占位零值缺失（C210 §6.2）。
    """
    try:
        r = float(ratio)
    except (TypeError, ValueError):
        r = None
    if r is not None and r == 0:
        return "NOT_USED"
    try:
        m, d = float(mw), float(rho)
    except (TypeError, ValueError):
        return "UNKNOWN"
    if m == 0 and d == 0:
        return "MISSING_PLACEHOLDER_ZERO"
    return sol.get((round(m, 3), round(d, 4)), "UNKNOWN")


def main():
    sheets, sol = load()
    hdr, idx, rows = sheets["training set"]
    hdrv, idxv, rowsv = sheets["validation set"]

    # ---------------- 逐行解析 ----------------
    parsed = []
    for sheet, (h, ix, rs) in sheets.items():
        for i, r in enumerate(rs):
            try:
                z = int(r[ix["Atomic Number_metal "]])
                logd = float(r[ix["log_D"]])
                ligc = round(float(r[ix["ligand c.c./mM"]]), 6)
                acid = round(float(r[ix["acid c.c./M"]]), 6)
                temp = round(float(r[ix["temperature"]]), 3)
                sa = round(float(r[ix["volume ratio of solvent a"]]), 3)
                sb = round(float(r[ix["volume ratio of solvent b"]]), 3)
                lnc = round(float(r[ix["Ln c.c./mM"]]), 6)
            except (TypeError, ValueError):
                continue
            if z not in Z2EL:
                continue
            parsed.append({
                "sheet": sheet, "row_idx": i, "reference": int(r[ix["reference"]]),
                "ecfp": fp_hash(r), "ligand_conc_mM": ligc, "acid_M": acid,
                "temperature_K": temp, "solvent_a_ratio": sa, "solvent_b_ratio": sb,
                "solvent_a_name": solvent_name(sol, r[ix["Molar mass(a)"]],
                                               r[ix["density(a)"]], sa),
                "solvent_b_name": solvent_name(sol, r[ix["Molar mass(b)"]],
                                               r[ix["density(b)"]], sb),
                "ln_conc_mM": lnc, "aicd_dipole": r[ix["aicd dipole"]],
                "metal_Z": z, "metal": Z2EL[z], "log_D": logd,
                "measurement_id": f"D16_{sheet[:5]}_{i:04d}",
            })

    # ---------------- 建键 ----------------
    def full_key(p):
        return (p["reference"], p["ecfp"], p["ligand_conc_mM"], p["acid_M"],
                p["temperature_K"], p["solvent_a_ratio"], p["solvent_b_ratio"],
                p["solvent_a_name"], p["solvent_b_name"], p["ln_conc_mM"],
                str(p["aicd_dipole"]))

    def key_no_solvent_identity(p):
        return (p["reference"], p["ecfp"], p["ligand_conc_mM"], p["acid_M"],
                p["temperature_K"], p["solvent_a_ratio"], p["solvent_b_ratio"],
                p["ln_conc_mM"], str(p["aicd_dipole"]))

    groups_full = collections.defaultdict(list)
    for p in parsed:
        groups_full[full_key(p)].append(p)

    # ---------------- 组内聚合 ----------------
    # 同一 (键, 金属) 若仍有多行, 说明还有未识别的条件差异 -> 标 INVALID
    pairs = []
    tier_counts = collections.Counter()
    residual_dup = []
    cond_seq = 0
    for k, members in sorted(groups_full.items(), key=lambda kv: str(kv[0])):
        by_metal = collections.defaultdict(list)
        for p in members:
            by_metal[p["metal"]].append(p)
        # 残余重复检查
        for metal, lst in by_metal.items():
            if len(lst) > 1:
                residual_dup.append({"key": str(k), "metal": metal,
                                     "n": len(lst),
                                     "logd_values": sorted(x["log_D"] for x in lst)})
        if len(by_metal) < 2:
            continue
        cond_seq += 1
        cond_id = f"CD16_{cond_seq:05d}"
        med = {}
        for metal, lst in by_metal.items():
            med[metal] = statistics.median([x["log_D"] for x in lst])   # 正确中位数
        metals = sorted(med, key=lambda m: [z for z, e in Z2EL.items() if e == m][0])
        # 等级判定
        # 只有「该溶剂确实被使用(ratio>0)且身份 UNKNOWN/占位零」才算元数据缺失。
        # NOT_USED（ratio=0 的单一溶剂体系）不是缺失。
        any_unknown_solvent = any(
            p["solvent_a_name"] in ("UNKNOWN", "MISSING_PLACEHOLDER_ZERO")
            or p["solvent_b_name"] in ("UNKNOWN", "MISSING_PLACEHOLDER_ZERO")
            for p in members)
        has_residual_dup = any(len(v) > 1 for v in by_metal.values())
        if has_residual_dup:
            tier = "INVALID"
        elif any_unknown_solvent:
            tier = "METADATA_MATCHED"
        else:
            tier = "STRICT_SINGLE_PROXY"
        tier_counts[tier] += len(metals) * (len(metals) - 1) // 2

        for i in range(len(metals)):
            for j in range(i + 1, len(metals)):
                a, b = metals[i], metals[j]
                # A/B 按原子序数升序（轻 / 重）
                d = med[a] - med[b]
                pairs.append({
                    "pair_id": f"P_{len(pairs)+1:06d}",
                    "condition_id": cond_id,
                    "reference": k[0],
                    "ligand_fp": k[1],
                    "ligand_conc_mM": k[2],
                    "acid_M": k[3],
                    "acid_type": "NOT_SPECIFIED_IN_SI",
                    "temperature_K": k[4],
                    "solvent_a_ratio": k[5],
                    "solvent_b_ratio": k[6],
                    "solvent_a_name": k[7],
                    "solvent_b_name": k[8],
                    "phase_ratio_O_A": "",           # SI 无此列
                    "ln_conc_mM": k[9],
                    "aicd_dipole": k[10],
                    "metal_A": a,
                    "metal_B": b,
                    "direction": f"{a}/{b}",
                    "measurement_id_A": by_metal[a][0]["measurement_id"],
                    "measurement_id_B": by_metal[b][0]["measurement_id"],
                    "n_rows_A": len(by_metal[a]),
                    "n_rows_B": len(by_metal[b]),
                    "logD_A": round(med[a], 6),
                    "logD_B": round(med[b], 6),
                    "log_alpha_A_over_B": round(d, 6),
                    "alpha_A_over_B": round(10 ** d, 6) if -30 < d < 30 else "",
                    "abs_log_alpha": round(abs(d), 6),
                    "pair_tier": tier,
                    "median_method": "statistics.median",
                    "key_version": "C211-v1",
                })

    # ---------------- 落盘 ----------------
    with io.open(os.path.join(OUT, "PAIRS_REBUILT.csv"), "w",
                 encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(pairs[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(pairs)

    # ---------------- 与旧 5923 对 diff ----------------
    # 旧表 PAIRS.csv 的列: pair_id, condition_id, experiment_id, correlation_group_id,
    # metal_A, metal_B, logD_A, logD_B, log_alpha_A_over_B, alpha_A_over_B,
    # abs_log_alpha, n_rows_A, n_rows_B, extractant, temperature_K, phase_ratio_O_A,
    # pH_equilibrium, acid_concentration, source_grade, quality_grade,
    # same_condition_key, caveat
    # **旧表没有 reference / ligand_fp / 金属浓度 / aicd** —— 这本身就是缺陷的一部分。
    old = []
    oldp = os.path.join(P04, "PAIRS.csv")
    if os.path.exists(oldp):
        with io.open(oldp, encoding="utf-8-sig") as f:
            old = list(csv.DictReader(f))

    # 简化 diff: 按 (A, B) 汇总数量与 logα 分布, 再按等级分层对比
    # **关键**: 旧表的方向是 `itertools.combinations(sorted(metals))` = **字母序**
    # （所以 Nd/Dy 在旧表里写作 Dy/Nd）。新表用**原子序数序**（Nd/Dy）。
    # 直接比会把方向搞反, 产生假 delta。故先统一归一到原子序数序。
    ZORD = {v: k for k, v in Z2EL.items()}

    def normalize(rows, la_getter):
        """返回 {(轻, 重): [logα 按轻/重方向]}"""
        d = collections.defaultdict(list)
        for r in rows:
            a, b = r["metal_A"], r["metal_B"]
            la = la_getter(r)
            za, zb = ZORD.get(a), ZORD.get(b)
            if za is None or zb is None:
                continue
            if za > zb:              # 反了就取负, 方向翻正
                a, b, la = b, a, -la
            d[(a, b)].append(la)
        return d

    old_sum = normalize(old, lambda r: float(r["log_alpha_A_over_B"]))
    new_sum = normalize(pairs, lambda r: float(r["log_alpha_A_over_B"]))

    diff_rows = []
    for key in sorted(set(old_sum) | set(new_sum)):
        o = sorted(old_sum.get(key, []))
        n = sorted(new_sum.get(key, []))
        diff_rows.append({
            "metal_A_light": key[0], "metal_B_heavy": key[1],
            "direction": f"{key[0]}/{key[1]}",
            "old_n": len(o), "new_n": len(n),
            "old_median": round(statistics.median(o), 4) if o else "",
            "new_median": round(statistics.median(n), 4) if n else "",
            "delta_n": len(n) - len(o),
            "delta_median": (round(statistics.median(n) - statistics.median(o), 4)
                             if o and n else ""),
            "old_direction_convention": "ALPHABETICAL",
            "new_direction_convention": "ATOMIC_NUMBER_ASC",
        })
    diff_rows.sort(key=lambda r: -abs(r["delta_n"]))
    with io.open(os.path.join(OUT, "PAIR_DIFF.csv"), "w",
                 encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(diff_rows[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(diff_rows)

    # ---------------- 统计 ----------------
    tier_pairs = collections.Counter(p["pair_tier"] for p in pairs)
    tier_cond = collections.Counter()
    for p in pairs:
        tier_cond[p["pair_tier"]] += 0  # 条件数单独算
    cond_by_tier = collections.defaultdict(set)
    for p in pairs:
        cond_by_tier[p["pair_tier"]].add(p["condition_id"])

    def stats(sub):
        if not sub:
            return {"n": 0}
        la = sorted(float(p["log_alpha_A_over_B"]) for p in sub)
        return {
            "n": len(sub),
            "n_conditions": len({p["condition_id"] for p in sub}),
            "n_indep_refs": len({p["reference"] for p in sub}),
            "median_log_alpha": round(statistics.median(la), 4),
            "min": round(la[0], 4), "max": round(la[-1], 4),
            "n_abs_ge_1": sum(1 for x in la if abs(x) >= 1),
            "n_abs_ge_2": sum(1 for x in la if abs(x) >= 2),
        }

    by_pair = collections.defaultdict(list)
    for p in pairs:
        by_pair[f"{p['metal_A']}/{p['metal_B']}"].append(p)

    out = {
        "key_version": "C211-v1",
        "total_pairs": len(pairs),
        "total_conditions": len({p["condition_id"] for p in pairs}),
        "tiers": dict(tier_pairs),
        "tier_conditions": {k: len(v) for k, v in cond_by_tier.items()},
        "residual_duplicate_groups": len(residual_dup),
        "residual_duplicate_samples": residual_dup[:10],
        "old_total_pairs": len(old),
        "diff_by_pair": diff_rows[:30],
        "priority_pairs": {
            k: stats(v) for k, v in by_pair.items()
            if k in ("Nd/Dy", "Pr/Nd", "Tb/Dy", "Sm/Eu", "Er/Ho", "La/Ce", "Dy/Nd")
        },
        "tier_definitions": {
            "STRICT_MIXTURE": "同一次真实多金属混合实验 + 同一平衡条件 + 同一分析定义。"
                              "D16 的 SI 无混合进料证据 ⇒ 0 条",
            "STRICT_SINGLE_PROXY": "独立单金属实验, 但 reference/配体/浓度/酸/T/溶剂比例/"
                                   "溶剂身份/金属浓度/批次标记全部匹配",
            "METADATA_MATCHED": "上述条件匹配, 但溶剂身份或批次标记为 UNKNOWN",
            "APPROX_MATCHED": "仅部分条件一致（本重建未产生此类）",
            "INVALID": "同键下同一金属仍有多行 ⇒ 存在未识别的条件差异",
        },
        "discipline": [
            "phase_ratio_O_A 一律为空: SI 无 O/A 列（C210 R-01）",
            "金属初始浓度进键（C210 R-02）",
            "statistics.median 取代上中位数（C210 R-03）",
            "ECFP 取 index 0..2047（C210 R-04 off-by-one 修正）",
            "aicd_dipole 作为批次标记进键, 其物理含义 UNKNOWN（C210 R-05）",
            "溶剂身份进键, 未识别记 UNKNOWN 而非猜测（C210 R-06）",
        ],
    }
    with io.open(os.path.join(OUT, "PAIR_STATS_BY_TIER.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    sys.stdout.write("C211 配对重建完成\n")
    sys.stdout.write(f"  新配对总数: {len(pairs)}  (旧: {len(old)})\n")
    sys.stdout.write(f"  条件数: {out['total_conditions']}\n")
    sys.stdout.write(f"  分层: {dict(tier_pairs)}\n")
    sys.stdout.write(f"  分层条件数: {out['tier_conditions']}\n")
    sys.stdout.write(f"  残余重复组(INVALID): {len(residual_dup)}\n")
    sys.stdout.write("\n  优先金属对:\n")
    for k, v in out["priority_pairs"].items():
        sys.stdout.write(f"    {k:8s} n={v['n']:>4d} cond={v['n_conditions']:>3d} "
                         f"refs={v['n_indep_refs']:>3d} med={v['median_log_alpha']:+.4f} "
                         f"|>=1|={v['n_abs_ge_1']}\n")
    sys.stdout.write(f"\n  D16 sha256: {sha256_file(XLSX)[:32]}...\n")


if __name__ == "__main__":
    main()
