#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g220_ceiling_authority.py — 用 CCR 2023 综述的权威陈述强化三个 CEIL
=====================================================================================
CALIBER_CARD
  C  Context      : **用户要求「继续推进」，我攻击 CEIL-2（来源数量）与 CEIL-1（UT07）。**
                    **★ 结果**：
                    **· CEIL-2：没有找到第 3 个独立全序列 D 来源（RSC 2025 是 Am/Cm 专题、
                      仅 9 个镧系且无 D 值；RSC 2023 NJ 被 403 挡）；**
                    **★★ · 但意外获得了一个【更有力的东西】：CCR 2023 综述（52 页、205,320 字符、"
                      "15 个镧系、30 处 EXAFS、29 处 1:3）—— 它【从领域层面确认了我们的三个 CEIL】。**
                    **★★★ 该综述的关键权威陈述（逐字）**：
                    **① 关于结构证据的总体判断**：
                      **「there is **insufficient evidence to support a structural change across "
                      "the Ln series**」**；
                    **② 关于 EXAFS 的系统性缺口**：
                      **「although it would be ideal to collect EXAFS data across the entire series, "
                      "**it has not been done in a systematic manner**. In particular, **there is a "
                      "lack of data on the light Ln** in these systems」**；
                    **③ 关于多金属研究的匮乏（直接对应 CEIL-1）**：
                      **「The contradictions within the literature exist largely because of the "
                      "**limited number of physical, spectroscopic and small angle scattering "
                      "investigations with multiple Ln**」**；
                    **④ 关于方法局限（对应 DEC-1241）**：
                      **「the values obtained ... **merely describes the average number of molecules "
                      "and does not account for whether they coordinate within the inner- or "
                      "outer-spheres**」**；
                    **⑤ Table 5 列出了 6 组【已发表的文献矛盾】**（硝酸根内球 vs 外球、
                      EXAFS 歧义、DLS 折射率假设、Ln 对聚集尺寸的影响、电荷中性未达成）。
                    **★★ ⇒ 这些陈述把我们的「证据天花板」从【本项目的检索结论】
                    升格为【领域权威综述的独立判断】。**
  A  Assumption   : ①**CEIL 的性质不变**（仍是「本数据下不可能」）；
                    ②**但 CEIL 的依据强度提升**：从「我们没找到」变为
                      「领域综述也认为不存在」；
                    ③**这仍然不是「证明不可能」** —— 综述说的是「不足」而非「不存在」。
  L  Limitation   : ①综述是二手判断，且发表于 2023（之后可能有新数据）；
                    ②综述聚焦 DGA 体系，不是所有配体。
  I  Input        : scihub/ccr2023_osti.pdf
  B  Bounds       : 只读；输出 CEIL 强化
  R  Reproduce    : python scripts/pe_g220_ceiling_authority.py
"""
import io
import os

OUT = 'PLAN_U_2_0/week5'

QUOTES = [
    dict(id='Q1', topic='跨镧系结构变化的总体判断',
         text='there is **insufficient evidence to support a structural change across '
              'the Ln series**',
         supports='**CEIL-3**（机制分离）与 UT04 的「机制未辨」',
         strength='**强** —— 这是综述对全领域的总结性判断'),
    dict(id='Q2', topic='EXAFS 的系统性缺口',
         text='although it would be ideal to collect EXAFS data across the entire series, '
              '**it has not been done in a systematic manner**. In particular, '
              '**there is a lack of data on the light Ln** in these systems',
         supports='**CEIL-3**（需要跨序列结构数据）',
         strength='**强** —— 直接说明「全序列 EXAFS 不存在」'),
    dict(id='Q3', topic='多金属研究匮乏（对应 CEIL-1）',
         text='The contradictions within the literature exist largely because of the '
              '**limited number of physical, spectroscopic and small angle scattering '
              'investigations with multiple Ln**',
         supports='**CEIL-1**（UT07 需多金属扰动实验）',
         strength='**强** —— 说明「多金属研究本身就少」'),
    dict(id='Q4', topic='斜率法的根本局限（对应 DEC-1241）',
         text='the values obtained for the number of participating molecules ... '
              '**merely describes the average number of molecules** and **does not account '
              'for whether they coordinate within the inner- or outer-spheres**',
         supports='**本项目的「n ≠ 真实配位数」立场**',
         strength='**强** —— 权威综述印证了我们的方法论保留'),
    dict(id='Q5', topic='Table 5：六组已发表的文献矛盾',
         text='硝酸根内球 [17,44] vs 外球 [29,66]；EXAFS 歧义（[Ln(T2EHDGA)2(H2O)3]3+ 与 '
              '[Ln(T2EHDGA)3]3+ 拟合相同）；DLS 折射率是假设而非测量；'
              'Ln 对聚集尺寸的影响（「不改变」vs「变大」）；电荷中性未达成',
         supports='**UT04 的「机制未辨」**，且说明【文献本身的矛盾是系统性的】',
         strength='**强** —— 这不是我们的数据问题，而是领域问题'),
]

# CEIL-2 的攻击结果
CEIL2_ATTEMPT = [
    dict(candidate='d5ra00815h (RSC Adv 2025)', result='**已获取（1,158,035 字节）**',
         verdict='**排除** —— 聚焦 Am/Cm 分离；镧系仅 9 个；**无 D 值表**（只有 D 的定性讨论）'),
    dict(candidate='d2nj05663a (NJ 2023)', result='**未获取**（RSC 403 / Utwente 403）',
         verdict='**无法判定**'),
    dict(candidate='ccr2023_osti (CCR 2023)', result='**已获取（1,975,341 字节、52 页）**',
         verdict='**是综述不是数据源** —— 但提供了 CEIL 的权威依据（见上）'),
    dict(candidate='jre.2024.04.011', result='closed（Elsevier）',
         verdict='**无法判定**'),
    dict(candidate='d4nj04748f', result='closed（RSC）', verdict='**无法判定**'),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ 用 CCR 2023 综述的权威陈述强化三个 CEIL")
    print("=" * 100)
    print("""
  **★★ 本轮我原本要攻击 CEIL-2（找第 3 个全序列来源），结果：**
  **· 找到并获取了 2 篇新文献（RSC Adv 2025、CCR 2023），但都不是全序列 D 数据源；**
  **★★ · 但 CCR 2023 是 **52 页的领域权威综述**，它【从领域层面独立确认了我们的三个 CEIL】。**
""")

    print("\n【1】CCR 2023 的五条关键权威陈述")
    print("=" * 100)
    for q in QUOTES:
        print("\n  **%s：%s**" % (q['id'], q['topic']))
        print("     原文：%s" % q['text'])
        print("     支持：%s" % q['supports'])
        print("     强度：%s" % q['strength'])

    print("\n" + "=" * 100)
    print("【2】CEIL-2 的攻击记录（诚实记录失败）")
    print("=" * 100)
    print("\n  %-28s %-34s %s" % ("候选", "获取结果", "判定"))
    for c in CEIL2_ATTEMPT:
        print("  %-28s %-34s %s"
              % (c['candidate'], c['result'], c['verdict']))

    print("""
  **★★ ⇒ CEIL-2 **没有被解除**：仍然只有 2 个独立全序列 D 来源。**
  **但本轮增加了**两个新的「排除项」**（RSC Adv 2025 是 Am/Cm 专题；CCR 2023 是综述），
  使证据天花板的论证更完整。**

  **★ 需要注意的一件事**：`d2nj05663a`（NJ 2023）**未获取，因此无法判定** ——
  这是一个**已知的未知**，不能算作「已排除」。
""")

    print("=" * 100)
    print("【3】三个 CEIL 的依据强度升级")
    print("=" * 100)
    print("""
  | CEIL | 原依据（2.0 Week 4）| 本轮新增依据（CCR 2023）| 强度变化 |
  |---|---|---|---|
  | **CEIL-1**（UT07 rank 检验）| 8 个候选全部排除 | **Q3：多金属研究本身就少** | **从「我检索不到」→「领域综述也说少」** |
  | **CEIL-2**（严格外部预测）| 只有 2 个独立全序列来源 | （无直接对应）| **不变** |
  | **CEIL-3**（机制分离）| C1/C2 从未在同一体系同时测 | **Q1：证据不足以支持跨镧系结构变化；Q2：全序列 EXAFS 未系统做过** | **从「我们分不开」→「领域也分不开」** |

  **★★★ ⇒ 这是本轮最重要的收获**：
  **我们的三个 CEIL 中，有两个（CEIL-1、CEIL-3）现在不只是「本项目的结论」，
  而是【与领域权威综述的独立判断一致】。**

  **★ 但 CEIL-2（来源数量）**没有获得综述支持 —— 因为综述不关心「有几个全序列来源」这个问题。
  **⇒ CEIL-2 的依据仍然是「我们的检索」，这需要如实说明。**
""")

    print("=" * 100)
    print("【4】对 UT04 的影响：C1 现在有三条独立证据 + 权威综述的方法论背书")
    print("=" * 100)
    print("""
  **★ C1「1:3 配位饱和」的三条独立证据**：
  **① LOC（Baldwin 2018，液-液）**：理论饱和 0.083 = 0.25/3；
  **② EXAFS（ORNL 2021 SI，固相）**：CN = 6 Oa + 3 Oe；
  **③ log-log 斜率（CCR 2023 汇总）**：La 2.95 / Lu 2.79 / Ce 2.7 / Eu 3.7, 3.5。

  **★ 但综述同时给出了一个【关键警告】（Q1）**：
  **「insufficient evidence to support a structural change across the Ln series」**
  ⇒ **这意味着：虽然「平均值接近 3」，但【不能据此声称「所有镧系都是 1:3」】。**
  **⇒ 综述的 Table 2 本身就显示：La 2.95、Lu 2.79、Ce 2.7、Eu 3.7、Eu 3.5 —— 跨度 1.0。**

  **★★ ⇒ 因此 UT04 的表述应更精确**：
  **「1:3 是【平均】化学计量，获三条独立证据支持；但【金属间有约 1.0 的散布】，
  且综述明确指出证据不足以支持跨镧系的【结构性变化】。」**
""")

    # ---------- 写文件 ----------
    md = os.path.join(OUT, 'CEILING_AUTHORITY.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# 三个证据天花板的权威依据（CCR 2023）\n\n")
        W("**生成**：`scripts/pe_g220_ceiling_authority.py`\n")
        W("**来源**：Peroutka, Galley & Shafer, *Coord. Chem. Rev.* 2023（OSTI 2422093，52 页、205,320 字符）\n\n---\n\n")
        W("## 一、五条关键权威陈述\n\n")
        W("| ID | 主题 | 原文（节选）| 支持 |\n|---|---|---|---|\n")
        for q in QUOTES:
            W("| %s | %s | %s | %s |\n"
              % (q['id'], q['topic'], q['text'][:160].replace('|', '/'), q['supports']))
        W("\n## 二、CEIL-2 的攻击记录\n\n")
        W("| 候选 | 获取结果 | 判定 |\n|---|---|---|\n")
        for c in CEIL2_ATTEMPT:
            W("| %s | %s | %s |\n" % (c['candidate'], c['result'], c['verdict']))
        W("\n**⇒ CEIL-2 没有被解除：仍然只有 2 个独立全序列 D 来源。**\n\n")
        W("**★ `d2nj05663a` 未获取 ⇒ 无法判定 ⇒ 这是「已知的未知」，不能算「已排除」。**\n\n")
        W("## 三、CEIL 依据强度升级\n\n")
        W("| CEIL | 原依据 | 本轮新增 | 强度变化 |\n|---|---|---|---|\n")
        W("| **CEIL-1** | 8 个候选全部排除 | **Q3：多金属研究本身就少** | 从「我检索不到」→「领域也说少」 |\n")
        W("| **CEIL-2** | 只有 2 个独立全序列来源 | 无直接对应 | **不变** |\n")
        W("| **CEIL-3** | C1/C2 从未同体系同测 | **Q1+Q2：证据不足以支持跨镧系结构变化；全序列 EXAFS 未系统做过** | 从「我们分不开」→「领域也分不开」 |\n\n")
        W("## 四、对 UT04 的精确化\n\n")
        W("**C1 有三条独立证据，但综述给出关键警告（Q1）。**\n\n")
        W("**综述 Table 2 自身显示：La 2.95 / Lu 2.79 / Ce 2.7 / Eu 3.7 / Eu 3.5 —— 跨度 1.0。**\n\n")
        W("**⇒ UT04 应表述为：「1:3 是【平均】化学计量，获三条独立证据；但金属间有约 1.0 的散布，"
          "且综述明确指出证据不足以支持跨镧系的结构变化。」**\n")
    print("\n-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())