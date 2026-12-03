#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_suspect_check.py — 核对 PLAN E 标记的可疑值与其余数据一致性
====================================================================
CALIBER_CARD
  C  Context      : PLAN E v7 的 README 标注「Eu 2-Nonanone 的 lnK `11.0 ± 0.` 可疑，
                    规范误差留空待核」。这是包内自报的待办，须独立核实：
                    该值究竟错在哪、影响多大、能否用其他证据校正。
  A  Assumption   : Kajan 原文 tab4（Eu 热力学）中 2-Nonanone 一行；
                    可用同族相邻行 + 该族其他行做内插合理性检验。
  L  Limitation   : 无法从外部证据确定原文真值；只能判断「是否明显偏离同族趋势」。
  I  Input        : PLAN E v7 的 kajan_thermodynamics.csv + kajan_numeric_long.csv
                    + 本项目 kajan_thermo_verified.csv
  B  Bounds       : 只读
  E  Expectation  : 定位可疑值并给出影响评估
  R  Reproduce    : python scripts/pe_suspect_check.py <解包根目录>
"""
import csv
import os
import re
import sys


def main():
    root = sys.argv[1]
    print("=" * 88)
    print("PLAN E 标记的可疑值核实：Eu 2-Nonanone 的 lnK")
    print("=" * 88)

    # 1. 在包内三处找 2-Nonanone / Eu
    print("\n【1】包内 kajan_thermodynamics.csv 中的 2-Nonanone 行")
    fp = os.path.join(root, "repo_snapshot/kajan_thermodynamics.csv")
    rows = list(csv.DictReader(open(fp, encoding="utf-8-sig")))
    for r in rows:
        if r["metal"] == "Eu" and "Nonanol" in r["diluent"]:
            for k, v in r.items():
                print("    %-10s %s" % (k, v))

    # 2. 同族对比：2-醇系列
    print("\n【2】同族对比（Eu，仲醇系列 C5–C10）")
    print("    %-14s %-16s %-14s %-12s %-12s" % ("稀释剂", "lnK", "dG", "dH", "dS"))
    fam = []
    for r in rows:
        if r["metal"] == "Eu" and r["diluent"].startswith("2-") and "anol" in r["diluent"]:
            fam.append(r)
            print("    %-14s %-16s %-14s %-12s %-12s"
                  % (r["diluent"], r["lnK"], r["dG"], r["dH"], r["dS"]))
    print("    → 除 2-Nonanone 外，同族 lnK 应平滑；2-Nonanone 若偏离即为异常")

    # 3. 与本项目已核对的版本比
    print("\n【3】与本项目 kajan_thermo_verified.csv 比对（Eu 全部行）")
    mine_fp = "PLAN_D/raw/literature/kajan_thermo_verified.csv"
    if os.path.exists(mine_fp):
        mrows = list(csv.DictReader(open(mine_fp, encoding="utf-8-sig")))
        mmap = {r["diluent"]: r for r in mrows if r["metal"] == "Eu"}
        print("    %-14s %-18s %-18s %s" % ("稀释剂", "包内 lnK", "本项目 lnK", "一致?"))
        for r in fam:
            m = mmap.get(r["diluent"])
            if not m:
                continue
            same = r["lnK"].strip() == m["lnK"].strip()
            print("    %-14s %-18s %-18s %s"
                  % (r["diluent"], r["lnK"], m["lnK"], "一致" if same else "★不同"))
    else:
        print("    【本项目文件缺失】")

    # 4. 不确定度解析
    print("\n【4】长表中的不确定度状态分布（包内自报）")
    fp2 = os.path.join(root, "normalized/kajan_numeric_long.csv")
    long_rows = list(csv.DictReader(open(fp2, encoding="utf-8-sig")))
    from collections import Counter
    print("    uncertainty_status: %s" % dict(Counter(r["uncertainty_status"] for r in long_rows)))
    susp = [r for r in long_rows if "RECHECK" in r["uncertainty_status"]
            or "TRUNCATED" in r["uncertainty_status"]]
    print("    待核条目 %d 条：" % len(susp))
    for r in susp[:6]:
        print("      %-14s %-4s %-26s value=%-14s unc=%s"
              % (r["diluent"], r["metal"], r["metric"], r["value"],
                 r["reported_uncertainty"]))

    # 5. 原文核对：XML 里 2-Nonanone 的原始写法
    print("\n【5】回到 Kajan 原文 XML 核对该行的原始写法")
    xml_fp = "PLAN_D/raw/literature/kajan2021_fulltext.xml"
    if os.path.exists(xml_fp):
        import xml.etree.ElementTree as ET
        root = ET.parse(xml_fp).getroot()
        for tw in root.findall(".//table-wrap"):
            if tw.get("id") == "tab4":
                for t in tw.findall(".//table"):
                    for tr in t.findall(".//tr"):
                        cs = [" ".join("".join(c.itertext()).split())
                              for c in list(tr) if c.tag in ("td", "th")]
                        if cs and "Nonanol" in cs[0]:
                            print("      原文 tab4 该行: %s" % cs)
    else:
        print("      【原文 XML 不在本地】")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
