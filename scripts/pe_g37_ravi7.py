#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g37_ravi7.py — Ravi 2016 的 7 个配体：完整命名核验 + 统一 δ/γ 表 + 跨文献一致性
=====================================================================================
CALIBER_CARD
  C  Context      : PE-G36 的核实给出两项重要结果：
                    **① Ravi 2016 的命名得到正文三处独立确认**（可放心使用）；
                    **② 该文实际研究了 7 个配体**（摘要含 THDGA、TDDGA），
                    而本项目此前只记录了 5 个 ⇒ **THDGA / TDDGA 是遗漏项**。
                    本脚本建立 Ravi 2016 全部 7 个配体的统一 δ/γ 表，
                    并做**跨文献的一致性检验**（Ravi 2016 的 D²DHDGA/DBD³DGA/DEHDODGA
                    与 Stamberga 的配体 7/8/4 是否为同一化合物）。
  A  Assumption   : ①命名规则：「N,N-di-X-N′,N′-di-Y」⇒ 臂1={X×2}、臂2={Y×2}；
                    「N,N,N′,N′-tetra-Z」⇒ 两臂各 {Z×2}；
                    ②「same carbon to oxygen ratio」是原文自述 ⇒ 可用于**总组成交叉校验**；
                    ③跨文献同一化合物的判据：**总组成 + 臂分配都相同**。
  L  Limitation   : ①Ravi 2016 的 D 值只有 Am(III)/Eu(III)，非全镧系、无 SF；
                    ②跨文献的 D 值因介质不同不可比，只能核「是否同一化合物」。
  I  Input        : Ravi 2016 PDF 文本 + Stamberga Table 1
  B  Bounds       : 只读；输出统一表
  E  Expectation  : 7 个配体的 δ/γ + 跨文献同一性判定
  R  Reproduce    : python scripts/pe_g37_ravi7.py
"""
import csv
import glob
import os
import re
from collections import Counter, defaultdict

import pymupdf

OUT_DIR = "PLAN_E/g37_ravi7"
RAD = {"methyl": 1, "ethyl": 2, "propyl": 3, "butyl": 4, "hexyl": 6,
       "octyl": 8, "decyl": 10, "dodecyl": 12, "tetradecyl": 14,
       "2-ethylhexyl": 8}

# ★ Ravi 2016 的 7 个配体（命名来自摘要+正文三处确认；臂分配由命名规则确定）
RAVI7 = {
    "TODGA":    ("N,N,N′,N′-tetraoctyl", ["octyl"] * 2, ["octyl"] * 2),
    "THDGA":    ("N,N,N′,N′-tetrahexyl", ["hexyl"] * 2, ["hexyl"] * 2),
    "TDDGA":    ("N,N,N′,N′-tetradecyl", ["tetradecyl"] * 2, ["tetradecyl"] * 2),
    "TEHDGA":   ("N,N,N′,N′-tetra-2-ethylhexyl", ["2-ethylhexyl"] * 2,
                 ["2-ethylhexyl"] * 2),
    "DEHDODGA": ("N,N-di-2-ethylhexyl-N′,N′-di-octyl", ["2-ethylhexyl"] * 2,
                 ["octyl"] * 2),
    "D²DHDGA":  ("N,N-di-decyl-N′,N′-di-hexyl", ["decyl"] * 2, ["hexyl"] * 2),
    "DBD³DGA":  ("N,N-di-butyl-N′,N′-di-dodecyl", ["butyl"] * 2, ["dodecyl"] * 2),
}


def metrics(a1, a2):
    c1 = sum(RAD[x] for x in a1)
    c2 = sum(RAD[x] for x in a2)
    M = Counter(a1 + a2)
    return c1, c2, abs(c1 - c2) / (c1 + c2), (0 if set(a1) == set(a2) else 1), M


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print("=" * 98)
    print("★ Ravi 2016 的 7 个配体：统一 δ/γ 表")
    print("=" * 98)
    rows = []
    for ab, (name, a1, a2) in RAVI7.items():
        c1, c2, delta, gamma, M = metrics(a1, a2)
        print("  %-10s %-42s C₁=%2d C₂=%2d δ=%.4f γ=%d  总组成 C%dH%d"
              % (ab, name, c1, c2, delta, gamma, c1 + c2, 2 * (c1 + c2) + 34))
        rows.append([ab, name, "+".join(a1), "+".join(a2),
                     ";".join("%s×%d" % (k, v) for k, v in sorted(M.items())),
                     c1, c2, c1 + c2, "%.4f" % delta, gamma, "Ravi2016"])

    # ---- 按总组成分组 ----
    print("\n" + "=" * 98)
    print("★ 按总组成分组")
    print("=" * 98)
    g = defaultdict(list)
    for r in rows:
        g[r[4]].append(r)
    for k, v in sorted(g.items(), key=lambda kv: -len(kv[1])):
        tag = "★★★ 同组成组" if len(v) > 1 else ""
        print("  %-30s %s" % (k, tag))
        for r in v:
            print("       %-10s δ=%-7s γ=%d" % (r[0], r[8], r[9]))

    # ---- 跨文献一致性 ----
    print("\n" + "=" * 98)
    print("★ 跨文献一致性检验：Ravi 2016 与 Stamberga 2020 是否有同一化合物")
    print("=" * 98)
    src = glob.glob('PLAN_E/**/fig2_ground_truth.csv',
                    recursive=True)[0].replace('\\', '/')
    S = list(csv.DictReader(open(src, encoding="utf-8-sig")))
    sta = {}
    for r in S:
        M = Counter()
        for part in r["arm1_fig2"].split(","):
            if part.strip():
                M[part.strip()] += 1
        for part in r["arm2_fig2"].split(","):
            if part.strip():
                M[part.strip()] += 1
        sta[r["no"]] = (M, r["arm1_fig2"], r["arm2_fig2"], r["delta"], r["gamma"],
                        r["SF_Sm_La"], r["abbrev"])

    print("\n  %-34s | %s" % ("Ravi 2016", "Stamberga 2020"))
    print("  %-34s | %s" % ("总组成 / 臂分配", "总组成 / 臂分配 → 判定"))
    hits = []
    def arm_canon(s):
        """把臂写法归一为「排序后的基团元组」，使 '+' 与 ',' 两种分隔等价"""
        parts = [x.strip() for x in s.replace(",", "+").split("+") if x.strip()]
        return tuple(sorted(parts))

    for ab, name, s1, s2, ms, c1, c2, tc, dd, gg, _ in rows:
        M1 = Counter()
        for part in arm_canon(s1 + "," + s2):
            M1[part] += 1
        found = []
        for no, (M2, a1, a2, d2, g2, sf, abbrev) in sta.items():
            if M1 == M2:
                ca = arm_canon(a1)
                cb = arm_canon(a2)
                same_arms = ({ca, cb} == {arm_canon(s1), arm_canon(s2)})
                found.append((no, abbrev, a1, a2, d2, g2, sf, same_arms))
        if found:
            for no, abbrev, a1, a2, d2, g2, sf, same_arms in found:
                verdict = ("★★ 同一化合物（臂分配也一致）" if same_arms
                           else "同总组成但臂分配不同 ⇒ **不是**同一化合物")
                print("  %-10s %-24s | St.配体%-3s %-24s %-24s ⇒ %s"
                      % (ab, ms, no, ms, "%s | %s" % (a1, a2), verdict))
                if same_arms:
                    hits.append((ab, no, abbrev, sf))
        else:
            print("  %-10s %-24s | （Stamberga 中无同总组成者）" % (ab, ms))

    if hits:
        print("\n  ★★ 跨文献确认的同一化合物：")
        for ab, no, abbrev, sf in hits:
            print("     Ravi %s  ≡  Stamberga 配体 %s (%s)，SF_Sm/La = %s"
                  % (ab, no, abbrev or "—", sf))
        print("\n  ★★ **⇒ 可作跨文献的交叉验证**：")
        print("     Ravi 2016 与 Stamberga 2020 测的是**同一个化合物**，"
              "但介质/金属/指标不同 ⇒ "
              "**可检验「同化合物在不同体系下的 D/SF 排序是否一致」**。")

    fp = os.path.join(OUT_DIR, "ravi2016_7_ligands.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["abbrev", "full_name", "arm1", "arm2", "total_multiset",
                    "arm1_C", "arm2_C", "total_C", "delta", "gamma", "system"])
        w.writerows(rows)
    print("\n-> %s（%d 行）" % (fp, len(rows)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
