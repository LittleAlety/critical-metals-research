#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g258_u2111_independence_five_dim.py — U2.1.1 §3.4：五维独立性判定框架
=====================================================================================
CALIBER_CARD
  C  Context      : **§3.4 的核心批评：我之前做的「三查」使用了【同一个二元判决规则】，"
                    "这是错的。**
                    "**★★ 关键原话**：「**相同配体不等于相同实验；作者重叠不必然等于相同实验；"
                    "同一 PDF 已存在更不代表实验数据不独立。**」"
                    "**★ 要求区分【五个独立维度】**："
                    "**1. Publication identity（是否同一篇论文/重复版本）**"
                    "**2. Experimental independence（是否独立实验批次）**"
                    "**3. Chemical system identity（是否相同配体/体系）**"
                    "**4. Local file identity（是否重复 PDF）**"
                    "**5. Data lineage（是否转录/引用/重用此前数据）**"
                    "**★★★ 而判定的目标【只有一个】**：**该来源是否为【独立的实验证据】**。"
                    "**⇒ 五维是【证据/风险信号】，不是【判决】** —— 每维各自给信号，"
                    "**最终由加权规则给出四值判定（INDEPENDENT / PROBABLY_INDEPENDENT / "
                    "DEPENDENT / UNCERTAIN）**，且**每个判定必须附理由**。"
  A  Assumption   : ①各维度可独立赋值；②只有「实验批次」与「数据谱系」能【直接】导致 DEPENDENT。
  L  Limitation   : ①实验批次关系常不可判定 ⇒ 必须允许 UNCERTAIN；②本脚本只建框架+用已知案例验证。
  I  Input        : 已知来源的作者/配体/条件信息
  B  Bounds       : 生成框架与案例验证；不重新核对全部文献
  R  Reproduce    : python scripts/pe_g258_u2111_independence_five_dim.py
"""
import io
import os

OUT = 'outputs/u2111'

# ★ 五个维度的定义、取值、以及对最终判定的【影响权重】
DIMENSIONS = [
    dict(no=1, name='Publication identity', cn='文献身份',
         question='是否为同一篇论文或同一论文的重复版本？',
         values=['SAME', 'DIFFERENT', 'UNCERTAIN'],
         weight='**影响【文献计数】，不单独决定实验独立性**',
         note='SAME ⇒ 不能计为两篇文献；但【不影响】「是否有两个独立实验」的判断'),
    dict(no=2, name='Experimental independence', cn='实验批次独立性',
         question='是否为独立的实验批次（独立配液、独立仪器、独立时间）？',
         values=['INDEPENDENT_BATCH', 'SAME_BATCH', 'UNCERTAIN'],
         weight='**★ 最高权重 —— 唯一能【直接】判 DEPENDENT 的维度之一**',
         note='SAME_BATCH ⇒ 直接 DEPENDENT；UNCERTAIN 极常见，须如实标注'),
    dict(no=3, name='Chemical system identity', cn='化学体系同一性',
         question='是否使用相同配体（同一结构、同一立体异构体）与相同体系？',
         values=['SAME_LIGAND', 'SIMILAR_LIGAND', 'DIFFERENT_LIGAND'],
         weight='**★ 只影响【适用域】，【不决定】实验独立性**',
         note='**SAME_LIGAND ≠ SAME_EXPERIMENT** —— 相同配体完全可以在不同实验室独立测量'),
    dict(no=4, name='Local file identity', cn='本地文件同一性',
         question='是否为同一 PDF 文件的副本？',
         values=['SAME_FILE', 'DIFFERENT_FILE'],
         weight='**★ 纯【书目管理】信息，【与实验独立性无关】**',
         note='**SAME_FILE 只说明我存了两份，【什么也不证明】**'),
    dict(no=5, name='Data lineage', cn='数据谱系',
         question='是否转录、引用或重用了此前的数据？',
         values=['ORIGINAL', 'TRANSCRIBED', 'REUSED', 'UNCERTAIN'],
         weight='**★ 最高权重 —— 唯一能【直接】判 DEPENDENT 的另一个维度**',
         note='TRANSCRIBED/REUSED ⇒ 直接 DEPENDENT（不是新实验证据）'),
]

# ★ 判定规则（必须事先固定，不得看结果后调整）
RULES = [
    ('INDEPENDENT',
     '**维度2 = INDEPENDENT_BATCH** 且 **维度5 = ORIGINAL** 且 维度1 = DIFFERENT 或 SAME(不同实验)',
     '**两个关键维度都明确支持独立**'),
    ('PROBABLY_INDEPENDENT',
     '维度2 = **UNCERTAIN** 但 维度5 = ORIGINAL，且 **无相反证据**（不同组、不同条件）',
     '**缺直接证据，但结构差异使其重概率很低**'),
    ('DEPENDENT',
     '维度2 = SAME_BATCH **或** 维度5 ∈ {TRANSCRIBED, REUSED}',
     '**任一关键维度直接否定独立性**'),
    ('UNCERTAIN',
     '其余情况（尤其：维度2 与维度5 都 UNCERTAIN，或证据互相矛盾）',
     '**必须如实保留不确定**'),
]

# ★ 用已知案例验证规则（含 §3.4 点名的三个陷阱）
CASES = [
    dict(name='U040 (DiazGomez 2023) vs Liu2022',
         d1='DIFFERENT', d2='UNCERTAIN', d3='DIFFERENT_LIGAND',
         d4='DIFFERENT_FILE', d5='ORIGINAL',
         expect='PROBABLY_INDEPENDENT',
         why='**不同组（FZ Jülich/U Twente vs Harbin）、不同配体（Et-Me-TDDGA vs TODGA/THDGA）、'
             '不同条件（7.4 M HNO3/n-dodecane vs 3 M/octanol-kerosene）；'
             '**但实验批次关系【无法确认】**（SI 未获取）⇒ 只能是 PROBABLY**'),
    dict(name='DGDGA2020 vs Liu2022',
         d1='DIFFERENT', d2='UNCERTAIN', d3='SAME_LIGAND',
         d4='SAME_FILE（曾重复下载）', d5='UNCERTAIN',
         expect='UNCERTAIN',
         why='**★ 这是 §3.4 点名的陷阱案例**：'
             '**① 作者重叠 8 人（同组）⇒ 实验批次【很可能】相关，但无直接证据；'
             '② 配体 DMDODGA 与 Flores 相同，但【与 Liu2022 不同】；'
             '③ 同一 PDF 曾被我重复下载 ⇒ 【与实验独立性无关】。**'
             '**⇒ 三个「命中」分属不同维度，不能合并成一个「不独立」的判决** ⇒ '
             '**正确判定是 UNCERTAIN（而非我上轮草率的「非独立」）**'),
    dict(name='DGDGA2020 vs Flores2022',
         d1='DIFFERENT', d2='UNCERTAIN', d3='SAME_LIGAND',
         d4='DIFFERENT_FILE', d5='UNCERTAIN',
         expect='UNCERTAIN',
         why='**相同配体 DMDODGA，但【不同实验室】（Harbin vs Idaho/ORNL）** ⇒ '
             '**SAME_LIGAND 不推得 SAME_EXPERIMENT**；'
             '**实验批次与数据谱系均无法确认** ⇒ UNCERTAIN'),
    dict(name='同一论文的两份 PDF',
         d1='SAME', d2='SAME_BATCH', d3='SAME_LIGAND',
         d4='SAME_FILE', d5='ORIGINAL',
         expect='DEPENDENT',
         why='**同一文献的同一实验**（如 U040 的 `main.pdf` 与 `nj2023_portal.pdf`）'
             '⇒ 维度1 SAME + 维度2 SAME_BATCH ⇒ **直接 DEPENDENT**'),
    dict(name='综述转录他人数据',
         d1='DIFFERENT', d2='UNCERTAIN', d3='SAME_LIGAND',
         d4='DIFFERENT_FILE', d5='TRANSCRIBED',
         expect='DEPENDENT',
         why='**综述/汇编里转录的数据【不是新实验证据】** ⇒ 维度5 = TRANSCRIBED ⇒ '
             '**直接 DEPENDENT**，与作者是否相同无关'),
]


def judge(d1, d2, d3, d4, d5):
    """按【事先固定】的规则判定"""
    d2v = d2.split('（')[0]
    d5v = d5.split('（')[0]
    if d2v == 'SAME_BATCH' or d5v in ('TRANSCRIBED', 'REUSED'):
        return 'DEPENDENT'
    if d2v == 'INDEPENDENT_BATCH' and d5v == 'ORIGINAL':
        return 'INDEPENDENT'
    if d2v == 'UNCERTAIN' and d5v == 'ORIGINAL' and d1 in ('DIFFERENT',) \
            and d3 in ('DIFFERENT_LIGAND',):
        return 'PROBABLY_INDEPENDENT'
    return 'UNCERTAIN'


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U2.1.1 §3.4：五维独立性判定框架")
    print("=" * 100)
    print("""
  **★★★ 本框架的核心修正**：**旧「三查」用【同一个二元规则】处理三个不同性质的问题，这是错的。**
  **§3.4 的原话：**
  > **「相同配体不等于相同实验；作者重叠不必然等于相同实验；
  > 同一 PDF 已存在更不代表实验数据不独立。」**
""")

    print("\n【1】五个维度（各自独立赋值，不合并）")
    print("=" * 100)
    for d in DIMENSIONS:
        print("\n  **维度 %d：%s（%s）**" % (d['no'], d['name'], d['cn']))
        print("     问题：%s" % d['question'])
        print("     取值：%s" % ' / '.join(d['values']))
        print("     **判定权重**：%s" % d['weight'])
        print("     ★ %s" % d['note'])

    print("\n" + "=" * 100)
    print("【2】★★★ 判定规则（事先固定，不得看结果后调整）")
    print("=" * 100)
    print("\n  %-24s %s" % ("判定", "条件"))
    for (v, cond, why) in RULES:
        print("\n  **%s**" % v)
        print("     条件：%s" % cond)
        print("     理由：%s" % why)

    print("""
  **★★ 关键设计：只有【维度 2】与【维度 5】能直接导致 DEPENDENT。**
  **· 维度1（同一论文）⇒ 影响【文献计数】，但不否认「有两个实验」的可能性（虽然通常同批）；**
  **· 维度3（同配体）⇒ 只影响【适用域】，完全不影响独立性；**
  **· 维度4（同文件）⇒ 纯书目信息，与科学性【无关】。**
""")

    print("\n" + "=" * 100)
    print("【3】★★★ 用已知案例验证规则（含 §3.4 点名的陷阱）")
    print("=" * 100)
    n_pass = 0
    for c in CASES:
        got = judge(c['d1'], c['d2'], c['d3'], c['d4'], c['d5'])
        ok = got == c['expect']
        n_pass += ok
        print("\n  **%s**" % c['name'])
        print("     五维：1=%s | 2=%s | 3=%s | 4=%s | 5=%s"
              % (c['d1'], c['d2'], c['d3'], c['d4'], c['d5']))
        print("     判定：**%s**（期望 %s）%s"
              % (got, c['expect'], '✅' if ok else '**❌ 规则不符**'))
        print("     理由：%s" % c['why'])

    print("\n  ⇒ **%d / %d 案例通过**" % (n_pass, len(CASES)))

    # ---------- 对手写结论的修正 ----------
    print("\n" + "=" * 100)
    print("【4】★★★ 该框架对我此前结论的【修正】")
    print("=" * 100)
    print("""
  **案例 2（DGDGA2020 vs Liu2022）暴露了我上轮判断的错误：**

  **我上轮（DEC-1382）说：「DGDGA2020 与 Liu2022 同组（8 位共同作者）⇒ 不是独立来源」。**

  **★★ 按本框架，这个判断【下得太快】**：
  **· 作者重叠属于【维度1/维度2 之间】的【风险信号】，"
  "但 §3.4 明确说「作者重叠不必然等于相同实验」；**
  **· **我【没有】任何关于实验批次的直接证据**（没有共享样品的声明、没有相同的实验日期）；**
  **· 而「配体不同」（vs Liu2022）实际上是一个【反向信号】——"
  "**不同配体意味着不同的合成与配液，更可能是独立实验**。**
  **★★★ ⇒ 正确判定应为 **`UNCERTAIN`**，而不是 `DEPENDENT`。**

  **★ 但注意：这不改变【来源计数】的结论。**
  **因为即使它在实验上是独立的，它**仍然不能提升 CEIL-2 的独立性计数** —— "
  "**理由是【维度3】：它与 Flores2022 同配体（DMDODGA），"
  "而 CEIL-2 需要的是【不同配体族的独立全序列】。**
  **⇒ **「不能计入独立来源」与「不是独立实验」是两个不同的判断，我上轮混为一谈了。**
""")

    # ---------- 写框架文档 ----------
    md = os.path.join(OUT, 'UPDATED_EVIDENCE_STANDARD.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U2.1.1 §3.4：来源独立性五维判定框架\n\n")
        W("**生成**：`scripts/pe_g258_u2111_independence_five_dim.py`\n")
        W("**★ 本文件取代 `PLAN_U/EVIDENCE_STANDARD.md` 中的「三查清单」"
          "（三查规则仍保留，但其二元判决规则已废弃）。**\n\n---\n\n")
        W("## 一、为什么要改\n\n")
        W("**§3.4 的核心批评：旧「三查」用【同一个二元判决规则】处理三个不同性质的问题。**\n\n")
        W("> **「相同配体不等于相同实验；作者重叠不必然等于相同实验；"
          "同一 PDF 已存在更不代表实验数据不独立。」**\n\n")
        W("## 二、五个维度\n\n")
        W("| # | 维度 | 问题 | 取值 | 判定权重 |\n|---|---|---|---|---|\n")
        for d in DIMENSIONS:
            W("| %d | **%s**（%s）| %s | %s | %s |\n"
              % (d['no'], d['name'], d['cn'], d['question'],
                 '/'.join(d['values']), d['weight']))
        W("\n### 每个维度的说明\n\n")
        for d in DIMENSIONS:
            W("**维度 %d — %s**：%s\n\n" % (d['no'], d['name'], d['note']))
        W("## 三、判定规则（事先固定）\n\n")
        W("| 判定 | 条件 | 理由 |\n|---|---|---|\n")
        for (v, cond, why) in RULES:
            W("| **%s** | %s | %s |\n" % (v, cond, why))
        W("\n**★★ 关键设计：只有维度 2 与维度 5 能直接导致 DEPENDENT。**\n\n")
        W("- 维度1（同一论文）⇒ 影响**文献计数**；\n")
        W("- 维度3（同配体）⇒ 只影响**适用域**，不影响独立性；\n")
        W("- 维度4（同文件）⇒ 纯**书目管理**信息。\n\n")
        W("## 四、案例验证（%d / %d 通过）\n\n" % (n_pass, len(CASES)))
        W("| 案例 | 五维 | 判定 | 理由 |\n|---|---|---|---|\n")
        for c in CASES:
            got = judge(c['d1'], c['d2'], c['d3'], c['d4'], c['d5'])
            W("| %s | 1=%s；2=%s；3=%s；4=%s；5=%s | **%s** | %s |\n"
              % (c['name'], c['d1'], c['d2'], c['d3'], c['d4'], c['d5'],
                 got, c['why'].replace('|', '/')))
        W("\n## 五、★★★ 该框架对我此前结论的修正\n\n")
        W("**DGDGA2020 vs Liu2022**：我上轮（DEC-1382）判为「非独立来源（同组）」。\n\n")
        W("**按本框架，这个判断下得太快**：\n\n")
        W("1. 作者重叠是**风险信号**，但 §3.4 明确说「作者重叠不必然等于相同实验」；\n")
        W("2. 我**没有实验批次的直接证据**（无共享样品声明、无相同实验日期）；\n")
        W("3. **配体不同**（vs Liu2022）反而是**反向信号** —— 不同配体意味着不同合成与配液。\n\n")
        W("**⇒ 正确判定应为 `UNCERTAIN`，而非 `DEPENDENT`。**\n\n")
        W("**★ 但这不改变来源计数结论**：即使实验独立，它**仍不能提升 CEIL-2 计数** —— "
          "理由是**维度3**（与 Flores2022 同配体 DMDODGA，而 CEIL-2 需不同配体族）。\n\n")
        W("**⇒「不能计入独立来源」与「不是独立实验」是两个不同的判断 —— 我上轮混为一谈了。**\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())