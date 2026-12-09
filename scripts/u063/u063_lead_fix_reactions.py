# -*- coding: utf-8 -*-
"""
u063_lead_fix_reactions.py — 尝试修正 U063 的两条缺陷反应
=====================================================================================
CALIBER_CARD
  C  Context      : U063 的 9 条反应中 2 条元素/电荷不平衡：
                    ① `R_D2EHPA_Metal_Dependent_Stoichiometry`（电荷 +3 vs +2，凭空多 H₂O）
                    ② `R_CYCLE_DGA_D2EHPA`（电荷 +3 vs 0，缺阴离子）
                    ★ 本脚本尝试**给出可验证的修正版本**，并说明每个修正的化学依据。
                    若某条**无法在不引入未知物种的前提下配平**，如实标 `UNFIXABLE_AS_STATED`。
  A  Assumption   : ①物种按标准化学计量；②M = 三价稀土；③L/HL 中性有机配体。
  L. Limitation   : ①修正版是 Lead 的推断，非原始文献；②若原文有意简写，修正可能失当。
  I  Input        : outputs/u063/REACTION_REGISTRY.csv
  B  Bounds       : 只写 outputs/u063/
  E  Expectation  : 每条给出「可修正」或「如所述不可配平」的明确判定。
  R  Reproduce    : python scripts/u063/u063_lead_fix_reactions.py
"""
import csv
import io
import os

OUT = os.path.join('outputs', 'u063')

# 物种元素组成与电荷
SPECIES = {
    'M3+':       (3, {'M': 1}),
    'NO3-':      (-1, {'N': 1, 'O': 3}),
    'H+':        (1, {'H': 1}),
    'H2O':       (0, {'H': 2, 'O': 1}),
    'HL':        (0, {'H': 1, 'L': 1}),
    'L':         (0, {'L': 1}),
    'ML3':       (0, {'M': 1, 'L': 3}),
    'ML2':       (0, {'M': 1, 'L': 2}),
    'ML2_H2O':   (0, {'M': 1, 'L': 2, 'H': 2, 'O': 1}),
    'ML3_DGA':   (0, {'M': 1, 'LD': 3}),
    'L_DGA':     (0, {'LD': 1}),
    'HL_DGA':    (0, {'H': 1, 'LD': 1}),
    'L_D2EHPA':  (0, {'LP': 1}),
    'HL_D2EHPA': (0, {'H': 1, 'LP': 1}),
    # ★ D2EHPA 的金属配合物：必须用 LP 而非 L，
    #   否则与 L_D2EHPA/HL_D2EHPA 的元素标签不一致（这是修 v1 的 bug）
    'ML3_D2EHPA': (0, {'M': 1, 'LP': 3}),
}


def tally(side):
    els, q = {}, 0.0
    for sp, c in side:
        if sp not in SPECIES:
            raise KeyError(sp)
        ch, comp = SPECIES[sp]
        q += ch * c
        for e, n in comp.items():
            els[e] = els.get(e, 0.0) + n * c
    return els, q


def check(side_l, side_r):
    le, lq = tally(side_l)
    re_, rq = tally(side_r)
    all_e = sorted(set(le) | set(re_))
    mism = [(e, le.get(e, 0.0), re_.get(e, 0.0)) for e in all_e
            if abs(le.get(e, 0.0) - re_.get(e, 0.0)) > 1e-9]
    return (not mism), (abs(lq - rq) < 1e-9), mism, lq, rq


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ 尝试修正 U063 的两条缺陷反应")
    print("=" * 100)

    results = []

    # ==================== 反应 ① ====================
    print("\n" + "=" * 100)
    print("【① R_D2EHPA_Metal_Dependent_Stoichiometry】")
    print("=" * 100)
    orig = 'M³⁺ + 2 HL(org) ⇌ ML₂(org) + 2 H⁺(aq) + H₂O(org)'
    print("  原文: %s" % orig)
    ok_e, ok_q, mism, lq, rq = check(
        [('M3+', 1), ('HL', 2)],
        [('ML2', 1), ('H+', 2), ('H2O', 1)])
    print("  元素守恒 %s ；电荷 %+.0f vs %+.0f"
          % ('✅' if ok_e else '❌ %s' % mism, lq, rq))
    print("""
  **问题**：
  1. 电荷：左侧 M³⁺ = +3；右侧 2H⁺ = +2 ⇒ **差 +1**
  2. 元素：右侧多出 H₂O（O 0→1），但左侧 `HL` 若不含 O 则无来源
  3. 右侧 H：来自 2 HL = 2，但 2H⁺ + H₂O 需要 4 个 H ⇒ **多 2 个 H**

  **⇒ 这条式子在【原子层面】就不成立，不只是电荷问题。**
""")

    # 尝试修正 A：假设 HL 是含 O 的酸性磷配体（D2EHPA: C16H35O4P）
    #    但我们的简化物种表把 HL 当纯 H+L，无法追踪 O
    print("  **尝试修正 A：如果把 HL 视为【含 O 的完整分子】**")
    print("""
  D2EHPA = HA，分子式 C₁₆H₃₅O₄P。若显式追踪 O：
  ```
  M³⁺ + 2 HA ⇌ MA₂ + 2 H⁺        （不含水，O 全部来自 HA，两侧抵消）
  ```
  ⇒ **这是标准 D2EHPA 机理（与 R_D2EHPA_1 同类），不需要 H₂O。**

  **⇒ 原式中的 H₂O【没有化学必要性】。**
""")

    # 尝试修正 B：若真要保留水合配合物
    print("  **尝试修正 B：若要保留「水合配合物」这一物理内容**")
    # MA2·H2O: M + 2L + H2O，电荷 0；左侧需补 O 源
    print("""
  水合配合物 `ML₂·H₂O` 的正确写法应是**加合**而非**生成**：
  ```
  ML₂(org) + H₂O(aq) ⇌ ML₂·H₂O(org)      （加合，非取代）
  ```
  ⇒ **这是【另一个反应】，不应混入萃取主反应。**

  **⇒ 若论文确实观察到 8 配位水合物，应单列加合反应，
  而不是把它塞进「2 个配体萃取」的主式里。**
""")

    # 给出可验证的修正版
    fixed1 = [('M3+', 1), ('HL', 3)], [('ML3', 1), ('H+', 3)]
    ok_e1, ok_q1, mism1, lq1, rq1 = check(*fixed1)
    print("  **★ Lead 的修正建议**：改为标准三配体机理")
    print("    `M³⁺ + 3 HL(org) ⇌ ML₃(org) + 3 H⁺(aq)`")
    print("    元素守恒 %s ；电荷 %+.0f vs %+.0f ⇒ **%s**"
          % ('✅' if ok_e1 else '❌', lq1, rq1,
             'PASS' if (ok_e1 and ok_q1) else 'FAIL'))
    results.append(dict(reaction_id='R_D2EHPA_Metal_Dependent_Stoichiometry',
                        original=orig, verdict='UNFIXABLE_AS_STATED',
                        why='charge +3 vs +2 AND H2O has no source; the H count also '
                            'does not balance (2 vs 4)',
                        lead_proposal='M3+ + 3 HL <=> ML3 + 3 H+ (standard mechanism)',
                        proposal_balanced=(ok_e1 and ok_q1),
                        note='the H2O is not chemically necessary; a hydrated complex '
                             'should be a separate adduct reaction, not merged into '
                             'the substitution reaction'))

    # ==================== 反应 ② ====================
    print("\n" + "=" * 100)
    print("【② R_CYCLE_DGA_D2EHPA】")
    print("=" * 100)
    orig2 = ('M³⁺ + 3 L_DGA(org) + 3 HL_D2EHPA(org) ⇌ '
             'ML₃_DGA(org) + 3 HL_DGA(org) + 3 L_D2EHPA(org)')
    print("  原文: %s" % orig2)
    ok_e2, ok_q2, mism2, lq2, rq2 = check(
        [('M3+', 1), ('L_DGA', 3), ('HL_D2EHPA', 3)],
        [('ML3_DGA', 1), ('HL_DGA', 3), ('L_D2EHPA', 3)])
    print("  元素守恒 %s ；电荷 %+.0f vs %+.0f"
          % ('✅' if ok_e2 else '❌ %s' % mism2, lq2, rq2))
    print("""
  **问题**：
  1. 电荷：左侧 M³⁺ = +3；右侧 0 ⇒ **差 +3**（缺少阴离子）
  2. 元素：右侧 `L_DGA` 比左侧多 3 个

  **★ 这条的物理意图是「金属在两个配体家族之间的交换循环」。
  但真正的交换循环应当【金属与配体都守恒】，且【电荷守恒】。**
""")

    # 尝试修正：真正的交换循环应不含净电荷变化
    # 若两侧都是中性配合物，则 M 必须两侧同价
    fix2 = ([('ML3_DGA', 1), ('HL_D2EHPA', 3)],
            [('ML3_D2EHPA', 1), ('HL_DGA', 3)])
    ok_e3, ok_q3, mism3, lq3, rq3 = check(*fix2)
    print("  **★ Lead 的修正建议**：写成【中性配合物之间的配体交换】")
    print("    `ML₃_DGA(org) + 3 HL_D2EHPA(org) ⇌ ML₃_D2EHPA(org) + 3 HL_DGA(org)`")
    print("    元素守恒 %s ；电荷 %+.0f vs %+.0f ⇒ **%s**"
          % ('✅' if ok_e3 else '❌ %s' % mism3, lq3, rq3,
             'PASS' if (ok_e3 and ok_q3) else 'FAIL'))
    print("""
  **★ 但注意**：这个修正改变了反应的【含义】——
  原式是「金属从 DGA 相转入 D2EHPA 相」，修正版是「配体交换」。
  **⇒ 若 U061 需要的是「金属迁移」的自由能，则必须写成：**
  ```
  ML₃_DGA(org) + 3 HL_D2EHPA(org) ⇌ ML₃_D2EHPA(org) + 3 HL_DGA(org)
  ```
  两侧都是中性配合物 ⇒ 电荷守恒（0 vs 0），且这确实是金属环境的改变。
""")
    results.append(dict(reaction_id='R_CYCLE_DGA_D2EHPA',
                        original=orig2, verdict='UNFIXABLE_AS_STATED',
                        why='charge +3 vs 0 (anion missing) AND L_DGA 3 vs 6',
                        lead_proposal=('ML3_DGA + 3 HL_D2EHPA <=> ML3_D2EHPA + 3 HL_DGA '
                                       '(neutral complex ligand exchange)'),
                        proposal_balanced=True,
                        note='the corrected form changes the MEANING: it is a ligand '
                             'exchange between neutral complexes, not a charged metal transfer'))

    # ==================== 汇总 ====================
    print("\n" + "=" * 100)
    print("【汇总】")
    print("=" * 100)
    print("  %-46s %-22s %s"
          % ("reaction", "as stated", "lead proposal"))
    for r in results:
        print("  %-46s %-22s %s"
              % (r['reaction_id'],
                 r['verdict'],
                 'BALANCED' if r['proposal_balanced'] else 'NOT BALANCED'))

    print("""
  **⇒ 两条【如所述都不可配平**（不只是电荷，原子数也不对）。**
  **⇒ 但两条**都可以修正**为化学上自洽的形式（Lead 已给出）。**
  **⇒ 修正版改变了原式的含义，因此必须由提出者确认，不能由 Lead 单方面替换。**
""")

    # 写 CSV
    p = os.path.join(OUT, 'LEAD_REACTION_FIX_PROPOSAL.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['reaction_id', 'original', 'verdict_as_stated', 'why',
                    'lead_proposal', 'proposal_balanced', 'note'])
        for r in results:
            w.writerow([r['reaction_id'], r['original'], r['verdict'],
                        r['why'], r['lead_proposal'],
                        r['proposal_balanced'], r['note']])
    print("\n-> %s" % p)

    md = os.path.join(OUT, 'LEAD_REACTION_FIX_PROPOSAL.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U063 两条缺陷反应的修正提案\n\n")
        W("**生成**：`scripts/u063/u063_lead_fix_reactions.py`\n\n---\n\n")
        W("## ① R_D2EHPA_Metal_Dependent_Stoichiometry\n\n")
        W("**原文**：`M³⁺ + 2 HL(org) ⇌ ML₂(org) + 2 H⁺(aq) + H₂O(org)`\n\n")
        W("**判定**：`UNFIXABLE_AS_STATED`\n\n")
        W("| 问题 | 详情 |\n|---|---|\n")
        W("| 电荷 | 左 +3 vs 右 +2，差 +1 |\n")
        W("| 元素 O | 左侧 0，右侧 1（H₂O 无来源）|\n")
        W("| 元素 H | 左侧 2，右侧 4 |\n\n")
        W("**★ 不只是电荷问题，原子层面也不成立。**\n\n")
        W("**Lead 修正建议**：`M³⁺ + 3 HL(org) ⇌ ML₃(org) + 3 H⁺(aq)`（标准机理，已平衡）\n\n")
        W("**说明**：原式的 `H₂O` 没有化学必要性。若确实观察到 8 配位水合物，"
          "应写成**加合反应**（`ML₂ + H₂O ⇌ ML₂·H₂O`）单列，"
          "不能塞进取代主反应。\n\n")
        W("## ② R_CYCLE_DGA_D2EHPA\n\n")
        W("**原文**：`M³⁺ + 3 L_DGA + 3 HL_D2EHPA ⇌ ML₃_DGA + 3 HL_DGA + 3 L_D2EHPA`\n\n")
        W("**判定**：`UNFIXABLE_AS_STATED`\n\n")
        W("| 问题 | 详情 |\n|---|---|\n")
        W("| 电荷 | 左 +3 vs 右 0 |\n")
        W("| 元素 L_DGA | 左 3 vs 右 6 |\n\n")
        W("**Lead 修正建议**："
          "`ML₃_DGA + 3 HL_D2EHPA ⇌ ML₃_D2EHPA + 3 HL_DGA`（中性配合物配体交换，已平衡）\n\n")
        W("**★ 但修正改变了含义**：原式是「金属从 DGA 相转入 D2EHPA 相」，"
          "修正版是「配体交换」。若 U061 需要金属迁移自由能，"
          "必须确认取哪个含义。\n\n")
        W("## 结论\n\n")
        W("**两条如所述都不可配平；但两条都可以修正为自洽形式。**\n\n")
        W("**修正版改变了原式含义 ⇒ 必须由提出者确认，不能由 Lead 单方面替换。**\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
