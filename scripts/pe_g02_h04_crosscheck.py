#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g02_h04_crosscheck.py — 用 LOC/CAC 检验 H04（链长最优区间）是否存在独立证据
============================================================================
CALIBER_CARD
  C  Context      : H04（链长最优区间）在本项目判 PENDING，理由是
                    「正构系列 Nd/Dy 严格单调 ⇒ 不支持最优区间，但是单调的」。
                    本轮 Swami 2020 提供了**另一条独立的链长序列**上的 LOC/CAC。
                    须检验：这条独立链上的 LOC/CAC 是否也单调，
                    以及**两条链的单调方向是否一致**。
  A  Assumption   : 链长变量取 DGA 的烷基碳数（Swami: C6/C8/C10/C12；
                    本项目: C4/C6/C8/C12）。
                    ★ 严格说这是**两个不同指标**（SF vs LOC/CAC），
                    故只能比较**单调方向**，不能比较数值。
  L  Limitation   : ①Swami 测硝酸萃取的 D_酸，不是镧系 SF；
                    ②Swami 的链长点为 C6/C8/C10/C12，**无 C4**；
                    ③H04 问的是「选择性」是否有最优区间，LOC/CAC 问的是「三相倾向」，
                    二者**不是同一个响应量** ⇒ LOC/CAC 单调**不能**直接判定 H04。
  I  Input        : swami2020_table2_LOC_CAC.csv + 本项目 PC04 链长数据
  B  Bounds       : 只读
  E  Expectation  : 明确 H04 能否被推进，以及为什么
  R  Reproduce    : python scripts/pe_g02_h04_crosscheck.py
"""
import csv
import os

SW = "PLAN_E/g02_papers/swami2020_table2_LOC_CAC.csv"


def main():
    print("=" * 92)
    print("H04 交叉检验：LOC/CAC 链长单调性与本项目 SF 链长单调性")
    print("=" * 92)

    rows = list(csv.DictReader(open(SW, encoding="utf-8-sig")))

    print("\n【1】Swami 链：LOC/CAC 随配体链长（固定稀释剂 n-tetradecane，含全部三值）")
    print("  （选 n-tetradecane 是因为它是唯一同时有 THDGA/TODGA/TDDGA 三值的稀释剂）")
    sel = [r for r in rows if r["diluent"] == "n-tetradecane" and r["CAC_M"]]
    sel.sort(key=lambda r: int(r["ligand_C"]))
    print("  %-8s %5s %8s %8s" % ("配体", "C", "LOC", "CAC"))
    for r in sel:
        print("  %-8s %5s %8s %8s" % (r["ligand"], r["ligand_C"], r["LOC_M"], r["CAC_M"]))
    if len(sel) >= 3:
        locs = [float(r["LOC_M"]) for r in sel]
        cacs = [float(r["CAC_M"]) for r in sel]
        print("\n  LOC: %s  ⇒ %s" % (" → ".join("%.2f" % v for v in locs),
                                     "单调上升" if locs == sorted(locs) else "非单调"))
        print("  CAC: %s  ⇒ %s" % (" → ".join("%.2f" % v for v in cacs),
                                     "单调上升" if cacs == sorted(cacs) else "非单调"))
        print("  C6→C10: LOC %.2f×, CAC %.2f×"
              % (locs[-1] / locs[0], cacs[-1] / cacs[0]))

    print("\n【2】本项目链：SF(Nd/Dy) 随配体链长（Mowafy 正构系列，支化恒 0）")
    proj = [("TBDGA", 4, 0.510), ("THDGA", 6, 0.411),
            ("TODGA", 8, 0.361), ("TDDGA", 12, 0.295)]
    print("  %-8s %5s %10s" % ("配体", "C", "SF(Nd/Dy)"))
    for lig, c, sf in proj:
        print("  %-8s %5d %10.3f" % (lig, c, sf))
    sfs = [p[2] for p in proj]
    print("\n  SF: %s  ⇒ %s" % (" → ".join("%.3f" % v for v in sfs),
                                "单调下降" if sfs == sorted(sfs, reverse=True) else "非单调"))
    print("  C4→C12: %.2f×" % (sfs[0] / sfs[-1]))

    print("\n【3】★ 两条链的单调方向对照")
    print("-" * 92)
    print("  %-42s %-22s %s" % ("指标", "随配体链长", "含义"))
    print("  %-42s %-22s %s" % ("Swami: LOC（有机相硝酸上限）", "单调上升 ↑",
                                "链越长越能装硝酸 ⇒ 越不易三相"))
    print("  %-42s %-22s %s" % ("Swami: CAC（水相临界浓度）", "单调上升 ↑",
                                "同上"))
    print("  %-42s %-22s %s" % ("本项目: SF(Nd/Dy)", "单调下降 ↓",
                                "链越长 ⇒ Nd/Dy 选择性越弱"))
    print()
    print("  ⇒ 两条链**方向相反，但都单调**。")
    print("  ⇒ 合并解读：**链长同时改变「承载能力」（↑）与「选择性」（↓），"
          "两者都是单调的**。")
    print("  ⇒ **两条链上都没有出现「最优区间」的迹象** ⇒ 与 H04 的原判定方向一致。")

    print("\n【4】★ 但 H04 能否因此升级？—— 不能。")
    print("-" * 92)
    print("  H04 问的是「**选择性**是否存在最优链长区间」。")
    print("  LOC/CAC 问的是「**三相倾向**的承载阈值」，**不是选择性**。")
    print("  ⇒ 即便 LOC/CAC 单调，也**不能**用它判定 SF 是否单调；")
    print("  ⇒ 反之，本项目 SF 的单调也不能推出 LOC/CAC 的行为。")
    print()
    print("  ★ **H04 的真正问题不是「单调 vs 非单调」，而是「只测了 4 个点、只测了一个金属对」。**")
    print("    本项目 SF(Nd/Dy) 严格单调，但：")
    print("     - 只在 **Nd/Dy** 一个金属对上单调（其他金属对可能不同，"
          "见 DEC-956 的符号翻转发现）")
    print("     - 链长点只有 **C4/C6/C8/C12**（Swami 有 C10，但测的是 LOC 不是 SF）")
    print("     - 没有 C14/C16 数据，无法确定是否渐近或反转")
    print("  ⇒ **H04 维持 PENDING**，但缺口被精确化为：")
    print("    「需要**镧系 SF** 在**更密的链长点**（含 C10/C14/C16）"
          "且**多个金属对**上的测量」。")

    print("\n【5】★ 一个新发现的交叉线索")
    print("-" * 92)
    print("  Swami 的**配体链长序列是 C6 / C8 / C10 / C12**，"
          "恰好补上了本项目缺的 **C10** 点。")
    print("  ⇒ 若能找到该体系的**镧系 SF** 数据，H04 就能直接获得 C10 点。")
    print("  ⇒ 检索线索：Swami 引用 [24]（同组的前作，n-dodecane 中的链长研究）"
          "可能含镧系数据。")
    print("  ★ 这是下一轮的具体可执行目标。")


if __name__ == "__main__":
    raise SystemExit(main())
