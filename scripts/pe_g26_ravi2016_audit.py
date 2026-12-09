#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g26_ravi2016_audit.py — Ravi 2016 的 5 个同分异构体的「总组成」与「不均衡度」审计
=====================================================================================
CALIBER_CARD
  C  Context      : PE-G25 审计发现 Kolesar 的 6 个同分异构体组**同时也是「同 C/O 比」组**
                    （C12H25 组 C/O 均为 10.00；C16H34 组均为 12.67 …），
                    这正是 **Ravi 2016 建立的「同 C/O 比」方法学**的延续。
                    ⇒ **Ravi 2016 的 5 个配体**（TODGA / D²DHDGA / DEHDODGA / DBD³DGA / TEHDGA）
                    很可能也是**同分异构体组**，且已实测了 D 的排序。
                    本脚本按 DEC-1016 的纪律审计它们的**总组成**与**不均衡度**，
                    判断它们能否提供 H01 所需的「不均衡度 → 选择性」多点对照。
  A  Assumption   : ①Ravi 2016 的配体臂写法按其正文：
                    TODGA = 4×n-octyl；D²DHDGA = 二癸基+二己基；
                    DEHDODGA = 2-乙基己基×2 + 正辛基×2；DBD³DGA = 正丁基×2 + 二十二烷基×2；
                    TEHDGA = 2-乙基己基×4；
                    ②按 DEC-1016，把每个臂展开为取代基多重集，算总 (C,H)；
                    ③「不均衡度」= 两个臂的取代基多重集之间的差异程度
                    （用两臂多重集的对称差元素数度量）。
  L  Limitation   : ①DBD³DGA 的「二十二烷基」= n-docosyl（C22H45），需确认原文写法；
                    ②Ravi 2016 只给了 D 的排序，未给全镧系 D 或 SF。
  I  Input        : PLAN_E/g10_ravi2016/ravi2016_isomer_set.csv（已有）+
                    Ravi 2016 PDF（scihub，缓存于 F:/偷偷做点东西/scihub）
  B  Bounds       : 只读；输出审计
  E  Expectation  : Ravi 2016 五配体的总组成分组 + 不均衡度排序 + 可用性判断
  R  Reproduce    : python scripts/pe_g26_ravi2016_audit.py
"""
import csv
import os
from collections import defaultdict

OUT_DIR = "PLAN_E/g26_ravi2016_audit"
RAD = {
    "methyl": (1, 3), "ethyl": (2, 5), "propyl": (3, 7), "butyl": (4, 9),
    "hexyl": (6, 13), "octyl": (8, 17), "decyl": (10, 21), "dodecyl": (12, 25),
    "docosyl": (22, 45), "2-ethylhexyl": (8, 17),
}

# Ravi 2016 的 5 个配体：两臂各自的取代基多重集
RAVI = {
    "TODGA":    (["octyl"] * 4, ["octyl"] * 4),
    "D²DHDGA":  (["decyl"] * 2 + ["hexyl"] * 2, ["decyl"] * 2 + ["hexyl"] * 2),
    "DEHDODGA": (["2-ethylhexyl"] * 2 + ["octyl"] * 2,
                 ["2-ethylhexyl"] * 2 + ["octyl"] * 2),
    "DBD³DGA":  (["butyl"] * 2 + ["docosyl"] * 2,
                 ["butyl"] * 2 + ["docosyl"] * 2),
    "TEHDGA":   (["2-ethylhexyl"] * 4, ["2-ethylhexyl"] * 4),
}


def formula(arms):
    c = h = 0
    for a in arms:
        rc, rh = RAD[a]
        c += rc
        h += rh
    return c, h


def asym(arms1, arms2):
    """不均衡度：两臂多重集的对称差大小（0 = 完全均衡）"""
    s1, s2 = set(arms1), set(arms2)
    return len(s1 ^ s2)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print("=" * 94)
    print("★ Ravi 2016 的 5 个「同 C/O 比」配体：总组成审计（DEC-1016 纪律）")
    print("=" * 94)
    rows = []
    for ab, (a1, a2) in RAVI.items():
        f = formula(a1 + a2)
        d = asym(a1, a2)
        # 每个臂的总 C
        c1, c2 = formula(a1)[0], formula(a2)[0]
        print("  %-10s 总 C%-3d H%-3d | 两臂 C 数 = %2d / %2d | 不均衡度(对称差) = %d"
              % (ab, f[0], f[1], c1, c2, d))
        rows.append([ab, f[0], f[1], c1, c2, d,
                     " + ".join(a1), " + ".join(a2)])

    g = defaultdict(list)
    for r in rows:
        g[(r[1], r[2])].append(r[0])
    print("\n  按总组成分组：")
    for k, v in sorted(g.items()):
        print("    C%-3d H%-3d → %s %s"
              % (k[0], k[1], v, "★★★ 同分异构体组" if len(v) > 1 else ""))

    print("\n  ★ 关键判读：")
    same = [k for k, v in g.items() if len(v) > 1]
    if same:
        print("    **存在同分异构体组** ⇒ Ravi 2016 的对照在组成上是「同组成不同分配」")
    else:
        print("    ★ Ravi 2016 的 5 个配体**总组成互不相同** ⇒ "
              "它们是「同 C/O 比但不同组成」的对照，**不是**同分异构体对照")
        print("    ⇒ 但这仍然是极有价值的对照："
              "**亲脂性（C/O 比）被严格控制，而总组成在变** ⇒ "
              "正好分离「亲脂性」这一个维度（DEC-987 的核心价值）")

    fp = os.path.join(OUT_DIR, "ravi2016_composition_audit.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["abbrev", "total_C", "total_H", "arm1_C", "arm2_C",
                    "asymmetry_degree", "arm1", "arm2", "same_formula_group"])
        for r in rows:
            w.writerow(r + [";".join(g[(r[1], r[2])])])
    print("\n-> %s（%d 行）" % (fp, len(rows)))

    # 已有 CSV 的 D 排序
    src = "PLAN_E/g10_ravi2016/ravi2016_isomer_set.csv"
    if os.path.exists(src):
        print("\n=== 已有实测（D 排序，L2）===")
        for r in csv.DictReader(open(src, encoding="utf-8-sig")):
            print("  %-10s %-42s %-30s"
                  % (r.get("abbrev", ""), r.get("R1", "") + " / " + r.get("R2", ""),
                     r.get("nature", "")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
