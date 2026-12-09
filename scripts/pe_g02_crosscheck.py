#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g02_crosscheck.py — 用 Nd 论文的 Table 3 交叉核对本项目的热力学转录
============================================================================
CALIBER_CARD
  C  Context      : Nd 论文（RSC Adv. 2021, 11）的 Table 3 含 LI 与 LII 两列热力学数据。
                    目视抽取显示：LII 列与本项目完全一致，但 **LI 的 ΔH 疑似为 −33.20
                    而本项目记为 −13.53**。须立即核对，这可能是原始转录错误。
  A  Assumption   : 论文 Table 3 的列为：Species | D | ΔH | ΔS | ΔG | logK。
                    本项目数值来自 outputs/c248 的 Liu2020 Table 2 转录。
  L  Limitation   : 目视抽取的表格列可能错位（PDF 表格按坐标排版，纯文本流顺序可能乱）。
                    须用数值自洽性（ΔG = ΔH − T·ΔS）验证哪个数值正确。
  I  Input        : Nd 论文提取文本 + 本项目 kajan/liu2020 热力学表
  B  Bounds       : 只读；输出核对结论
  E  Expectation  : 判定 LI 的 ΔH 是 −13.53 还是 −33.20
  R  Reproduce    : python scripts/pe_g02_crosscheck.py
"""
import csv
import math
import os

T = 298.0
PAPER_TXT = ("PLAN_E/g02_papers/A comparative study on the coordination of "
             "diglycolamide isomers with Nd( scp iii scp ) extraction, "
             "third phase formation, structure, and computational studies.txt")
MINE = "PLAN_D/raw/literature/liu2020_thermo_check.csv"
MINE2 = "PLAN_D/raw/literature/thermo_master_table.csv"


def load_lines(p):
    out = []
    for l in open(p, encoding="utf-8", errors="replace"):
        l = l.rstrip("\n")
        if "\t" in l:
            head, rest = l.split("\t", 1)
            if head.strip() and all(c in "0123456789" for c in head.strip()):
                out.append(rest)
                continue
        if l.strip():
            out.append(l)
    return out


def selfcons(g, dg):
    return abs((g - (g0 + T * s0 / 1000.0))) < 0.05


def main():
    print("=" * 88)
    print("交叉核对：Nd 论文 Table 3 vs 本项目的 Liu2020/Liu2022 热力学转录")
    print("=" * 88)

    # 本项目的值
    mine = {}
    if os.path.exists(MINE):
        for r in csv.DictReader(open(MINE, encoding="utf-8-sig")):
            if r["metal"] == "Nd":
                mine["LI"] = (float(r["dH"]), float(r["dS"]), float(r["dG_printed"]))
    if os.path.exists(MINE2):
        for r in csv.DictReader(open(MINE2, encoding="utf-8-sig")):
            if r["metal"] == "Nd" and r["source"] in ("Liu2020", "Liu2022-LI", "Liu2022-LII"):
                mine[r["source"]] = (float(r["dH"]), float(r["dS"]), float(r["dG_printed"]))

    print("\n【本项目记录的 Nd 值】")
    for k, (h, s, g) in sorted(mine.items()):
        calc = h - T * s / 1000.0
        print("  %-12s ΔH=%8.2f  ΔS=%8.2f  ΔG=%8.2f   自洽检查 ΔG−(ΔH−TΔS)=%+.3f"
              % (k, h, s, g, g - calc))

    # 论文 Table 3 目视抽取值
    paper = {
        "LI":  {"dH": -33.20, "dS": 32.53, "dG": -23.51, "logK": 4.13},
        "LII": {"dH": -22.82, "dS": 24.69, "dG": -15.46, "logK": 4.08},
    }
    print("\n【Nd 论文 Table 3 目视抽取】")
    for k, v in paper.items():
        calc = v["dH"] - T * v["dS"] / 1000.0
        print("  %-12s ΔH=%8.2f  ΔS=%8.2f  ΔG=%8.2f  logK=%.2f   "
              "自洽检查 ΔG−(ΔH−TΔS)=%+.3f"
              % (k, v["dH"], v["dS"], v["dG"], v["logK"], v["dG"] - calc))

    print("\n【比对】")
    for k in ("LI", "LII"):
        p = paper[k]
        m = mine.get("Liu2020" if k == "LI" else "Liu2022-LII")
        if not m:
            print("  %-4s 【本项目无对应条目】" % k)
            continue
        same_h = abs(p["dH"] - m[0]) < 0.02
        same_s = abs(p["dS"] - m[1]) < 0.02
        same_g = abs(p["dG"] - m[2]) < 0.02
        print("  %-4s  ΔH %s   ΔS %s   ΔG %s"
              % (k, "一致" if same_h else "★不同",
                 "一致" if same_s else "★不同",
                 "一致" if same_g else "★不同"))
        if not same_h:
            print("       论文 ΔH=%.2f  本项目 ΔH=%.2f" % (p["dH"], m[0]))
            # 哪个自洽
            for label, hh, ss, gg in (
                    ("论文值", p["dH"], p["dS"], p["dG"]),
                    ("本项目值", m[0], m[1], m[2])):
                c = hh - T * ss / 1000.0
                print("       %-10s 自洽残差 %+.3f  ⇒ %s"
                      % (label, gg - c,
                         "自洽" if abs(gg - c) < 0.05 else "不自洽"))
    print("\n★ 提示：PDF 表格的纯文本流顺序可能与视觉列顺序不同，"
          "故须以数值自洽性（ΔG = ΔH − T·ΔS）判定，而非目视。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
