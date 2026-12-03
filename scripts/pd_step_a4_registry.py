#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_step_a4_registry.py — 重建图号登记表（含逐字核对的印制方程）
============================================================
CALIBER_CARD
  C  Context      : 原生分辨率提取后逐面板放大核对，发现 _FIGURE_REGISTRY.csv 有
                    4 处错误：Liu2022_Fig4 整行方程实为 van't Hoff 图(obj037)的方程；
                    Liu2020_Fig3 p1 Nd 截距 3.7359 应为 5.7359；p2 Tb 斜率 2.9558
                    应为 2.8560、Sm 截距 6.3325 应为 6.2325。
  A  Assumption   : 方程归属由"斜率+截距同时落在对应数据点上"判定，非靠颜色/位置猜测。
  L  Limitation   : 无 OCR；方程数字为人工在高倍放大下逐字读取后写入本脚本常量。
  I  Input        : 核对结果（本文件常量）+ 原 _FIGURE_REGISTRY.csv
  B  Bounds       : 覆盖写 _FIGURE_REGISTRY.csv；原文件备份为 _FIGURE_REGISTRY.v1.csv
  E  Expectation  : 生成含 printed_equations 列的登记表 v2。
  R  Reproduce    : python scripts/pd_step_a4_registry.py
"""
import os
import csv
import shutil

REG = "PLAN_D/raw/figure_crops/_FIGURE_REGISTRY.csv"
BAK = "PLAN_D/raw/figure_crops/_FIGURE_REGISTRY.v1.csv"

# 逐字核对的印制方程：panel -> metal -> (slope, intercept)
EQ = {
    "Liu2020_Fig3": {
        "p1": {"La": (2.0339, 3.2965), "Ce": (2.1590, 3.6938),
               "Pr": (2.1132, 3.8445), "Nd": (3.0950, 5.7359)},
        "p2": {"Sm": (2.8473, 6.2325), "Eu": (2.9400, 6.3700),
               "Gd": (3.0270, 6.2837), "Tb": (2.8560, 6.2711),
               "Dy": (2.9494, 6.7932)},
        "p3": {"Ho": (3.0372, 7.2277), "Er": (2.9722, 7.0110),
               "Tm": (3.0353, 7.2181), "Yb": (2.9071, 6.8410),
               "Lu": (3.0621, 7.0424)},
    },
    "Liu2022_Fig4": {
        "p1": {"La": (1.8423, 2.1234), "Ce": (1.8623, 2.7127),
               "Pr": (1.9578, 3.2429), "Nd": (2.8625, 5.3611)},
        "p2": {"Sm": (2.9960, 5.74464), "Eu": (3.1106, 5.9240),
               "Gd": (3.1611, 5.9267), "Tb": (3.0472, 6.4171),
               "Dy": (2.9093, 6.0572)},
        "p3": {"Ho": (2.9756, 6.2011), "Er": (3.1151, 6.7048),
               "Tm": (3.0718, 6.7964), "Yb": (3.0676, 6.8517),
               "Lu": (3.1698, 7.1470)},
    },
}


def eqstr(fig):
    if fig not in EQ:
        return ""
    parts = []
    for p in ("p1", "p2", "p3"):
        if p not in EQ[fig]:
            continue
        seg = "；".join("%s y=%.4fx+%.4f" % (m, b, a)
                       for m, (b, a) in EQ[fig][p].items())
        parts.append("%s: %s" % (p, seg))
    return " | ".join(parts)


ROWS = [
    dict(
        fig_id="Liu2020_Fig2", source="Liu2020",
        doi="10.1007/s10967-020-07242-1", pdf_page="3", printed_page="411",
        panel="single",
        x_label="[HNO3] (mol L^-1)", x_range="0 - 6.5", x_scale="linear",
        y_label="D_Ln", y_range="0.01 - 1000", y_scale="log",
        n_curves="14",
        curves_legend="Lu,Yb,Tm,Er,Ho,Dy,Tb,Gd,Eu,Sm,Nd,Pr,Ce,La（自上而下）",
        error_bars="present；原文未定义 SD/SE（Experimental 只写 error within 5%）",
        dual_y="no",
        caption="Effect of HNO3 concentration on distribution ratios of Ln(III) by DMDODGA in 40/60 (V/V)% 1-octanol/kerosene, O:A=1:1, [Ln(III)]=3 mmol/L, [DMDODGA]=0.024 mol/L",
        condition_summary="DMDODGA 0.024 M; 40/60 1-octanol/kerosene; O:A=1:1; [Ln]=3 mM; HNO3 0-6 M",
        digitization_note="x 线性、y 对数；y 轴十进制主刻度像素 53(1000)/182(100)/312(10)/442(1)/571(0.1)/698(0.01)，十进间距 129 px；x 轴 0-6 对应像素 93-837，间距 124 px/单位；右下角有内嵌柱状图需排除",
        printed_equations="",
        pdf_object="obj095", native_px="969x815",
        verified="Lead 原生分辨率目视核对 2026-12-03",
    ),
    dict(
        fig_id="Liu2020_Fig3", source="Liu2020",
        doi="10.1007/s10967-020-07242-1", pdf_page="5", printed_page="413",
        panel="3 panels：La-Nd / Sm-Dy / Ho-Lu",
        x_label="log[DMDODGA]", x_range="-2.2 - -0.8", x_scale="linear(变量已取对数)",
        y_label="logD_Ln", y_range="p1 3.5~-1.0 / p2 4.5~0.0 / p3 4.5~0.5", y_scale="linear(变量已取对数)",
        n_curves="14",
        curves_legend="p1: La,Ce,Pr,Nd；p2: Sm,Eu,Gd,Tb,Dy；p3: Ho,Er,Tm,Yb,Lu",
        error_bars="present（较小）", dual_y="no",
        caption="Effect of free DMDODGA concentration on distribution ratios of Ln(III) by DMDODGA in 40/60 (V/V)% 1-octanol/kerosene, O:A=1:1, [Ln(III)]=3 mmol/L, [HNO3]=3 mol/L",
        condition_summary="DMDODGA 变化; 40/60 1-octanol/kerosene; O:A=1:1; [Ln]=3 mM; 3 M HNO3",
        digitization_note="★每 panel 内印有拟合方程，斜率即配位数 n。p1 x 刻度像素 134(-2.0)…690(-0.8)，间距 46.3 px/0.1；y 刻度 p1 10(3.5)…518(-1.0)，间距 28 px/0.25。方程区需排除（p1 x>470,y<340；p2 x>1180,y<300；p3 x>1850,y<310）",
        printed_equations=eqstr("Liu2020_Fig3"),
        pdf_object="obj221", native_px="2032x598",
        verified="Lead 原生分辨率 5-6 倍放大逐字核对 2026-12-03；已用 x=-1.6 处数据点验证",
    ),
    dict(
        fig_id="Liu2022_Fig3", source="Liu2022",
        doi="10.1039/d1ra07020g", pdf_page="2", printed_page="791",
        panel="2 panels（左 4 金属 / 右 8 金属）",
        x_label="[HNO3] (M)", x_range="0 - 6", x_scale="linear",
        y_label="D_Ln（双 y 轴）", y_range="左轴 0-14 / 右轴 0-500", y_scale="linear（非对数！）",
        n_curves="14",
        curves_legend="左: La,Ce,Pr,Nd,Sm,Eu,Gd；右: Tb,Dy,Ho,Er,Tm,Yb,Lu",
        error_bars="present", dual_y="YES — 左轴 0-14（La..Gd 低 D 组）/ 右轴 0-500（Tb..Lu 高 D 组）",
        caption="Fig.3 Effect of HNO3 concentration on the extraction of Ln(III) by LII in 40/60 (v/v)% n-octanol/kerosene (O:A=1:1, [Ln3+]init=3 mM)",
        condition_summary="仅 LII; 40/60 n-octanol/kerosene; O:A=1:1; [Ln]=3 mM; HNO3 0-6 M; 30 min",
        digitization_note="★双 y 轴且 y 为线性。必须分别标定左右轴：低 D 组用左轴 0-14，高 D 组用右轴 0-500。只有 LII ⇒ 不能由此图得到 LI/LII 酸度响应对照。x 刻度像素 37(0)/104(1)/172(2)/240(3)/307(4)/374(5)/442(6)，间距 67.5 px/单位",
        printed_equations="",
        pdf_object="obj010", native_px="916x436",
        verified="Lead 原生分辨率目视核对 2026-12-03",
    ),
    dict(
        fig_id="Liu2022_Fig4", source="Liu2022",
        doi="10.1039/d1ra07020g", pdf_page="3", printed_page="792",
        panel="3 panels：Nd-Pr-Ce-La / Dy-Tb-Gd-Eu-Sm / Lu-Yb-Tm-Er-Ho",
        x_label="log[L]", x_range="-2.1 - -0.9", x_scale="linear(变量已取对数)",
        y_label="logD_Ln", y_range="p1 3.5~-1.0 / p2 4.0~0.5 / p3 4.4~0.4", y_scale="linear(变量已取对数)",
        n_curves="14",
        curves_legend="p1: La,Ce,Pr,Nd；p2: Sm,Eu,Gd,Tb,Dy；p3: Ho,Er,Tm,Yb,Lu",
        error_bars="present（较小）", dual_y="no（但 p2 右侧另有副刻度标注 0.5-4.0）",
        caption="Fig.4 Dependency of logD_Ln on extractant concentration in 40/60 (v/v)% n-octanol/kerosene (O:A=1:1), [Ln3+]init=3 mM, [LII]=0.012-0.12 M",
        condition_summary="仅 LII（0.012-0.12 M）; 40/60 n-octanol/kerosene; O:A=1:1; [Ln]=3 mM; 3 M HNO3",
        digitization_note="★每 panel 内印有拟合方程，斜率即配位数 n。p1 y 刻度像素 10(3.5)/62(3.0)/114(2.5)/166(2.0)/218(1.5)/270(1.0)/322(0.5)/374(0.0)/426(-0.5)/478(-1.0)，间距 52 px/0.5。方程区需排除（p1 x<400,y<130；p2 x<960,y<130；p3 x<1500,y<130）",
        printed_equations=eqstr("Liu2022_Fig4"),
        pdf_object="obj021", native_px="1743x540",
        verified="Lead 原生分辨率 2 倍放大逐面板核对 2026-12-03；★原 v1 登记表此行的方程系误取自 van't Hoff 图(obj037)，已更正",
    ),
]

FIELDS = list(ROWS[0].keys())


def main():
    if os.path.exists(REG) and not os.path.exists(BAK):
        shutil.copy2(REG, BAK)
        print("备份原登记表 -> %s" % BAK)
    with open(REG, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(ROWS)
    print("写入 %d 行 -> %s" % (len(ROWS), REG))
    print("\n核对出的 v1 错误（已在本版更正）：")
    print("  1. Liu2022_Fig4 整行方程误取自 van't Hoff 图 obj037")
    print("  2. Liu2020_Fig3 p1 Nd 截距 3.7359 -> 5.7359")
    print("  3. Liu2020_Fig3 p2 Tb 斜率 2.9558 -> 2.8560")
    print("  4. Liu2020_Fig3 p2 Sm 截距 6.3325 -> 6.2325")
    for r in ROWS:
        if r["printed_equations"]:
            n = r["printed_equations"].count("y=")
            print("  %-14s 印制方程 %d 条" % (r["fig_id"], n))


if __name__ == "__main__":
    main()
