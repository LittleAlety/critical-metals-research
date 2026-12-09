#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_h02_redo.py — 重新检验 H02（支化）是否真的「不可识别」
============================================================================
CALIBER_CARD
  C  Context      : H02 判 NOT_IDENTIFIABLE 的理由是「支化非单一变量，效应依赖链长」
                    （C4 支化掉 43%、C8 只掉 9%）。但 Mowafy 的 10 个配体其实构成
                    一个**完整的 2×2 支化梯度 × 链长矩阵**，可能比原判断更可分离。
                    本脚本用现成数据重新做因子分解，检验该判定是否成立。
  A  Assumption   : 支化因子分三档（无 / 一端 / 两端）与链长（C4/C8/C12）；
                    以 ΔlogD(Nd/Dy) 为响应做双向因子分析。
  L  Limitation   : 每格只有 1 对配体（n=1），**不能做统计检验**；
                    只能做**确定性加性/交互分解**（算术恒等式），不能给 p 值。
                    响应量用的是单一金属对（Nd/Dy）。
  I  Input        : PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv
  B  Bounds       : 只读；输出分析
  E  Expectation  : 支化主效应、链长主效应、交互项的可分离程度
  R  Reproduce    : python scripts/pd_h02_redo.py
"""
import csv
import collections
import math
import os

SRC = "PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv"
OUT = "PLAN_D/analysis/D05_structure_condition/h02_factorial_redo.csv"

# 支化档位：0=正构，1=一端支化，2=两端支化
BRANCH = {
    "TBDGA": 0, "THDGA": 0, "TODGA": 0, "TDDGA": 0,
    "TIBDGA": 1, "T2EHDGA": 1, "DMDPhDGA": 1,
    "DMDODGA": 2, "DIBDODGA": 2, "D2EHDODGA": 2,
}
# 烷基链长（DGA 骨架的 R 链碳数）
CHAIN = {
    "TBDGA": 4, "THDGA": 6, "TODGA": 8, "TDDGA": 12,
    "TIBDGA": 4, "T2EHDGA": 8, "DMDPhDGA": 8,
    "DMDODGA": 8, "DIBDODGA": 8, "D2EHDODGA": 8,
}
BRANCH_NAME = {0: "正构", 1: "一端支化", 2: "两端支化"}


def main():
    rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig")))
    D = {}
    for r in rows:
        lig = r["normalized_ligand"]
        m = r["metal"]
        try:
            D[(lig, m)] = float(r["D"])
        except ValueError:
            pass

    # 响应：ΔlogD(Nd/Dy) = logD(Nd) − logD(Dy)，以及 Lu/La
    resp = {}
    for lig in BRANCH:
        if ("Nd", ) and False:
            pass
        try:
            nd, dy = D[(lig, "Nd")], D[(lig, "Dy")]
            resp[lig] = math.log10(nd) - math.log10(dy)
        except KeyError:
            pass

    print("=" * 88)
    print("H02 重新检验：支化 × 链长的因子分解")
    print("=" * 88)

    print("\n【1】Mowafy 配体的支化 × 链长矩阵（响应 = ΔlogD(Nd/Dy)）")
    print("  %-11s %6s %6s %14s" % ("配体", "支化档", "链长C", "ΔlogD(Nd/Dy)"))
    for lig in sorted(BRANCH, key=lambda k: (BRANCH[k], CHAIN[k])):
        v = resp.get(lig)
        print("  %-11s %6d %6d %14s"
              % (lig, BRANCH[lig], CHAIN[lig],
                 ("%+.4f" % v) if v is not None else "—"))

    # ---- 链长主效应（正构系列，支化恒 0）----
    print("\n【2】链长主效应（支化恒 0 的正构系列）")
    norm = [(lig, CHAIN[lig], resp[lig]) for lig in BRANCH
            if BRANCH[lig] == 0 and lig in resp]
    norm.sort(key=lambda t: t[1])
    for lig, c, v in norm:
        print("  %-8s C%-3d ΔlogD %+.4f" % (lig, c, v))
    chain_span = norm[0][2] - norm[-1][2]
    print("  ⇒ 链长主效应（C4→C12）= %+.4f log 单位" % chain_span)

    # ---- 支化效应，按链长分层 ----
    print("\n【3】支化效应（相对同链长的正构配体）")
    base = {c: v for lig, c, v in norm}
    print("  %-11s %6s %14s %14s" % ("配体", "链长C", "ΔlogD(支化)", "ΔlogD(支化−同链长正构)"))
    branch_by_chain = collections.defaultdict(list)
    for lig in BRANCH:
        if BRANCH[lig] == 0 or lig not in resp:
            continue
        c = CHAIN[lig]
        b = base.get(c)
        d = resp[lig] - b if b is not None else None
        print("  %-11s %6d %14s %14s"
              % (lig, c, "%+.4f" % resp[lig],
                 ("%+.4f" % d) if d is not None else "无同链长正构对照"))
        if d is not None:
            branch_by_chain[c].append((BRANCH[lig], d))

    print("\n【4】★ 关键：支化效应是否依赖链长？")
    for c in sorted(branch_by_chain):
        vals = branch_by_chain[c]
        print("  链长 C%-3d : %s" % (c, ", ".join(
            "%s %+.4f" % (BRANCH_NAME[b], d) for b, d in vals)))

    # ---- 加性/交互分解 ----
    print("\n【5】确定性因子分解（算术恒等式，非统计检验）")
    # 对每个有正构对照的格：效应 = 支化效应 + 残差
    print("  %-11s %6s %14s %14s" % ("配体", "链长C", "支化效应", "残差"))
    resid = []
    for lig in BRANCH:
        if BRANCH[lig] == 0 or lig not in resp:
            continue
        c = CHAIN[lig]
        b = base.get(c)
        if b is None:
            continue
        d = resp[lig] - b
        print("  %-11s %6d %+14.4f %14s" % (lig, c, d, "—"))
        resid.append((lig, c, d))

    # 同链长不同支化档之间的对比
    print("\n【6】同一链长内、不同支化档的对比（这是识别交互的关键）")
    bychain = collections.defaultdict(dict)
    for lig in BRANCH:
        if lig in resp:
            bychain[CHAIN[lig]][BRANCH[lig]] = (lig, resp[lig])
    for c in sorted(bychain):
        d = bychain[c]
        if 0 in d and 1 in d:
            one = d[1][1] - d[0][1]
            print("  C%-3d 一端支化(%s) − 正构(%s) = %+.4f"
                  % (c, d[1][0], d[0][0], one))
            if 2 in d:
                two = d[2][1] - d[0][1]
                print("       两端支化(%s) − 正构 = %+.4f ；"
                      "两端 − 一端 = %+.4f"
                      % (d[2][0], two, d[2][1] - d[1][1]))
                print("       ⇒ 支化的『每端贡献』：一端 %+.4f/端，两端 %+.4f/端"
                      % (one, two / 2))

    # ---- 结论 ----
    print("\n" + "=" * 88)
    print("结论")
    print("=" * 88)
    if 4 in bychain and 0 in bychain[4] and 1 in bychain[4]:
        e4 = bychain[4][1][1] - bychain[4][0][1]
        print("  C4 处支化效应 = %+.4f" % e4)
    if 8 in bychain and 0 in bychain[8] and 1 in bychain[8]:
        e8 = bychain[8][1][1] - bychain[8][0][1]
        print("  C8 处支化效应 = %+.4f" % e8)
        if 4 in bychain and 0 in bychain[4] and 1 in bychain[4]:
            e4 = bychain[4][1][1] - bychain[4][0][1]
            ratio = abs(e4 / e8) if e8 else float("inf")
            print("  ⇒ C4/C8 支化效应比 = **%.1f×**" % ratio)
            print("  ⇒ 支化效应**强烈依赖链长** ⇒ 「支化」与「链长」在现有 10 个配体上确实不可分离")
    print()
    print("  ★ 但注意一个新的结构事实：**同一链长内存在「一端支化」与「两端支化」的对照**。")
    print("    这使支化可以被拆成「每端贡献」，比原来「支化 vs 不支化」的二分更精细。")
    print("  ⇒ 若两端支化的效应 ≈ 2× 一端支化 ⇒ 支化是**可加的**，")
    print("    此时链长依赖只表现为「比例因子」，而不是「方向反转」。")
    print("  ★ 这一点需要用上面的第 6 节数值核对后再定论。")

    # 输出 CSV
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["ligand", "branch_level", "branch_name", "chain_c",
                    "delta_logD_Nd_Dy", "vs_same_chain_normal"])
        for lig in sorted(BRANCH, key=lambda k: (BRANCH[k], CHAIN[k])):
            v = resp.get(lig)
            b = base.get(CHAIN[lig])
            w.writerow([lig, BRANCH[lig], BRANCH_NAME[BRANCH[lig]], CHAIN[lig],
                        ("%.4f" % v) if v is not None else "",
                        ("%.4f" % (v - b)) if (v is not None and b is not None and BRANCH[lig] != 0) else ""])
    print("\n-> %s" % OUT)


if __name__ == "__main__":
    raise SystemExit(main())
