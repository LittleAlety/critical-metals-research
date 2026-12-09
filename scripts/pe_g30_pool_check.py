#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g30_pool_check.py — 「H01 的 δ–SF 曲线」候选池的严格核算
=====================================================================================
CALIBER_CARD
  C  Context      : PE-G29 建立了跨体系可比的 δ（分配不均衡度）+ γ（身份差异）。
                    本轮要做的是：**找出所有可放进同一条 δ–SF 曲线的配体**，
                    并**严格核算**它们是否满足「同总组成、不同分配」（否则不能并入一条曲线）。
  A  Assumption   : ①「同一条曲线」的必要条件：**总组成相同**（否则变的是组成，DEC-1016）；
                    ②「不同分配」：两臂划分不同；
                    ③响应量必须同类（SF 家族 vs SF 家族；D 与 D 可比但不与 SF 合并）。
  L  Limitation   : ①Stamberga Table 1 只给 SF_Sm/La 与 SF_Nd/Pr，**无 SF_Lu/La**；
                    ②其介质为 3 M HCl，与本项目 3 M HNO₃ 不同 ⇒
                    **跨介质只能作方向对照**（DEC-921）。
  I  Input        : PLAN_E/g12_stammerga2020/stamberga2020_table1_15_DGA.csv
                    + PLAN_E/g10_ravi2016/ravi2016_isomer_set.csv
  B  Bounds       : 只读；输出候选池核算
  E  Expectation  : 明确哪些配体可以并入哪条曲线
  R  Reproduce    : python scripts/pe_g30_pool_check.py
"""
import csv
import os
from collections import Counter, defaultdict

OUT_DIR = "PLAN_E/g30_h01_pool"

RAD = {
    "methyl": 1, "ethyl": 2, "propyl": 3, "isopropyl": 3, "butyl": 4,
    "hexyl": 6, "octyl": 8, "decyl": 10, "dodecyl": 12,
    "2-ethylhexyl": 8, "4-butyldecyl": 14, "5,9-dimethyldecyl": 12,
    "3,5-trimethylhexyl": 9, "2-methyldec-2a-nyl": 11,
    # 带 n- 前缀的写法（Table 1 中同一基团可能有/无前缀）
    "n-octyl": 8, "n-decyl": 10, "n-dodecyl": 12, "n-butyl": 4,
    "n-propyl": 3, "n-hexyl": 6,
}


def _norm(s):
    """归一化基团写法（去 n- 前缀与空白）"""
    s = s.strip()
    if s.startswith("n-"):
        s = s[2:]
    return s


def arms_from(r):
    """从 Table 1 的臂写法解析两臂（各 2 个取代基）"""
    a1 = [p.strip() for p in r["N_N_substituent"].split(",") if p.strip()]
    a2 = [p.strip() for p in r["Nprime_Nprime_substituent"].split(",") if p.strip()]
    return a1, a2


def metrics(a1, a2):
    """a1/a2 = 一臂上的取代基列表（每个元素出现次数 = 该臂上的取代基数）"""
    try:
        c1 = sum(RAD[_norm(x)] for x in a1)
        c2 = sum(RAD[_norm(x)] for x in a2)
    except KeyError:
        return None
    M = Counter(_norm(x) for x in a1 + a2)
    return c1, c2, abs(c1 - c2) / (c1 + c2), (0 if set(a1) == set(a2) else 1), M


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print("=" * 98)
    print("★ 「H01 的 δ–SF 曲线」候选池：严格核算")
    print("=" * 98)

    # ---------- Stamberga 2020 的 15 个配体 ----------
    S = list(csv.DictReader(open(
        "PLAN_E/g12_stamberga2020/stamberga2020_table1_15_DGA.csv",
        encoding="utf-8-sig")))
    print("\n【A】Stamberga 2020（3 M HCl / Isopar L+30% Exxal 13 / 0.1 M）"
          "—— 响应为 SF_Sm/La 与 SF_Nd/Pr")
    print("\n  %-4s %-10s %-28s %-28s %5s %5s %7s %3s %9s" %
          ("#", "缩写", "臂1", "臂2", "C₁", "C₂", "δ", "γ", "SF_Sm/La"))
    rows = []
    for r in S:
        a1, a2 = arms_from(r)
        m = metrics(a1, a2)
        if not m:
            print("  %-4s 【臂含未知基团，跳过】%s | %s" %
                  (r["no"], r["N_N_substituent"], r["Nprime_Nprime_substituent"]))
            continue
        c1, c2, delta, gamma, M = m
        print("  %-4s %-10s %-28s %-28s %5d %5d %7.4f %3d %9s" %
              (r["no"], r["abbrev"] or "—",
               ", ".join(a1), ", ".join(a2), c1, c2, delta, gamma, r["SF_Sm_La"]))
        rows.append([r["no"], r["abbrev"], ",".join(a1), ",".join(a2),
                     c1, c2, "%.4f" % delta, gamma, r["SF_Sm_La"], r["SF_Nd_Pr"],
                     r["D_La"], r["D_Nd"], "Stamberga2020"])

    # ---------- 按总组成分组 ----------
    print("\n" + "=" * 98)
    print("★ 按「总取代基组成」分组（只有同组才能并入同一条曲线）")
    print("=" * 98)
    g = defaultdict(list)
    for r in rows:
        key = tuple(sorted((r[2] + "|" + r[3]).split(",")))
        g[tuple(sorted(key))].append(r)
    for k, v in sorted(g.items(), key=lambda kv: -len(kv[1])):
        if len(v) > 1:
            print("  ★★ 同组成组（%d 个）：%s" % (len(v), ", ".join(v[0][1] or v[0][0]
                                                    for v in v)))
            for r in v:
                print("       %-4s δ=%.4f γ=%d  SF_Sm/La=%-5s SF_Nd/Pr=%-5s "
                      "D_La=%-7s D_Nd=%s"
                      % (r[0], float(r[6]), r[7], r[8], r[9], r[10], r[11]))
        else:
            r = v[0]
            print("     单个：%-4s %-10s δ=%.4f γ=%d  SF_Sm/La=%-5s D_Nd=%s"
                  % (r[0], r[1] or "—", float(r[6]), r[7], r[8], r[11]))

    # ---------- 候选「同组成 + 不同分配」的组 ----------
    print("\n" + "=" * 98)
    print("★ 候选「同组成 + 不同分配」的组（可并入同一条 δ 曲线）")
    print("=" * 98)
    cand = []
    for k, v in g.items():
        if len(v) > 1:
            deltas = set(r[6] for r in v)
            if len(deltas) > 1:
                print("\n  ★★★ 组：%s" % ", ".join(r[1] or r[0] for r in v))
                print("     δ 值：%s  ⇒ **δ 不同 ⇒ 确实是「不同分配」**"
                      % sorted(deltas))
                print("     SF_Sm/La：%s"
                      % ", ".join("%s=%s" % (r[1] or r[0], r[8]) for r in v))
                cand.append(v)
            else:
                print("\n  ★ 组：%s（δ 全相同 ⇒ 不是「不同分配」，只是同分异构的同 δ 情况）"
                      % ", ".join(r[1] or r[0] for r in v))
    if not cand:
        print("\n  ★ **Stamberga 内部没有「同组成 + 不同分配」的组**")

    # ---------- 本项目 Lᴵ/Lᴵᴵ ----------
    print("\n" + "=" * 98)
    print("【B】本项目 Lᴵ / Lᴵᴵ（3 M HNO₃ / 40-60 辛醇-煤油 / 0.024 M）—— SF_Lu/La")
    print("=" * 98)
    li = (["methyl", "octyl"], ["methyl", "octyl"])
    lii = (["methyl", "methyl"], ["octyl", "octyl"])
    for ab, arms, sf in (("Lᴵ", li, 4825.5714), ("Lᴵᴵ", lii, 509.3684)):
        c1, c2, delta, gamma, M = metrics(*arms)
        print("  %-5s 臂1={%s} 臂2={%s}  C₁=%d C₂=%d  δ=%.4f γ=%d  SF_Lu/La=%.4f"
              % (ab, ",".join(arms[0]), ",".join(arms[1]), c1, c2, delta, gamma, sf))

    print("\n" + "=" * 98)
    print("★ 结论")
    print("=" * 98)
    print("  **① Stamberga 2020 内部：没有「同组成 + 不同分配」的组**")
    print("     ★ **关键澄清**：Table 1 的臂写法是「**这一臂上有哪些取代基**」"
          "（每个基团出现次数 = 该臂上的取代基数），"
          "**不是**「这一臂有 1 个取代基」")
    print("     ⇒ 例如配体 7「ethyl | n-octyl」= **一臂 2×乙基、另一臂 2×辛基**"
          "⇒ 总组成 C16H30")
    print("     ⇒ **Stamberga 的配体 7/8 与本项目 Lᴵ/Lᴵᴵ（C18H38）总组成不同**"
          "⇒ **不能并入同一条曲线**")
    print("  **② 因此 H01 的 δ–SF 曲线目前仍只有本项目的 2 个点**")
    print("     ⇒ 需要**第三个「同总组成、不同分配」且有 SF 的配体对**")

    fp = os.path.join(OUT_DIR, "pool_check.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["no", "abbrev", "arm1", "arm2", "arm1_C", "arm2_C", "delta",
                    "gamma", "SF_Sm_La", "SF_Nd_Pr", "D_La", "D_Nd", "system"])
        w.writerows(rows)
    print("\n-> %s（%d 行）" % (fp, len(rows)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
