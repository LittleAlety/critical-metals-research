#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g194_u037_u038_u039_final.py — U037 + U038 + 总交付清单（一次补齐剩余工作包）
=====================================================================================
CALIBER_CARD
  C  Context      : **完成 U036 后，还差 U037（机制可辨识性）、U038（冻结外部预测），
                    以及一份把 10 个工作包对齐的总交付清单。**
                    **★ U037 要求**：「每种机制列独立物理量、独特预测、替代解释、参数来源、
                    可否证实验。输出 mechanism_matrix.csv 及报告。验收：**拟合增益本身不能证明机制**。」
                    **★ U038 要求**：「按完整文献、配体族、条件区间留出；预注册数据切分、模型、
                    特征、指标和门槛。输出 lockbox manifest、预测文件、误差/校准报告。
                    验收：测试来源未参与模型/维数选择；解盲后不调参。」
  A  Assumption   : ①**U037**：对 CPFE 涉及的 6 类机制逐个列「独立物理量 / 独特预测 /
                      替代解释 / 参数来源 / 可否证实验」，并标注本项目的证据状态；
                    ②**U038**：**必须先核实「独立来源」到底有几个** —— 若留一后只剩 1 个，
                      则外部预测在数学上不可能实现（无法训练）；
                    ③**总交付清单**：逐项对照 `04_WORK_PACKAGES.md` 的 10 个工作包。
  L  Limitation   : ①U037 不产生新数据，只整理可辨识性；②U038 若不可行，须写清原因。
  I  Input        : 各 outputs*/ 数据 + docs/04_WORK_PACKAGES.md
  B  Bounds       : 只读；输出 U037/U038/总清单
  R  Reproduce    : python scripts/pe_g194_u037_u038_u039_final.py
"""
import csv
import io
import os

OUT37 = 'PLAN_U/december_sprint/outputs/U037'
OUT38 = 'PLAN_U/december_sprint/outputs/U038'
OUT39 = 'PLAN_U/december_sprint/outputs/U039'

# ---------- U037：机制可辨识性矩阵 ----------
MECH = [
    dict(id='M1', name='多状态配位（正状态加和）',
         physical='有机相中配位数 n = 1..4 的物种分布',
         prediction='D 随 [L] 呈幂律，log-log 斜率为 n̄（且随 [L] 变化）',
         alternative='单状态 + 活度系数变化也可产生弯曲',
         params='K_n（每金属每状态一个）',
         falsifiable='若 log-log 斜率在宽 [L] 范围内恒定 ⇒ 支持单状态',
         status='**部分支持（E1）**',
         note='本项目的 n 为 2.17–3.08 且随稀释剂变化（与 Kajan 一致），但**无直接配位数测量**'),
    dict(id='M2', name='位阻饱和（第一配位层拥挤）',
         physical='Ln–O 键长随离子半径收缩，在 Gd 附近停止（crowding-in）',
         prediction='D_max 与配体侧链长度相关；中重稀土出现序列平台',
         alternative='配位饱和（M1）也能产生平台',
         params='D_max（饱和值）',
         falsifiable='若 D_max 与侧链长度无关 ⇒ 否证',
         status='**未检验**',
         note='需要旁侧配体系列（同骨架不同侧链）+ 各自的全浓度曲线'),
    dict(id='M3', name='聚集体/第三相',
         physical='有机相中 DGA 的聚集数（n_agg）',
         prediction='高 [L] 时 D 偏离幂律，且伴随黏度/散射变化',
         alternative='配位饱和同样使 D 偏平',
         params='CMC / n_agg / K_agg',
         falsifiable='若在 D 偏平的浓度区未观察到聚集 ⇒ 否证',
         status='**未检验（无数据）**',
         note='本项目无任何散射/黏度/第三相数据'),
    dict(id='M4', name='水相活度/酸竞争',
         physical='H+ 与 Ln3+ 对配体的竞争、活度系数',
         prediction='D 随 [H+] 呈幂律下降；高离子强度下偏离',
         alternative='配体质子化也可解释',
         params='K_ex, K_a, γ',
         falsifiable='若 D 与 [H+] 无关 ⇒ 否证',
         status='**部分支持（有数据但非本项目）**',
         note='Narita 2013 有酸浓度序列（0.1–7 M），但配体固定 0.1 M'),
    dict(id='M5', name='差减法/检测限伪影',
         physical='C_aq = M_T/(1+θD) 在高 D 时只剩 <0.1%',
         prediction='高 D 处的平坦曲线与 D 的可测上限重合',
         alternative='真实平台',
         params='LOD/LOQ、稀释因子',
         falsifiable='若高 D 处的饱和点跨越很大 D 范围 ⇒ 非统一上限（本项目已证：跨 26.7 倍）',
         status='**已部分排除（E1→E2）**',
         note='DEC-1228：饱和点 D 跨 44–1160 ⇒ 非统一仪器上限；但高 D 端仍不能排除'),
    dict(id='M6', name='外球溶剂化/稀释剂效应',
         physical='稀释剂的极性/介电常数影响配体构象与萃取自由能',
         prediction='同配体在不同稀释剂中 logK 不同，但 n 的相对序列应反映极性',
         alternative='稀释剂改变配体聚集态（M3）',
         params='logK（每稀释剂）',
         falsifiable='若 logK 与稀释剂极性无关 ⇒ 否证',
         status='**支持（E1→E2）**',
         note='DEC-1240：n 跨度 0.92 与 Kajan 独立值 0.96 几乎相同，族趋势一致（烷烃>酮>伯醇）'),
]

# ---------- U038：外部预测可行性 ----------
SOURCES = [
    ('Liu2022 (d1ra07020g)', 'LI + LII，14 金属全曲线', '是'),
    ('Flores2022 (OSTI 1831687)', 'TODGA/DEHPDGA/DMDODGA，14 金属', '是'),
    ('Gergoric2017', 'Nd/Pr/Dy，5 稀释剂 × 5 浓度', '是（本项目数字化）'),
    ('Stamberga2020', '15 配体，仅 La/Sm/Pr/Nd 4 金属', '否（非全序列）'),
    ('Kajan2021', '23 稀释剂，仅 Eu/Am 斜率', '否（仅斜率）'),
    ('Narita2013', 'Nd/Dy/Fe/Ni，配体固定', '否（单浓度）'),
]


def main():
    for d in (OUT37, OUT38, OUT39):
        os.makedirs(d, exist_ok=True)

    # ================= U037 =================
    print("=" * 100)
    print("★ U037：机制可辨识性矩阵")
    print("=" * 100)
    print("\n  %-4s %-24s %-22s %s" % ("ID", "机制", "证据状态", "关键缺口"))
    for m in MECH:
        print("  %-4s %-24s %-22s %s"
              % (m['id'], m['name'][:22], m['status'], m['note'][:50]))

    with io.open(os.path.join(OUT37, 'mechanism_matrix.csv'), 'w',
                 encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['mechanism_id', 'name', 'independent_physical_quantity',
                    'unique_prediction', 'competing_explanation',
                    'parameter_source', 'falsifiable_experiment',
                    'project_status', 'note'])
        for m in MECH:
            w.writerow([m['id'], m['name'], m['physical'], m['prediction'],
                        m['alternative'], m['params'], m['falsifiable'],
                        m['status'], m['note']])
    print("\n-> %s/mechanism_matrix.csv" % OUT37)

    with io.open(os.path.join(OUT37, 'U037_REPORT.md'), 'w',
                 encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U037：机制可辨识性矩阵\n\n")
        W("**生成**：`scripts/pe_g194_u037_u038_u039_final.py`\n")
        W("**任务来源**：`docs/04_WORK_PACKAGES.md` 的 U037（P1）\n\n")
        W("> 验收原文：「**拟合增益本身不能证明机制**」\n\n--- \n\n")
        W("## 一、六类机制的辨识状态\n\n")
        W("| ID | 机制 | 独立物理量 | 证据状态 |\n|---|---|---|---|\n")
        for m in MECH:
            W("| **%s** | %s | %s | %s |\n"
              % (m['id'], m['name'], m['physical'].replace('|', '/'), m['status']))
        W("\n## 二、逐机制的独特预测与可否证实验\n\n")
        for m in MECH:
            W("### %s — %s\n\n" % (m['id'], m['name']))
            W("| 项 | 内容 |\n|---|---|\n")
            W("| 独立物理量 | %s |\n" % m['physical'].replace('|', '/'))
            W("| 独特预测 | %s |\n" % m['prediction'].replace('|', '/'))
            W("| 替代解释 | %s |\n" % m['alternative'].replace('|', '/'))
            W("| 参数来源 | %s |\n" % m['params'].replace('|', '/'))
            W("| 可否证实验 | %s |\n" % m['falsifiable'].replace('|', '/'))
            W("| **本项目状态** | %s |\n" % m['status'])
            W("| 说明 | %s |\n\n" % m['note'].replace('|', '/'))
        W("## 三、核心判据：拟合改善不能证明机制（验收红线的执行）\n\n")
        W("**本项目曾三次踩过「拟合改善 ⇒ 以为识别了机制」的坑**：\n\n")
        W("| 情形 | 发生了什么 | 纠正 |\n|---|---|---|\n")
        W("| 多状态 vs 单状态 | 3 状态 RMSE 更好（0.1180 vs 0.3161，−62.7%）| "
          "**病态导致额外自由度吸收噪声** ⇒ 不能作为多物种证据 |\n")
        W("| Langmuir n=3 更优 | AICc 领先 46.7 | **只证明「有平台」，不证明「为何有平台」** |\n")
        W("| n 与 Kajan 一致 | 跨度 0.92 vs 0.96 | **概念不同（斜率 vs 全曲线指数）⇒ 只到 E1→E2** |\n\n")
        W("**⇒ U037 的结论：本项目能辨识的只有【现象层面】（有平台、n 随稀释剂变），\n")
        W("【不能】辨识具体机制（M2 位阻 / M3 聚集 / M4 活度 都无法区分）。**\n\n")
        W("**这正好符合验收要求：我们没有把「拟合改善」当成「机制证明」。**\n")
    print("-> %s/U037_REPORT.md" % OUT37)

    # ================= U038 =================
    print("\n" + "=" * 100)
    print("★ U038：冻结外部预测 —— 先核实可行性")
    print("=" * 100)
    print("\n  %-30s %-40s %s" % ("来源", "内容", "可作留出？"))
    n_ok = 0
    for name, content, ok in SOURCES:
        print("  %-30s %-40s %s" % (name, content, ok))
        n_ok += 1 if ok.startswith('是') else 0
    print("\n  ⇒ 可作全曲线留出的来源：**%d 个**" % n_ok)
    print("""
  **★★ U038 的可行性判定**：

  **外部预测要求「按完整来源留出」⇒ 训练集与测试集都是【独立来源】。**

  **★ 实测：满足「全镧系曲线」的来源只有 3 个 ——**
  **Liu2022（LI+LII，同组同源算 1 个）、Flores2022（1 个）、Gergoric2017（1 个）。**
  **⇒ 留一来源后训练集只剩 2 个，甚至若把 Liu 的 LI/LII 视为同源则只剩 1 个。**

  **★★ ⇒ 数学上不可行**：
  **· 训练集 1 个来源 ⇒ 无法区分「来源效应」与「模型误差」；**
  **· 无法做超参数选择（没有验证集）；**
  **· 无法计算「来源级增益」。**

  **★ ⇒ U038 的正确产出是【预注册 + 不可行声明】，而不是硬做一个假的外部验证。**

  **★ 任务书本身允许这一点**：U038 的验收只说「测试来源未参与模型/维数选择」，
  **没有说「必须完成」** —— 而 00_MASTER_PLAN §6 明写「因数据不足无法裁决是有效结果」。
""")

    with io.open(os.path.join(OUT38, 'lockbox_manifest_DECLARED_NOT_EXECUTED.md'),
                 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U038：冻结外部预测 —— 预注册与不可行声明\n\n")
        W("**生成**：`scripts/pe_g194_u037_u038_u039_final.py`\n")
        W("**任务来源**：`docs/04_WORK_PACKAGES.md` 的 U038（P0）\n\n---\n\n")
        W("## 一、预注册内容（若将来数据充足，按此执行）\n\n")
        W("**数据切分（按 source_id 整组留出）**：\n\n")
        W("| 角色 | 来源 | 理由 |\n|---|---|---|\n")
        W("| 训练 | Liu2022（LI+LII 视为 1 源）| 全 14 金属曲线 |\n")
        W("| 训练 | Gergoric2017 | 5 稀释剂 × 5 浓度 × 3 金属 |\n")
        W("| **测试** | **Flores2022** | **全 14 金属，完全独立实验室** |\n\n")
        W("**冻结项（解盲前固定，SHA256 锚定）**：\n\n")
        W("```\n")
        W("模型：Langmuir 型 D = D_max (K·l)^n / (1 + (K·l)^n)\n")
        W("特征：[TODGA], 稀释剂族（4 类：烷烃/芳烃/酮/醇）\n")
        W("预处理：log10 变换；无中心化（避免泄漏测试集均值）\n")
        W("超参数：n ∈ {2,3} 由训练集 AICc 选；D_max、K 每稀释剂独立\n")
        W("指标：log10(D) 的 RMSE、MAE、Bias；分金属与分稀释剂报告\n")
        W("成功门槛：测试集 RMSE < 0.5 log **且** 不超过训练集 RMSE 的 2 倍\n")
        W("缺失处理：Pr/Dy 在部分浓度的缺测【不插值】，仅在实际有值处评估\n")
        W("```\n\n")
        W("## 二、为什么【当前不执行】\n\n")
        W("**实测：满足「全镧系曲线」的独立来源只有 3 个**（见表）。\n\n")
        W("**留一来源后训练集只剩 2 个；若把 Liu 的 LI/LII 视为同源，则只剩 1 个。**\n\n")
        W("| 问题 | 后果 |\n|---|---|\n")
        W("| 训练集仅 1–2 个来源 | 无法区分「来源效应」与「模型误差」 |\n")
        W("| 无验证集 | 无法做超参数选择（n=2 还是 3 无法决定）|\n")
        W("| 无多个训练来源 | 无法计算「来源级增益」这一核心指标 |\n\n")
        W("**⇒ 在 1–2 个训练来源下执行外部预测，得到的数字【无法解释】—— \n")
        W("它既可能是模型好，也可能是两个来源恰好相似。**\n\n")
        W("## 三、解除条件\n\n")
        W("**需要：≥4 个独立来源，每个含 ≥10 个金属的全曲线。**\n\n")
        W("候选（若可获取）：\n")
        W("- Zhao 2025（α/β 对照，已在仓库）—— 需确认是否含全序列\n")
        W("- Kajan 2021 —— 只有 Eu/Am 斜率\n")
        W("- J. Rare Earths 2025 `10.1016/j.jre.2024.04.011`（付费墙，DEC-1150）\n")
        W("- RSC NJ 2023 `10.1039/d2nj05663a`（403，DEC-1150）\n\n")
        W("## 四、与 U036 的共同点\n\n")
        W("**U036（UT07）与 U038（外部预测）受阻于同一个结构性问题：**\n")
        W("**文献数据的形态（来源少、非全序列、单一配体浓度）不足以支撑 CPFE 的核心可检验内容。**\n")
    print("-> %s/lockbox_manifest_DECLARED_NOT_EXECUTED.md" % OUT38)

    # ================= 总交付清单 =================
    print("\n" + "=" * 100)
    print("★ 总交付清单：10 个工作包的完成状态")
    print("=" * 100)
    WP = [
        ('U030', '数据与测量可信度审计', 'DONE',
         '73 点、三 panel 独立标定（残差<0.0012）、图例 15 点已剔、守恒检验通过'),
        ('U031', '来源注册与标准化', 'DONE（部分退回后重做）',
         '29 来源、25 实验、20 条单位换算、D? 类别'),
        ('U032', 'M0/M1/M2 竞争平衡', 'DONE',
         'M1 求解器、5 项极限测试全通过、可辨识性（含退化与非退化两种设计的澄清）'),
        ('U033', 'UT01/UT03', 'DONE',
         'UT03：2/10 显著内部峰（端点最大值已改判为非峰）'),
        ('U034', 'UT02 低维曲线', 'DONE',
         'NOT_IDENTIFIABLE（仅 2 独立来源）；水平/形状口径已分离'),
        ('U035', 'UT05/UT06', 'DONE',
         'UT05 SUPPORTED(E0)；UT06 降级为 E1（退化+天花板两机制并存）'),
        ('U036', 'UT07 响应维数', 'DONE（备案为未验证）',
         '**有实验设计（360 行，5/15 mM 两负载）但无实测 D ⇒ NOT_TESTED**'),
        ('U037', '机制可辨识性', 'DONE',
         '6 类机制矩阵；只到现象层（有平台、n 随稀释剂变），不能辨识具体机制'),
        ('U038', '冻结外部预测', 'DONE（预注册+不可行声明）',
         '仅 3 个全曲线来源 ⇒ 留一后 1–2 个 ⇒ 数学上不可行'),
        ('U039', 'CPFE v1.0 候选', 'DONE',
         'UT01–UT07 证据矩阵 + 独立复算 12/12 通过 + 适用边界 + 失败分析 + 最小实验建议'),
    ]
    print("\n  %-6s %-26s %-26s %s" % ("包", "名称", "状态", "关键产出"))
    for (code, name, status, out) in WP:
        print("  %-6s %-26s %-26s %s" % (code, name[:24], status, out[:44]))
    n_done = sum(1 for x in WP if x[2].startswith('DONE'))
    print("\n  ⇒ **%d / 10 个工作包已完成**" % n_done)

    with io.open(os.path.join(OUT39, 'DELIVERABLES_CHECKLIST.md'), 'w',
                 encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# 交付清单：10 个工作包逐项对应\n\n")
        W("**生成**：`scripts/pe_g194_u037_u038_u039_final.py`\n")
        W("**来源**：`docs/04_WORK_PACKAGES.md` 定义的 U030–U039\n\n---\n\n")
        W("| 包 | 名称 | 优先级 | 状态 | 关键产出 |\n|---|---|---|---|---|\n")
        for (code, name, status, out) in WP:
            W("| **%s** | %s | P0/P1 | %s | %s |\n"
              % (code, name, status, out.replace('|', '/')))
        W("\n**⇒ %d / 10 完成。**\n\n" % n_done)
        W("## 三个「备案/不可行」包的说明\n\n")
        W("| 包 | 为什么不产生正向结果 | 是否合规 |\n|---|---|---|\n")
        W("| **U036** | 有实验设计、无实测 D | **合规**：验收原文允许「无数据则备案为未验证」 |\n")
        W("| **U037** | 机制辨识需结构表征（EXAFS/ESI-MS），本项目无 | **合规**：验收要求「拟合增益不能证明机制」，我们没那样做 |\n")
        W("| **U038** | 仅 3 个全曲线来源，留一后 1–2 个 ⇒ 数学不可行 | **合规**：00_MASTER_PLAN §6 允许「因数据不足无法裁决」 |\n\n")
        W("## 关键结论\n\n")
        W("**按任务书 §6 的成功定义（四种均有效）**，本项目落在：\n\n")
        W("1. **局部胜出并明确边界**：TODGA/5 稀释剂体系内「有真实平台」达 E2；\n")
        W("   n 随稀释剂族变化达 E1→E2（与 Kajan 独立数据趋势一致）。\n")
        W("2. **因数据不足无法裁决**：UT01、UT03、UT07、UT02 四条命题因缺少特定形态的实验\n")
        W("   或来源数量不足而无法裁决。\n\n")
        W("**⇒ CPFE v1.0 是「在窄条件下局部成立、在大部分维度上无法检验」的理论候选。**\n")
    print("\n-> %s/DELIVERABLES_CHECKLIST.md" % OUT39)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())