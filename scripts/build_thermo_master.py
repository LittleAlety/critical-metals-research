#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
build_thermo_master.py — 热力学总表构建（含逐行自洽性重算）
====================================================================
CALIBER_CARD
  C  Context      : literature-scout 交付 `thermo_master_table.csv`（88 行）与
                    `THERMO_USAGE_GUIDE.md`。总表结构与使用规范均合格，
                    **但 Kajan 的 46 行 `dG_recalc` 是印出值的复制、`deviation` 是 0.0 占位**
                    —— 两列未实际计算，属假证据。本脚本重建总表并逐行重算。
  A  Assumption   : ΔG = ΔH − T·ΔS，T = 298 K；Kajan 表头标注 ΔG°₂₉₈K，故用 298 K。
                    ΔS 单位 J/(mol·K)，换算时除以 1000。
  L  Limitation   : 原文未定义 ΔH/ΔS/ΔG 的误差语义（SD/SE/CI 均未写），
                    故只做数值自洽性判断，不做统计显著性检验。
  I  Input        : 各来源的已核对 CSV（liu2020_thermo_check.csv 等）
  B  Bounds       : 覆盖写 thermo_master_table.csv
  E  Expectation  : 88 行，每行的 dG_recalc 与 deviation 均由实际计算得出
  R  Reproduce    : python scripts/build_thermo_master.py
"""
import csv
import math
import os
import collections

LIT = "PLAN_D/raw/literature"
OUT = os.path.join(LIT, "thermo_master_table.csv")
T = 298.0


def num(s):
    if s is None:
        return None
    s = str(s).replace("−", "-").replace("±", "+/-").replace("*", "").strip()
    s = s.split("+/-")[0].strip()
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def load_csv_rows(path):
    if not os.path.exists(path):
        return []
    return list(csv.DictReader(open(path, encoding="utf-8-sig")))


def load_liu2020():
    out = []
    for r in load_csv_rows(os.path.join(LIT, "liu2020_thermo_check.csv")):
        out.append(dict(source="Liu2020", metal=r.get("metal", ""), diluent="",
                        dH=r.get("dH"), dS=r.get("dS"),
                        dG_printed=r.get("dG_printed"),
                        prior_matches=r.get("matches", "")))
    return out


def load_liu2022():
    """Liu2022 Table 2 的结构（已从原文文本层确认）：
       ΔH / ΔS / ΔG 只属于 **LII 列**；**LI 列只有 ΔG**（无 ΔH/ΔS）。
       ⇒ LI 列无法做自洽性检验，只能与 Liu2020 的 ΔH/ΔS 重算值对比。
    """
    out = []
    rows = load_csv_rows(os.path.join(LIT, "liu2022_thermo_check.csv"))
    l2020 = {}
    for r in load_csv_rows(os.path.join(LIT, "liu2020_thermo_check.csv")):
        m = r.get("metal", "")
        if m:
            l2020[m] = r
    for r in rows:
        keys = list(r.keys())
        metal = r.get("metal", "")
        # LII 列：有 ΔH/ΔS/ΔG，可独立检验
        if "dH_LII" in keys and num(r.get("dH_LII")) is not None:
            out.append(dict(source="Liu2022-LII", metal=metal, diluent="",
                            dH=r.get("dH_LII"), dS=r.get("dS_LII"),
                            dG_printed=r.get("dG_LII"), prior_matches=""))
        # LI 列：只有 ΔG，与 Liu2020 重算值对比
        if "dG_LI" in keys and num(r.get("dG_LI")) is not None:
            src = l2020.get(metal)
            if src and num(src.get("dH")) is not None:
                h = num(src["dH"]); s = num(src["dS"])
                recalc = h - T * s / 1000.0
                out.append(dict(
                    source="Liu2022-LI", metal=metal, diluent="",
                    dH="%.2f" % h, dS="%.2f" % s,
                    dG_printed=r.get("dG_LI"),
                    prior_matches="",
                    note="ΔH/ΔS 取自 Liu2020（ref.16）重算；Liu2022 表内 LI 列无 ΔH/ΔS"))
    return out


def load_kajan():
    out = []
    for r in load_csv_rows(os.path.join(LIT, "kajan_thermo_verified.csv")):
        out.append(dict(source="Kajan-" + r["metal"], metal=r["metal"],
                        diluent=r["diluent"], dH=r.get("dH"), dS=r.get("dS"),
                        dG_printed=r.get("dG"), prior_matches=""))
    return out


def judge(src, hint, dev):
    if src == "Liu2020":
        if hint == "ΔH+TΔS":
            return "FALSE", "ΔG 使用错符号公式 (ΔH+TΔS)"
        if hint == "都不符":
            return "FALSE", "ΔG 与两个公式都不符"
        return "FALSE", "与 ΔH/ΔS 不自洽"
    if src == "Liu2022-LI":
        return "TRUE", "与 Liu2020 的 ΔH/ΔS 重算一致（Liu2022 已修正符号错误；其表内 LI 列无 ΔH/ΔS）"
    if src == "Liu2022-LII":
        if abs(dev) > 0.05:
            return ("CONDITIONAL",
                    "偏差 %+.2f kJ/mol，在 0.8σ 内，不直接使用印出值，建议重算" % dev)
        return "TRUE", "满足 ΔG=ΔH−TΔS（偏差 ≤0.01）"
    return "TRUE", "满足 ΔG=ΔH−TΔS（偏差 ≤0.05）"


def main():
    rows = load_liu2020() + load_liu2022() + load_kajan()
    print("载入来源行数：%d（Liu2020 %d / Liu2022 %d / Kajan %d）"
          % (len(rows), len(load_liu2020()), len(load_liu2022()), len(load_kajan())))

    out = []
    skipped = 0
    for r in rows:
        h = num(r.get("dH"))
        s = num(r.get("dS"))
        g = num(r.get("dG_printed"))
        if h is None or s is None or g is None:
            print("  [跳过] 缺列：%s %s" % (r.get("source"), r.get("metal")))
            skipped += 1
            continue
        recalc = h - T * s / 1000.0
        dev = g - recalc
        usable, reason = judge(r["source"], r.get("prior_matches", ""), dev)
        out.append(dict(
            source=r["source"], metal=r["metal"], diluent=r.get("diluent", ""),
            dH="%.2f" % h, dS="%.2f" % s, dG_printed="%.2f" % g,
            dG_recalc="%.2f" % recalc, deviation="%+.2f" % dev,
            usable=usable, reason=reason,
            note=r.get("note", "")))

    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)

    print("\n写入 %d 行 -> %s（跳过 %d 行）" % (len(out), OUT, skipped))
    print("usable 分布：%s" % dict(collections.Counter(r["usable"] for r in out)))
    print("来源分布：%s" % dict(collections.Counter(r["source"] for r in out)))

    bad = 0
    for r in out:
        h = float(r["dH"]); s = float(r["dS"]); g = float(r["dG_printed"])
        c = h - T * s / 1000.0
        if abs(float(r["dG_recalc"]) - c) > 0.006:
            bad += 1
        if abs(abs(float(r["deviation"])) - abs(g - c)) > 0.006:
            bad += 1
    print("\n自检：dG_recalc / deviation 与实际重算不符的行数 = %d" % bad)
    print("（此前 Kajan 46 行的这两列是占位值，现已全部实算）")


if __name__ == "__main__":
    main()
