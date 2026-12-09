# -*- coding: utf-8 -*-
import io

DECS = [
("U055 的 T2 一致性检验【连续失败三次】，每一次错的都是【检验方法】而不是【模型】",
 "★★★ 三次失败：**v1** 用【无约束梯度】检验【有约束问题】 ⇒ dG/dlnl = −1.17 ≠ 0（应为 0）；"
 "**v2** G 写成 7 个【独立变量】，但 l 与 h 由守恒【唯一确定】（自由度只有 3）"
 " ⇒ 优化器跑到违反配体守恒的点（lig_used = 0.039 vs L_T = 0.1）；"
 "**v3** G 表达式漏了【两项】—— −RT Σ n_s 与【硝酸根储库项】。"
 "★★ v3 的精确诊断：理论 ∂G/∂m1a = RT·n1·(1 − ln[NO₃]) = −0.733367；"
 "实测 −0.733244 ⇒ 吻合 0.02%。"
 "★★★ 【危险的巧合】：因 n1 = 硝酸根数 = 3，两项【恰好部分抵消】"
 "（+n·RT = +7.4369 与 −n·RT·ln3 = −8.1702，合计 −0.7334），"
 "所以 v3 的残留看起来「像只有硝酸根项」。若 n ≠ 3，误差会更大且更难诊断。",
 "outputs/u055/U055_T2_RESOLUTION.md; outputs/u055/U055_GRADIENT_DECOMPOSITION.md; "
 "scripts/u055/u055_t2_final.py; scripts/u055/u055_grad_decompose.py",
 "★★★★★ 三次误判"),

("U055 的 T1–T4 全部通过：最小两相 Gibbs 体系数值自洽",
 "★★★ 自由能（3 自由度，独立变量 (m1a, m2a, HL)）："
 "G = Σ_s n_s μ°_s + RT Σ_s n_s(ln c_s − 1) − 3RT·ln[NO₃]·(m1o + m2o)。"
 "**T1 反应闭合** R1 = R2 = R3 = 0.0（机器精度）✅；"
 "**T2 G 最小化** max|grad| = 1.11e−4，ΔG = −1.221e−15 kJ/mol，max rel = 3.12e−8 ✅；"
 "**T3 与 CPFE 一致** D1 rel = 3.751e−16，D2 rel = 3.824e−16 ✅；"
 "**T4 极限行为** D(L_T→0) = 6.62e−17，dlnD/dln l = 3.0000000000（精确 = ν）✅。"
 "★★ T3 需要对齐两个定义差异：①标准态 logK_app = logK_thermo + 3ln[NO₃]；"
 "②酸消耗 ligand_acid(l) = K3·H_T·l/(1+K3·l)（CPFE 默认为 0）。"
 "★★ T4 又踩了一次「检验对象选错」的坑：最初用 dlnD/dlnL_T 检验 ν 得 5.19 ≠ 3.0 ⇒ 误判 FAIL；"
 "但 ν 的定义是 dlnD/dln l，不是对 L_T。大 L_T 时酸仍消耗配体（l/L_T = 0.709），两个斜率本来就不同。",
 "outputs/u055/U055_THERMO_FRAMEWORK.md; outputs/u055/U055_CONSISTENCY_TESTS.csv; "
 "scripts/u055/u055_minimal_system.py",
 "★★★★ T1-T4全过"),

("U055 的物理副产物：酸竞争消耗 92.9% 的配体",
 "★★★ 基线（L_T = 0.1 M，H_T = 3.0 M，[NO₃] = 3.0 M）："
 "HL = 9.287e−2 M ⇒ 92.9% 的配体被质子占据；l = 7.13e−3 M ⇒ 自由配体只有 7.1%。"
 "★★ 后果：① D 很小（~7e−5）；②「配体浓度」和「酸度」通过 K3 耦合 ⇒ 实验上不可分离；"
 "③ 改变 H_T 与改变 L_T 对 l 的影响高度共线 ⇒ 直接约束 U056 的实验设计。",
 "outputs/u055/U055_THERMO_FRAMEWORK.md",
 "★★★★ 物理副产物"),

("U054 的 crossover 矛盾：Agent 2 与复核者【都错】，因为 M1 本身也预言 crossover",
 "★★★ 矛盾：Agent 2 说「crossover ⇒ M2 被证伪」；复核者说「crossover ⇒ 支持 M2、证伪 M1」。"
 "★★ 两者都错，因为 M1（单态）ln D_i = ln K_i + ν_i ln l 是直线，"
 "Δ = ln(K1/K2) + (ν1−ν2)·ln l 必有唯一根 l* = exp[−ln(K1/K2)/(ν1−ν2)]。"
 "★ 本基线实测 l* = 0.2636 M > L_T = 0.1 M ⇒ 窗口内两者都不 crossover ⇒ "
 "「有没有 crossover」作为判据不可用（不是谁对谁错的问题）。"
 "★★★ 正确的判据 —— 比值检验：R_i = (∂lnD_i/∂lnL_T) / (∂lnD_i/∂lnH_T)。"
 "M1：R_i = A/B ⇒ 与 i 无关；实测 R₁ = R₂ = −1.07675288，相对差 6.1e−11；"
 "M2：R_i = ν_i A/(ν_i B + m_i) ⇒ 随 i 变；实测 R₁ = −1.2270、R₂ = −0.9906，相对差 1.9e−1。"
 "★★ 这个判据的关键优势：不需要 Type ①（金属进料扰动），只需两种扰动方向。",
 "outputs/u054/U054_CROSSOVER_RESOLUTION.md; scripts/u054/u054_ratio_test.py; "
 "outputs/u054/U054_THEORY.md（已修正）",
 "★★★★★ 三方判据失效"),

("U057 的 NOT_TESTABLE【过强】，修正为 APPROXIMATELY_TESTABLE",
 "★★★ 原结论 NOT_TESTABLE，理由「0 个数据集含 Type ①（金属进料扰动）」。"
 "★★ 矛盾：U057 自己的 type_2 字段标着 approximate_only，却在 summary 里给 NOT_TESTABLE ⇒ "
 "把「最强检验不可做」等同于「任何检验都不可做」。"
 "★★★ 修正理由：比值检验（见 DEC-1457）不需要 Type ①，只需两种扰动方向。"
 "1970 三元系数据（OSTI 4102449）有 Type ②（组成）+ 可变酸度（0.35–0.9 M）⇒ 两个方向都有。"
 "★ 但必须诚实标注代价：只有 2 个金属（Sm/Nd）⇒ R_i 只有 2 个值 ⇒ 功效极低；"
 "1970 年代 D 精度 5–10% ⇒ lnD 误差 0.05–0.1，而 M1/M2 的 R 差异是 0.19 ⇒ 信噪比 2–4，勉强可分。"
 "★★ ⇒ 正确分级 APPROXIMATELY_TESTABLE（判据可算，功效不足以下结论）。"
 "既不是 NOT_TESTABLE（过严），也不是 SUPPORTED（过宽）。",
 "outputs/u057/U057_CORRECTION_TESTABILITY.md; outputs/u057/U057_VERDICT.json（已修正）",
 "★★★★ 分级修正"),

("U056 的「负信息增益」bug：logdet 在秩亏时不可用",
 "★★★ 症状：Design F 的 info_gain_logdet = −156.41（负信息增益，数学上不可能）。"
 "★★ 根因：logdet 用绝对阈值 s > 1e−10，而 FIM 尺度约 1e3："
 "baseline 保留 14 项（最小奇异值 1.3e−16 < 阈值，被截断）；"
 "Design F 保留 28 项（最小 4.5e−9 > 阈值），其中 14 项是 1e−7 量级的数值零，"
 "每项贡献 log(1e−7) ≈ −16 ⇒ 合计 −224。"
 "⇒「保留更多项」反而让 logdet 更小 ⇒ 假的负增益。"
 "★★★ 更深的问题：即使改用相对阈值，Design A 仍给出 −93.66，"
 "因为其秩从 14 增到 28，而新增方向极弱（σ_min/σ_max = 1.1e−7）。"
 "⇒ log det 在秩不同时根本不可比。"
 "★★ 正确的替代指标：有效秩 + 谱比值。用它们重算："
 "baseline 14/28（9.997e−1）；A 金属进料 28/28（1.104e−7）；"
 "B 配体浓度 28/28（1.140e−2）；F 竞争 14/28（9.996e−1）。"
 "⇒「B 优于 A」仍成立，但理由是条件数，不是 logdet。",
 "outputs/u056/U056_INFO_GAIN_BUG.md; outputs/u056/U056_INFO_GAIN_FIX.md; "
 "scripts/u056/u056_info_gain_fix.py",
 "★★★★★ 指标误用"),

("U056 的 FIM 秩结论【独立确认】，但「2 个 C0 水平即可满秩」必须加限定",
 "★★★ 独立复核（scripts/u056/u056_verify.py，用真实 CPFE 模型）："
 "单条件有效秩 14/28 ✅（与 U056 一致）；双条件有效秩 28/28 ✅（与 U056 一致）。"
 "★★ 但发现 U056 未提及的关键限定：σ₁₅/σ₁ = 6.217e−7；σ₂₈/σ₁ = 1.540e−7；"
 "满秩只在 tol ≤ 1e−8 成立（tol = 1e−6 时降回 14）。"
 "⇒ 这 14 个「新增」方向在数值上只比零大一点点。"
 "★★★ 正确的表述：❌「2 个 C0 水平即可满秩」；"
 "✅「2 个 C0 水平在无噪声极限下可达满秩，但最弱方向 σ₂₈/σ₁ = 1.5e−7，"
 "实际需要 C0 跨度远大于 100 倍（或配合 L_T 变化）才能稳健辨识」。"
 "★ 物理机理：lnD = logK + ν ln l，当 ln l 变化量 Δ 很小时，"
 "(logK, ν) 沿 δlogK + ln l·δν = 0 方向近乎简并，条件数 ~ 1/Δ。",
 "outputs/u056/U056_VERIFY_FIM_RANK.csv; scripts/u056/u056_verify.py",
 "★★★★ 限定补充"),

("U051.2：Var(ν)/ν̄ 奇点 —— 复核者的反例【形式成立但物理不可达】",
 "★★★ 复核者反例：ν = [2, −2] ⇒ ν̄ = 0 ⇒ Var/ν̄ = ∞。"
 "★★ 化学可达性：ν_{j,s} 是物种 s 携带的配体数。中性配合物 ML_n ⇒ ν = n ≥ 1；"
 "自由金属 M³⁺ ⇒ ν = 0；负 ν 意味着「该物种释放配体」——不对应任何配位化学物种。"
 "⇒ 在本项目设定下 ν ≥ 0 且至少一个 ν > 0 ⇒ ν̄ > 0 ⇒ 奇点不可达。"
 "★★★ 关键发现：ν̄ → 0 本身不导致发散。对 ν = [0, 3]："
 "ν̄ = 3w₂，Var = 9w₁w₂ ⇒ Var/ν̄ = 3w₁ → 0（不发散！）。"
 "精确判据：Var/ν̄ 发散 ⟺ ν̄ → 0 且 Var ↛ 0 ⟺ ν 变号。"
 "★★ 为什么仍要加硬断言：[2,3] 时 Var/ν̄ = 0.10（正常）；[2,−2] 时 ∞（明显）；"
 "[2,−0.1] 时 1.16（与正常值同量级，无法区分）；[2,0.1] 时 0.86（正常全正）。"
 "⇒ 轻微负 ν 产生的错误量级与正常值无法区分 ⇒ 必须硬失败。"
 "★ 已实现：cpfe_multimetal.py 的 __init__ 加三条断言（非有限值、非负、至少一个为正）。",
 "outputs/u051_2/U051_2_VARBAR_SINGULARITY.md; scripts/u051_2/u051_2_varbar_singularity.py; "
 "scripts/cpfe_multimetal.py（已加断言）",
 "★★★★ 反例裁决"),

("三类「验证工具的盲区」—— 本项目最有价值的方法论产出",
 "★★★ 本项目识别出三类系统性错误模式，每一类都有具体案例："
 "**类型一：测试覆盖不到 bug**（U051.1）——两个 CPFE bug 躲过 U045 的 9.8e−10 测试："
 "Bug 1 需高负载（测试用低负载），Bug 2 需多态（测试用单态）。"
 "⇒ 教训：「有限差分验证只证明所测点上正确」。"
 "**类型二：检验方法表达错了约束**（U055，三次）——v1 用无约束梯度检验有约束问题；"
 "v2 自由度算错；v3 漏两项。⇒ 教训：「一致性检验只证明检验方法正确时有效」；"
 "更狠：「步长不当时，连『所测点』都不是真的」。"
 "**类型三：用了在该情形下无定义的指标**（U056）——log det 在秩亏时是 −∞，"
 "截断求和等于人为赋了有限值。⇒ 教训：「log det 只在满秩时有意义」；"
 "「负信息增益 = 数学上不可能的 bug」。"
 "★★★ 三者的共同点：都是「验证工具的盲区」，而不是「被验证对象的问题」。"
 "★★ 可操作检查清单：①测试覆盖 ②自由度 ③梯度 ④步长 ⑤指标定义域 ⑥判据独有性"
 "（把某现象当「判决性证据」前，先算更简单的模型是否也预言它）。",
 "outputs/u31/PLAN_U31_FINAL_REPORT.md 第8节; outputs/u31/PLAN_U31_LIMITATIONS.md 第7节",
 "★★★★★★ 方法论核心"),

("PLAN U 3.1 总判定：PARTIALLY_SUPPORTED —— 数学可靠但决定性实验检验缺失",
 "★★★ 六项交付的判定：R1 CPFE 重审——发现并修复 2 个 bug，rank=1 不变"
 "（PROVEN + COMPUTATIONALLY_SUPPORTED）；R2 多态秩理论——rank(J) ≤ q，"
 "比值检验证实 M2 独立预测力（DERIVED）；R3 统一 Gibbs——T1–T4 全过，"
 "酸消耗 92.9% 配体（COMPUTATIONALLY_SUPPORTED）；R4 可辨识性——单条件 14/28，"
 "双条件 28/28 但极弱（DERIVED）；R5 独立数据——0 个 Type ①，"
 "修正为 APPROXIMATELY_TESTABLE（NOT_TESTED）；R6 分子桥——绝对 K NOT_COMPUTABLE，"
 "δ(ln K) = 3.19（NOT_COMPUTABLE）。"
 "★★★ 不能说：「CPFE 模型被验证了」。"
 "★★★ 只能说：「CPFE 的数学基础被审计并修复，其核心结构性预言（rank = 1）未被推翻，"
 "但决定性的实验检验仍缺失。」"
 "★★ 三个最重要的「不知道」：①需要几个状态变量（数据不存在）；"
 "②分子尺度相对趋势是否可靠（误差结构未分解）；③活度系数的影响（未建模）。",
 "outputs/u31/PLAN_U31_FINAL_REPORT.md; outputs/u31/PLAN_U31_FINAL_VERDICT.json; "
 "outputs/u31/PLAN_U31_LIMITATIONS.md",
 "★★★★★★ 总判定"),
]

lines = []
for i, (title, body, evidence, stars) in enumerate(DECS, start=1454):
    txt = "| DEC-%d | 【%s】%s | `%s` | %s 已记录（2026-12-08） |" % (
        i, title, body, evidence, stars)
    txt = txt.replace("\n", " ")
    lines.append(txt)

with io.open('DECISIONS.md', 'a', encoding='utf-8', newline='\n') as f:
    f.write("\n")
    for ln in lines:
        f.write(ln + "\n\n")

print("appended %d DEC entries (DEC-1454 .. DEC-%d)" % (len(DECS), 1453 + len(DECS)))
