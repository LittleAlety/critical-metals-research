#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g212_thakur_ut07_adjudicate.py — Thakur 1993 能否满足 UT07？（严格裁决）
=====================================================================================
CALIBER_CARD
  C  Context      : **PLAN U 2.0 的 `ut07_intervention_audit.csv` 里，Thakur 1993 被标为
                    `Needs full-text check`** —— 这是 UT07 审计中【唯一还没定论的条目】。
                    **★ 本轮经 Sci-Hub 获取到全文（416 KB、10 页、17,947 字符）。**
                    **★★ 必须严格按 `docs/UT07_ACCEPTANCE.md` 的 7 条标准逐条核对。**
                    **★ 从全文提取到的事实**：
                    **· 体系：20% 皂化 PC 88A（1.0 M）in kerosene + 5% (v/v) isodecanol；**
                    **O/A = 1.0；介质 HCl；温度未在摘要中出现；**
                    **· 金属：La, Ce, Pr, Nd, Sm（5 个轻稀土）；**
                    **★★ · Table 1（实验实测）：只改变 **Nd 一个金属**的浓度（0.05/0.10/0.20/0.30 M），"
                      给出 D vs 校正初始酸度 Hi；**
                    **★★★ · Table 2（La/Ce/Pr/Sm）：原文明确写「**were computed (Table 2) theoretically "
                       "using the data of Table 1 and the following relationship reported by Thakur [3]**」"
                       ⇒ **不是实测，是从 Nd 的单金属数据【理论推算】的。**"
  A  Assumption   : ①**严格按 `UT07_ACCEPTANCE.md` 的 7 条验收**；
                    ②**判据**：任一必要条件不满足 ⇒ 不能用于 UT07；
                    ③**关键区分**：**「不同总金属浓度」（Table 1 的 Nd 0.05–0.30 M）"
                      与「不同金属的进料扰动」是【两件事】**。
  L  Limitation   : ①Table 1 的 Nd 浓度变化确实【是单金属的】—— 这点必须承认；
                    ②但【没有其他金属同时存在】⇒ 无法得到「对其他金属的导数」。
  I  Input        : scihub/Separation of neodymium from lighter rare earths using alkyl phosphonic
                    acid, PC 88A.pdf（本轮下载）
  B  Bounds       : 只读；输出 UT07 裁决
  R  Reproduce    : python scripts/pe_g212_thakur_ut07_adjudicate.py
"""
import io
import os

OUT = 'PLAN_U_2_0/week3'

# UT07_ACCEPTANCE.md 的 7 条
CRITERIA = [
    ('1', '混合金属体系，至少追踪 3 个镧系',
     '**⚠ 部分**：论文涉及 La/Ce/Pr/Nd/Sm 5 个，但 Table 1 的实测只有 Nd 一个'),
    ('2', '一个金属的初始进料浓度在多个水平变化',
     '**✅ 满足**：Nd 在 0.05 / 0.10 / 0.20 / 0.30 M 四个水平'),
    ('3', '其他金属进料固定或独立测得足以校正',
     '**❌ 不满足**：Table 1 的实验【只有 Nd】，其他金属【不在体系中】'),
    ('4', '萃取剂浓度、酸度、离子强度、相比、温度、规程固定或明示',
     '**✅ 满足**：1.0 M 20% 皂化 PC 88A + 5% isodecanol，O/A=1.0，HCl 介质，Hi 已校正'),
    ('5', '每个追踪金属在每个扰动水平下都测了 D',
     '**❌ 不满足**：La/Ce/Pr/Sm 的 D 是「computed theoretically」，**不是实测**'),
    ('6', '有足够多的独立扰动方向做目标秩检验',
     '**❌ 不满足**：只有 1 个方向（Nd），秩检验需要 ≥3'),
    ('7', '报告不确定度与重复',
     '**⚠ 未知**：正文未见 triplicate/±σ 的明确表述'),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ Thakur 1993 能否满足 UT07？—— 严格按 7 条验收逐条核对")
    print("=" * 100)
    print("""
  **★ UT07 的目标**：`J_ij = d ln(D_i) / d M_j,T`
  （行 = 金属 i 的响应，列 = 金属 j 的进料扰动）
""")

    print("\n" + "=" * 100)
    print("★ 逐条核对（`docs/UT07_ACCEPTANCE.md` 的 7 条）")
    print("=" * 100)
    n_ok = 0
    for (no, crit, verdict) in CRITERIA:
        print("\n  【%s】%s" % (no, crit))
        print("       ⇒ %s" % verdict)
        if verdict.startswith('**✅'):
            n_ok += 1
    print("\n  ⇒ **完全满足 %d / 7**" % n_ok)

    print("\n" + "=" * 100)
    print("★ 核心裁决：Table 2 是【理论推算】不是实测")
    print("=" * 100)
    print("""
  **★★ 原文逐字**：
  **「Similar data (D vs Hi) for La, Ce, Pr and Sm, were **computed (Table 2) theoretically**
  **using the data of Table 1 and the following relationship reported by Thakur [3]」**

  **⇒ 这是一个【决定性的排除理由】**：
  **Table 1 的实验只有 Nd 一个金属；La/Ce/Pr/Sm 的 D 值是从 Nd 的数据
  通过一个【已发表的经验关系】推算出来的。**

  **★★ 而 UT07 需要的是 `∂ln D_i / ∂M_j` —— 即「改变金属 j 的进料，看金属 i 的响应」。**
  **而这个推算关系是「用 Nd 的 D 去算其他金属的 D」，它【没有任何跨金属的耦合信息】。**
  **⇒ 用它算出的 J 会是一个【由经验关系决定的】矩阵，不是【由数据决定的】。**

  **★★★ ⇒ 与 `docs/UT07_ACCEPTANCE.md` 的禁止项对照**：
  | 禁止项 | Thakur 是否触犯 |
  |---|---|
  | 总 REE 进料一起缩放 | 否（只有 Nd 变）|
  | 变配体浓度 | 否 |
  | 变 A/O | 否 |
  | 变 pH/硝酸根 | **部分**（Hi 是变量之一）|
  | **单金属饱和** | **✅ 触犯 —— Table 1 就是单金属饱和测量** |
  | **模拟 Jacobian** | **✅ 触犯 —— Table 2 是理论推算** |
  | 无平衡接触数据的工艺流表 | 否 |

  **⇒ **两条禁止项被触犯** ⇒ **Thakur 1993 不能满足 UT07。**
""")

    print("\n" + "=" * 100)
    print("★ 但它仍然有【其他价值】（不能因为 UT07 不用就丢掉）")
    print("=" * 100)
    print("""
  **★ Thakur 1993 提供了什么可用的东西**：

  **① 【单金属 Nd 的 D vs Hi 在 4 个浓度下的实测数据】（Table 1，20 个点）**
     ⇒ 可用于检验 **M4（水相活度/酸竞争）** —— 而这正是 Week 2 约束图里
     **唯一【无任何强约束】的机制**（DEC-1291）！
     **★ 这是本轮一个意外的收获。**

  **② 【异常的「负初始酸度」概念】**
     原文：「**-0.1 M Hi means the solvent saponified is 10%**, provided the phase ratio is 1.0」
     ⇒ 这是皂化萃取剂体系特有的现象，**与 Gergoric 的非皂化 TODGA 体系不同**
     ⇒ **不能与 Gergoric 数据合并**（DEC-921）。

  **③ 【20% 皂化 + 5% isodecanol 的相改性剂组合】**
     ⇒ 与 PLAN U 1.0 的「稀释剂效应」讨论相关，但体系不同。

  **★★ ⇒ 结论**：
  **「Thakur 1993 **不能**用于 UT07（单金属饱和 + 模拟 Jacobian 双重触犯禁止项），
  但它的 Table 1 **可以**用于 M4（酸竞争）的约束 —— 这是 Week 2 里唯一缺失的强约束。」**
""")

    # ---------- 写裁决 ----------
    import csv
    fp = os.path.join(OUT, 'thakur_ut07_verdict.csv')
    with io.open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['criterion_no', 'criterion', 'verdict'])
        for (no, crit, verdict) in CRITERIA:
            w.writerow([no, crit, verdict.replace('**', '')])
    print("\n-> %s" % fp)

    md = os.path.join(OUT, 'THAKUR_UT07_VERDICT.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# Thakur 1993 的 UT07 裁决\n\n")
        W("**生成**：`scripts/pe_g212_thakur_ut07_adjudicate.py`\n")
        W("**来源**：Sci-Hub 获取，416 KB、10 页、17,947 字符\n")
        W("**背景**：这是 2.0 包 `ut07_intervention_audit.csv` 里唯一标 `Needs full-text check` 的条目\n\n---\n\n")
        W("## 一、逐条核对 7 条验收\n\n")
        W("| # | 验收标准 | 结论 |\n|---|---|---|\n")
        for (no, crit, verdict) in CRITERIA:
            W("| %s | %s | %s |\n" % (no, crit, verdict))
        W("\n**⇒ 完全满足 %d / 7。**\n\n" % n_ok)
        W("## 二、决定性排除理由\n\n")
        W("**原文逐字**：「Similar data (D vs Hi) for La, Ce, Pr and Sm, were **computed (Table 2) "
          "theoretically** using the data of Table 1 and the following relationship reported by Thakur [3]」\n\n")
        W("**⇒ Table 1 的实验只有 Nd 一个金属；La/Ce/Pr/Sm 的 D 是【从 Nd 推算】的。**\n\n")
        W("**⇒ UT07 需要 `∂ln D_i/∂M_j`（改变 j 的进料、看 i 的响应），"
          "而这个推算关系【没有任何跨金属耦合信息】。**\n\n")
        W("## 三、触犯的禁止项\n\n")
        W("| 禁止项 | 是否触犯 |\n|---|---|\n")
        W("| **单金属饱和** | **✅ 触犯（Table 1 就是单金属饱和测量）** |\n")
        W("| **模拟 Jacobian** | **✅ 触犯（Table 2 是理论推算）** |\n\n")
        W("**⇒ Thakur 1993 不能满足 UT07。**\n\n")
        W("## 四、但它仍有价值（意外收获）\n\n")
        W("**① Table 1 的单金属 Nd 的 D vs Hi（4 浓度 × 5 酸度 = 20 点）可用于检验 M4（酸竞争）** ——\n")
        W("   而这正是 Week 2 约束图里**唯一无强约束的机制**（DEC-1291）。\n\n")
        W("**② 「负初始酸度」概念**：「-0.1 M Hi means the solvent saponified is 10%」——\n")
        W("   皂化萃取剂特有，**与 Gergoric 非皂化体系不同，不能合并**。\n\n")
        W("**③ 20% 皂化 + 5% isodecanol 的相改性剂组合** —— 与稀释剂效应讨论相关。\n\n")
        W("**⇒ 结论：「不能用于 UT07，但 Table 1 可用于 M4」。**\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())