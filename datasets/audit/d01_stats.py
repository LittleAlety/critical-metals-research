#!/usr/bin/env python3
# D01 MARIS v1 统计脚本（可复现）；标准库 only，无第三方依赖。
# 用法：python d01_stats.py [csv路径]  默认 ../raw/D01/ree_lgD_pH_data_clean.csv
# 输出：行数/唯一值/缺失率/严格条件键/逐对配对覆盖率/ΔlgD 分布
# 口径唯一权威说明见 D01_audit.md §3（分母定义写在那里，改动须同步）。

import csv
import sys
import os
import collections
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT = os.path.join(HERE, "..", "raw", "D01", "ree_lgD_pH_data_clean.csv")

# 候选金属对（RESEARCH_SCOPE）。稀土对来自 knowledge/07，其余来自 knowledge/08。
CANDIDATE_PAIRS = [
    ("Pr", "Nd"), ("Tb", "Dy"), ("Nd", "Dy"),   # 稀土（本数据集唯一可测的）
    ("Er", "Ho"), ("Gd", "Tb"), ("Eu", "Gd"), ("Tm", "Yb"), ("La", "Ce"),
    ("Co", "Ni"), ("Li", "Mg"), ("Cu", "Ni"), ("Ga", "In"), ("Pd", "Pt"),  # 预期不含
]

# confidence 的 medium/moderate 混用，须归一（否则同一等级被拆成两类）。
CONF_ALIASES = {"medium": "moderate", "moderate": "moderate",
                "high": "high", "low": "low"}


def norm_extractant(s):
    # HDOØP 与 HDOøP 是同一物质的两种 Ø 写法；不归一会把体系数多算一个。
    s = s.strip().lower().replace("\u00f8", "\u00d8")  # ø -> Ø
    return " ".join(s.split())


def condition_key(r):
    """本数据集可用的最严格同条件键。
    注意：CSV 无温度、无相比(O:A)、无离子强度列，因此这三项无法进入键。
    """
    return (norm_extractant(r["extractant"]),
            r["concentration_M"].strip(),
            r["pH"].strip())


def main(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    print(f"file: {os.path.abspath(path)}")
    print(f"rows: {len(rows)}")
    print(f"columns ({len(rows[0])}): {list(rows[0].keys())}")

    # ---- 1. 唯一值 ----
    rees = sorted({r["ree"] for r in rows})
    exts = {r["extractant"].strip() for r in rows}
    ext_norm = {norm_extractant(r["extractant"]) for r in rows}
    groups = {r["group_id"] for r in rows}
    subgroups = {(r["group_id"], r["subgroup_id"]) for r in rows}
    sources = {r["source_ref"] for r in rows}
    keys = {condition_key(r) for r in rows}

    print(f"\nunique: groups={len(groups)} subgroups={len(subgroups)} "
          f"extractant_raw={len(exts)} extractant_normalized={len(ext_norm)} "
          f"REE={len(rees)} source_ref={len(sources)} condition_keys={len(keys)}")
    print(f"REEs: {rees}")

    # ---- 2. 缺失率 ----
    print("\nmissing per column:")
    for c in rows[0].keys():
        miss = sum(1 for r in rows if str(r[c]).strip() == "")
        print(f"  {c:16} {miss:4}/{len(rows)} = {miss / len(rows):6.1%}")

    # ---- 3. confidence / note ----
    print("\nconfidence (raw):", dict(collections.Counter(r["confidence"] for r in rows)))
    print("confidence (normalized):",
          dict(collections.Counter(CONF_ALIASES.get(r["confidence"].strip().lower(),
                                                    r["confidence"].strip().lower())
                                   for r in rows)))
    print("note:", dict(collections.Counter(r["note"] for r in rows)))

    # low-confidence 行与 note='LOW CONFIDENCE, verify' 的重合
    low = [r for r in rows if r["confidence"].strip().lower() == "low"]
    low_tagged = [r for r in low if "LOW CONFIDENCE" in r["note"]]
    print(f"confidence=low: {len(low)}; 其中带 'LOW CONFIDENCE, verify' 标记: {len(low_tagged)}")

    # ---- 4. 数值域 ----
    ph = [float(r["pH"]) for r in rows]
    lgd = [float(r["lg_D"]) for r in rows]
    print(f"\npH range: {min(ph):.2f} .. {max(ph):.2f}")
    print(f"lg_D range: {min(lgd):.2f} .. {max(lgd):.2f}")

    # ---- 5. 逐对严格配对覆盖率 ----
    by_ree = collections.defaultdict(list)
    for r in rows:
        by_ree[r["ree"]].append(r)

    total_keys = len(keys)
    paired_rows = sum(1 for r in rows
                      if sum(1 for o in rows
                             if condition_key(o) == condition_key(r)
                             and o["ree"] != r["ree"]) > 0)

    print(f"\n=== 配对覆盖率 ===")
    print(f"分母 A：全库条件键总数 = {total_keys}")
    print(f"分母 B：全库数据行总数 = {len(rows)}")
    print(f"分子：至少与另一 REE 共享同一条件键的行数 = {paired_rows} "
          f"({paired_rows / len(rows):.1%} of rows)")
    print(f"仅含单一 REE 的条件键 = "
          f"{sum(1 for k in keys if len({r['ree'] for r in rows if condition_key(r) == k}) == 1)}"
          f" / {total_keys}")

    print(f"\n{'pair':10} {'rowsA':>6} {'rowsB':>6} {'共用键':>7} {'配对行':>7} "
          f"{'Δmin':>7} {'Δmax':>7} {'Δmedian':>8}  方向")
    for a, b in CANDIDATE_PAIRS:
        ra, rb = by_ree.get(a, []), by_ree.get(b, [])
        if not ra or not rb:
            print(f"{a + '/' + b:10} {len(ra):6} {len(rb):6} {'—':>7} {'0':>7} "
                  f"{'—':>7} {'—':>7} {'—':>8}  数据集中不含")
            continue
        ma = {condition_key(r): r for r in ra}
        mb = {condition_key(r): r for r in rb}
        shared = set(ma) & set(mb)
        d = [float(ma[k]["lg_D"]) - float(mb[k]["lg_D"]) for k in shared]
        if d:
            hi_a = sum(1 for x in d if x > 0)
            hi_b = sum(1 for x in d if x < 0)
            eq = sum(1 for x in d if x == 0)
            direction = f"{a}高{hi_a} 相等{eq} {b}高{hi_b}"
            print(f"{a + '/' + b:10} {len(ra):6} {len(rb):6} {len(shared):7} "
                  f"{len(shared):7} {min(d):+7.2f} {max(d):+7.2f} "
                  f"{statistics.median(d):+8.2f}  {direction}")
        else:
            print(f"{a + '/' + b:10} {len(ra):6} {len(rb):6} {0:7} {0:7} "
                  f"{'—':>7} {'—':>7} {'—':>8}  无共用键")

    # ---- 6. 逐提取剂的 REE 覆盖（覆盖率上不去的根因） ----
    print("\n每个提取剂的 REE 覆盖数（top 10）:")
    ext_counts = collections.Counter(norm_extractant(r["extractant"]) for r in rows)
    for e, c in ext_counts.most_common(10):
        n_ree = len({r["ree"] for r in rows if norm_extractant(r["extractant"]) == e})
        print(f"  {c:4} rows  {n_ree:2} REE  {e}")

    # ---- 7. 高置信子集重算（D01_audit §3.4 / gate1 §2.4 引用；reviewer 要求补） ----
    hi = [r for r in rows if r["confidence"].strip().lower() == "high"]
    by_hi = collections.defaultdict(list)
    for r in hi:
        by_hi[r["ree"]].append(r)
    print(f"\n=== 高置信子集（confidence=high，n={len(hi)}）配对重算 ===")
    for a, b in [("Pr", "Nd"), ("Tb", "Dy"), ("Nd", "Dy")]:
        A = {condition_key(r) for r in by_hi.get(a, [])}
        B = {condition_key(r) for r in by_hi.get(b, [])}
        print(f"  {a}/{b}: 共用键 = {len(A & B)}")

    # ---- 8. 仅含单一 REE 的键，其行数分布（reviewer 实测：每个这样的键恰好 1 行） ----
    key_ree = collections.defaultdict(set)
    key_rows = collections.Counter()
    for r in rows:
        k = condition_key(r)
        key_ree[k].add(r["ree"])
        key_rows[k] += 1
    single = [k for k, v in key_ree.items() if len(v) == 1]
    print(f"\n仅含单一 REE 的键: {len(single)}；其行数分布: "
          f"{dict(collections.Counter(key_rows[k] for k in single))}")

    # ---- 9. 键敏感性：加入 group_id 后配对是否变化（若有变化=跨组拼接） ----
    def key_g(r):
        return (r["group_id"],) + condition_key(r)

    print("\n键敏感性（+group_id，若无变化=配对全部发生在同一实验组内）:")
    for a, b in [("Pr", "Nd"), ("Tb", "Dy"), ("Nd", "Dy"), ("Er", "Ho"), ("La", "Ce")]:
        A = {key_g(r): r for r in by_ree.get(a, [])}
        B = {key_g(r): r for r in by_ree.get(b, [])}
        sh = set(A) & set(B)
        d = [float(A[k]["lg_D"]) - float(B[k]["lg_D"]) for k in sh]
        med = f"{statistics.median(d):+.4f}" if d else "—"
        print(f"  {a}/{b}: pairs={len(sh)} median={med}")

    # ---- 10. 检出地板 / 删失敏感性（lg D <= -10，须披露） ----
    floor = [r for r in rows if float(r["lg_D"]) <= -10.0]
    print(f"\n=== 检出地板行（lg D <= -10）: {len(floor)} 行 ===")
    for r in floor:
        print(f"  {r['extractant']} {r['concentration_M']}M {r['ree']} pH={r['pH']} "
              f"lgD={r['lg_D']} group={r['group_id']}")
    print(f"  这些行覆盖的条件键数 = {len({condition_key(r) for r in floor})}")

    kept = [r for r in rows if float(r["lg_D"]) > -10.0]
    by_kept = collections.defaultdict(list)
    for r in kept:
        by_kept[r["ree"]].append(r)
    print(f"\n剔除检出地板后（n={len(kept)}）配对重算:")
    for a, b in [("Pr", "Nd"), ("Tb", "Dy"), ("Nd", "Dy"), ("La", "Ce")]:
        A = {condition_key(r): r for r in by_kept.get(a, [])}
        B = {condition_key(r): r for r in by_kept.get(b, [])}
        sh = set(A) & set(B)
        d = [float(A[k]["lg_D"]) - float(B[k]["lg_D"]) for k in sh]
        med = f"{statistics.median(d):+.4f}" if d else "—"
        print(f"  {a}/{b}: pairs={len(sh)} median={med}")

    # ---- 11. 半径差（CN=VIII, Shannon 有效离子半径）vs |ΔlgD 中位|：Spearman ----
    # 半径值取自 chemistry/notes/shannon_radii.md §2（La-Lu CN=VIII 行）。
    RADIUS_CN8 = {"La": 1.160, "Ce": 1.143, "Pr": 1.126, "Nd": 1.109, "Pm": 1.093,
                  "Sm": 1.079, "Eu": 1.066, "Gd": 1.053, "Tb": 1.040, "Dy": 1.027,
                  "Ho": 1.015, "Er": 1.004, "Tm": 0.994, "Yb": 0.985, "Lu": 0.977}
    obs = []
    for a, b in [("Pr", "Nd"), ("Tb", "Dy"), ("Nd", "Dy"), ("Er", "Ho"), ("La", "Ce")]:
        A = {condition_key(r): r for r in by_ree.get(a, [])}
        B = {condition_key(r): r for r in by_ree.get(b, [])}
        sh = set(A) & set(B)
        if not sh:
            continue
        dr = abs(RADIUS_CN8[a] - RADIUS_CN8[b])
        dmed = abs(statistics.median([float(A[k]["lg_D"]) - float(B[k]["lg_D"]) for k in sh]))
        obs.append((f"{a}/{b}", dr, dmed))

    def _rank(v):
        s = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(s):
            j = i
            while j + 1 < len(s) and v[s[j + 1]] == v[s[i]]:
                j += 1
            avg = (i + j) / 2 + 1
            for k in range(i, j + 1):
                r[s[k]] = avg
            i = j + 1
        return r

    print("\n=== 半径差(CN=VIII) vs |ΔlgD 中位| ===")
    for name, dr, dmed in obs:
        print(f"  {name}: Δr={dr:.4f} Å  |ΔlgD|={dmed:.4f}")
    if len(obs) >= 3:
        x = [o[1] for o in obs]
        y = [o[2] for o in obs]
        rx, ry = _rank(x), _rank(y)
        n = len(x)
        mx, my = sum(rx) / n, sum(ry) / n
        num = sum((rx[i] - mx) * (ry[i] - my) for i in range(n))
        den = (sum((rx[i] - mx) ** 2 for i in range(n))
               * sum((ry[i] - my) ** 2 for i in range(n))) ** 0.5
        rho = num / den if den else float("nan")
        print(f"  Spearman ρ (n={n}) = {rho:+.4f}  "
              f"（⚠ 仅 5 对，且 D01 无温度/相比/离子强度列；"
              f"该 ρ 不可与 R06 的 ρ 直接比较——见 gate1 v5 §4 方向 B 撤回说明。"
              f"『ρ<0.5 即推翻』这一门槛已废弃，DEC-021）")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else DEFAULT)
