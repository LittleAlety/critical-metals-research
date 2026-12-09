# -*- coding: utf-8 -*-
"""P04-13 路径 B(文献 SF) 与 路径 A(D16 logD) 的跨源方向一致性检查。

CALIBER_CARD
1. 目的: 用 22 篇里抽出的 18 条 SF, 检查「同一金属对, 不同体系, 分离方向是否一致」。
         这是路径 B 对项目的唯一实质贡献 —— 它不能提供 D, 但能提供独立锚点。
2. 输入: outputs/p04/LITERATURE_RECORDS.csv (18 条 SF),
          outputs/p04/PAIRS.csv (D16 严格层 5923 对)
3. 输出: outputs/p04/CROSS_SOURCE_LIT_CHECK.csv, 控制台摘要
4. 单位: SF 与 α 同为无量纲比值; log(SF) 与 logα 可直接比。
         **方向 = log(SF) 的符号**, 归一化为「按元素名字母序的 A/B」。
5. 口径:
   - D16 的 logα 中位数按金属对取, 并报配对数与独立来源数。
   - 文献 SF 按 (论文, 金属对) 取范围与中位, 不做跨论文合并。
   - **一致 = 两者 log 值的符号相同**。|log| < 0.05 视为「近零」, 单列一类。
   - **绝不把 SF 反推成 D**: SF=D_A/D_B 需已知其一, 两者都不知道。
6. 局限: 只有 3 个金属对可比 (Nd/Pr, Dy/Nd, Dy/Pr), 且文献侧只有 2 篇论文。
         样本量小, 只能作方向性提示, 不能作统计检验。
7. 可复现: python scripts/p04_cross_lit.py
"""
import csv
import io
import json
import math
import os
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P04 = os.path.join(ROOT, "outputs", "p04")
NEAR_ZERO = 0.05


def load(name):
    with io.open(os.path.join(P04, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main():
    pairs = load("PAIRS.csv")
    lits = load("LITERATURE_RECORDS.csv")

    # ---- D16 侧: 按金属对 (字母序归一) 取 logα 中位数 ----
    d16 = defaultdict(list)
    d16_refs = defaultdict(set)
    for p in pairs:
        a, b = p["metal_A"], p["metal_B"]
        sgn = 1 if a < b else -1          # 归一化到「字母序 A / 字母序 B」
        key = tuple(sorted([a, b]))
        d16[key].append(sgn * float(p["log_alpha_A_over_B"]))
        d16_refs[key].add(p["correlation_group_id"])

    # ---- 文献侧: 按 (ref_no, 金属对字母序归一) 收集 log(SF) ----
    lit = defaultdict(list)
    lit_meta = defaultdict(list)
    for r in lits:
        a, b = r["metal"], r["SF_with"]
        sf = float(r["SF"])
        if sf <= 0:
            continue
        sgn = 1 if a < b else -1
        key = tuple(sorted([a, b]))
        lit[key].append(sgn * math.log10(sf))
        lit_meta[key].append((r["ref_no"], r["source_doi"], a, b, sf, r["pH"]))

    rows = []
    for key in sorted(set(d16) | set(lit)):
        a, b = key
        dv = sorted(d16.get(key, []))
        lv = sorted(lit.get(key, []))
        d_med = (dv[len(dv) // 2] if dv else None)
        l_med = (lv[len(lv) // 2] if lv else None)
        if d_med is None or l_med is None:
            verdict = "ONE_SIDE_ONLY"
        elif abs(d_med) < NEAR_ZERO and abs(l_med) < NEAR_ZERO:
            verdict = "BOTH_NEAR_ZERO"
        elif abs(d_med) < NEAR_ZERO:
            verdict = "D16_NEAR_ZERO"
        elif abs(l_med) < NEAR_ZERO:
            verdict = "LIT_NEAR_ZERO"
        elif (d_med > 0) == (l_med > 0):
            verdict = "AGREE"
        else:
            verdict = "REVERSED"
        rows.append({
            "pair_alphabetical": f"{a}/{b}",
            "d16_median_log_alpha": (round(d_med, 4) if d_med is not None else ""),
            "d16_n_pairs": len(dv),
            "d16_n_indep_refs": len(d16_refs.get(key, ())),
            "lit_median_log_sf": (round(l_med, 4) if l_med is not None else ""),
            "lit_n_records": len(lv),
            "lit_sources": ";".join(sorted({m[0] for m in lit_meta.get(key, [])})),
            "lit_range_log_sf": (f"[{lv[0]:+.3f}, {lv[-1]:+.3f}]" if lv else ""),
            "verdict": verdict,
            "note": ("" if verdict != "ONE_SIDE_ONLY" else
                     ("D16 无此对" if not dv else "文献无此对")),
        })

    # 只保留至少一侧有数据的, 且优先输出两侧都有的
    both = [r for r in rows if r["verdict"] not in ("ONE_SIDE_ONLY",)]
    both.sort(key=lambda r: (r["verdict"] != "AGREE", r["pair_alphabetical"]))

    with io.open(os.path.join(P04, "CROSS_SOURCE_LIT_CHECK.csv"), "w",
                 encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(both if both else rows)

    from collections import Counter
    c = Counter(r["verdict"] for r in rows)
    sys.stdout.write(f"CROSS_SOURCE_LIT_CHECK.csv -> {len(both)} 个可比金属对\n")
    sys.stdout.write(f"  {dict(c)}\n\n")
    sys.stdout.write(f"{'金属对':10s} {'D16 logα':>10s} {'n':>5s} {'refs':>5s} "
                     f"{'文献 logSF':>11s} {'n':>3s}  判定\n")
    for r in both:
        sys.stdout.write(
            f"{r['pair_alphabetical']:10s} {str(r['d16_median_log_alpha']):>10s} "
            f"{r['d16_n_pairs']:>5d} {r['d16_n_indep_refs']:>5d} "
            f"{str(r['lit_median_log_sf']):>11s} {r['lit_n_records']:>3d}  {r['verdict']}\n")

    # 逐条明细
    sys.stdout.write("\n文献侧明细:\n")
    for key in sorted(lit):
        sys.stdout.write(f"  {key[0]}/{key[1]}:\n")
        for ref, doi, a, b, sf, ph in sorted(lit_meta[key], key=lambda x: -x[4]):
            sys.stdout.write(f"    {ref} {a}/{b} SF={sf:6.2f} logSF={math.log10(sf):+.3f} pH={ph}  {doi}\n")

    out = {
        "n_pairs_comparable": len(both),
        "verdicts": dict(c),
        "rows": both,
        "discipline": ("SF 与 logα 同为无量纲, 可直接比方向; "
                       "但 SF 不可反推 D (SF=D_A/D_B, 两者均未知)。"
                       "文献侧只有 2 篇论文, 样本量不足以做统计检验, 只作方向性提示。"),
    }
    with io.open(os.path.join(P04, "CROSS_SOURCE_LIT_CHECK.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
