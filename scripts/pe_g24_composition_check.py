#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g24_composition_check.py — 核查配体 3/9/10 的「总取代基组成」是否真的相同
=====================================================================================
CALIBER_CARD
  C  Context      : **★ 自我纠错核查**。DEC-1008 声称「配体 9 → 10 → 3 构成
                    **同一取代基集合**的不均衡度递增三点序列」，并据此把 H15 的
                    「效应可能非单调」子主张升级为 SUPPORTED。
                    **★ 本脚本用「拆开臂内逗号、统计全部 4 个取代基的多重集」
                    来独立核查该说法。**
                    **若 10 的总组成与 3/9 不同，则 DEC-1008 的前提错误，
                    必须撤销相关结论。**
  A  Assumption   : 「总组成」= 两个臂内的取代基**展开后**的多重集
                    （例如「n-octyl, methyl」表示该臂上有 1 个辛基 + 1 个甲基）。
                    **这与「按臂分组」是不同口径**（DEC-921 口径纪律）。
  L  Limitation   : 臂内写法来自 Table 1 的印刷文字；碳数估算另用于交叉核对。
  I  Input        : PLAN_E/g12_stammerga2020/stammerga2020_table1_15_DGA.csv
  B  Bounds       : 只读；输出核查结论
  E  Expectation  : 明确回答「9/10/3 是否同总组成」
  R  Reproduce    : python scripts/pe_g24_composition_check.py
"""
import csv
from collections import Counter

SRC = "PLAN_E/g12_stamberga2020/stamberga2020_table1_15_DGA.csv"


def expand(arm):
    """把臂内写法拆成取代基多重集"""
    parts = [p.strip() for p in arm.split(",") if p.strip()]
    return parts


def main():
    rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig")))
    print("=" * 94)
    print("★ 核查：配体 3 / 9 / 10 的「总取代基组成」是否相同")
    print("=" * 94)
    print()
    print("  %-4s %-26s %-26s %-34s" % ("配体", "N,N′ 臂", "N′,N′ 臂", "总组成（4 个取代基）"))
    comp = {}
    for r in rows:
        if r["no"] not in ("1", "3", "9", "10"):
            continue
        a = expand(r["N_N_substituent"])
        b = expand(r["Nprime_Nprime_substituent"])
        tot = Counter(a + b)
        key = tuple(sorted(tot.items()))
        comp[r["no"]] = key
        print("  %-4s %-26s %-26s %s"
              % (r["no"], r["N_N_substituent"], r["Nprime_Nprime_substituent"],
                 " + ".join("%s×%d" % (k, v) for k, v in sorted(tot.items()))))

    print()
    print("  按总组成分组：")
    from collections import defaultdict
    g = defaultdict(list)
    for no, k in comp.items():
        g[k].append(no)
    for k, v in sorted(g.items(), key=lambda kv: kv[1]):
        tag = "★★ 真正的同总组成组" if len(v) > 1 else "（单独）"
        print("    %-40s → 配体 %s  %s"
              % (" + ".join("%s×%d" % (a, b) for a, b in k), ",".join(v), tag))

    print()
    print("=" * 94)
    print("核查结论")
    print("=" * 94)
    if comp.get("3") == comp.get("9"):
        print("  ✔ 配体 3 与配体 9 **总组成相同** ⇒ 它们是真正的**结构同分异构体**")
        print("    （DEC-1008 关于「同一取代基集合、不同分配」的**这一部分成立**）")
    else:
        print("  ✘ 配体 3 与 9 总组成不同")
    if comp.get("10") == comp.get("3"):
        print("  ✔ 配体 10 与 3 总组成相同 ⇒ 「9→10→3 三点序列」成立")
    else:
        print("  ✘★ 配体 10 与配体 3 **总组成不同** ⇒")
        print("     「配体 9 → 10 → 3 构成同一取代基集合的不均衡度递增三点序列」"
              "**这一说法不成立**")
        print("     ⇒ DEC-1008 的「三点序列」前提**错误**")
        print("     ⇒ 由该前提推出的「分布不均衡的三点非单调（9→10→3 的 D_Nd "
              "跨 2410×、先降后升）」**必须撤销**")
        print("     ⇒ H15 的「效应可能非单调」子主张**不能**由该三点序列支持，"
              "**升级必须撤回**")
        print("     ⇒ ★ 幸而：非单调性在**支化位置**（Stamberga 系列 B：32→211→97）"
              "上独立成立")
        print("     ⇒ H15 的整体判定回到 **SUPPORTED_WEAK**"
              "（「可能非单调」由支化位置一例支持）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
