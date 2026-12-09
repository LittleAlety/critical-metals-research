#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g31_compound_check.py — 严格核算「配体 9/10」「配体 3/4」「配体 7/8」的组成
=====================================================================================
CALIBER_CARD
  C  Context      : PE-G30 的 δ 表揭示了若干「δ 相同或相近」的配体对，
                    但**必须逐一核算总组成**才能判断它们能否并入同一条曲线
                    （DEC-1016/1021）。
                    **★ 同时厘清一个基础定义问题**：Table 1 的臂写法
                    「n-octyl, methyl」到底表示什么？
                    **★ 关键**：该写法来自 Table 1 的印刷文字，而 **Figure 2 的结构图**
                    与 Figure 4 的 D 数据才是权威。
                    **Figure 2 的结构图**显示配体 9 与 10 都是**四取代基** DGA
                    （每个 N 上有 2 个取代基），
                    因此「n-octyl, methyl」= **同一臂上有 1 个辛基 + 1 个甲基**（共 2 个），
                    而「n-octyl」= **该臂上有 2 个辛基**。
                    **★ 本脚本用「臂内取代基数 = 2」这一约束，从化学计量反推每个配体的总组成**。
  A  Assumption   : ①所有 DGA 均为**四取代基**（每臂 2 个 N-取代基）——
                    这由 Figure 2 的结构图与命名（N,N,N′,N′-tetra…/N,N-di-…-N′,N′-di-…）共同确认；
                    ②因此每臂的「取代基数」恒为 2，
                    臂写法的每个条目若含逗号则表示「同一臂上多个不同基团」。
  L  Limitation   : ①若某配体实际为**二取代基**（如配体 11「2-methyldec-2a-nyl」单臂），
                       则需另行处理（其另一臂为空）；
                    ②该推导依赖 Figure 2 的结构图，本脚本用文字证据交叉核对。
  I  Input        : Stamberga Table 1 + Figure 2 结构信息（已提取的 CSV）
  B  Bounds       : 只读；输出严格组成表
  E  Expectation  : 每个配体的总组成（多重集）与 δ/γ
  R  Reproduce    : python scripts/pe_g31_compound_check.py
"""
import csv
import glob
import os
from collections import Counter, defaultdict

OUT_DIR = "PLAN_E/g31_compound_check"

RAD = {
    "methyl": 1, "ethyl": 2, "propyl": 3, "isopropyl": 3, "butyl": 4,
    "hexyl": 6, "octyl": 8, "decyl": 10, "dodecyl": 12,
    "2-ethylhexyl": 8, "4-butyldecyl": 14, "5,9-dimethyldecyl": 12,
    "3,5-trimethylhexyl": 9, "2-methyldec-2a-nyl": 11,
}


def norm(s):
    s = s.strip()
    return s[2:] if s.startswith("n-") else s


def arm_multiset(arm):
    """把臂写法解析为该臂的取代基多重集。

    规则（由 Figure 2 的四取代基结构与命名确认）：
      - 每臂恒有 **2 个** N-取代基；
      - 写法中的每个条目若含逗号 ⇒ 表示多个不同基团各 1 个；
      - 若该臂只有 1 个条目且不含逗号 ⇒ 该条目占满 2 个位置（如「n-octyl」= 2×辛基）；
      - 若条目含逗号 ⇒ 逗号分隔的各基团各占 1 个位置。
    """
    parts = [norm(p) for p in arm.split(",") if p.strip()]
    if not parts:
        return []
    if len(parts) == 1:
        return [parts[0], parts[0]]        # 该臂 2 个同基团
    return parts                            # 逗号分隔 ⇒ 各 1 个


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    src = glob.glob('PLAN_E/**/stamberga2020_table1_15_DGA.csv',
                    recursive=True)[0].replace('\\', '/')
    S = list(csv.DictReader(open(src, encoding="utf-8-sig")))

    print("=" * 100)
    print("★ 严格的总组成核算（四取代基约束：每臂 2 个 N-取代基）")
    print("=" * 100)

    rows = []
    for r in S:
        a1 = arm_multiset(r["N_N_substituent"])
        a2 = arm_multiset(r["Nprime_Nprime_substituent"])
        M = Counter(a1 + a2)
        try:
            c1 = sum(RAD[x] for x in a1)
            c2 = sum(RAD[x] for x in a2)
            tc = c1 + c2
            delta = abs(c1 - c2) / (c1 + c2)
        except KeyError:
            c1 = c2 = tc = delta = None
        gamma = 0 if set(a1) == set(a2) else 1
        key = tuple(sorted(M.items()))
        rows.append([r["no"], r["abbrev"], r["N_N_substituent"],
                     r["Nprime_Nprime_substituent"],
                     ";".join("%s×%d" % (k, v) for k, v in sorted(M.items())),
                     c1, c2, tc,
                     "%.4f" % delta if delta is not None else "",
                     gamma, r["SF_Sm_La"], r["D_Nd"]])
        print("  %-4s %-9s 臂1=[%s]→%s  臂2=[%s]→%s" %
              (r["no"], r["abbrev"] or "—", r["N_N_substituent"], a1,
               r["Nprime_Nprime_substituent"], a2))
        print("       总组成 = %-28s 总 C=%-4s δ=%-7s γ=%d  SF_Sm/La=%-5s D_Nd=%s"
              % (";".join("%s×%d" % (k, v) for k, v in sorted(M.items())),
                 tc, ("%.4f" % delta) if delta is not None else "—",
                 gamma, r["SF_Sm_La"], r["D_Nd"]))

    # ---- 分组 ----
    print("\n" + "=" * 100)
    print("★ 按总组成（多重集）分组")
    print("=" * 100)
    g = defaultdict(list)
    for r in rows:
        g[r[4]].append(r)
    groups = []
    for k, v in sorted(g.items(), key=lambda kv: -len(kv[1])):
        if len(v) > 1:
            ds = set(r[8] for r in v)
            print("  ★★★ 同组成组（%d 个）：%s" % (len(v), k))
            for r in v:
                print("       %-4s %-9s δ=%-7s γ=%d  SF_Sm/La=%-5s D_Nd=%s"
                      % (r[0], r[1] or "—", r[8], r[9], r[10], r[11]))
            groups.append((k, v, len(ds) > 1))
        else:
            r = v[0]
            print("     单个：%-4s %-9s %-28s δ=%-7s γ=%d  SF_Sm/La=%-5s"
                  % (r[0], r[1] or "—", k, r[8], r[9], r[10]))

    print("\n" + "=" * 100)
    print("★ 哪些组是「同组成 + 不同分配」⇒ 可并入同一条 δ 曲线")
    print("=" * 100)
    usable = [(k, v) for k, v, diff in groups if diff]
    if not usable:
        print("  ★ **Stamberga 内部没有任何「同组成 + 不同分配」的组**")
        print("    ⇒ 其配体只能作为「不同组成的独立点」，不能与本项目 Lᴵ/Lᴵᴵ 并成一条曲线")
    for k, v in usable:
        print("  ★★★ %s" % k)
        for r in v:
            print("       %-4s %-9s δ=%-7s γ=%d  SF_Sm/La=%-5s SF_Nd/Pr=%s"
                  % (r[0], r[1] or "—", r[8], r[9], r[10], r[9]))

    fp = os.path.join(OUT_DIR, "strict_compositions.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["no", "abbrev", "arm1_raw", "arm2_raw", "total_multiset",
                    "arm1_C", "arm2_C", "total_C", "delta", "gamma",
                    "SF_Sm_La", "D_Nd"])
        w.writerows(rows)
    print("\n-> %s（%d 行）" % (fp, len(rows)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
