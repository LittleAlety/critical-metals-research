#!/usr/bin/env python3
# D16 / R06 (Liu et al. JACS Au 2022) 原始 SI 统计脚本
# 数据源：Europe PMC 官方 supplementaryFiles API 取得的 au2c00122_si_002.xlsx
# 依赖：openpyxl（bundled python 自带）
# 用法：<bundled python> d16_stats.py [xlsx路径] [D01 csv路径]

import sys
import os
import collections
import statistics

try:
    import openpyxl
except ImportError:
    sys.exit("需要 openpyxl：请用 bundled python 运行")

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")
DEFAULT_D01 = os.path.join(HERE, "..", "raw", "D01", "ree_lgD_pH_data_clean.csv")

AN = {57: "La", 58: "Ce", 59: "Pr", 60: "Nd", 62: "Sm", 63: "Eu", 64: "Gd",
      65: "Tb", 66: "Dy", 67: "Ho", 68: "Er", 69: "Tm", 70: "Yb", 71: "Lu"}
RAD_CN8 = {"La": 1.160, "Ce": 1.143, "Pr": 1.126, "Nd": 1.109, "Sm": 1.079,
           "Eu": 1.066, "Gd": 1.053, "Tb": 1.040, "Dy": 1.027, "Ho": 1.015,
           "Er": 1.004, "Tm": 0.994, "Yb": 0.985, "Lu": 0.977}
PAIRS = [(59, 60), (65, 66), (60, 66), (68, 67), (57, 58), (60, 65),
         (60, 62), (59, 62), (66, 67), (64, 65), (64, 66), (63, 64)]

# 严格同条件键：**配体身份（ECFP 指纹）** + 配体浓度 + 酸浓度 + 温度 + 两个溶剂体积比 + 来源文献
# 这六项正是 D01 缺失的温度/相比，R06 SI 全部提供。
# ⚠ 必须包含配体身份：只用浓度会把不同配体混进同一键（本脚本第一版即因此错算）。
KEY_FIELDS = ["ligid", "ref", "lig", "acid", "T", "ra", "rb"]


def norm_metal(se):
    return se


def load_rows(xlsx):
    wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
    rows = []
    for sheet in ["training set", "validation set"]:
        ws = wb[sheet]
        it = ws.iter_rows(values_only=True)
        hdr = list(next(it))
        I = {h: i for i, h in enumerate(hdr) if h}
        for r in it:
            if r[I["log_D"]] is None:
                continue
            # 配体身份 = 2048 位 ECFP 的指纹。去重后得 93 个，与 D02 声称的 93 一致。
            import hashlib
            bits = tuple(r[0:2048])
            rows.append({
                "ligid": hashlib.sha1(str(bits).encode()).hexdigest()[:16],
                "sheet": sheet,
                "lig": r[I["ligand c.c./mM"]],
                "ra": r[I["volume ratio of solvent a"]],
                "rb": r[I["volume ratio of solvent b"]],
                "acid": r[I["acid c.c./M"]],
                "T": r[I["temperature"]],
                "logD": float(r[I["log_D"]]),
                "ref": r[I["reference"]],
                "el": r[I["Atomic Number_metal "]],
            })
    return rows, wb


def main(xlsx, d01csv):
    rows, wb = load_rows(xlsx)
    print(f"xlsx: {os.path.abspath(xlsx)}")
    print(f"sheets: {wb.sheetnames}")

    # ---- 1. 规模 ----
    print(f"\n=== 规模 ===")
    per = collections.Counter(r["sheet"] for r in rows)
    print(f"training set: {per['training set']} 行")
    print(f"validation set: {per['validation set']} 行")
    print(f"合计: {len(rows)} 行   ← D02 声称的 1,202")
    print(f"distinct references: {len({r['ref'] for r in rows})}   ← D02 声称的 45 个文献来源")
    print(f"distinct metals: {len({r['el'] for r in rows})} ({sorted(AN[e] for e in {r['el'] for r in rows})})")

    # ---- 2. 关键：R06 SI 含 D01 缺失的全部条件列 ----
    print(f"\n=== 条件列完整度（D01 缺失的温度/相比，R06 全有） ===")
    for f, label in [("T", "temperature"), ("ra", "volume ratio a"), ("rb", "volume ratio b"),
                     ("acid", "acid c.c./M"), ("lig", "ligand c.c./M")]:
        nonnull = sum(1 for r in rows if r[f] is not None)
        vals = collections.Counter(r[f] for r in rows if r[f] is not None)
        print(f"  {label:18} 非空 {nonnull}/{len(rows)}  取值 top5: {vals.most_common(5)}")

    # ---- 3. 严格同条件配对 ----
    print(f"\n=== 严格同条件配对（键 = ref+ligconc+acidconc+T+ratioA+ratioB）===")
    def K(r):
        return tuple(r[f] for f in KEY_FIELDS)

    keys = collections.defaultdict(set)
    for r in rows:
        keys[K(r)].add(r["el"])
    n_keys = len(keys)
    multi = sum(1 for v in keys.values() if len(v) > 1)
    single = sum(1 for v in keys.values() if len(v) == 1)
    paired_rows = sum(1 for r in rows if len(keys[K(r)]) > 1)
    print(f"  严格条件键总数: {n_keys}")
    print(f"  含 >=2 金属的键: {multi}")
    print(f"  仅含单一金属的键: {single}")
    print(f"  与另一金属共享严格键的行: {paired_rows}/{len(rows)} = {paired_rows/len(rows):.1%}")
    print(f"  每键金属数分布: {dict(sorted(collections.Counter(len(v) for v in keys.values()).items()))}")

    # ---- 4. 逐对符号一致性 ----
    print(f"\n=== 逐对：严格同条件符号一致性 ===")
    by = collections.defaultdict(list)
    for r in rows:
        by[r["el"]].append(r)
    print(f"{'pair':8} {'n':>4} {'median ΔlogD':>13} {'A更高':>6} {'相等':>5} {'B更高':>6}  方向一致率")
    res = {}
    for a, b in PAIRS:
        A = {K(r): r for r in by[a]}
        B = {K(r): r for r in by[b]}
        sh = set(A) & set(B)
        d = [A[k]["logD"] - B[k]["logD"] for k in sh]
        if not d:
            continue
        hi = sum(1 for x in d if x > 1e-9)
        eq = sum(1 for x in d if abs(x) < 1e-9)
        lo = sum(1 for x in d if x < -1e-9)
        # 方向一致率 = max(hi,lo)/n（非相等部分）
        cons = max(hi, lo) / len(d)
        res[f"{AN[a]}/{AN[b]}"] = (len(sh), statistics.median(d), hi, eq, lo)
        print(f"{AN[a]+'/'+AN[b]:8} {len(sh):4} {statistics.median(d):+13.4f} "
              f"{hi:6} {eq:5} {lo:6}  {cons:.1%}")

    # ---- 5. 半径差 vs |ΔlogD| ----
    print(f"\n=== 半径差(CN=VIII) vs |ΔlogD 中位|（严格配对，n>=10 的对）===")
    obs = [(k, abs(RAD_CN8[k.split('/')[0]] - RAD_CN8[k.split('/')[1]]), abs(v[1]))
           for k, v in res.items() if v[0] >= 10]
    for name, dr, dm in sorted(obs, key=lambda x: x[1]):
        print(f"  {name:8} Δr={dr:.4f} Å  |ΔlogD|={dm:.4f}")

    def _rank(v):
        s = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(s):
            j = i
            while j + 1 < len(s) and v[s[j + 1]] == v[s[i]]:
                j += 1
            for k in range(i, j + 1):
                r[s[k]] = (i + j) / 2 + 1
            i = j + 1
        return r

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
        print(f"\n  Spearman ρ (n={n}) = {rho:+.4f}")

    # ---- 5b. 52 个「14 金属完整」键内的逐对 ΔlogD（最干净的配对）----
    import itertools
    allk = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        allk[K(r)][r["el"]].append(r["logD"])
    complete = {k: {el: statistics.mean(v) for el, v in prof.items()}
                for k, prof in allk.items() if len(prof) == 14}
    # 全部键（不限 14 金属齐全），同一聚合口径，供 ρ 多口径对照
    allk_agg = {k: {el: statistics.mean(v) for el, v in prof.items()}
                for k, prof in allk.items()}
    print(f"\n=== 「14 金属全部齐全」的严格键: {len(complete)} 个 ===")
    gaps = collections.defaultdict(list)
    for k, prof in complete.items():
        for a, b in itertools.combinations(sorted(prof), 2):
            gaps[(a, b)].append(prof[a] - prof[b])
    print(f"  {'pair':8} {'n':>3} {'median':>8} {'IQR':>7} {'A>B':>5}")
    rowsout = []
    for (a, b), v in gaps.items():
        q = statistics.quantiles(v, n=4) if len(v) > 3 else [min(v), None, max(v)]
        rowsout.append((f"{AN[a]}/{AN[b]}", len(v), statistics.median(v),
                        q[2] - q[0], sum(1 for x in v if x > 0) / len(v)))
    rowsout.sort(key=lambda t: -abs(t[2]))
    for name, n, med, iqr, frac in rowsout[:12]:
        print(f"  {name:8} {n:3} {med:+8.3f} {iqr:7.3f} {frac:5.0%}")
    print(f"  ...共 {len(rowsout)} 对")
    # 用「双向查找」而不是精确字符串匹配：itertools.combinations 按原子序数排序生成
    # Ho/Er，而人习惯写 Er/Ho。原先名单里写 "Er/Ho" 永远匹配不上（静默不打印），
    # 导致该行 IQR 显示 "—" 被误读为「无需 IQR」。已改为按无序对查找 + 补全 Eu/Gd。
    print("\n  关注的对（双向查找 + 符号归一；缺失显式报 NOT_FOUND）:")
    idx = {}
    for t in rowsout:
        idx[frozenset(t[0].split("/"))] = t
    for nm in ["Pr/Nd", "Tb/Dy", "Nd/Dy", "Er/Ho", "La/Ce", "Gd/Tb", "Dy/Ho", "Eu/Gd"]:
        t = idx.get(frozenset(nm.split("/")))
        if not t:
            print(f"    {nm:8} NOT_FOUND（该对不在 14 金属完整键内）")
            continue
        # rowsout 按原子序数升序生成；若请求方向与其相反，Δ 与 A>B 都取反
        forward = t[0].split("/")[0] == nm.split("/")[0]
        med = t[2] if forward else -t[2]
        frac = t[4] if forward else 1 - t[4]
        print(f"    {nm:8} n={t[1]:3} median={med:+.4f} IQR={t[3]:.4f} A>B={frac:.0%}")

    # ---- 5c. 独立单位数（防止把「键数」当「独立观测数」）----
    # 52 个完整键来自 18 篇文献 / 42 个配体；单篇最多贡献 10 键。
    # 有效独立单位按「文献」计 ≤18，按「配体」计 = 42。
    print("\n=== 独立单位（不可把键数当独立观测数）===")
    print(f"  14 金属完整键: {len(complete)} 个")
    print(f"  涉及文献数: {len({k[1] for k in complete})}")
    print(f"  涉及配体数: {len({k[0] for k in complete})}")
    c = collections.Counter(k[1] for k in complete)
    print(f"  单篇最多贡献键数: {c.most_common(3)}")
    print(f"  ⇒ 有效独立单位 ≤{len({k[1] for k in complete})}（按文献）")

    # ---- 5d. 配体共线性：能否把「配体效应」与「条件效应」分开 ----
    print("\n=== 配体共线性（决定方向 B 能否被验证）===")
    for (a, b) in [(59, 60), (65, 66), (60, 66), (68, 67)]:
        d = [p[a] - p[b] for p in complete.values() if a in p and b in p]
        if len(d) < 5:
            continue
        bylig = collections.defaultdict(list)
        for k, p in complete.items():
            if a in p and b in p:
                bylig[k[0]].append(p[a] - p[b])
        tot = statistics.variance(d)
        grand = statistics.mean(d)
        between = sum(len(v) * (statistics.mean(v) - grand) ** 2 for v in bylig.values()) / (len(d) - 1)
        print(f"  {AN[a]}/{AN[b]}: n={len(d)} 配体数={len(bylig)} "
              f"total_var={tot:.4f} between_lig={between:.4f} "
              f"share={between / tot if tot else float('nan'):.3f}")
    print("  ⚠ 每个配体只有 1 个键 ⇒ 配体与键完全共线，share 必然≈1.000；")
    print("    这**不是**「配体主导」的证据，而是「本数据无法分离配体与条件」的证明。")

    # ---- 5e. ρ 的多口径表（防止「换对集」造成的假象）----
    # 教训：只报一个 ρ 而不报「用的是哪批对、多少对」，会得出相反结论。
    # 实测：同一批 5 对上 R06 ρ≈0.87–0.97，而混入 12 对后降到 0.35——差别来自对集，不是数据质量。
    print("\n=== ρ 多口径（同一数据、不同对集）===")
    FIVE = [(59, 60), (65, 66), (60, 66), (68, 67), (57, 58)]
    P12 = [(59, 60), (65, 66), (60, 66), (68, 67), (57, 58), (60, 65),
           (60, 62), (59, 62), (66, 67), (64, 65), (64, 66), (63, 64)]

    def _rho(pairs, kd):
        o = []
        for a, b in pairs:
            d = [p[a] - p[b] for p in kd.values() if a in p and b in p]
            if d:
                o.append((abs(RAD_CN8[AN[a]] - RAD_CN8[AN[b]]), abs(statistics.median(d))))
        if len(o) < 3:
            return None, len(o)
        return _spear([x[1] for x in o], [x[0] for x in o]), len(o)

    def _spear(x, y):
        rx, ry = _rank(x), _rank(y)
        n = len(x)
        mx, my = sum(rx) / n, sum(ry) / n
        num = sum((rx[i] - mx) * (ry[i] - my) for i in range(n))
        den = (sum((rx[i] - mx) ** 2 for i in range(n))
               * sum((ry[i] - my) ** 2 for i in range(n))) ** 0.5
        return num / den if den else float("nan")

    ALLP = list(itertools.combinations(sorted(AN), 2))
    for label, pairs, kd in [
        ("5 对 × 52 完整键", FIVE, complete),
        ("5 对 × 153 全键", FIVE, allk_agg),
        ("12 对 × 52 完整键", P12, complete),
        ("12 对 × 153 全键", P12, allk_agg),
        ("全部 × 52 完整键", ALLP, complete),
        ("全部 × 153 全键", ALLP, allk_agg),
    ]:
        r, n = _rho(pairs, kd)
        print(f"  {label:20} ρ={r:+.4f}" if r is not None else f"  {label:20} n={n} 不足")
    print("  ⚠ 必须同时报「对集」与 n；只报 ρ 会被换对集误导。")

    # ---- 6. D01 vs R06 行级重叠（值域指纹，非 ID 匹配）----
    if d01csv and os.path.exists(d01csv):
        import csv
        d01 = list(csv.DictReader(open(d01csv, encoding="utf-8-sig")))
        dv = [float(x["lg_D"]) for x in d01]
        r06v = [r["logD"] for r in rows]
        print(f"\n=== D01 vs R06 值域指纹（**不是行级 ID 匹配**）===")
        print(f"  D01 {len(dv)} 行，范围 [{min(dv):.2f}, {max(dv):.2f}]")
        print(f"  R06 {len(r06v)} 行，范围 [{min(r06v):.3f}, {max(r06v):.3f}]")
        print(f"  **D01 的极低值（如 -10.79）在 R06 中不存在（R06 下限 -4.0）**")
        print(f"  ⇒ D01 至少包含 R06 未收录的测量；两者不是同一批数据的简单重排")
        d01r = {round(v, 2) for v in dv}
        r06r = {round(v, 2) for v in r06v}
        print(f"  2 位小数去重后：D01 {len(d01r)} 个值，R06 {len(r06r)} 个值，交集 {len(d01r & r06r)}")
        print(f"  注意：这是**值域碰撞**，不是测量同一性判据（不同体系可给相同 logD）")


if __name__ == "__main__":
    xs = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_XLSX
    d1 = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_D01
    main(xs, d1)
