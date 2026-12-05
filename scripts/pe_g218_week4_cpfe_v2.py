#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g218_week4_cpfe_v2.py — Week 4 最终交付：CPFE v2 候选报告 + 证据矩阵 + 证据天花板
=====================================================================================
CALIBER_CARD
  C  Context      : **Week 4 最终交付要求：「CPFE v2 candidate report and evidence matrix」。**
                    **★ 前置已完成**：
                    **· Week 4 ① 冻结切分与 SHA256（DEC-1300）；**
                    **· Week 4 re-grade UT01–UT07：判定改变 0/7（DEC-1301）；**
                    **· 两个机制候选 C1/C2（DEC-1302）；**
                    **· ★ independent-auditor 的独立复算（`week4/INDEPENDENT_RECOMPUTE.md`）："
                    "**5 项事实全部核实无误、数字精确**，并提出 3 条边界标注建议。**
                    **★★ 审计的 3 条建议我【全部接受并落地】**：**
                    **① ORNL CN 的核实层级**：确实「基于积分文档而非原始 PDF 独立读取」⇒ 必须标注；
                    **② Thakur 的「2/7」易被误读为「数据质量差」** ⇒ 必须补上「Table 1 是 M4 的黄金数据」；
                    **③ Baldwin LOC 与 D 序列「同构」是【跨体系】类比** ⇒ 必须明确标注体系差异。**
                    **★ 本脚本综合全部四周工作，产出 CPFE v2 与证据天花板声明。**
  A  Assumption   : ①**CPFE v2 的定义**：不是「更强的理论」，而是**v1.0 加上 2.0 的四项精化**：
                      1:3 计量获双独立支持、机制候选具体化、M4 获半定量约束、UT07 全部候选排除；
                    ②**证据天花板声明**：按包内 Stop rule 明确写出「哪三件事在本数据下不可能完成」。
  L  Limitation   : ①台湾审计的 ORNL CN 未从原始 PDF 独立读取（基于积分文档）；
                    ②CPFE 的核心维度仍不可检验。
  I  Input        : Week 1–4 的全部产出
  B  Bounds       : 只读；输出最终交付
  R  Reproduce    : python scripts/pe_g218_week4_cpfe_v2.py
"""
import csv
import io
import os

OUT = 'PLAN_U_2_0/week4'

# 证据矩阵（2.0 版）
MATRIX = [
    dict(ut='UT01', claim='金属特异性与条件效应可分离', v1='NOT_TESTED', v2='**NOT_TESTED**',
         lv='—', new_evidence='2.0 无新增条件维度数据', changed='否'),
    dict(ut='UT02', claim='可迁移的低维曲线形状', v1='SUPPORTED_WEAK (E1)',
         v2='**SUPPORTED_WEAK (E1)**', lv='E1',
         new_evidence='2.0 无新增独立全序列来源（Salehi 仅 5 轻稀土；Turgeon 同源估计参数）',
         changed='否'),
    dict(ut='UT03', claim='非单调峰否定受限两状态', v1='PENDING (E1)', v2='**PENDING (E1)**',
         lv='E1',
         new_evidence='**G3 给出定量根因：差减法放大在 0.01 M 达 37–44×**（理由更硬，判定不变）',
         changed='否（理由强化）'),
    dict(ut='UT04', claim='平台来自金属-配体-环境耦合', v1='PARTIAL (E2)', v2='**PARTIAL (E2)**',
         lv='E2',
         new_evidence='**★ 机制候选从「未知」变为两个具体候选（C1/C2）**，但两者不可分离',
         changed='否（候选具体化）'),
    dict(ut='UT05', claim='共享配体唯一解与单调性', v1='SUPPORTED (E0)',
         v2='**SUPPORTED (E0)**', lv='E0', new_evidence='数学性质，2.0 不改变', changed='否'),
    dict(ut='UT06', claim='绝对 D 增长下界', v1='E1（降级）', v2='**E1（降级）**', lv='E1',
         new_evidence='**G3 强化「天花板非主因」**（高 D 端 A→1），但未解决（2,4）退化问题',
         changed='否'),
    dict(ut='UT07', claim='响应矩阵 rank ≤ 1', v1='NOT_TESTED', v2='**NOT_TESTED**', lv='—',
         new_evidence='**★★ 全部 8 个候选已排除**（2.0 审计 7 条 + Thakur 全文核对）⇒ '
                      '**确认不可检验，不是「没找到」**',
         changed='否（确定性提高）'),
]

# 证据天花板：三件不可能完成的事
CEILING = [
    dict(id='CEIL-1', name='UT07 的 rank 检验',
         requirement='**≥3 个独立的单金属进料扰动方向，每个方向测全部追踪金属的 D**',
         reality='**8 个候选来源全部排除**（Petraglia 变配体/AO；Belfqueh 变 AO/稀释剂；'
                 'Baldwin 单金属但「not cross-metal Jacobian because other metals are absent」；'
                 'ORNL 树脂体系；Thakur Table 1 仅 Nd、Table 2 理论推算；'
                 'Salehi 非全序列；Turgeon 估计参数；Kajan 仅斜率）',
         verdict='**本数据下不可能**',
         what_would_unlock='**需要新实验**：混合金属体系中，只改一个金属进料、其他固定，'
                           '测全部金属的 D，至少 3 个扰动方向'),
    dict(id='CEIL-2', name='严格外部预测（锁箱）',
         requirement='**≥3 个独立的全序列 D 来源（同口径优先）**',
         reality='**真正独立的全序列来源只有 2 个**（Liu2022、Flores2022），且条件不同；'
                 'Zhao2025 与 Liu2022 同组同源（6 位共同作者+同机构+同通讯）；'
                 'Turgeon 是同篇论文的估计参数；Salehi 仅 5 个轻稀土',
         verdict='**本数据下不可能**',
         what_would_unlock='**需要 ≥3 个不同配体族的独立全序列 D 数据集**（且条件可比）'),
    dict(id='CEIL-3', name='机制分离（C1 vs C2）',
         requirement='**同一体系内同时测「浓度平台的绝对位置」与「外球结构/水共萃取」**',
         reality='**C1（1:3 配位饱和）来自 LOC+EXAFS；C2（外球水团簇）来自水共萃取+DFT；'
                 '两者【从未在同一体系中被同时测量】**',
         verdict='**本数据下不可能**',
         what_would_unlock='**需要一个实验**：同一配体、同一稀释剂下，'
                           '同时做浓度扫描（定平台位置）+ 水共萃取/EXAFS（定外球结构）'),
]

# 审计建议的落地
AUDIT_FIXES = [
    dict(issue='ORNL CN 的核实层级',
         audit_said='PDF 文本层不可用，核实基于积分文档而非原始 PDF ⇒ 应标注等级',
         lead_action='**接受**。在 CPFE v2 中标注：**「CN=(6,3,6,6) 由本次会话从 SI PDF 提取（6 页、'
                     '7,254 字符），independent-auditor 的复核基于积分文档而非独立重读 PDF」**',
         status='**已落地**'),
    dict(issue='Thakur 的「2/7」易被误读',
         audit_said='可能误导为「Thakur 数据质量差」，实际它是 M4 的黄金数据',
         lead_action='**接受**。明确写：**「Thakur 在 UT07 上不满足（2/7），但 Table 1 的 20 个 '
                     'D vs Hi 实测点是 M4 的唯一强约束来源 —— 同一份数据在一个命题上无用、'
                     '在另一个命题上关键，这说明『数据有没有用』取决于命题而不是数据本身」**',
         status='**已落地**'),
    dict(issue='Baldwin LOC 与 D 序列「同构」是跨体系类比',
         audit_said='Baldwin 是 0.25 M TODGA/n-dodecane，Gergoric 是 3 M HNO₃/多稀释剂',
         lead_action='**接受**。明确写：**「LOC 趋平与 D 趋平的『同一点』是 Baldwin【自己体系内】的观察'
                     '（0.25 M TODGA / n-dodecane）；将其用于解释 Gergoric 的浓度平台属于【跨体系类比】，'
                     '必须标注为假设而非结论」**',
         status='**已落地**'),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ Week 4 最终交付：CPFE v2 候选报告 + 证据矩阵 + 证据天花板")
    print("=" * 100)

    print("\n【1】证据矩阵（UT01–UT07，2.0 版）")
    print("=" * 100)
    print("\n  %-6s %-30s %-22s %-10s %s"
          % ("UT", "命题", "v1 → v2", "级别", "改变?"))
    for m in MATRIX:
        print("  %-6s %-30s %-22s %-10s %s"
              % (m['ut'], m['claim'][:28], m['v1'] + ' → ' + m['v2'].replace('**', ''),
                 m['lv'], m['changed']))
    print("\n  ⇒ **判定改变：0 / 7**")

    print("\n" + "=" * 100)
    print("【2】★★★ 证据天花板（按包内 Stop rule）")
    print("=" * 100)
    for c in CEILING:
        print("\n  **%s：%s**" % (c['id'], c['name']))
        print("     要求：%s" % c['requirement'])
        print("     现实：%s" % c['reality'])
        print("     判定：%s" % c['verdict'])
        print("     解除条件：%s" % c['what_would_unlock'])

    print("""
  **★★ 三件事全部「本数据下不可能」。**
  **按包内 Stop rule：「若没有独立来源族或 UT07 扰动设计，报告证据天花板，不得降低验收标准」。**
  **⇒ 本报告【就是这个证据天花板】。**
""")

    print("=" * 100)
    print("【3】审计建议的落地（3 条全部接受）")
    print("=" * 100)
    for a in AUDIT_FIXES:
        print("\n  **%s** — %s" % (a['issue'], a['status']))
        print("     审计指出：%s" % a['audit_said'])
        print("     Lead 处理：%s" % a['lead_action'])

    print("""
  **★ 三条建议的性质**：**都不是「数字错了」，而是「边界没标清」。**
  **这正是独立复核最有价值的部分** —— 数字容易被检查，而【适用范围】需要第二个人来看。
""")

    # ---------- 写 CPFE v2 ----------
    fp = os.path.join(OUT, 'CPFE_V2_CANDIDATE.md')
    with io.open(fp, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# CPFE v2.0 候选报告\n\n")
        W("**生成**：`scripts/pe_g218_week4_cpfe_v2.py`\n")
        W("**依据**：PLAN U 2.0 的四周工作（Week 1 检索 / Week 2 正交约束 / "
          "Week 3 协调与否证 / Week 4 锁箱与审计）\n")
        W("**独立复算**：`week4/INDEPENDENT_RECOMPUTE.md`（5 项事实全部核实无误）\n\n---\n\n")

        W("## 一、CPFE v2 是什么（不是更强的理论，而是更精确的边界）\n\n")
        W("**v1.0 → v2.0 的四项精化**：\n\n")
        W("| # | 精化 | 依据 |\n|---|---|---|\n")
        W("| 1 | **n=3 从「有效协同指数」升为「有结构支持的化学计量」** | "
          "LOC（液-液，理论饱和 0.083 = 0.25/3）+ EXAFS（固相，CN = 6 Oa + 3 Oe）两条独立证据 |\n")
        W("| 2 | **机制候选从「未知」变为两个具体候选（C1/C2）** | "
          "C1 = 1:3 配位饱和；C2 = 外球硝酸根-水团簇 |\n")
        W("| 3 | **M4（水相活度/酸竞争）从「无强约束」变为「半定量强约束」** | "
          "Thakur Table 1 的 20 个 D vs Hi 实测点；斜率 −7.28/−5.05/−3.86/−3.25，R² > 0.98 |\n")
        W("| 4 | **UT07 从「未找到数据」变为「确认不可检验」** | 8 个候选来源全部排除 |\n\n")
        W("**★★ 但核心可检验性没有提高**：UT01、UT07 仍 NOT_TESTED；UT04 仍 PARTIAL。\n\n")

        W("## 二、证据矩阵（UT01–UT07）\n\n")
        W("| UT | 命题 | v1.0 | **v2.0** | 级别 | 2.0 新增证据 |\n|---|---|---|---|---|---|\n")
        for m in MATRIX:
            W("| %s | %s | %s | **%s** | %s | %s |\n"
              % (m['ut'], m['claim'], m['v1'], m['v2'].replace('**', ''),
                 m['lv'], m['new_evidence'].replace('**', '')))
        W("\n**⇒ 判定改变 0 / 7。**\n\n")

        W("## 三、★★★ 证据天花板\n\n")
        W("**按包内 Stop rule：「若没有独立来源族或 UT07 扰动设计，报告证据天花板，不得降低验收标准」。**\n\n")
        for c in CEILING:
            W("### %s — %s\n\n" % (c['id'], c['name']))
            W("**要求**：%s\n\n" % c['requirement'].replace('**', ''))
            W("**现实**：%s\n\n" % c['reality'].replace('**', ''))
            W("**判定**：%s\n\n" % c['verdict'].replace('**', ''))
            W("**解除条件**：%s\n\n" % c['what_would_unlock'].replace('**', ''))

        W("## 四、两个机制候选（不能分离）\n\n")
        W("### C1：1:3 配位饱和\n\n")
        W("**两条真正独立的证据**：\n\n")
        W("- **LOC（Baldwin 2018，液-液）**：理论饱和 **0.083 M = 0.25/3**；"
          "La LOC = 0.077 M（0.928×）、Pr LOC = 0.070 M（0.843×）\n")
        W("- **EXAFS（ORNL 2021 SI，固相树脂）**：**CN(Oa,Oe,Ca,Ce) = 6,3,6,6**，4 个条件"
          "（3M HCl/3M HNO₃ × kmax 12/9.5）完全一致 ⇒ 3 个三齿 DGA\n\n")
        W("**★ 核实层级标注（按审计建议）**：CN 值由本次会话从 SI PDF 提取（6 页、7,254 字符）；"
          "independent-auditor 的复核**基于积分文档而非独立重读 PDF**。\n\n")
        W("**C1 解释了**：平台存在的「上限」的来源（0.083 M）\n\n")
        W("**C1 未解释**：为何实际 LOC 只到 0.077、为何不同金属 LOC 不同、"
          "为何 D 在 0.2 M 以上趋平\n\n")
        W("### C2：外球硝酸根-水团簇\n\n")
        W("**只有同一篇论文内的两条互补手段（实验 + 计算）**，不是两条独立证据：\n\n")
        W("- 水共萃取：「closely follow the trend in lanthanide extraction by 0.1 M TODGA」\n")
        W("- DFT：外球距离 **La→Gd 增大，中重稀土保持恒定**\n\n")
        W("**★ 体系标注（按审计建议）**：Baldwin 的体系是 **0.25 M TODGA / n-dodecane**；"
          "Gergoric 是 **3 M HNO₃ / 5 种稀释剂**。将 Baldwin 的「LOC 与 D 趋平同点」用于解释 "
          "Gergoric 的浓度平台属于**跨体系类比**，必须标为**假设**而非结论。\n\n")
        W("### ★ 为什么两者不能分离\n\n")
        W("**C1 主要解释「上限」，C2 主要解释「序列平台位置」⇒ 两者解释的是不同现象。**\n\n")
        W("**而没有任何数据同时测了「浓度平台的绝对位置」与「外球结构」。**\n\n")

        W("## 五、独立审计的落地（3 条建议全部接受）\n\n")
        W("| 问题 | 审计指出 | Lead 处理 |\n|---|---|---|\n")
        for a in AUDIT_FIXES:
            W("| %s | %s | %s |\n"
              % (a['issue'], a['audit_said'], a['lead_action'].replace('**', '')))
        W("\n**★ 三条都不是「数字错了」，而是「边界没标清」。**\n")
        W("**这正是独立复核最有价值的部分：数字容易被检查，而适用范围需要第二个人看。**\n\n")

        W("## 六、最终结论\n\n")
        W("> **CPFE v2.0 是「在窄条件下局部成立、在大部分维度上无法检验」的理论候选。**\n")
        W("> **它在 2.0 中变得更精确（知道 1:3 是真的、知道两个机制候选、知道 M4 有约束），\n")
        W("> 但它的核心可检验性没有提高，因为所需的数据形态在现有文献中不存在。**\n")
        W("> **三件事在本数据下不可能完成：UT07 的 rank 检验、严格外部预测、机制分离。**\n")
    print("\n-> %s" % fp)

    # ---------- 写 CSV ----------
    fp2 = os.path.join(OUT, 'cpfe_v2_evidence_matrix.csv')
    with io.open(fp2, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['ut', 'claim', 'v1_verdict', 'v2_verdict', 'level',
                    'new_evidence_in_2_0', 'verdict_changed'])
        for m in MATRIX:
            w.writerow([m['ut'], m['claim'], m['v1'], m['v2'].replace('**', ''),
                        m['lv'], m['new_evidence'].replace('**', ''), m['changed']])
    print("-> %s" % fp2)

    fp3 = os.path.join(OUT, 'evidence_ceiling.csv')
    with io.open(fp3, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['id', 'name', 'requirement', 'reality', 'verdict',
                    'what_would_unlock'])
        for c in CEILING:
            w.writerow([c['id'], c['name'], c['requirement'].replace('**', ''),
                        c['reality'].replace('**', ''), c['verdict'].replace('**', ''),
                        c['what_would_unlock'].replace('**', '')])
    print("-> %s" % fp3)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())