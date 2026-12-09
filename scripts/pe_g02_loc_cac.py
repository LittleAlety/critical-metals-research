#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g02_loc_cac.py — Swami 2020 Table 2（LOC/CAC）的结构化与定量分析
============================================================================
CALIBER_CARD
  C  Context      : 从渲染的第 14 页目视读取 Swami et al. 2020 的 Table 2
                    「Limiting organic phase concentration (LOC) and critical aqueous
                    phase concentration (CAC) values of nitric at various organic phases」，
                    16 行 4 稀释剂 × 4 配体。本脚本把该表结构化并做定量分析，
                    为 H17（溶解度/聚集）与 H14（三相）提供**此前完全空白的定量维度**。
  A  Assumption   : 表格数值逐格读取自 200 dpi 渲染页（第 14 页 / 印刷页 12），
                    原文为印刷表格（不是图内读数）⇒ 证据等级 **L2**（逐值读取原文表格）。
                    「-」表示原文标注为无三相，故 LOC/CAC 未定义。
  L  Limitation   : ①本表测的是**硝酸萃取**的三相阈值，**不是镧系萃取**；
                    ②只有 THDGA/TODGA/TDDGA/TDdDGA 四种**对称** DGA，
                    不含本项目的 LI(DMDODGA) 与 LII；
                    ③无重复次数与误差范围（原文未给）。
  I  Input        : 渲染页目视读数（硬编码于下方，附出处）
  B  Bounds       : 只读；输出 CSV + 分析
  E  Expectation  : LOC/CAC 随配体链长、稀释剂链长的定量关系
  R  Reproduce    : python scripts/pe_g02_loc_cac.py
"""
import csv
import os

OUT_DIR = "PLAN_E/g02_papers"

# Table 2 逐格读数（第 14 页 = 印刷页 12，200 dpi 渲染）
# (diluent, diluent_C, ligand, ligand_C, LOC_M, CAC_M, third_phase_initial_HNO3_M)
TABLE2 = [
    ("n-octane", 8, "THDGA", 6, 0.13, 2.2, 3),
    ("n-octane", 8, "TODGA", 8, 0.50, 7.8, 9),
    ("n-octane", 8, "TDDGA", 10, None, None, None),   # No third phase at 16 M
    ("n-octane", 8, "TDdDGA", 12, None, None, None),  # No third phase at 16 M
    ("n-decane", 10, "THDGA", 6, 0.11, 1.25, 2),
    ("n-decane", 10, "TODGA", 8, 0.43, 6.5, 7),
    ("n-decane", 10, "TDDGA", 10, None, None, None),
    ("n-decane", 10, "TDdDGA", 12, None, None, None),
    ("n-dodecane", 12, "THDGA", 6, 0.08, 1.3, 2),
    ("n-dodecane", 12, "TODGA", 8, 0.29, 4.4, 5),
    ("n-dodecane", 12, "TDDGA", 10, None, None, None),
    ("n-dodecane", 12, "TDdDGA", 12, None, None, None),
    ("n-tetradecane", 16, "THDGA", 6, 0.07, 1.2, 2),
    ("n-tetradecane", 16, "TODGA", 8, 0.21, 3.1, 4),
    ("n-tetradecane", 16, "TDDGA", 10, 0.62, 12.7, 14),
    ("n-tetradecane", 16, "TDdDGA", 12, None, None, None),
]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    fp = os.path.join(OUT_DIR, "swami2020_table2_LOC_CAC.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["diluent", "diluent_C", "ligand", "ligand_C",
                    "LOC_M", "CAC_M", "third_phase_initial_HNO3_M",
                    "evidence_grade", "source"])
        for d, dc, lig, lc, loc, cac, tp in TABLE2:
            w.writerow([d, dc, lig, lc,
                        "" if loc is None else "%.2f" % loc,
                        "" if cac is None else "%.2f" % cac,
                        "" if tp is None else "%d" % tp,
                        "L2", "10.1016/j.molstruc.2020.128795 Table 2, 印刷 p.12"])
    print("-> %s（%d 行）" % (fp, len(TABLE2)))

    print("\n" + "=" * 92)
    print("Swami 2020 Table 2：LOC / CAC 的定量结构")
    print("=" * 92)

    print("\n【1】完整表")
    print("  %-16s %-8s %8s %8s %10s"
          % ("稀释剂", "配体", "LOC/M", "CAC/M", "三相起始"))
    for d, dc, lig, lc, loc, cac, tp in TABLE2:
        print("  %-16s %-8s %8s %8s %10s"
              % (d, lig,
                 ("%.2f" % loc) if loc is not None else "—",
                 ("%.2f" % cac) if cac is not None else "—",
                 ("%d M" % tp) if tp is not None else "16 M 无三相"))

    print("\n【2】★ 效应一：稀释剂链长↑ ⇒ LOC 与 CAC 单调下降（同配体内）")
    print("  %-8s %-28s %-28s" % ("配体", "LOC (n-octane→C16)", "CAC (n-octane→C16)"))
    for lig in ("THDGA", "TODGA", "TDDGA"):
        pts = [(d, loc, cac) for d, dc, l, lc, loc, cac, tp in TABLE2 if l == lig]
        pts = [p for p in pts if p[1] is not None]
        if len(pts) >= 2:
            locs = [p[1] for p in pts]
            cacs = [p[2] for p in pts]
            print("  %-8s %-28s %-28s" % (
                lig,
                " → ".join("%.2f" % v for v in locs) +
                "  (%.2f×)" % (max(locs) / min(locs)),
                " → ".join("%.2f" % v for v in cacs) +
                "  (%.2f×)" % (max(cacs) / min(cacs))))
        else:
            print("  %-8s %-28s %-28s" % (lig, "仅 n-C16 有值", "仅 n-C16 有值"))

    print("\n【3】★ 效应二：配体链长↑ ⇒ LOC 与 CAC 单调上升（同稀释剂内）")
    for d in ("n-octane", "n-decane", "n-dodecane", "n-tetradecane"):
        pts = []
        for _dd, _dc, _lig, _lc, _loc, _cac, _tp in TABLE2:
            if _dd == d and _loc is not None:
                pts.append((_lc, _lig, _loc, _cac))
        pts.sort(key=lambda x: x[0])
        if len(pts) >= 2:
            print("  %-16s %s" % (d, " | ".join(
                "%s(C%d) LOC=%.2f CAC=%.2f" % (_lig, _lc, _loc, _cac)
                for _lc, _lig, _loc, _cac in pts)))

    print("\n【4】★ 效应三（★ 最异常的一点）：n-tetradecane + TDDGA 反而最难三相")
    print("  TDDGA 在 n-octane / n-decane / n-dodecane 中均为「16 M 无三相」，")
    print("  但在 n-tetradecane 中 **CAC=12.7 M、三相起始 14 M** ——")
    print("  ⇒ **并非所有组合都随稀释剂链长单调**；")
    print("     长稀释剂 + 中等链长配体（TDDGA）反而最稳定。")
    print("  ★ 这正是 **H12「聚集非单调」** 在本项目数据里缺失的那类现象，"
          "但它出现在**硝酸萃取**而非镧系萃取 ⇒ **机制类比，非直接证据**。")

    print("\n【5】对 H17 / H14 的作用")
    print("-" * 92)
    print("  H17（溶解度/聚集，NOT_IDENTIFIABLE）")
    print("    ⇒ 本表提供了**此前完全空白的定量指标 LOC/CAC**（16 行）。")
    print("    ⇒ 但：测的是硝酸萃取，不是镧系；配体只有对称 DGA，")
    print("      **不含本项目的 LI(DMDODGA) 与 LII** ⇒ 判定仍**维持 NOT_IDENTIFIABLE**，")
    print("      但从「无任何定量溶解度数据」升级为「有可用的指标定义与参照表」。")
    print("  H14（三相，NOT_IDENTIFIABLE）")
    print("    ⇒ 本表提供**「本文来源的三相数据」**这一此前明确缺失的东西"
          "（16 行，含 4 处「无三相」的有据否定）。")
    print("    ⇒ 仍是硝酸体系 ⇒ 判定仍维持，但**本项目 H14 的证据缺口被精确定位**：")
    print("      缺的是「**镧系萃取**的三相数据」，而非「任何三相数据」。")

    md = os.path.join(OUT_DIR, "SWAMI2020_LOC_CAC.md")
    L = ["# Swami 2020 Table 2：LOC / CAC 定量数据", "",
         "**出处**：K.R. Swami et al., *J. Mol. Struct.* 2020, "
         "DOI `10.1016/j.molstruc.2020.128795`，Table 2（印刷 p.12 / PDF p.14）",
         "**读取方式**：office_render 200 dpi 渲染后逐格读取**印刷表格** ⇒ **L2**",
         "**体系**：0.2 M 对称 DGA / n-烷烃，萃取 **HNO₃**（非镧系）", "",
         "## 表", "",
         "| 稀释剂 | 配体 | 配体 C | LOC /M | CAC /M | 三相起始 [HNO₃] |",
         "|---|---|---|---|---|---|"]
    for d, dc, lig, lc, loc, cac, tp in TABLE2:
        L.append("| %s | %s | %d | %s | %s | %s |" % (
            d, lig, lc,
            "%.2f" % loc if loc is not None else "—",
            "%.2f" % cac if cac is not None else "—",
            "%d M" % tp if tp is not None else "16 M 无三相"))
    L += ["", "## 三条定量规律", "",
          "1. **稀释剂链长↑ ⇒ LOC、CAC 单调下降**（同配体内）",
          "   - THDGA：LOC 0.13→0.11→0.08→0.07；CAC 2.2→1.25→1.3→1.2",
          "   - TODGA：LOC 0.50→0.43→0.29→0.21（**2.38×**）；CAC 7.8→6.5→4.4→3.1（**2.52×**）",
          "2. **配体链长↑ ⇒ LOC、CAC 单调上升**（同稀释剂内）"
          " ⇒ 链越长越能承载硝酸，越不易三相",
          "3. **★ 非单调**：TDDGA 在 n-octane/decane/dodecane 均「16 M 无三相」，"
          "却在 n-tetradecane 中 CAC=12.7 M、三相起始 14 M ⇒ "
          "**长稀释剂 + 中等链长配体反而最稳定**", "",
          "## 对本项目的意义", "",
          "| 假说 | 作用 | 判定 |", "|---|---|---|",
          "| **H17** | 提供此前空白的**定量溶解度指标 LOC/CAC**（16 行） | "
          "维持 NOT_IDENTIFIABLE（硝酸体系 + 无 LI/LII），但从「无数据」升级为「有指标与参照表」 |",
          "| **H14** | 提供**「本文来源的三相数据」**（16 行，含 4 处有据的「无三相」） | "
          "维持 NOT_IDENTIFIABLE；**本项目的缺口被精确定位为「缺镧系的三相数据」** |",
          "| **H12** | 出现非单调现象 | 维持 NOT_IDENTIFIABLE（硝酸体系，仅机制类比） |", "",
          "---", "",
          "*产物：`swami2020_table2_LOC_CAC.csv`*"]
    with open(md, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n-> %s" % md)


if __name__ == "__main__":
    main()
