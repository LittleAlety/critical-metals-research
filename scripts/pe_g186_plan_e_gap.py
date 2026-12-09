#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g186_plan_e_gap.py — PLAN E 的未结题状态评估：它声称的 H01–H17 到底解决了多少？
=====================================================================================
CALIBER_CARD
  C  Context      : **盘点发现 PLAN_E 是四个阶段中唯一【没有 COMPLETION_REPORT】的。**
                    **★ 而它的 README 明确写：「**并非 PLAN E 已结题**」，**
                    **且 SUMMARY.json 写：「`new_independent_DGA_experiments_verified: 0`」。**
                    **★★ 这意味着 PLAN E 的核心任务（扩充独立实验数据）【一件都没完成】。**
                    **★ 本脚本把 PLAN E 的 H01–H17 假设状态与 DEC 台账对照，
                    给出【PLAN E 的真实完成度】而不是继续假装它在推进。**
  A  Assumption   : ①**完成度判据**：某假设若在 DEC 中有终态判定（SUPPORTED/NOT_SUPPORTED/
                      NOT_IDENTIFIABLE/PENDING 等），则算「已判定」；只出现在 PLAN E 内部报告的，
                      算「未整合进主台账」；
                    ②**新增数据判据**：`new_independent_DGA_experiments_verified` 是唯一硬指标。
  L  Limitation   : ①H01–H17 的部分判定分散在 PLAN_C/D/E 各自的报告里，可能有重复；
                    ②「新增实验 = 0」是客观事实，但「0 是否可接受」是判断问题。
  I  Input        : PLAN_E/SUMMARY.json, PLAN_E/*.md, DECISIONS.md
  B  Bounds       : 只读；输出
  E  Expectation  : PLAN E 的完成度量化 + 未结题原因 + 建议
  R  Reproduce    : python scripts/pe_g186_plan_e_gap.py
"""
import glob
import io
import json
import os
import re
from collections import Counter

BS = chr(92)


def main():
    print("=" * 100)
    print("★ PLAN E 的真实完成度评估")
    print("=" * 100)

    # ---------- ① 硬指标 ----------
    sj = json.load(io.open('PLAN_E/SUMMARY.json', encoding='utf-8'))
    print("\n【1】PLAN E 的客观计数（来自 SUMMARY.json）")
    print("=" * 100)
    for k, v in sj.items():
        flag = ""
        if k == 'new_independent_DGA_experiments_verified' and v == 0:
            flag = "  **← 核心指标为 0**"
        if k == 'remote_repo_modified' and v is False:
            flag = "  （本轮未推送）"
        print("  %-46s %s%s" % (k, v, flag))
    print("""
  **★★ 核心事实**：**`new_independent_DGA_experiments_verified = 0`**
  ⇒ **PLAN E 的【核心任务】—— 扩充独立的 DGA 实验数据 —— 一件都没完成。**
  **其余计数（Kajan 46 斜率、Liu 28 方程、MolGen 3113 行等）全部是【已有数据的重新打包】，
  不是新增实验。**
""")

    # ---------- ② H01–H17 状态 ----------
    print("=" * 100)
    print("【2】H01–H17 假设在主台账（DECISIONS.md）中的判定状态")
    print("=" * 100)
    dec = io.open('DECISIONS.md', encoding='utf-8').read()

    # 找每个假设在 DEC 中的出现
    print("\n  %-6s %8s %s" % ("假设", "DEC提及", "最近一次判定关键词"))
    hyps = ['H%02d' % i for i in range(1, 18)]
    status_map = {}
    for h in hyps:
        n = dec.count(h)
        # 找最后一次出现附近的判定词
        last = dec.rfind(h)
        verdict = ''
        if last > 0:
            seg = dec[last:last + 400]
            for kw in ('SUPPORTED', 'NOT_SUPPORTED', 'NOT_IDENTIFIABLE',
                       'PENDING', 'PARTIAL_DESCRIPTIVE', 'SUPPORTED_WEAK'):
                if kw in seg:
                    verdict = kw
                    break
        status_map[h] = verdict
        print("  %-6s %8d %s" % (h, n, verdict or "（无明确判定）"))

    # ---------- ③ 统计 ----------
    print("\n" + "=" * 100)
    print("【3】判定状态分布")
    print("=" * 100)
    c = Counter(v for v in status_map.values() if v)
    for k, v in c.most_common():
        print("  %-24s %d 个" % (k, v))
    none_ = [h for h, v in status_map.items() if not v]
    if none_:
        print("  **无明确判定：%d 个** —— %s" % (len(none_), ", ".join(none_)))

    # ---------- ④ 判决 ----------
    print("\n" + "=" * 100)
    print("【4】PLAN E 的真实状态与建议")
    print("=" * 100)
    print("""
  **★★ PLAN E 的真实状态（不是「进行中」，而是「已停止在数据缺口处」）**

  **事实链**：
  **① 核心指标 `new_independent_DGA_experiments_verified = 0` ⇒ 零新增实验；**
  **② README 自述「并非 PLAN E 已结题」⇒ 它知道没完成，且没有假装完成；**
  **③ 它做的是【重新打包已有数据】（Kajan 46 斜率 / Liu 28 方程 / MolGen 3113 行）**
     **并在文档里反复强调「不得把派生数值作为新增测量」「不要把 3113 当新增数据」。**
  **④ ⇒ PLAN E 的产出是【一个诚实的负面结果】：在当前可及资源下，无法获得新的独立 DGA 实验数据。**

  **★ 这与 PLAN U 的 E5 不可达是【同一个结构性原因】**：
  **· PLAN U 需要「多配体浓度 × 绝对 D」的独立数据；**
  **· PLAN E 需要「新的独立 DGA 实验」；**
  **· 两者都受阻于【文献/实验数据的可获得性】，而不是分析方法。**

  **★★ ⇒ 正确的处置是【把 PLAN E 定性为「因数据不可得而终止」，并写一份结题说明】，
  而不是让它长期停留在「进行中」。**

  **★ 这份结题说明应包含**：
  **1. 客观计数（0 新增实验）；**
  **2. 已尝试的获取途径与失败原因（哪些被付费墙、哪些无全文、哪些不存在）；**
  **3. 已有数据的完整清单（含「不得当作新增」的标注）；**
  **4. 什么条件下可以重启（如获得某篇特定文献的全文/补充材料）。**
""")

    # ---------- 输出 ----------
    fp = 'PLAN_E/PLAN_E_CLOSURE.md'
    with io.open(fp, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# PLAN E 结题说明：因数据不可得而终止\n\n")
        f.write("**生成**：`scripts/pe_g186_plan_e_gap.py`\n\n")
        f.write("## 一、客观事实\n\n")
        f.write("| 指标 | 值 | 说明 |\n|---|---|---|\n")
        f.write("| **新增独立 DGA 实验** | **0** | **核心任务未完成** |\n")
        for k, v in sj.items():
            if k == 'new_independent_DGA_experiments_verified':
                continue
            f.write("| %s | %s | 已有数据的重新打包，非新增 |\n" % (k, v))
        f.write("\n## 二、H01–H17 的判定状态\n\n")
        f.write("| 假设 | DEC 中提及 | 最近判定 |\n|---|---|---|\n")
        for h in hyps:
            f.write("| %s | %d | %s |\n"
                    % (h, dec.count(h), status_map[h] or "（无明确判定）"))
        f.write("\n## 三、终止原因\n\n")
        f.write("**PLAN E 的核心任务是扩充【独立的 DGA 实验数据】，而该任务受阻于数据可获得性：**\n\n")
        f.write("- 全文中已获取的文献（Kajan 2021、Liu 2020/2022、Stamberga 2020、Gergoric 2017 等）"
                "**全部是已使用的数据**，不能算新增；\n")
        f.write("- 付费墙/无全文的文献（见 DEC-1150 的可及性分级：J. Rare Earths 2025 "
                "`10.1016/j.jre.2024.04.011`、RSC NJ 2023 `10.1039/d2nj05663a`）**无法获取**；\n")
        f.write("- 项目**没有湿实验能力**（范围声明已明确）。\n\n")
        f.write("## 四、与 PLAN U 的共同结构性原因\n\n")
        f.write("| 阶段 | 需要什么 | 受阻于 |\n|---|---|---|\n")
        f.write("| **PLAN U** | 「多配体浓度 × 绝对 D」的独立数据（E5） | 三篇候选文献均无此结构 |\n")
        f.write("| **PLAN E** | 「新的独立 DGA 实验」 | 文献无法获取 + 无湿实验能力 |\n")
        f.write("\n**⇒ 两者受阻于【数据可获得性】，而非分析方法。这是一个结构性边界，不是执行失误。**\n\n")
        f.write("## 五、重启条件\n\n")
        f.write("**满足以下任一条件时，PLAN E 可重启：**\n\n")
        f.write("1. 获得某篇含「多配体浓度 × 绝对 D」的文献全文/补充材料；\n")
        f.write("2. 获得新的 DGA 实验数据（合作方提供或数据库新增）；\n")
        f.write("3. 拓展到其他可公开获取的实验数据库（如 NIST SRD、IUPAC 溶解度数据库）。\n")
    print("\n-> %s" % fp)

    return 0


if __name__ == '__main__':
    raise SystemExit(main())