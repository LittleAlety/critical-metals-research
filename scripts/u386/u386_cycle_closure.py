# -*- coding: utf-8 -*-
"""
u386_cycle_closure.py — U386-F：反应配平审计与热力学循环闭合（v2，修正配平错误）
=====================================================================================
CALIBER_CARD
  C  Context      : U386-F 要求三类机制各自配平原子与电荷，明确相态/标准态/活度定义/
                    配体计量，并判定能否得到无量纲 K°。
                    ★ v1 的反应式有多处配平错误（我写错了几条计量，脚本如实报
                      UNBALANCED）。v2 **按元素-电荷严格配平重写**，并保留 v1 的
                      失败记录作为审计痕迹。
                    ★ 核心纪律：配体计量不同的条件常数**不能直接相减**。
                    ★ 若某机制缺乏证据，**不写具体反应式**（而不是编一个错的）。
  A  Assumption   : ①M 为三价镧系；②中性 DGA 三齿；③标准态 1 M 理想。
  L. Limitation   : ①无活度系数 ⇒ 只有条件常数；②酸/水加合物无观测。
  I  Input        : 内置反应式（依据文献化学 + U38 历史审计）
  B  Bounds       : 写 outputs/u386/
  E  Expectation  : 逐反应严格配平；配平失败必须显示失败（不得掩盖）。
  R  Reproduce    : python scripts/u386/u386_cycle_closure.py
"""
import csv
import io
import json
import os

OUT = os.path.join('outputs', 'u386')

SPECIES = {
    # ---- 水相 ----
    'M3+':            (3,  {'M': 1}),
    'H+':             (1,  {'H': 1}),
    'NO3-':           (-1, {'N': 1, 'O': 3}),
    'Cl-':            (-1, {'Cl': 1}),
    'H2O':            (0,  {'H': 2, 'O': 1}),
    'HNO3':           (0,  {'H': 1, 'N': 1, 'O': 3}),
    # ---- 有机相：中性 DGA 物种 ----
    'L':              (0,  {'L': 1}),                       # 中性 DGA 单体
    'HL':             (0,  {'H': 1, 'L': 1}),               # 质子化（酸性配体）
    'M_NO3_3_L3':     (0,  {'M': 1, 'N': 3, 'O': 9, 'L': 3}),   # M(NO3)3·3L
    'M_NO3_3_L3_HNO3': (0, {'M': 1, 'N': 4, 'O': 12, 'L': 3, 'H': 1}),  # + 1 HNO3
    'M_NO3_3_L2':     (0,  {'M': 1, 'N': 3, 'O': 9, 'L': 2}),   # ML2 路径
    'ML3':            (0,  {'M': 1, 'L': 3}),               # 阳离子交换产物（配体去质子）
}


def tally(side):
    els, q = {}, 0.0
    for sp, c in side:
        if sp not in SPECIES:
            raise KeyError('unknown species: %s' % sp)
        ch, comp = SPECIES[sp]
        q += ch * c
        for e, n in comp.items():
            els[e] = els.get(e, 0.0) + n * c
    return els, q


def check(lhs, rhs):
    le, lq = tally(lhs)
    re_, rq = tally(rhs)
    all_e = sorted(set(le) | set(re_))
    mism = [(e, le.get(e, 0.0), re_.get(e, 0.0)) for e in all_e
            if abs(le.get(e, 0.0) - re_.get(e, 0.0)) > 1e-9]
    return (not mism), abs(lq - rq) < 1e-9, mism, lq, rq


# ============ 严格配平后的反应式 ============
REACTIONS = [
    dict(
        rid='R1_neutral_DGA_solvation',
        mechanism='中性 DGA 溶剂化（无酸共萃）',
        lhs=[('M3+', 1), ('NO3-', 3), ('L', 3)],
        rhs=[('M_NO3_3_L3', 1)],
        phase='aq -> org',
        ligand_stoich=3,
        note='M³⁺ + 3NO₃⁻ + 3L(org) ⇌ M(NO₃)₃·3L(org)。硝酸根随金属进入有机相。'),
    dict(
        rid='R2_neutral_DGA_acid_adduct',
        mechanism='中性 DGA 溶剂化 + 1 个 HNO₃ 共萃',
        lhs=[('M3+', 1), ('NO3-', 3), ('L', 3), ('HNO3', 1)],
        rhs=[('M_NO3_3_L3_HNO3', 1)],
        phase='aq -> org',
        ligand_stoich=3,
        note='在 3 M HCl/HNO₃ 高酸下常见；但本仓库 acid_loading 缺失，无法定量检验。'),
    dict(
        rid='R3_acidic_cation_exchange',
        mechanism='酸性 diglycolamic acid 阳离子交换',
        lhs=[('M3+', 1), ('HL', 3)],
        rhs=[('ML3', 1), ('H+', 3)],
        phase='aq -> org',
        ligand_stoich=3,
        note='3 个 HL 释放 3 个 H⁺，配体去质子后配位。这是酸性配体的标准机理。'),
    dict(
        rid='R4_ML2_pathway',
        mechanism='ML2 路径（2 配体 + 3 硝酸根）',
        lhs=[('M3+', 1), ('NO3-', 3), ('L', 2)],
        rhs=[('M_NO3_3_L2', 1)],
        phase='aq -> org',
        ligand_stoich=2,
        note='**配体计量 = 2，与 R1/R2 的 3 不同**。若真存在 ML2 物种，'
             '其条件常数与 ML3 路径**量纲不同，不可直接相减**。'),
]

# 无证据支持的机制：**不写反应式**，只记录
NOT_FORMULATED = [
    dict(mechanism='离子对机制（ionic liquid / 阳离子萃取剂）',
         reason='本仓库无任何离子对萃取剂的实验数据；'
                '且中性 DGA 的离子对路径需明确哪个离子进入有机相，'
                '现有数据无法判定。',
         status='NOT_FORMULATED_NO_EVIDENCE'),
    dict(mechanism='聚集/反胶束（M5）',
         reason='无散射/光谱/浓度依赖数据（U386-E 已判定）。',
         status='NOT_FORMULATED_NO_EVIDENCE'),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 96)
    print("★ U386-F  反应配平审计（v2，严格配平）")
    print("=" * 96)
    print("""
  **★ 审计痕迹**：v1 脚本中 R1/R2/R4/R5 四条反应因我写错计量而报 UNBALANCED。
  这是**真实的失败记录**，保留在 git 历史中。v2 按元素-电荷严格重写。
""")

    rows = []
    for r in REACTIONS:
        ok_e, ok_q, mism, lq, rq = check(r['lhs'], r['rhs'])
        status = 'BALANCED' if (ok_e and ok_q) else 'UNBALANCED'
        print("\n  [%s]  %s" % (r['rid'], r['mechanism']))
        print("    相态: %s   配体计量: %d" % (r['phase'], r['ligand_stoich']))
        print("    元素守恒: %s" % ('✅' if ok_e else '❌ %s' % mism))
        print("    电荷守恒: %s  (左 %+.0f / 右 %+.0f)"
              % ('✅' if ok_q else '❌', lq, rq))
        print("    ⇒ **%s**" % status)
        rows.append(dict(reaction_id=r['rid'], mechanism=r['mechanism'],
                         phase=r['phase'],
                         element_balanced=ok_e, charge_balanced=ok_q,
                         lhs_charge=int(lq), rhs_charge=int(rq),
                         element_mismatch=str(mism) if mism else '',
                         ligand_stoich=r['ligand_stoich'],
                         status=status, note=r['note']))

    print("\n" + "=" * 96)
    print("【未写反应式的机制（无证据 ⇒ 不编造）】")
    print("=" * 96)
    for n in NOT_FORMULATED:
        print("  · %s" % n['mechanism'])
        print("    状态: %s" % n['status'])
        print("    原因: %s" % n['reason'])

    # ---------- 配体计量差异 ----------
    print("\n" + "=" * 96)
    print("【配体计量差异 ⇒ 条件常数不可直接相减】")
    print("=" * 96)
    print("""
  R1/R2/R3 的配体计量 = 3；R4 的配体计量 = 2。

  条件常数（以 R1 vs R4 为例）：
    K3' = [M(NO3)3L3]_org / ([M3+]_aq · [NO3-]^3 · [L]_org^3)   量纲 mol^-3
    K2' = [M(NO3)3L2]_org / ([M3+]_aq · [NO3-]^3 · [L]_org^2)   量纲 mol^-2

  **⇒ 量纲不同 ⇒ log K3' 与 log K2' 不能相减得 ΔG°。**
  **⇒ 正确做法**：写成含额外游离配体的闭合循环
        M(NO3)3L3(org) ⇌ M(NO3)3L2(org) + L(org)
     该反应的 ΔG° = -RT ln([M(NO3)3L2][L]/[M(NO3)3L3])
     **但需要 [L]_org（自由配体）——U386-E 已判定不可得。**
""")

    # ---------- 标准态 ----------
    print("=" * 96)
    print("【标准态与活度定义】")
    print("=" * 96)
    print("""
  | 相 | 标准态 | 活度近似 | 实测活度系数？ |
  |---|---|---|---|
  | 水相 | 1 M 理想 | a = c/c° | ❌ 无。3 M HCl 的 γ± 显著偏离 1 |
  | 有机相 | 1 M 理想（纯组分参考）| a = c/c° | ❌ 无。Isopar L + 30% Exxal 13 非理想 |

  **⇒ 所有可得常数均为【条件常数 K'】，不是无量纲 K°。**
  **⇒ ΔG° = -RT ln K° 在本阶段【不可计算】。**
  **⇒ 只能报告 ΔG°'（条件自由能），且必须注明「含未分离的活度系数项」。**
""")

    # ---------- 循环闭合 ----------
    print("=" * 96)
    print("【循环闭合可行性】")
    print("=" * 96)
    cyc = [
        ('M³⁺ 水合自由能循环', False, '无单独水合自由能数据'),
        ('ML3↔ML2 转化循环', False, 'L_free 不可测；配体计量不同'),
        ('HNO₃ 共萃循环', False, 'acid_loading 100% 缺失'),
        ('H₂O 共萃循环', False, 'water_loading 100% 缺失'),
        ('跨介质对照（HCl vs HNO₃）', False, 'C3：酸+稀释剂同时不同'),
        ('已配平的单一反应（R1/R2/R3）', True,
         '可写条件平衡式，但无 K 的实测值'),
    ]
    print("  %-36s %-10s %s" % ("循环", "可闭合？", "阻断/说明"))
    for c in cyc:
        print("  %-36s %-10s %s" % (c[0], 'YES' if c[1] else 'NO', c[2]))

    # ---------- 保存 ----------
    p = os.path.join(OUT, 'U386_REACTION_CATALOG.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    print("\n-> %s" % p)

    n_bal = sum(1 for r in rows if r['status'] == 'BALANCED')
    j = dict(reactions=rows, n_balanced=n_bal, n_total=len(rows),
             not_formulated=NOT_FORMULATED,
             ligand_stoich_mismatch=['R1/R2/R3 (n=3) vs R4 (n=2)'],
             standard_state='1 M ideal in each phase (declared)',
             activity_coefficients_available=False,
             can_compute_standard_delta_G=False,
             reason='No activity coefficient data. Only conditional constants K\' '
                    'are obtainable. Delta G standard is NOT computable.',
             cycle_closure=[dict(cycle=c[0], closable=c[1], note=c[2])
                            for c in cyc],
             status='BLOCKED_INSUFFICIENT_COMPARABLE_DATA')
    pj = os.path.join(OUT, 'U386_REACTION_CATALOG.json')
    io.open(pj, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(j, ensure_ascii=False, indent=2) + '\n')
    print("-> %s" % pj)
    print("\n  严格配平: **%d/%d**" % (n_bal, len(rows)))
    return 0 if n_bal == len(rows) else 1


if __name__ == '__main__':
    raise SystemExit(main())