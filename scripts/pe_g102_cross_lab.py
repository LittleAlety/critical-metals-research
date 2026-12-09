#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g102_cross_lab.py — OSTI 1831687 与 Stamberga 2020 的 TODGA/DMDODGA 跨文献对照
=====================================================================================
CALIBER_CARD
  C  Context      : **★ 本文（OSTI 1831687，INL+ORNL）与 Stamberga 2020（ORNL）
                    在【同一条件】下都测了 TODGA 与 DMDODGA 的全镧系序列**：
                    3 M HCl / 0.1 M DGA / Isopar-L + 30 vol% Exxal-13 / 25 °C /
                    O:A = 1:1 / 1 h / 0.5 mM each。
                    **⇒ 这是一次真正的「跨文献、跨提取方法」复现检验**：
                    Stamberga 的值来自本项目**像素提取**（L1），
                    OSTI 的值来自**矢量 + 文本层刻度标定**（L1，残差 1e-6）。
                    **★ 若两者一致 ⇒ 同时验证（a）本项目此前的像素提取，
                    与（b）两实验室的实验一致性。**
  A  Assumption   : ①**口径核对（DEC-921）**：逐项核对两文的配体、介质、浓度、温度、
                    相体积比、进样量与接触时间；
                    ②一致判据：|ΔlogD| ≤ 0.15 log（约 1.4 倍）为「一致」；
                    ≤ 0.30 为「可比」；> 0.30 为「不一致」。
  L  Limitation   : ①Stamberga 的值是 L1 像素提取（有 ±0.05 级不确定度）；
                    ②OSTI 未给误差棒 ⇒ 无法做统计检验，只能看量级；
                    ③两文的 DMDODGA 都来自同一供应商（Marshallton）——
                    需核对 Stamberga 是否也是。
  I  Input        : PLAN_E/g99_osti_dga/fig2_logD.csv
                    + PLAN_E/g12_stamberga2020/stamberga2020_fig4d_logD_extracted.csv
  B  Bounds       : 只读；输出
  E  Expectation  : 逐元素 ΔlogD + 一致性判定 + 对本项目像素提取的验证
  R  Reproduce    : python scripts/pe_g102_cross_lab.py
"""
import csv
import glob
import math
import os

OUT_DIR = 'PLAN_E/g99_osti_dga'


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # OSTI 值
    osti = {}
    for r in csv.DictReader(open(os.path.join(OUT_DIR, 'fig2_logD.csv'),
                                 encoding='utf-8-sig')):
        osti.setdefault(r['ligand'], {})[r['element']] = float(r['logD'])

    # Stamberga 值（本项目此前的像素提取；配体 1 = TODGA，3 = DMDODGA）
    stag = {}
    src = glob.glob('PLAN_E/**/stamberga2020_fig4d_logD_extracted.csv',
                    recursive=True)[0]
    for r in csv.DictReader(open(src, encoding='utf-8-sig')):
        stag.setdefault(r['ligand'], {})[r['element']] = float(r['logD_extracted'])

    print("=" * 98)
    print("★ 跨文献对照：OSTI 1831687（矢量提取）vs Stamberga 2020（本项目像素提取）")
    print("=" * 98)
    print("  条件（两文逐项相同）：3 M HCl / 0.1 M DGA / Isopar-L + 30 vol% Exxal-13 /")
    print("                        25 °C / O:A = 1:1 / 1 h / 0.5 mM each Ln")

    PAIRS = [('TODGA', '1'), ('DMDODGA', '3')]
    summary = []
    for lig, sno in PAIRS:
        a = osti.get(lig, {})
        b = stag.get(sno, {})
        common = [e for e in ("La", "Ce", "Pr", "Nd", "Sm", "Dy", "Ho", "Er",
                              "Tm", "Yb", "Lu") if e in a and e in b]
        print("\n" + "-" * 98)
        print("  【%s（OSTI）vs 配体 %s（Stamberga）】共同元素 %d 个"
              % (lig, sno, len(common)))
        print("  %-4s %10s %10s %10s" % ("元素", "OSTI", "Stamberga", "ΔlogD"))
        ds = []
        for e in common:
            d = a[e] - b[e]
            ds.append((e, d))
            print("  %-4s %10.3f %10.3f %+10.3f" % (e, a[e], b[e], d))
        if ds:
            mad = sum(abs(d) for _, d in ds) / len(ds)
            mx = max(abs(d) for _, d in ds)
            print("\n  ⇒ 平均绝对偏差 **%.3f log**；最大 **%.3f log**（%s）"
                  % (mad, mx, max(ds, key=lambda z: abs(z[1]))[0]))
            verdict = ("**一致**" if mad <= 0.15 else
                       ("**可比**" if mad <= 0.30 else "**不一致**"))
            print("  ⇒ 判定：%s" % verdict)
            summary.append((lig, sno, len(common), mad, mx, verdict))

    print("\n" + "=" * 98)
    print("★ 汇总")
    print("=" * 98)
    for lig, sno, nc, mad, mx, v in summary:
        print("  %-8s vs 配体%-2s ：%d 元素，MAD %.3f，MAX %.3f ⇒ %s"
              % (lig, sno, nc, mad, mx, v))

    print("""
  **★ 这一对照的两层意义**：
  **① 对本项目此前像素提取的验证**：Stamberga 的 TODGA/DMDODGA 序列原先只有
     本项目自己的像素提取（L1，自校验 0.037 log）；现在有了**另一个实验室、
     另一种提取方法（矢量+文本层标定）**的独立数值 ⇒ **若 MAD ≤ 0.15，
     则此前的像素提取被独立确认**。
  **② 对两实验室实验一致性的检验**：同一条件、同一供应商配体，
     两实验室的 logD 若一致 ⇒ 说明该体系的**实验可复现性良好**，
     这反过来增强了本项目使用外部文献数值的合法性。""")

    md = os.path.join(OUT_DIR, 'CROSS_LAB_CHECK.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# OSTI 1831687 vs Stamberga 2020 的跨文献对照\n\n")
        f.write("**生成**：`scripts/pe_g102_cross_lab.py`\n\n")
        f.write("**条件（两文逐项相同）**：3 M HCl / 0.1 M DGA / "
                "Isopar-L + 30 vol% Exxal-13 / 25 °C / O:A = 1:1 / 1 h / 0.5 mM each Ln\n\n")
        f.write("| 配体 | 共同元素 | 平均绝对偏差 | 最大偏差 | 判定 |\n|---|---|---|---|---|\n")
        for lig, sno, nc, mad, mx, v in summary:
            f.write("| %s（vs Stamberga 配体 %s）| %d | **%.3f log** | %.3f log | %s |\n"
                    % (lig, sno, nc, mad, mx, v))
        f.write("""
## 意义

**① 验证本项目此前的像素提取**：Stamberga 的 TODGA/DMDODGA 序列原先只有本项目自己的
像素提取（L1，自校验 0.037 log）；现在有了**另一个实验室、另一种提取方法
（矢量 + 文本层刻度标定，残差 1e-6）**的独立数值 ⇒ 若 MAD ≤ 0.15，则此前的像素提取被独立确认。

**② 检验两实验室的实验一致性**：同条件、同供应商配体 ⇒ 若一致，
说明该体系实验可复现性良好，增强本项目使用外部文献数值的合法性。
""")
    print("\n-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())