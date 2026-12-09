# -*- coding: utf-8 -*-
"""
u32_build_claim_matrix.py — 构建 CLAIM_EVIDENCE_MATRIX.csv（不虚报）
=====================================================================================
CALIBER_CARD
  C  Context      : PLAN U 3.2 §6 要求交付 `CLAIM_EVIDENCE_MATRIX.csv`，
                    且要求「输出实际样本数、独立来源数、测试数、计算完成数、
                    被拒绝的结论，不以文件数量代替研究进展」。
                    ★ 本脚本把本轮**所有可核验的结论**逐条列出，
                    每条带证据定位、可执行命令、数据/代码 SHA、证据等级。
  A  Assumption   : 无（只汇总已存在的产出）。
  L. Limitation   : ①证据等级由 Lead 判定，Reviewer 可能不同意；②未含 Reviewer 结论。
  I  Input        : outputs/u059..u064, outputs/u061..u063 的 Lead 产出
  B  Bounds       : 只写 outputs/u32/
  E  Expectation  : 每条结论有 status 与 evidence_grade，且禁止跨维度升级。
  R  Reproduce    : python scripts/u32/u32_build_claim_matrix.py
"""
import csv
import io
import os

OUT = os.path.join('outputs', 'u32')

# 证据等级词表（严格按 ACCEPTANCE.md）
# PROVEN / DERIVED / SYNTHETIC / COMPUTATIONALLY_SUPPORTED /
# EXPERIMENTALLY_SUPPORTED / DESCRIPTIVE / EXPLORATORY / NOT_TESTED /
# NOT_IDENTIFIABLE / BLOCKED_BY_DESIGN / BLOCKED_BY_DATA / UNCERTAIN / REFUTED

CLAIMS = [
    # id, claim, status, evidence_grade, evidence_path, command, assumption, caveat
    ('C32-01',
     'M01: rank(J)>q => 完全中介不成立（逆否成立）；但反向不成立',
     'REFUTED_AS_BICONDITIONAL', 'PROVEN',
     'outputs/u059/LEAD_CORE_COUNTEREXAMPLES.csv; outputs/u059/CORRECTION_MATRIX.csv',
     'python scripts/u059/u059_lead_core_counterexamples.py',
     'J = AB + C，A=m×q, B=q×p',
     '构造性反例：C=AB（非零但仍外积）=> J=2AB，rank 仍 ≤ q'),

    ('C32-02',
     'M02: rank 1 不代表各向同性；各金属响应幅度可差数倍',
     'REFUTED', 'PROVEN',
     'outputs/u059/LEAD_CORE_COUNTEREXAMPLES.csv',
     'python scripts/u059/u059_lead_core_counterexamples.py',
     'J = ν ⊗ du',
     '实测响应范数比 max/min = 1.95；零响应时 rank=0 而非 1'),

    ('C32-03',
     'M03: crossover 不是 M1/M2 独有；单态 M1 也有唯一正交点',
     'REFUTED', 'PROVEN',
     'outputs/u059/LEAD_CORE_COUNTEREXAMPLES.csv',
     'python scripts/u059/u059_lead_core_counterexamples.py',
     'ν1 ≠ ν2 时 l* = exp[−ΔlnK/Δν]',
     '本基线 l*=0.2636 > L_T=0.1 => 窗口内两者都不 crossover'),

    ('C32-04',
     'M04: rank 1 只说明不能拒绝 M1，不证明 M1（M2 可退化为 rank 1）',
     'REFUTED_AS_SUFFICIENT', 'PROVEN',
     'outputs/u059/LEAD_CORE_COUNTEREXAMPLES.csv',
     'python scripts/u059/u059_lead_core_counterexamples.py',
     'M2 在 m=cν, b=a/c 时退化为 2ν⊗a',
     '需要非零且独立的二阶子式才能拒绝'),

    ('C32-05',
     'M06: ν=[0,3] 时 Var/ν̄ = 3w₁ → 3（w₁→1），不是 0',
     'REFUTED', 'PROVEN',
     'outputs/u059/LEAD_CORE_COUNTEREXAMPLES.csv; outputs/u051_2/U051_2_VARBAR_SINGULARITY.md',
     'python scripts/u059/u059_lead_core_counterexamples.py',
     'ν̄=3w₂, Var=9w₁w₂ => Var/ν̄=3w₁；上界 Var/ν̄ ≤ ν_max−ν̄',
     'U3.1 的「→0」是错误断言，已加勘误章节'),

    ('C32-06',
     'M07: L_T=0 时 C_aq=C0, C_org=0（金属不得凭空清零）',
     'REFUTED', 'PROVEN',
     'outputs/u059/CORRECTION_MATRIX.csv; outputs/u059/U059_LEAD_ACCEPTANCE.md',
     'python scripts/u059/u059_math_audit.py',
     '守恒 C_aq+θC_org=C0',
     '若存在 ν=0 有机物种需另定义极限'),

    ('C32-07',
     'M08: 秩不同时 logdet 不可比；非嵌套设计可出现负增益',
     'REFUTED', 'PROVEN',
     'outputs/u059/LEAD_CORE_COUNTEREXAMPLES.csv',
     'python scripts/u059/u059_lead_core_counterexamples.py',
     '仅固定正定先验 + 嵌套新增时 ΔF ≥ 0',
     '20 次独立抽样中 7 次负增益，范围 [−1.74, 1.25]'),

    ('C32-08',
     'M01–M12 全部纠错条目已裁决并通过回归测试（12 PASS / 0 FAIL / 0 ERROR）',
     'COMPLETE', 'COMPUTATIONALLY_SUPPORTED',
     'outputs/u059/REGRESSION_RESULTS.csv; outputs/u059/U059_LEAD_ACCEPTANCE.md',
     'python scripts/u059/u059_math_audit.py',
     '需 PYTHONIOENCODING=utf-8',
     '★ 原始交付为 9 PASS/3 ERROR/1 FAIL，Lead 修了缺 brentq 导入 + FD 步长固定'),

    ('C32-09',
     'ρ* = 0.9508：若 σ=7.9 kJ/mol 且各金属相等，要让 σ(ΔlnK)≤1 需 ρ≥0.9508',
     'DERIVED', 'DERIVED',
     'outputs/u061/LEAD_RHO_THRESHOLD.md',
     'python scripts/u061/u061_lead_rho_threshold.py',
     'σ(Δ)=σ·sqrt(2(1−ρ))；T=298.15K',
     '解析解 0.950767，数值求根 0.950767281250，差 0.0e+00。★ 这是敏感性阈值，不是实测'),

    ('C32-10',
     '「相对选择性比绝对 K 更可预测」【无条件时不成立】：ρ=0 时相对误差是绝对的 1.415 倍',
     'REFUTED_AS_UNCONDITIONAL', 'COMPUTATIONALLY_SUPPORTED',
     'outputs/u061/LEAD_RELATIVE_VS_ABSOLUTE.md',
     'python scripts/u061/u061_lead_relative_vs_absolute.py',
     '蒙特卡洛 n=20000，5 金属',
     'ρ=0 时方向准确率仅 57%；只有 ρ>0.5 才有精度优势；ρ=0.99 才达 90%'),

    ('C32-11',
     '配体浓度梯度显著优于金属进料梯度（等跨度下好 5288–3.1e8 倍）',
     'DERIVED', 'COMPUTATIONALLY_SUPPORTED',
     'outputs/u062/LEAD_FAIR_COMPARISON.csv; outputs/u062/LEAD_DESIGN_COMPARISON_SUPPLEMENT.csv',
     'python scripts/u062/u062_lead_fair_comparison.py',
     '真实 CPFE 模型，14 金属，M1 单态，σ=0.1',
     '机制：C0 只能让 l 下降且有上界；L_T 是 l 的直接控制变量'),

    ('C32-12',
     'C0 无法让自由配体 l 上升（只能下降）；L_T 1.5× 即可让 l 上升 50%',
     'DERIVED', 'COMPUTATIONALLY_SUPPORTED',
     'outputs/u062/LEAD_FAIR_COMPARISON.csv',
     'python scripts/u062/u062_lead_fair_comparison.py',
     '同上',
     'brentq 求解「l 上升 50% 所需 C0」失败，属物理上界而非数值问题'),

    ('C32-13',
     '1970 资料 OSTI 4102449 真实存在且元数据吻合（U057 不是伪造）',
     'VERIFIED', 'DESCRIPTIVE',
     'outputs/u060/U060_SOURCE_PROVENANCE.md',
     'python scripts/u060/u060_lead_source_provenance_audit.py',
     '文件在仓库外 ../scihub/',
     '3,752,649 字节 ✅；133 页 ✅；SHA256=3ed2426...；2/2 引用命中'),

    ('C32-14',
     'Table 8 直接给出逐金属浓度 => D 可直接算，不需从 Y_T/β 反推',
     'DESCRIPTIVE', 'DESCRIPTIVE',
     'outputs/u060/U060_OCR_ATTEMPT_AND_BLOCKER.md',
     'python scripts/u060/u060_lead_parse_table8.py',
     '第 82 页',
     '★ 但 OCR 解析失败（11 处噪声，列错位）=> 标 BLOCKED_BY_OCR'),

    ('C32-15',
     '1970 酸度扫描【单独】无法区分 M1/M2（设计维度不足，与噪声无关）',
     'NEGATIVE_RESULT', 'COMPUTATIONALLY_SUPPORTED',
     'outputs/u060/POWER_SIMULATION.csv; outputs/u060/DESIGN_SUPPORT.csv',
     'python scripts/u060/u060_lead_power_simulation.py',
     '合成数据，9 个 HCl 水平，3 金属',
     'σ=0.01 时功效仅 0.103；根因 corr(ln l, ln H)=−0.999675，条件数 3.09e3'),

    ('C32-16',
     'DGA 与 D2EHPA 共享「热力学原理」但【不共享】反应或参数',
     'DERIVED', 'DERIVED',
     'outputs/u063/LEAD_CROSS_FAMILY_SHARING.csv',
     'python scripts/u063/u063_lead_cross_family.py',
     'm 与 s 是家族特征；K 的金属依赖部分是金属特征',
     '可证伪判据：若 m 或 s 出现金属专属显著变化 => 需按金属分别建模'),

    ('C32-17',
     'logK 与 1/r 近似线性（R²=0.993）',
     'SYNTHETIC', 'SYNTHETIC',
     'outputs/u063/LEAD_CROSS_FAMILY_SHARING.md',
     'python scripts/u063/u063_lead_cross_family.py',
     '★ 数据是我用线性公式构造的',
     '★ 自证循环，不构成证据。真实检验需文献逐金属 logK（未做）'),

    ('C32-18',
     'Agent 模型：所有非 Lead 成员（含 Reviewer）使用 DeepSeek V4.1 Flash',
     'VERIFIED', 'DESCRIPTIVE',
     'outputs/u32/AGENT_REGISTRY.json',
     'read ~/.dsh/dsh-team-conductor/teams/session-0a520c9c-*.json',
     '侧车 roster 为权威记录',
     '★ 侧车记 aiclub/deepseek-v4.1-flash；team_overview 显示 workbuddy-global 别名，已记录差异'),

    ('C32-19',
     'U3.1 的 U051_2 报告「Var/ν̄ → 0」是错误陈述',
     'REFUTED', 'PROVEN',
     'outputs/u051_2/U051_2_VARBAR_SINGULARITY.md（勘误章节）',
     'python scripts/u059/u059_lead_core_counterexamples.py',
     'ν=[0,3]',
     '已加勘误但不覆盖原文（保留历史）'),

    ('C32-20',
     'U059 原始交付含 3 个未执行的测试（ERROR）与 1 个假 FAIL，Agent 未汇报',
     'FINDING', 'DESCRIPTIVE',
     'outputs/u059/U059_LEAD_ACCEPTANCE.md',
     'python scripts/u059/u059_math_audit.py',
     'Lead 验收时发现',
     '3 ERROR = 缺 brentq 导入；1 FAIL = FD 固定步长（h=1e-2 时 rel=2.2e−5，改善 575 倍）'),

    # ★★★ 以下三条是【撤回后的状态】，必须固化在脚本里，
    #     否则每次重建都会被覆盖掉（这是 Lead 2026-12-08 实际遇到的 bug）。
    ('C32-21',
     'RETRACTED: D01/EHEHPA 曾被声称拒绝 rank-1（该结论已撤回）',
     'RETRACTED', 'RETRACTED',
     'outputs/u32/MAJOR_FINDING_D01_RANK_TEST.md（顶部撤回声明）; '
     'outputs/u060/D01_RANK_TEST_STRICT.csv; outputs/u32/REVIEW_INDEX.json',
     'python scripts/u060/u060_lead_rank_test_strict.py',
     '需要 pH 区间重叠 + ≥2 共同金属',
     '撤回原因：三个浓度水平（0.0236/0.5/1.0 M）的 pH 区间不重叠'
     '（+0.45..+0.91 vs −0.48..0.00 vs −0.60..0.00），且来自不同来源图。'
     '严格重做后 4 个候选组全部不合格（共同金属 0 或 1）。'
     '最早结论（拒绝 rank-1）不成立。'
     ' ★ 2026-12-08 独立复核确认：Reviewer 独立报告三区间'
     '（0.45-0.91 / -0.48-0.00 / -0.60-0.00）不重叠，明确结论「Lead 撤回正确」；'
     'Lead 重算六端点完全一致。'),

    ('C32-22',
     'RETRACTED: D01 曾被认为提供二维支持（条件数 6.16）',
     'RETRACTED', 'RETRACTED',
     'outputs/u062/D01_GRADIENT_CHECK.csv; outputs/u060/D01_STRICT_SUPPORT.csv',
     'python scripts/u060/u060_lead_d01_strict_support.py',
     'corr 度量共线性',
     '撤回原因：corr(ln[L_T], pH)=+0.130 是在拼接后的数据集上算的。'
     '底层 pH 区间不重叠，低相关性是拼接假象而非真正正交。'),

    ('C32-23',
     '仓库内真正的独立实验数据集数量：1 个（D01），而非 12 个',
     'CORRECTION', 'DESCRIPTIVE',
     'outputs/u062/TYPE3_RECOUNT.md; outputs/u062/SCAN_INVENTORY.csv',
     'python scripts/u062/u062_lead_recount_type3.py',
     '按数据血缘分类',
     'Lead 先前报「12 个配体梯度数据集」是高估：6 个项目元数据、'
     '3 个 D01 派生表、2 个已废弃、1 个真实测量（D01）。'
     'Agent 的「Type 3 = BLOCKED_BY_DATA」结论对，但它给的理由'
     '（「没有配体浓度列」）错——D01 有 18 个浓度水平。'),
]

BLOCKED = [
    ('B32-01', 'G60 原始逐金属 D', 'BLOCKED_BY_OCR',
     'Table 8 OCR 解析失败：11 处噪声，列错位累积。不用猜测填补。'),
    ('B32-02', 'G64-R 响应维数验证', 'BLOCKED_BY_DESIGN',
     '酸度扫描只提供一个方向；二阶子式检验需两个独立方向。'),
    ('B32-03', 'G64-E 相对自由能验证', 'BLOCKED',
     'G61 未完成 + 误差相关性 ρ 未知。'),
    ('B32-04', 'G64-I 条件迁移验证', 'BLOCKED',
     '缺独立未见来源。'),
    ('B32-05', '7.9 kJ/mol 的量定义', 'NOT_VERIFIED',
     'U058 未说明是标准差/RMSE/上界；结论差别巨大（需 ρ 0.5569~0.9508）。'),
    ('B32-06', '误差协方差 ρ 的实测值', 'NOT_IDENTIFIABLE',
     '无可靠独立基准，只能做敏感性分析。'),
    ('B32-07', 'Type ① 金属进料扰动数据', 'BLOCKED_BY_DATA',
     '仓库内 0 个数据集。'),
    ('B32-08', 'HPC / DFT 计算', 'NOT_STARTED',
     '未确认可用性与授权；未提交任何生产作业。'),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, 'CLAIM_EVIDENCE_MATRIX.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['claim_id', 'claim', 'status', 'evidence_grade',
                    'evidence_path', 'reproduce_command', 'assumption',
                    'caveat', 'reviewed_by', 'review_verdict'])
        for c in CLAIMS:
            w.writerow(list(c) + ['', ''])
    print("-> %s (%d claims)" % (p, len(CLAIMS)))

    p2 = os.path.join(OUT, 'BLOCKERS.csv')
    with io.open(p2, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['blocker_id', 'item', 'status', 'reason'])
        for b in BLOCKED:
            w.writerow(list(b))
    print("-> %s (%d blockers)" % (p2, len(BLOCKED)))

    # 统计
    from collections import Counter
    print("\n  证据等级分布: %s"
          % dict(Counter(c[3] for c in CLAIMS)))
    print("  状态分布: %s"
          % dict(Counter(c[2] for c in CLAIMS)))
    print("  阻塞分布: %s"
          % dict(Counter(b[2] for b in BLOCKED)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
