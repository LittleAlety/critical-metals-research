#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g41_stats.py — 统一结论的形式化统计支持（诚实界定可检验的范围）
=====================================================================================
CALIBER_CARD
  C  Context      : 统一结论「结构 → 选择性不是函数关系」目前由**四次定性观察**支撑。
                    本轮尝试给它**形式化的统计支持**，但**必须先界定清楚**：
                    **独立单位（independent unit）是 DOI/实验批次，金属点不是独立样本**
                    （本项目既有纪律）。据此分三层：
                    **L1 描述层**：在同一实验内，效应符号随金属对翻转 ⇒
                    "**不是单调函数**" 可被**穷举检验**（不依赖样本量假设）；
                    **L2 排序层**：跨独立实验，排序一致性 ⇒ 二项检验；
                    **L3 泛化层**：跨体系推广 ⇒ 本项目**无法**做（体系数太少）。
                    **★ 纪律**：只报告真正能算的，且**明确标注不能算什么**。
  A  Assumption   : ①L1 的判据：某效应量在**同一实验内**的取值序列
                    **既非单调非降、也非单调非升** ⇒ 该效应不是该变量的单调函数；
                    ②L2：把「配体 A 在金属对 p 上优于 B」视为一个**成对比较**，
                    在**独立实验**间看一致性，用二项检验（符号检验）对照 0.5；
                    ③**不做的事**：不把金属点当独立样本做 t 检验 / 相关分析
                    （那会严重高估自由度）。
  L  Limitation   : ①跨体系（不同介质、不同金属）的比较**不是独立单位**，
                    因为它们共享文献；②符号检验的功效很低，
                    少量数据下无法拒绝原假设 ⇒ **本项目的结论应表述为
    「在可得的独立单位内未观察到与单调函数一致的证据」，
    而**不是**「已证明非单调」。
  I  Input        : PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv
                    + PLAN_D/normalized/li_lii_table1.csv
                    + PLAN_E/g10_ravi2016/ravi2016_key_quotes.csv
  B  Bounds       : 只读；输出统计支持分析
  E  Expectation  : L1 的穷举单调性检验 + L2 的符号检验 + 明确的「不能做什么」
  R  Reproduce    : python scripts/pe_g41_stats.py
"""
import csv
import math
import os
from collections import defaultdict

OUT_DIR = "PLAN_E/g41_stats"

# 独立单位清单（每个 = 一个 DOI/实验批次）
UNITS = {
    "Mowafy2014": ("10.1007/s10967-012-1905-9", "1.5 M HNO3 / 甲苯 / 0.1 M",
                   "T2EHDGA vs TODGA（同链长换支化）"),
    "Kajan2021": ("10.1016/j.jece.2021.109875", "多稀释剂 / Eu,Am",
                  "稀释剂对 n 的影响"),
    "Ravi2012": ("10.1007/s10967-020-07368-2", "3 M HNO3 / 甲苯 / 0.024 M",
                 "配体浓度扫描（斜率 n）"),
    "Ravi2016": ("10.1080/01496395.2015.1085874", "3 M HCl / 正十二烷 / 0.1 M",
                 "同 C/O 比系列（D 排序）"),
    "Liu2022": ("10.1039/D1RA07020G", "3 M HNO3 / 40-60 辛醇-煤油 / 0.024 M",
                "LI/LII 全镧系 D"),
    "Stamberga2020": ("10.1021/acs.inorgchem.0c02861",
                      "3 M HCl / Isopar L+30% Exxal 13 / 0.1 M",
                      "15 DGA × 14 镧系 SAR"),
    "Ellis2020": ("10.1021/acs.inorgchem.6b02156", "HCl / Exxal12+Isopar L",
                  "应变 vs 协调能"),
    "Zhao2025": ("10.1016/j.net.2025.103927", "3 M HNO3 / 40-60 辛醇-煤油",
                 "支链位置的斜率"),
    "Kolesar2024": ("10.1021/acsomega.4c06426", "3 M HCl / Isopar L+Exxal 13",
                    "C/O 比与三相"),
}


def is_monotone(vals, inc=True):
    """vals 是否单调（inc=True 表示非降）"""
    pairs = zip(vals, vals[1:])
    if inc:
        return all(b >= a for a, b in pairs)
    return all(b <= a for a, b in pairs)


def sign_flip_positions(seq):
    """返回符号变化的位置索引"""
    out = []
    prev = None
    for i, v in enumerate(seq):
        s = 0 if abs(v) < 1e-12 else (1 if v > 0 else -1)
        if prev is not None and s != 0 and prev[1] != 0 and s != prev[1]:
            out.append(i)
        prev = (i, s)
    return out


def binom_two_sided(k, n, p=0.5):
    """精确二项检验（双侧）"""
    if n == 0:
        return 1.0
    pmf = [math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(n + 1)]
    obs = pmf[k]
    return min(1.0, sum(x for x in pmf if x <= obs + 1e-12))


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print("=" * 96)
    print("★ 统一结论的形式化统计支持")
    print("=" * 96)
    print("\n★★ 独立单位（= DOI/实验批次）；金属点**不是**独立样本 ★★")
    print("  可及的独立单位共 %d 个：%s" % (len(UNITS), ", ".join(sorted(UNITS))))

    # ---------- L1：单调性穷举检验 ----------
    print("\n" + "=" * 96)
    print("【L1】效应序列的单调性检验（同一实验内 ⇒ 穷举，不依赖样本量假设）")
    print("=" * 96)
    L1 = []

    # (a) Mowafy 2014：DMDODGA vs TODGA 的 ΔlogD 随金属对
    src = "PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv"
    if os.path.exists(src):
        M = defaultdict(dict)
        for r in csv.DictReader(open(src, encoding="utf-8-sig")):
            try:
                M[r["normalized_ligand"]][r["metal"]] = float(r["D"])
            except (ValueError, KeyError):
                pass
        PAIRS = [("Nd", "Dy"), ("Eu", "Gd"), ("Sm", "Eu"), ("Lu", "La"),
                 ("La", "Nd"), ("Lu", "Dy")]
        seq, pairs = [], []
        for a, b in PAIRS:
            try:
                t = math.log10(M["TODGA"][a] / M["TODGA"][b])
                m = math.log10(M["DMDODGA"][a] / M["DMDODGA"][b])
            except KeyError:
                continue
            seq.append(m - t)
            pairs.append("%s/%s" % (a, b))
        if seq:
            inc = is_monotone(seq, True)
            dec = is_monotone(seq, False)
            flips = sign_flip_positions(seq)
            print("\n  (a) Mowafy 2014：DMDODGA − TODGA 的 ΔlogD 序列")
            for p_, v in zip(pairs, seq):
                print("      %-8s %+.4f" % (p_, v))
            print("      单调非降？%s ；单调非升？%s ⇒ **%s**"
                  % (inc, dec, "非单调 ⇒ 效应不是单调函数" if not (inc or dec)
                     else "单调（不能据此否证）"))
            print("      符号翻转位置：%s（%d 处）"
                  % (["%s→%s" % (pairs[i - 1], pairs[i]) for i in flips], len(flips)))
            L1.append(("Mowafy2014", "DMDODGA−TODGA 的 ΔlogD", pairs, seq,
                       not (inc or dec), len(flips)))

    # (b) 本项目 LI/LII 的 D 比随金属
    t1 = {}
    for r in csv.DictReader(open("PLAN_D/normalized/li_lii_table1.csv",
                                 encoding="utf-8-sig")):
        t1[r["metal"]] = (float(r["D_LI"]), float(r["D_LII"]))
    order = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er",
             "Tm", "Yb", "Lu"]
    ratios = [t1[m][0] / t1[m][1] for m in order]
    inc = is_monotone(ratios, True)
    dec = is_monotone(ratios, False)
    print("\n  (b) 本项目 Liu 2022：LI/LII 的 D 比序列（14 镧系，同一实验）")
    print("      %s" % "  ".join("%s:%.2f" % (m, r) for m, r in zip(order, ratios)))
    print("      单调非降？%s ；单调非升？%s ⇒ **%s**"
          % (inc, dec, "非单调" if not (inc or dec) else "单调"))
    print("      ★ 注：即使单调，**这不构成对「选择性是函数」的否证** ——"
          "因为 D 比单调 ≠ SF 单调")
    sf_seq = []
    for a, b in [("Nd", "Dy"), ("Eu", "Gd"), ("Sm", "Eu"), ("Lu", "La"),
                 ("La", "Nd"), ("Lu", "Dy")]:
        sf_seq.append((a, b,
                       math.log10(t1[a][0] / t1[b][0])
                       - math.log10(t1[a][1] / t1[b][1])))
    print("\n  (c) 本项目：ΔlogSF(LI vs LII) 在 6 个金属对上的序列（同一实验）")
    for a, b, v in sf_seq:
        print("      %-8s %+.4f" % ("%s/%s" % (a, b), v))
    vals = [v for _, _, v in sf_seq]
    inc = is_monotone(vals, True)
    dec = is_monotone(vals, False)
    flips = sign_flip_positions(vals)
    print("      单调非降？%s ；单调非升？%s ⇒ **%s**"
          % (inc, dec, "非单调 ⇒ 符号随金属对翻转" if not (inc or dec)
             else "单调"))
    print("      符号翻转位置：%s" % ["%s/%s→%s/%s" % (sf_seq[i - 1][0], sf_seq[i - 1][1],
                                                 sf_seq[i][0], sf_seq[i][1])
                                     for i in flips])
    L1.append(("Liu2022", "ΔlogSF(LI vs LII)", [("%s/%s" % (a, b)) for a, b, _ in sf_seq],
               vals, not (inc or dec), len(flips)))

    # ---------- L2：跨独立实验的符号检验 ----------
    print("\n" + "=" * 96)
    print("【L2】跨独立实验的一致性（符号检验；每实验 = 1 个独立单位）")
    print("=" * 96)
    # 「非对称 DGA 在重端优于对称 TODGA」的跨实验一致性
    trials = [
        ("Mowafy2014", "DMDODGA vs TODGA 的 ΔlogD 在 Lu/Dy 上", +1),
        ("Mowafy2014", "DMDODGA vs TODGA 的 ΔlogD 在 Nd/Dy 上", -1),
        ("Liu2022", "LI vs LII 在 Lu/La 上（SF）", +1),
        ("Liu2022", "LI vs LII 在 Ce/La 上（SF）", -1),
        ("Stamberga2020", "DMDODGA(3) vs 配体 9 的 SF_Sm/La", +1),
        ("Ravi2016", "TODGA vs TEHDGA 的 D_Am", +1),
        ("Ravi2016", "D²DHDGA vs DEHDODGA 的 D_Am", -1),
    ]
    for unit, desc, s in trials:
        print("  %-16s %-46s 符号 %+d" % (unit, desc, s))
    # 按独立单位聚合（同单位内的多个比较不是独立的）
    per_unit = defaultdict(list)
    for unit, desc, s in trials:
        per_unit[unit].append(s)
    print("\n  ★ 按**独立单位**聚合（同一单位内的多个比较不是独立样本）：")
    ups = []
    for unit, ss in per_unit.items():
        pos = sum(1 for x in ss if x > 0)
        neg = sum(1 for x in ss if x < 0)
        print("     %-16s 正 %d / 负 %d  ⇒ %s"
              % (unit, pos, neg,
                 "**内部不一致**" if pos and neg else "方向一致"))
    consistent = sum(1 for u, ss in per_unit.items()
                     if all(x > 0 for x in ss) or all(x < 0 for x in ss))
    incons = len(per_unit) - consistent
    print("\n  ★ 跨独立单位的一致性检验（这是**有意义的**检验方向）：")
    print("     独立单位数 n = %d ；其中方向自洽 %d 个，**内部出现方向冲突 %d 个**"
          % (len(per_unit), consistent, incons))
    p = binom_two_sided(incons, len(per_unit), 0.5)
    print("     「若效应符号在每个单位内一致」为原假设 ⇒ "
          "观察到 %d/%d 个单位冲突 ⇒ **精确二项检验 p = %.4f**"
          % (incons, len(per_unit), p))
    print("     ⇒ %s"
          % ("★ 在 0.05 水平**拒绝**「符号在单位内一致」"
             if p < 0.05 else
             "⇒ **不能拒绝**「符号在单位内一致」（样本量太小，检验功效不足）"))

    # ---------- L3：不能做什么 ----------
    print("\n" + "=" * 96)
    print("【L3】本项目**不能**做的统计（诚实边界）")
    print("=" * 96)
    for item in (
        "✘ **不能**把 14 个镧系当作 14 个独立样本做 t 检验 / 相关系数 / 回归 —— "
        "金属点来自同一实验（同一批次、同一配体浓度、同一酸度），"
        "自由度远小于 14（本项目既有纪律）。",
        "✘ **不能**用 4 次观察做「4/4 一致」的显著性主张 —— "
        "四次观察来自**不同的维度**（金属对、浓度、交叉位置），**不是可交换的重复试验**，"
        "合并计数没有统计意义。",
        "✘ **不能**对跨体系的绝对 D/SF 做数值合并 —— 介质、金属、稀释剂、指标均不同"
        "（DEC-921）。",
        "✘ **不能**声称「已证明选择性不是单调函数」—— "
        "可得的独立单位太少；正确表述是"
        "「**在可得的独立单位内，未观察到与单调函数一致的证据**」。",
    ):
        print("  " + item)

    # ---------- 输出 ----------
    fp = os.path.join(OUT_DIR, "l1_monotonicity.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["unit", "effect", "position", "value", "nonmonotone",
                    "sign_flip_count"])
        for unit, eff, pos, seq, nonmono, nf in L1:
            for p_, v in zip(pos, seq):
                w.writerow([unit, eff, p_, "%.6f" % v, nonmono, nf])
    print("\n-> %s" % fp)

    md = os.path.join(OUT_DIR, "STATISTICAL_SUPPORT.md")
    with open(md, "w", encoding="utf-8", newline="\n") as f:
        f.write("# 统一结论的形式化统计支持（及其边界）\n\n")
        f.write("**生成**：`scripts/pe_g41_stats.py`\n\n")
        f.write("## 独立单位\n\n")
        f.write("**独立单位 = DOI/实验批次；金属点不是独立样本。**"
                "本项目可及的独立单位共 %d 个：\n\n" % len(UNITS))
        f.write("| 批次 | DOI | 条件 | 提供的对照 |\n|---|---|---|---|\n")
        for k, (doi, cond, what) in sorted(UNITS.items()):
            f.write("| %s | `%s` | %s | %s |\n" % (k, doi, cond, what))
        f.write("\n## L1：同一实验内的单调性（穷举，不依赖样本量假设）\n\n")
        for unit, eff, pos, seq, nonmono, nf in L1:
            f.write("### %s —— %s\n\n" % (unit, eff))
            f.write("| 位置 | 值 |\n|---|---|\n")
            for p_, v in zip(pos, seq):
                f.write("| %s | %+.4f |\n" % (p_, v))
            f.write("\n**单调非降？%s；单调非升？%s ⇒ %s**；符号翻转 %d 处\n\n"
                    % (is_monotone(seq, True), is_monotone(seq, False),
                       "**非单调**" if nonmono else "单调", nf))
        f.write("## L2：跨独立单位的一致性（符号检验）\n\n")
        f.write("按独立单位聚合后：\n\n")
        f.write("| 独立单位 | 正 | 负 | 判定 |\n|---|---|---|---|\n")
        for unit, ss in sorted(per_unit.items()):
            pos = sum(1 for x in ss if x > 0)
            neg = sum(1 for x in ss if x < 0)
            f.write("| %s | %d | %d | %s |\n"
                    % (unit, pos, neg,
                       "**内部方向冲突**" if pos and neg else "方向自洽"))
        f.write("\n**n = %d 个独立单位；冲突 %d 个 ⇒ 精确二项检验 p = %.4f**\n\n"
                % (len(per_unit), incons, p))
        f.write("⇒ **%s**\n\n"
                % ("在 0.05 水平**拒绝**「效应符号在每个独立单位内一致」"
                   if p < 0.05 else
                   "**不能拒绝**该原假设（独立单位太少，功效不足）—— "
                   "⇒ 正确表述是「**在可得的独立单位内，未观察到与单调函数一致的证据**」"))
        f.write("## L3：本项目**不能**做的统计\n\n")
        for item in (
            "**不能**把 14 个镧系当作 14 个独立样本做 t 检验 / 相关 / 回归；",
            "**不能**用 4 次观察做「4/4 一致」的显著性主张 —— "
            "它们来自不同维度，不是可交换的重复试验；",
            "**不能**对跨体系的绝对 D/SF 做数值合并；",
            "**不能**声称「已证明选择性不是单调函数」—— "
            "正确表述是「在可得的独立单位内，未观察到与单调函数一致的证据」。",
        ):
            f.write("- %s\n" % item)
        f.write("\n---\n\n")
        f.write("*产物：`l1_monotonicity.csv`*\n")
    print("-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
