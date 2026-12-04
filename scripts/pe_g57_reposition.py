#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g57_reposition.py — 剩余 PENDING 假说的统一重新定位（H06 / H16 / H10 / H13）
=====================================================================================
CALIBER_CARD
  C  Context      : 「重新定位」模式已在 H03/H04/H07 上证明高产
                    （每个假说都从「PENDING/不可识别」变成「形态改变 + 缺口精确化」）。
                    **本轮把它形式化**：对每个假说给出统一的定位四元组：
                    **① 它问的是什么（形式化）② 现有证据支持到哪一步 ③ 缺什么（精确到数据项）
                    ④ 定位类型**。
  A  Assumption   : ①每个假说的「所需数据」取自冻结登记表；
                    ②「现有证据」只引用已在台账登记的条目；
                    ③定位类型沿用 PE-G45 的枚举。
  L  Limitation   : 本审计**不新增证据**，只重新组织已有证据的可判定性。
  I  Input        : 冻结登记表 + 台账 + 汇总报告 + DECISIONS
  B  Bounds       : 只读；输出
  E  Expectation  : 4 个假说的定位四元组
  R  Reproduce    : python scripts/pe_g57_reposition.py
"""
import csv
import os
import re

OUT_DIR = 'PLAN_E/g57_reposition'

# 定位类型枚举（沿用 PE-G45）
TYPES = {
    "①": "真不可识别（数据不存在且需新实验）",
    "②": "数据已齐、结论为负",
    "③": "提问方式需改写（子命题可析出）",
    "④": "已被统一结论吸收",
    "⑤": "缺口可精确化（数据可能在文献可得）",
}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    reg = {r['id']: r for r in csv.DictReader(open(
        'PLAN_E/H01_H17_PLAN_D_frozen.csv', encoding='utf-8-sig'))}
    led = open('EVIDENCE_LEDGER.md', encoding='utf-8').read()
    rev = open('outputs/H01_H17_CONSOLIDATED_REVIEW.md', encoding='utf-8').read()

    TARGETS = ["H06", "H16", "H10", "H13"]

    # ---------- 逐个假说的定位四元组 ----------
    ITEMS = {
        "H06": {
            "q": "「镧系收缩结合增益」与「配位应变」**两个机制分量**中，"
                 "哪一个主导了镧系间的选择性差异？",
            "evidence": [
                ("Ellis 2020（印刷正文 + Table 2，L2）",
                 "① 应变能 ΔΔE_strain 对离子半径呈**二次依赖**；"
                 "② 预测选择性 ΔΔG_aq(La/Ln) 对 1/r（La 0 → Lu ≈ 8.8 kcal/mol）；"
                 "③ 机制原文「收缩越强 ⇒ 结合增益越大，**但应变涨得更快 "
                 "⇒ 重稀土端分离能力下降**」；"
                 "④ NBO：每配体总稳定化能 La 148.4 → Eu 164.8 → Lu 183.4 kcal/mol，"
                 "**而 Ln 上电荷 +2.19 → +2.07**"),
                ("Zhao 2026（印刷表格，L2）",
                 "键长 O_ether 2.724/2.548/2.464 Å（La/Eu/Yb）；"
                 "**预组织能 381.784/378.659/364.189 kJ/mol**；"
                 "**轻稀土用 5d、重稀土用 4f**"),
            ],
            "missing": "**形变能（deformation energy）与配位几何的同体系配对测量**"
                       "（`new_data_required` 明写）"
                       "—— Ellis 2020 已给出应变能与 NBO，**但用的是 TODGA/TMDGA 与 HCl**；"
                       "本项目介质（3 M HNO₃）与配体（LI）下未复现",
            "type": "⑤ 缺口可精确化",
            "verdict": "PENDING（形态改变：从「缺机理证据」变为「机理证据已在手，"
                       "缺的是在本项目条件下的复现」）",
        },
        "H16": {
            "q": "「选择性曲线的交叉位置」是否由**配体结构**决定？"
                 "—— 若由，则换配体应移动交叉点；若不由，则交叉点由配体对共同决定。",
            "evidence": [
                ("Stamberga 2020 Figure 4d（像素级提取，自校验 0.037 log，L1）",
                 "配体 9 vs 10（同总组成）：**差值全程为正 ⇒ 不交叉**；"
                 "TODGA(1) vs 配体 9（**非**同总组成）：**反而在 La–Ce 之间交叉**"),
                ("本项目 Liu 2022（印刷表格，L2）",
                 "LI vs LII（**同分异构体对**）在 **Ce–Pr 之间交叉**"),
                ("Liu 2020/2022 原文（L2）",
                 "两条曲线的形状与机理相同（先升后降、盐析 + H⁺ 竞争），"
                 "**平台位置相同（3–4 M）**"),
            ],
            "missing": "**≥2 对独立同分异构体在同一介质下的交叉区间**"
                       "（本项目只有 LI/LII 一对；Stamberga 的配体 3/9 是同总组成但只给 SF_Sm/La，"
                       "无逐元素曲线）",
            "type": "⑤ 缺口可精确化",
            "verdict": "PENDING（形态改变：从「缺数据」变为「已得三组判据，"
                       "缺的是第二对同分异构体的逐元素交叉区间」）",
        },
        "H10": {
            "q": "「共萃取水」（total organic water）是否与重端选择性平台相关？",
            "evidence": [
                ("PM24（本项目，FT-IR/UV-vis/TRLIFS 三法一致，L2）",
                 "**内球水 = 0** ⇒ 内球水**不能**解释选择性"),
                ("Liu 2022 原文（L2）",
                 "「Third phase formation was not observed」"
                 "⇒ 本体系的三相维度已被排除"),
            ],
            "missing": "**有机相总水含量**（与内球水不同的量，"
                       "`new_data_required` 明写「total organic water vs inner sphere water」）"
                       "—— 本项目只测了内球水；总有机相水需 **Karl Fischer / TGA** 等方法",
            "type": "① 真不可识别（需新实验）",
            "verdict": "PENDING（维持；★ 但内球水这一侧已被明确排除，"
                       "缺口仅剩「总有机相水」一项）",
        },
        "H13": {
            "q": "改变水相络合剂/金属进料能否改变**相对选择性**？"
                 "且结构效应能否与之**分相**（分开解释）？",
            "evidence": [
                ("本项目条件设定（L2）",
                 "水相组成被**固定**（3 M HNO₃、示踪浓度）⇒ **水相维度已被控制**"),
                ("Swami 2018（L2）",
                 "相改性剂（HDEHP）使 CAC 3.58 → 8.14 M、LOC 0.23 → 0.52 M"
                 "（2.28× / 2.3×）⇒ **加相改性剂会显著改变三相边界**"),
            ],
            "missing": "**改变进料组成的对照扫描**（加络合剂 / 加金属）+ "
                       "「结构效应必须分相解释」的分解"
                       "⇒ 需新实验",
            "type": "① 真不可识别（需新实验）",
            "verdict": "PENDING（维持；★ 但「水相已被控制」这一前提已明确，"
                       "缺口收敛为「进料扫描 + 分相」两项新实验）",
        },
    }

    print("=" * 96)
    print("★ 剩余 PENDING 假说的统一重新定位")
    print("=" * 96)

    for hid in TARGETS:
        r = reg[hid]
        it = ITEMS[hid]
        print("\n" + "=" * 96)
        print("【%s】%s" % (hid, r['historical_definition']))
        print("  所需数据（登记表）：%s" % r['new_data_required'])
        print("  " + "-" * 90)
        print("  ① 它问的是什么（形式化）：")
        print("     %s" % it['q'])
        print("  ② 现有证据支持到哪一步：")
        for src, txt in it['evidence']:
            print("     · %s" % src)
            print("       %s" % txt)
        print("  ③ 缺什么（精确到数据项）：")
        print("     %s" % it['missing'])
        print("  ④ 定位类型：")
        print("     **%s — %s**" % (it['type'], TYPES[it['type'][0]]))
        print("     ⇒ 判定：%s" % it['verdict'])

    # ---------- 汇总 ----------
    print("\n" + "=" * 96)
    print("★ 汇总")
    print("=" * 96)
    print("\n  %-5s %-42s %s" % ("假说", "定位类型", "判定形态"))
    for hid in TARGETS:
        print("  %-5s %-42s %s" % (hid, ITEMS[hid]['type'], ITEMS[hid]['verdict']))
    print("""
  **★ 结论**：4 个剩余 PENDING 中 ——
  **① H06、H16 的缺口可精确化到具体数据项**（属「文献可得 + 条件复现」），
  **② H10、H13 确认为需新实验**（但缺口已收敛到具体项，且各自的一个前提已明确）。

  **★ 与 H03/H04/H07 的合并效果**：本项目 8 个 PENDING 假说中，
  **3 个（H03、H04、H07）已完成「形态改变 + 缺口精确化」**，
  **2 个（H06、H16）本轮完成**，**2 个（H10、H13）确认为需新实验**，
  **1 个（H05 为 PARTIAL_DESCRIPTIVE）**。
""")

    md = os.path.join(OUT_DIR, 'REMAINING_PENDING_REPOSITION.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# 剩余 PENDING 假说的统一重新定位\n\n")
        f.write("**生成**：`scripts/pe_g57_reposition.py`\n\n")
        f.write("**定位四元组**：① 它问的是什么（形式化）② 现有证据支持到哪一步 "
                "③ 缺什么（精确到数据项）④ 定位类型\n\n")
        f.write("## 定位类型枚举\n\n")
        for k, v in TYPES.items():
            f.write("- **%s** %s\n" % (k, v))
        for hid in TARGETS:
            it = ITEMS[hid]
            f.write("\n## %s —— %s\n\n" % (hid, reg[hid]['historical_definition']))
            f.write("- **所需数据**：%s\n" % reg[hid]['new_data_required'])
            f.write("- **① 问的是什么**：%s\n" % it['q'])
            f.write("- **② 现有证据**：\n")
            for src, txt in it['evidence']:
                f.write("  - *%s*：%s\n" % (src, txt))
            f.write("- **③ 缺什么**：%s\n" % it['missing'])
            f.write("- **④ 定位类型**：**%s — %s**\n"
                    % (it['type'], TYPES[it['type'][0]]))
            f.write("- **⇒ 判定**：%s\n" % it['verdict'])
        f.write("\n## 汇总\n\n")
        f.write("| 假说 | 定位类型 | 判定形态 |\n|---|---|---|\n")
        for hid in TARGETS:
            f.write("| %s | %s | %s |\n" % (hid, ITEMS[hid]['type'],
                                          ITEMS[hid]['verdict']))
    print("\n-> %s" % md)


if __name__ == "__main__":
    raise SystemExit(main())
