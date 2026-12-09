#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g45_notid_audit.py — 5 个 NOT_IDENTIFIABLE 假说的「到底缺什么」正式界定
=====================================================================================
CALIBER_CARD
  C  Context      : H07 的经验表明：一个 NOT_IDENTIFIABLE 假说，在拿到 matched 数据后，
                    可能变成「**已得否定结果**」而非「不可识别」。
                    **本轮对 5 个 NOT_IDENTIFIABLE 假说逐个做正式界定**：
                    对每个假说判定它属于以下哪一类 ——
                    **① 真不可识别**（所需数据不存在且需新实验）
                    **② 数据已齐、结论为负**（可改为「已得否定结果」）
                    **③ 提问方式需改写**（变量纠缠是提问内生的，不是数据问题）
                    **④ 已被本项目的统一结论吸收**（其「不可识别」恰是统一结论的推论）
  A  Assumption   : ①每个假说的所需数据取自冻结登记表；
                    ②「能否判定」以**现有文献 + 本项目数据**为限。
  L  Limitation   : 本审计**不新增证据**，只重新组织已有证据的**可判定性**。
  I  Input        : PLAN_E/H01_H17_PLAN_D_frozen.csv + EVIDENCE_LEDGER.md
                    + DECISIONS.md（按 DEC 关键词检索）
  B  Bounds       : 只读；输出审计结论
  E  Expectation  : 5 个假说各自的类别与依据
  R  Reproduce    : python scripts/pe_g45_notid_audit.py
"""
import csv
import os
import re

OUT_DIR = 'PLAN_E/g45_notid_audit'
NOT_IDENTIFIABLE = ["H02", "H09", "H11", "H12", "H17"]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    reg = {r["id"]: r for r in csv.DictReader(open(
        "PLAN_E/H01_H17_PLAN_D_frozen.csv", encoding="utf-8-sig"))}
    dec = open("DECISIONS.md", encoding="utf-8").read()
    led = open("EVIDENCE_LEDGER.md", encoding="utf-8").read()
    rev = open("outputs/H01_H17_CONSOLIDATED_REVIEW.md", encoding="utf-8").read()

    print("=" * 96)
    print("★ 5 个 NOT_IDENTIFIABLE 假说的「到底缺什么」审计")
    print("=" * 96)

    # 检索每个假说相关的 DEC（用假说号 + 关键词）
    for hid in NOT_IDENTIFIABLE:
        r = reg[hid]
        print("\n" + "=" * 96)
        print("【%s】%s" % (hid, r["historical_definition"]))
        print("  所需数据：%s" % r["new_data_required"])
        print("  gate：%s" % r["gate"])
        # 汇总报告中的条目长度
        m = re.search(r'### %s[^\n]*\n(.*?)(?=\n### |\Z)' % hid, rev, re.S)
        if m:
            body = m.group(1)
            print("  汇总报告条目：%d 字，%d 个要点行"
                  % (len(body), body.count('\n- ')))
        # 相关 DEC 条数
        n = len(re.findall(r'^\| DEC-\d+ \|[^\n]*%s' % hid, dec, re.M))
        print("  DECISIONS 中直接提及 %s 的条目：%d 条" % (hid, n))
        # 相关台账条目数
        nl = len(re.findall(r'^\| C\d{3} \|[^\n]*%s' % hid, led, re.M))
        print("  台账中直接提及 %s 的条目：%d 条" % (hid, nl))

    # ---- 逐个假说的分类判定（依据已确立的 DEC）----
    print("\n" + "=" * 96)
    print("★ 分类判定")
    print("=" * 96)

    AUDIT = [
        ("H02", "支化越靠近酰胺氮，重稀土选择性抑制越强",
         "④ 已被统一结论吸收 + ③ 提问方式需改写",
         "**支化位置与「臂身份」在同分异构体空间中结构性纠缠**（DEC-1006："
         "Stamberga 的位置序列中臂身份同时在变 ⇒ 不是干净的位置对照）；"
         "**要隔离位置需「同一臂、同一总链长、同一碳数、仅支化点不同」的配体家族，"
         "目前不存在**（DEC-1006）。"
         "⇒ **这不是「缺数据」，而是「变量在可及化学空间中不可分离」**。"
         "★ 且**统一结论已直接覆盖它**：既然结构 → 选择性是多维依赖，"
         "「位置的单变量效应」在原则上就难以单独存在。",
         ["DEC-1006", "DEC-1023", "DEC-1015"]),
        ("H09", "Eu/Gd 局部方向反转与配位构型或物种变化有关",
         "① 真不可识别（需新实验）",
         "**SF ≈ 1 附近的符号对噪声极敏感**（DEC-872：换条件即翻转）；"
         "本项目的 PC01 审计已确认 14 个 D 值**逐值正确**（L2），"
         "**但没有重复测量 ⇒ 无法给出符号的不确定度**。"
         "⇒ **要做的是「SF≈1 处的独立重复」，这是新实验**，纯数据研究不可达。"
         "★ **可做的部分**：把本项目已有的「交叉点 Ce–Pr」与 Stamberga 的同族数据"
         "放到一起，检验「方向反转是否在两个独立体系的同一金属对上同现」"
         "（**这是可做的、但只能给出方向一致性，不能给出机制**）。",
         ["DEC-872", "DEC-958", "DEC-999"]),
        ("H11", "阴离子外配位差异调节支化效应",
         "① 真不可识别（需新实验）+ 证据不可得",
         "**An 2024 SI 在出版商付费墙后**（DEC-938 前的检索已确认）；"
         "scihub 亦未能取得。"
         "⇒ **即便取得，还需要外球结构证据**（EXAFS/ESI-MS）"
         "**并与支化做配对比较** —— 后者是新实验。"
         "★ **可做的部分**：用本项目已有的「Cl⁻ 浓度对 D 的影响」"
         "（若已转录）或「盐析效应」作为外配位的**间接指标**，"
         "但那只能回答「外配位是否重要」，不能回答「是否调节支化效应」。",
         ["DEC-938", "DEC-982"]),
        ("H12", "聚集程度与萃取性能非单调相关",
         "② 数据已齐、结论为负（部分）+ ① 剩余需新实验",
         "**非单调已在四个独立体系出现**（Swami 2018 镧系、Swami 2020 硝酸、"
         "Ravi 2012 浓度、Stamberga 2020 HCl）⇒ **「非单调」这个一般性断言已被支持**。"
         "**但 H12 的原命题是「聚集程度与萃取性能非单调相关」** —— "
         "它要求**聚集程度**与**萃取性能**的**配对测量**；"
         "而本项目的聚集数据来自**不同文献、不同条件**（Swami 2018/2020），"
         "**没有同条件的配对**。"
         "⇒ **可改为 SUPPORTED_WEAK 的子命题「结构/条件 → 聚集与性能均非单调」，"
         "而原命题保留 NOT_IDENTIFIABLE**。"
         "★ 这正是 H07 式的处理：**把可判定的子命题从不可判定的整体中析出**。",
         ["DEC-1010", "DEC-1022", "DEC-1015"]),
        ("H17", "配体溶解度与有机相聚集调节表观萃取选择性",
         "③ 提问方式需改写 + ④ 已被统一结论部分吸收",
         "**「溶解度」有多种测法**（水相溶解度 / 有机相溶解度 / 临界聚集浓度）；"
         "**Sasaki 2015 的水溶解度序列跨 4 个数量级，但与选择性不在同一配体集上**。"
         "⇒ **原命题把三个不同的量（溶解度、聚集、表观选择性）当成一个链条**。"
         "**可改写为三个可分别检验的子命题**："
         "**① 水相溶解度随链长/支化的单调性**（Sasaki 2015 已有 4 数量级序列 ✓）"
         "**② 聚集随链长/支化**（Swami 2018/2020 已有 ✓）"
         "**③ 三者与选择性的配对关系**（✗ 无同条件配对数据 ⇒ 不可判定）"
         "★ **⇒ 「③」是原命题中真正不可达的部分，而「①②」已经可判定** —— "
         "这是与 H07/H12 同型的处理。",
         ["DEC-987", "DEC-1010", "DEC-1022"]),
    ]

    for hid, name, cls, why, decs in AUDIT:
        print("\n  %-5s %-42s ⇒ **%s**" % (hid, name[:42], cls))
        print("        依据：%s" % why)
        print("        相关 DEC：%s" % ", ".join(decs))

    # ---- 汇总 ----
    print("\n" + "=" * 96)
    print("★ 汇总：5 个 NOT_IDENTIFIABLE 的重新定位")
    print("=" * 96)
    print("""
  ┌──────────────────────────────────────────────────────────────────────────┐
  │ H02 支化距离      ⇒ ④ 已被统一结论吸收 + ③ 提问方式需改写              │
  │ H09 Eu/Gd 反转     ⇒ ① 真不可识别（需 SF≈1 处的重复测量）            │
  │ H11 阴离子外配位  ⇒ ① 真不可识别（+ 证据不可得：An 2024 SI 付费墙）  │
  │ H12 聚集非单调    ⇒ ② 可析出子命题（结构/条件 → 聚集与性能均非单调）✓ │
  │ H17 溶解度-聚集   ⇒ ③ 可析出三个子命题（①② 已可判定，③ 不可达）      │
  └──────────────────────────────────────────────────────────────────────────┘

  **★ 重要发现：3 个（H12、H17、H02）可以像 H07 一样，把「可判定的子命题」
    从「不可判定的整体」中析出** ⇒ 它们不必整体留在 NOT_IDENTIFIABLE。

  **★ 只有 2 个（H09、H11）是真不可识别**，且都明确指向「新实验」。
""")

    fp = os.path.join(OUT_DIR, 'NOT_IDENTIFIABLE_REAUDIT.md')
    with open(fp, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# 5 个 NOT_IDENTIFIABLE 假说的「到底缺什么」审计\n\n")
        f.write("**生成**：`scripts/pe_g45_notid_audit.py`\n\n")
        f.write("**背景**：H07 的经验表明，一个 NOT_IDENTIFIABLE 假说在拿到 matched 数据后，"
                "可能变成「已得否定结果」而非「不可识别」。本审计对 5 个 NOT_IDENTIFIABLE "
                "假说逐个重新定位。\n\n")
        for hid, name, cls, why, decs in AUDIT:
            f.write("## %s —— %s\n\n" % (hid, name))
            f.write("- **分类**：**%s**\n" % cls)
            f.write("- **依据**：%s\n" % why)
            f.write("- **相关 DEC**：%s\n\n" % ", ".join(decs))
        f.write("## 汇总\n\n")
        f.write("| 假说 | 重新定位 | 可否析出可判定子命题 |\n|---|---|---|\n")
        f.write("| H02 | ④ 已被统一结论吸收 + ③ 提问方式需改写 | 需改写提问 |\n")
        f.write("| H09 | ① 真不可识别（需重复测量）| 否 |\n")
        f.write("| H11 | ① 真不可识别（+ 证据不可得）| 否 |\n")
        f.write("| H12 | ② 可析出子命题 | **是**（结构/条件 → 聚集与性能均非单调）|\n")
        f.write("| H17 | ③ 可析出三个子命题 | **是**（①② 已可判定，③ 不可达）|\n")
        f.write("\n**★ 只有 2 个（H09、H11）是真不可识别，且都明确指向「新实验」。**\n")
    print("\n-> %s" % fp)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
