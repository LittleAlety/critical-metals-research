#!/usr/bin/env python3
# G5-⑤ D20 条件效应方差分解（优先级 2 的主体）
#
# 问题：条件的三个维度（酸度 / HBD / xTOPO）各能解释多少选择性方差？
#       残差是否超出测量误差？（若超出，说明有真实的交互/未测因素）
#
# 数据：D20 = 2 酸 × 3 HBD × 2 xTOPO × 5 金属 = 12 完全平衡格，每格 1 次测量
#       选择性 = log10(D_a / D_b)，用 ±SD 传播得测量误差
#
# 方法：
#   平衡全因子设计，主效应方差分解（正交，各效应互不混杂）：
#     SS_acid  = (N/2) * Σ_levels (mean_acid - grand)^2
#     SS_hbd   = (N/3) * Σ_levels (mean_hbd  - grand)^2
#     SS_xtopo = (N/2) * Σ_levels (mean_xtopo - grand)^2
#     SS_resid = SS_total - 三者之和
#   残差与测量误差比较：
#     E[SS_resid | 纯噪声] ≈ df_resid × σ²_meas
#     比值 >> 1 ⇒ 存在真实交互或未测因素
#
# 依赖：openpyxl + stdlib（手写方差分解，不依赖 scipy）

import os
import re
import math
import collections
import statistics
from itertools import combinations

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D20_zenodo_23689464", "Ln_SX.xlsx")

METALS = [57, 60, 63, 65, 71]
AN = {57: "La", 60: "Nd", 63: "Eu", 65: "Tb", 71: "Lu"}


def pn(s):
    if s is None:
        return None, None
    t = str(s).replace("\xa0", " ")
    m = re.match(r"\s*([\d\s.]+?)\s*(?:±\s*([\d\s.]+))?\s*$", t)
    if not m:
        return None, None
    try:
        v = float(m.group(1).replace(" ", ""))
    except ValueError:
        return None, None
    sd = None
    if m.group(2):
        try:
            sd = float(m.group(2).replace(" ", ""))
        except ValueError:
            sd = None
    return v, sd


def load():
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    ws = wb["Folha1"]
    rows = list(ws.iter_rows(values_only=True))
    acid = hbd = None
    recs = []
    for r in rows[4:]:
        c = list(r)
        if len(c) < 8:
            continue
        if c[0] is not None and str(c[0]).strip():
            acid = str(c[0]).strip()
        if c[1] is not None and str(c[1]).strip():
            hbd = str(c[1]).strip()
        try:
            xt = float(c[2])
        except (TypeError, ValueError):
            continue
        if not acid or not hbd:
            continue
        D, SD = {}, {}
        for i, m in enumerate(METALS, 3):
            if i < len(c):
                D[m], SD[m] = pn(c[i])
        if sum(1 for v in D.values() if v is not None) < 3:
            continue
        recs.append(dict(acid=acid, hbd=hbd, xt=xt, D=D, SD=SD))
    return recs


def logse(v, s):
    if v is None or s is None or v <= 0:
        return None
    return s / (v * math.log(10))


def main():
    recs = load()
    print("=" * 92)
    print("G5-⑤ D20 条件效应方差分解：酸度 / HBD / xTOPO 各解释多少选择性方差")
    print("=" * 92)
    print("12 个完全平衡格（2 酸 × 3 HBD × 2 xTOPO），每格 1 次测量。")
    print("残差 = 全部交互 + 未测因素 + 测量噪声；用 ±SD 判断它是否超出纯噪声。\n")

    print(f"{'对':8} {'SS_total':>10} {'酸度':>8} {'HBD':>8} {'xTOPO':>8} {'残差':>8} "
          f"{'残差/噪声':>9}  主导因素")
    rows_out = []
    for a, b in combinations(METALS, 2):
        nm = f"{AN[a]}/{AN[b]}"
        cells = []
        for r in recs:
            da, db = r["D"].get(a), r["D"].get(b)
            if da is None or db is None or da <= 0 or db <= 0:
                continue
            y = math.log10(da / db)
            sa, sb = logse(da, r["SD"].get(a)), logse(db, r["SD"].get(b))
            se = math.sqrt((sa or 0) ** 2 + (sb or 0) ** 2)
            cells.append(dict(y=y, se=se, acid=r["acid"], hbd=r["hbd"], xt=r["xt"]))
        if len(cells) < 10:
            continue
        N = len(cells)
        grand = statistics.mean(c["y"] for c in cells)
        ss_total = sum((c["y"] - grand) ** 2 for c in cells)

        def ss_fac(key):
            grp = collections.defaultdict(list)
            for c in cells:
                grp[c[key]].append(c["y"])
            k = len(grp)
            return (N / k) * sum((statistics.mean(v) - grand) ** 2 for v in grp.values())

        ss_acid = ss_fac("acid")
        ss_hbd = ss_fac("hbd")
        ss_xt = ss_fac("xt")
        ss_resid = max(ss_total - ss_acid - ss_hbd - ss_xt, 0.0)

        # 期望残差（纯噪声）= df_resid * mean(se^2)
        df_resid = N - 1 - (2 - 1) - (3 - 1) - (2 - 1)
        mean_var = statistics.mean(c["se"] ** 2 for c in cells)
        exp_ss = df_resid * mean_var
        ratio = ss_resid / exp_ss if exp_ss > 0 else float("nan")

        parts = {"酸度": ss_acid, "HBD": ss_hbd, "xTOPO": ss_xt}
        dom = max(parts, key=parts.get)
        # 占比
        frag = {k: (v / ss_total if ss_total > 0 else 0) for k, v in parts.items()}
        rows_out.append(dict(nm=nm, N=N, total=ss_total, acid=ss_acid, hbd=ss_hbd,
                             xt=ss_xt, resid=ss_resid, ratio=ratio, frag=frag, dom=dom))
        print(f"{nm:8} {ss_total:10.4f} {ss_acid:8.4f} {ss_hbd:8.4f} {ss_xt:8.4f} "
              f"{ss_resid:8.4f} {ratio:9.2f}  {dom}({frag[dom]:.0%})")

    # ---- 汇总 ----
    print("\n" + "=" * 92)
    print("汇总：各因素占总方差的比例（10 对）")
    print("=" * 92)
    if rows_out:
        for k in ("酸度", "HBD", "xTOPO"):
            vals = [r["frag"][k] for r in rows_out]
            print(f"  {k:6} 中位占比 {statistics.median(vals):6.1%}  "
                  f"均值 {statistics.mean(vals):6.1%}  范围 [{min(vals):.0%}, {max(vals):.0%}]")
        res = [r["resid"] / r["total"] if r["total"] > 0 else 0 for r in rows_out]
        print(f"  残差   中位占比 {statistics.median(res):6.1%}  "
              f"均值 {statistics.mean(res):6.1%}  范围 [{min(res):.0%}, {max(res):.0%}]")
        print()
        print(f"  主导因素分布: {dict(collections.Counter(r['dom'] for r in rows_out))}")
        print()
        ratios = [r["ratio"] for r in rows_out]
        print(f"  残差/纯噪声 比值: 中位 {statistics.median(ratios):.2f}  "
              f"范围 [{min(ratios):.2f}, {max(ratios):.2f}]")
        n_gt2 = sum(1 for x in ratios if x > 2)
        print(f"  比值 >2（残差明显超出测量噪声）的对: {n_gt2}/{len(ratios)}")

    # ---- 判定 ----
    print("\n" + "=" * 92)
    print("判定")
    print("=" * 92)
    if rows_out:
        med_hbd = statistics.median([r["frag"]["HBD"] for r in rows_out])
        med_acid = statistics.median([r["frag"]["酸度"] for r in rows_out])
        med_xt = statistics.median([r["frag"]["xTOPO"] for r in rows_out])
        med_res = statistics.median([r["resid"] / r["total"] for r in rows_out])
        print(f"  条件三维合计中位解释率: {(med_hbd+med_acid+med_xt):.0%}")
        print(f"  残差（交互+未测+噪声）中位: {med_res:.0%}")
        print()
        if med_hbd > med_acid and med_hbd > med_xt:
            print("  ⇒ **配体体系（HBD）是最大单一因素**，酸度次之。")
            print("     含义：选对配体比调酸度更能改变选择性方向 ⇒ 结构模型有物理基础。")
        elif med_acid > med_hbd:
            print("  ⇒ **酸度是最大单一因素** ⇒ 条件模型有物理基础。")
        else:
            print("  ⇒ **xTOPO 是最大单一因素**。")
        print()
        if med_res > 0.5:
            print("  ⇒ 残差过半 ⇒ 三因素不足以解释选择性，存在强交互或未测因素。")
            print("     **任何只含这三因素的模型都会有很大不可解释部分。**")
        elif med_res < 0.2:
            print("  ⇒ 残差很小 ⇒ 三因素基本解释选择性。")
        else:
            print("  ⇒ 残差中等（{}）⇒ 三因素解释一部分，其余为交互/噪声。".format(f"{med_res:.0%}"))

    print("\n⚠ 局限：")
    print("  1. 每格只有 1 次测量 ⇒ **交互项与残差不可分离**，全部并入残差。")
    print("  2. 12 格、5 主效应自由度、7 残差自由度 ⇒ 检验力很低。")
    print("  3. 只有 5 个金属（缺 Pr/Sm/Gd/Dy/Er 等）⇒ 10 对，且不可代表全部镧系对。")
    print("  4. D20 是低共熔溶剂体系，**结论不可搬到 R06**。")


if __name__ == "__main__":
    main()
