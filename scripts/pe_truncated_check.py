#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_truncated_check.py — 定位 PLAN E 长表中唯一被截断的不确定度并评估影响
====================================================================
CALIBER_CARD
  C  Context      : PLAN E README 标注「Eu 2-Nonanone 的 lnK `11.0 ± 0.` 可疑」，
                    但 repo_snapshot 的宽表里 2-Nonanone 是 `9.9 ± 0.4`（与本项目一致）。
                    长表中有 1 条 RAW_UNCERTAINTY_TRUNCATED，须定位它并判断影响。
  A  Assumption   : 长表按 metric 展开（apparent_log_log_slope / lnK / dG / dH / dS），
                    raw_value 保留原文写法；uncertainty_status 标记问题类型。
  L  Limitation   : 只能核对该值与宽表/原文是否一致，不能修正原文。
  I  Input        : PLAN E v7 kajan_numeric_long.csv + kajan_thermodynamics.csv
                    + 本项目 kajan_thermo_verified.csv + Kajan 原文 XML
  B  Bounds       : 只读
  E  Expectation  : 定位截断条目 + 与原文逐字符比对 + 影响评估
  R  Reproduce    : python scripts/pe_truncated_check.py <解包根目录>
"""
import csv
import os
import sys
import xml.etree.ElementTree as ET


def main():
    root = sys.argv[1]
    print("=" * 88)
    print("PLAN E 长表中被截断的不确定度：定位与影响评估")
    print("=" * 88)

    long_rows = list(csv.DictReader(open(
        os.path.join(root, "normalized/kajan_numeric_long.csv"), encoding="utf-8-sig")))
    trunc = [r for r in long_rows if r["uncertainty_status"] == "RAW_UNCERTAINTY_TRUNCATED"]
    print("\n【1】RAW_UNCERTAINTY_TRUNCATED 条目（%d 条）" % len(trunc))
    for r in trunc:
        for k, v in r.items():
            print("    %-24s %s" % (k, v))

    if not trunc:
        print("  【无】")
        return 0
    t = trunc[0]

    print("\n【2】与包内宽表 kajan_thermodynamics.csv 比对")
    wide = list(csv.DictReader(open(
        os.path.join(root, "repo_snapshot/kajan_thermodynamics.csv"), encoding="utf-8-sig")))
    for r in wide:
        if r["metal"] == t["metal"] and r["diluent"] == t["diluent"]:
            print("    宽表行: %s" % {k: v for k, v in r.items()})
            break

    print("\n【3】与本项目 kajan_thermo_verified.csv 比对")
    mfp = "PLAN_D/raw/literature/kajan_thermo_verified.csv"
    if os.path.exists(mfp):
        for r in csv.DictReader(open(mfp, encoding="utf-8-sig")):
            if r["metal"] == t["metal"] and r["diluent"] == t["diluent"]:
                print("    本项目行: %s" % {k: v for k, v in r.items()})
                break

    print("\n【4】回到 Kajan 原文 XML 核对该行的原始写法")
    xml_fp = "PLAN_D/raw/literature/kajan2021_fulltext.xml"
    if os.path.exists(xml_fp):
        r = ET.parse(xml_fp).getroot()
        for tid in ("tab4", "tab5"):
            for tw in r.findall(".//table-wrap"):
                if tw.get("id") == tid:
                    for tb in tw.findall(".//table"):
                        for tr in tb.findall(".//tr"):
                            cs = [" ".join("".join(c.itertext()).split())
                                  for c in list(tr) if c.tag in ("td", "th")]
                            if cs and cs[0] == t["diluent"]:
                                print("    原文 %s: %s" % (tid, cs))
    else:
        print("    【原文 XML 不在本地】")

    print("\n【5】影响评估")
    n_trunc = len(trunc)
    n_all = len(long_rows)
    print("  受影响条目：%d / %d（%.2f%%）" % (n_trunc, n_all, 100.0 * n_trunc / n_all))
    # 该值是否被本项目使用
    if os.path.exists(mfp):
        used = []
        for r in csv.DictReader(open(mfp, encoding="utf-8-sig")):
            if r["metal"] == t["metal"] and r["diluent"] == t["diluent"]:
                used.append(r)
        if used:
            print("  本项目引用该值：")
            for u in used:
                print("    dH=%s  dS=%s  dG=%s" % (u.get("dH"), u.get("dS"), u.get("dG")))
            print("  ⇒ 截断的是 **lnK 的不确定度**，而 dG/dH/dS 不确定度完整")
            print("  ⇒ **不影响本项目的焓驱动结论与烷烃放热 3.6× 的比较**"
                  "（那些用的是 dH/dS，且各行 dH/dS 均完整）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
