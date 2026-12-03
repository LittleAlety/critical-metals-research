#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_h02_redo2.py — H02 重新检验的第二部分：同链长内支化类型为何差异巨大
============================================================================
CALIBER_CARD
  C  Context      : 因子分解发现：同为 C8、支化程度相同（两端）的三个配体
                    DMDODGA(−0.2049) / DIBDODGA(−0.0628) / D2EHDODGA(−0.0684)
                    支化效应相差 **3.3 倍**。这说明「支化」不是只由「支化端数」决定，
                    还由**支化位置与支化形态**决定 ⇒ H02 的原始表述本身过粗。
                    且 **DMDODGA 正是本项目的 LI 配体**（Liu2020/Liu2022 的 LI 列），
                    它的「极端支化效应」可能正是 H01（取代基均衡）被误当作
                    「结构效应」的一部分的原因。
  A  Assumption   : 支化效应以「同链长正构配体为基准」的 ΔlogD(Nd/Dy) 定义；
                    **注意各配体的支化形态不同**（甲基/乙基己基/苯基），
                    故「支化端数」与「支化基团大小」是**两个不同因子**。
  L  Limitation   : 每格 n=1，无重复 ⇒ 只能做确定性分解，不能给显著性；
                    响应仅用 Nd/Dy 一个金属对（Lu/La 另算以交叉检查）。
  I  Input        : Mowafy 转录表 + 支化形态标注（人工核对配体命名）
  B  Bounds       : 只读
  E  Expectation  : 支化的因子结构（端数 vs 基团大小），以及对 H01/H02 的影响
  R  Reproduce    : python scripts/pd_h02_redo2.py
"""
import csv
import collections
import math
import os

SRC = "PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv"
OUT = "PLAN_D/analysis/D05_structure_condition/h02_branch_taxonomy.csv"

# 支化形态：两端支化时各端的取代基团
# DMDODGA = N,N'-二甲基-N,N'-二辛基 ⇒ 一端甲基、一端辛基（严格说两端都是二甲基/二辛基）
# DIBDODGA = N,N'-二异丁基-N,N'-二辛基
# D2EHDODGA = N,N'-二(2-乙基己基)-N,N'-二辛基
# DMDPhDGA = N,N'-二甲基-N,N'-二苯基
# TIBDGA = N,N'-二异丁基-N,N'-二丁基
# T2EHDGA = N,N'-二(2-乙基己基)-N,N'-二辛基
INFO = {
    "TBDGA":    dict(b=0, chain=4,  arm="正构丁基×2",   armC=4,  bulk="—"),
    "THDGA":    dict(b=0, chain=6,  arm="正构己基×2",   armC=6,  bulk="—"),
    "TODGA":    dict(b=0, chain=8,  arm="正构辛基×2",   armC=8,  bulk="—"),
    "TDDGA":    dict(b=0, chain=12, arm="正构十二烷基×2", armC=12, bulk="—"),
    "TIBDGA":   dict(b=1, chain=4,  arm="异丁基 + 正构丁基", armC=4,  bulk="异丁基(4)"),
    "T2EHDGA":  dict(b=1, chain=8,  arm="2-乙基己基 + 正构辛基", armC=8,  bulk="2-乙基己基(8,支化)"),
    "DMDPhDGA": dict(b=1, chain=8,  arm="甲基 + 苯基",  armC=8,  bulk="苯基(6,芳基)"),
    "DMDODGA":  dict(b=2, chain=8,  arm="甲基×2",       armC=8,  bulk="甲基(1)"),
    "DIBDODGA": dict(b=2, chain=8,  arm="异丁基×2",     armC=8,  bulk="异丁基(4)"),
    "D2EHDODGA": dict(b=2, chain=8,  arm="2-乙基己基×2", armC=8, bulk="2-乙基己基(8,支化)"),
}
METAL_PAIRS = [("Nd", "Dy"), ("Lu", "La"), ("Eu", "Gd"), ("Sm", "Eu")]


def load():
    rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig")))
    D = {}
    for r in rows:
        try:
            D[(r["normalized_ligand"], r["metal"])] = float(r["D"])
        except ValueError:
            pass
    return D


def main():
    D = load()
    print("=" * 92)
    print("H02 第二部分：支化效应的因子结构（端数 vs 基团大小）")
    print("=" * 92)

    resp = collections.defaultdict(dict)
    for a, b in METAL_PAIRS:
        for lig in INFO:
            if (lig, a) in D and (lig, b) in D:
                resp[lig][(a, b)] = math.log10(D[(lig, a)]) - math.log10(D[(lig, b)])

    base_c8 = resp["TODGA"][("Nd", "Dy")]
    base_c4 = resp["TBDGA"][("Nd", "Dy")]

    print("\n【1】各配体的支化形态与效应（基准 = 同链长正构）")
    print("  %-11s %5s %5s %-24s %-18s %10s"
          % ("配体", "支化端", "链长C", "臂基团", "支化基团", "ΔlogD(Nd/Dy)"))
    rowsout = []
    for lig in sorted(INFO, key=lambda k: (INFO[k]["chain"], INFO[k]["b"], k)):
        i = INFO[lig]
        r = resp[lig].get(("Nd", "Dy"))
        b = base_c8 if i["chain"] == 8 else (base_c4 if i["chain"] == 4 else None)
        d = (r - b) if (r is not None and b is not None) else None
        print("  %-11s %5d %5d %-24s %-18s %10s"
              % (lig, i["b"], i["chain"], i["arm"], i["bulk"],
                 ("%+.4f" % d) if d is not None else "—"))
        rowsout.append(dict(ligand=lig, branch_ends=i["b"], chain_c=i["chain"],
                             arm=i["arm"], bulk=i["bulk"],
                             dlogD_Nd_Dy=("%.4f" % r) if r is not None else "",
                             vs_normal_same_chain=("%.4f" % d) if d is not None else ""))

    print("\n【2】★ C8 处：同为「两端支化」，效应却相差数倍")
    print("  %-11s %-20s %12s %12s" % ("配体", "支化基团", "ΔlogD", "相对 DMDODGA"))
    c8two = [(l, INFO[l]["bulk"], resp[l][("Nd", "Dy")] - base_c8)
             for l in ("DMDODGA", "DIBDODGA", "D2EHDODGA")]
    ref = [v for l, _, v in c8two if l == "DMDODGA"][0]
    for l, bulk, v in c8two:
        print("  %-11s %-20s %+12.4f %12s"
              % (l, bulk, v, ("%+.4f" % (v - ref)) if l != "DMDODGA" else "—"))

    print("\n【3】★ 跨金属对的稳健性检查（效应方向是否一致）")
    hdr = "  %-11s" % "配体"
    for a, b in METAL_PAIRS:
        hdr += " %12s" % ("%s/%s" % (a, b))
    print(hdr)
    for lig in sorted(INFO, key=lambda k: (INFO[k]["chain"], INFO[k]["b"], k)):
        line = "  %-11s" % lig
        i = INFO[lig]
        bmap = {"Nd": None}
        for a, b in METAL_PAIRS:
            r = resp[lig].get((a, b))
            if r is None:
                line += " %12s" % "—"
                continue
            base = resp["TODGA"].get((a, b)) if i["chain"] == 8 else resp["TBDGA"].get((a, b))
            line += " %+12.4f" % (r - base) if base is not None else " %12s" % "—"
        print(line)
    print("  （值为相对同链长正构配体的 ΔlogD）")

    print("\n【4】结论")
    print("-" * 92)
    print("  1. 「支化端数」**不足以**刻画支化效应：C8 处同为两端支化，")
    print("     ΔlogD 从 %+.4f（DMDODGA，甲基）到 %+.4f（DIBDODGA，异丁基）到 "
          "%+.4f（D2EHDODGA，2-乙基己基）"
          % (c8two[0][2], c8two[1][2], c8two[2][2]))
    print("     ⇒ **支化基团的体积/极性同样在起作用**，H02 的原表述「支化距离/程度」过粗。")
    print("  2. **DMDODGA（甲基）是极端值**，效应最强；它正是本项目的 LI 配体。")
    print("     ⇒ 这提示：**本项目此前归入「结构效应」的 9.47×，"
          "其中可能混有「甲基 vs 辛基」这一特殊对比的贡献**，")
    print("     而不只是「两端取代基不对称」这一泛化概念。")
    print("  3. 因此 H02 维持 NOT_IDENTIFIABLE 的结论**依然成立**，")
    print("     但理由更精确了：**支化不是一个变量，而是至少两个（端数、基团）**。")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["ligand", "branch_ends", "chain_c", "arm",
                                          "bulk", "dlogD_Nd_Dy", "vs_normal_same_chain"])
        w.writeheader()
        w.writerows(rowsout)
    print("\n-> %s" % OUT)


if __name__ == "__main__":
    raise SystemExit(main())
