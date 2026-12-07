# -*- coding: utf-8 -*-
import io

ROWS = [
("★★★ U055 T2 连续失败三次，每次错的都是【检验方法】不是模型",
 "v1 用无约束梯度检验有约束问题 ⇒ dG/dlnl = −1.17 ≠ 0；"
 "v2 G 写成 7 个独立变量但 l、h 由守恒唯一确定（自由度 3）⇒ 跑到违反配体守恒的点"
 "（lig_used = 0.039 vs L_T = 0.1）；v3 漏 −RTΣn 与硝酸根项两项。"
 "v3 精确诊断：理论 ∂G/∂m1a = RT·n1·(1−ln[NO₃]) = −0.733367，实测 −0.733244，吻合 0.02%。"
 "危险巧合：n1 = 硝酸根数 = 3 使两项恰好部分抵消（+7.4369 与 −8.1702 ⇒ −0.7334），"
 "若 n ≠ 3 误差会更大更难诊断。",
 "OBSERVED（三次误判）",
 "outputs/u055/U055_T2_RESOLUTION.md; outputs/u055/U055_GRADIENT_DECOMPOSITION.md; DEC-1454",
 "★★★ 三次误判"),

("★★★ U055 T1–T4 全部通过：最小两相 Gibbs 体系数值自洽",
 "G = Σn μ° + RT Σn(ln c − 1) − 3RT·ln[NO₃]·(m1o+m2o)，3 自由度 (m1a,m2a,HL)。"
 "T1 R1=R2=R3=0.0；T2 max|grad|=1.11e−4、ΔG=−1.221e−15、max rel=3.12e−8；"
 "T3 D1 rel=3.751e−16、D2 rel=3.824e−16；T4 D(L_T→0)=6.62e−17、dlnD/dln l=3.0000000000。"
 "T3 需对齐两定义差异：logK_app = logK_thermo + 3ln[NO₃]；"
 "ligand_acid(l)=K3·H_T·l/(1+K3·l)（CPFE 默认为 0）。"
 "T4 又踩「检验对象选错」坑：用 dlnD/dlnL_T 检验 ν 得 5.19≠3.0 误判 FAIL，"
 "但 ν 定义是 dlnD/dln l，大 L_T 时酸仍消耗配体（l/L_T=0.709）。",
 "OBSERVED（T1-T4全过）",
 "outputs/u055/U055_THERMO_FRAMEWORK.md; outputs/u055/U055_CONSISTENCY_TESTS.csv; DEC-1455",
 "★★★★ T1-T4全过"),

("★★★ U055 物理副产物：酸竞争消耗 92.9% 配体",
 "基线 L_T=0.1 M、H_T=3.0 M、[NO₃]=3.0 M：HL=9.287e−2 M ⇒ 92.9% 配体被质子占据；"
 "l=7.13e−3 M ⇒ 自由配体仅 7.1%。后果：①D 很小（~7e−5）；"
 "②配体浓度与酸度通过 K3 耦合 ⇒ 实验上不可分离；"
 "③改变 H_T 与 L_T 对 l 的影响高度共线 ⇒ 约束 U056 实验设计。",
 "OBSERVED（物理副产物）",
 "outputs/u055/U055_THERMO_FRAMEWORK.md; DEC-1456",
 "★★★★ 物理副产物"),

("★★★ U054 crossover 矛盾：Agent 2 与复核者【都错】，M1 本身也预言 crossover",
 "M1（单态）ln D_i = ln K_i + ν_i ln l 是直线，"
 "Δ = ln(K1/K2) + (ν1−ν2)ln l 必有唯一根 l* = exp[−ln(K1/K2)/(ν1−ν2)]。"
 "本基线 l* = 0.2636 M > L_T = 0.1 M ⇒ 窗口内两者都不 crossover ⇒ "
 "「有没有 crossover」判据不可用。"
 "正确判据——比值检验 R_i = (∂lnD_i/∂lnL_T)/(∂lnD_i/∂lnH_T)："
 "M1 实测 R₁=R₂=−1.07675288（相对差 6.1e−11）；"
 "M2 实测 R₁=−1.2270、R₂=−0.9906（相对差 1.9e−1）。"
 "关键优势：不需要 Type ①，只需两种扰动方向。",
 "OBSERVED（判据重建）",
 "outputs/u054/U054_CROSSOVER_RESOLUTION.md; scripts/u054/u054_ratio_test.py; DEC-1457",
 "★★★★★ 三方判据失效"),

("★★★ U057 NOT_TESTABLE 过强，修正为 APPROXIMATELY_TESTABLE",
 "原理由「0 个 Type ①」只对最强检验成立。U057 自己的 type_2 字段标 approximate_only，"
 "却在 summary 给 NOT_TESTABLE ⇒ 把「最强检验不可做」等同于「任何检验都不可做」。"
 "比值检验不需要 Type ①；1970 三元系（OSTI 4102449）有 Type ② + 酸度 0.35–0.9 M 可变"
 "⇒ 两方向都有。代价：仅 2 个金属 ⇒ R_i 只有 2 个值 ⇒ 功效极低；"
 "1970 年代 D 精度 5–10% ⇒ lnD 误差 0.05–0.1 vs M1/M2 的 R 差异 0.19 ⇒ 信噪比 2–4。"
 "⇒ 正确分级 APPROXIMATELY_TESTABLE，既非 NOT_TESTABLE 亦非 SUPPORTED。",
 "DERIVED（分级修正）",
 "outputs/u057/U057_CORRECTION_TESTABILITY.md; outputs/u057/U057_VERDICT.json; DEC-1458",
 "★★★★ 分级修正"),

("★★★ U056 负信息增益 bug：logdet 在秩亏时不可用",
 "症状：Design F 的 info_gain_logdet = −156.41（负信息增益数学上不可能）。"
 "根因：logdet 用绝对阈值 s>1e−10，FIM 尺度约 1e3；baseline 保留 14 项"
 "（最小奇异值 1.3e−16 < 阈值被截断），Design F 保留 28 项（最小 4.5e−9 > 阈值），"
 "其中 14 项是 1e−7 量级数值零，每项 log(1e−7)≈−16 ⇒ 合计 −224 ⇒ 假的负增益。"
 "更深问题：即使相对阈值，Design A 仍 −93.66，因秩 14→28 且新增方向极弱"
 "（σ_min/σ_max=1.1e−7）⇒ log det 在秩不同时根本不可比。"
 "正确指标：有效秩+谱比值。baseline 14/28(9.997e−1)；A 28/28(1.104e−7)；"
 "B 28/28(1.140e−2)；F 14/28(9.996e−1) ⇒ B 优于 A 但理由是条件数。",
 "OBSERVED（bug 修正）",
 "outputs/u056/U056_INFO_GAIN_BUG.md; outputs/u056/U056_INFO_GAIN_FIX.md; DEC-1459",
 "★★★★★ 指标误用"),

("★★★ U056 FIM 秩独立确认，但「2 个 C0 水平即可满秩」须加限定",
 "Lead 独立复核（scripts/u056/u056_verify.py，真实 CPFE 模型）："
 "单条件 14/28 ✅、双条件 28/28 ✅，与 U056 一致。"
 "但 U056 未提及：σ₁₅/σ₁=6.217e−7、σ₂₈/σ₁=1.540e−7，满秩只在 tol≤1e−8 成立"
 "（tol=1e−6 降回 14）。正确表述：「2 个 C0 水平在无噪声极限下可达满秩，"
 "但最弱方向 σ₂₈/σ₁=1.5e−7，实际需要 C0 跨度远大于 100 倍或配合 L_T 变化」。"
 "机理：lnD=logK+νln l，ln l 变化量 Δ 很小时 (logK,ν) 沿 δlogK+ln l·δν=0 近乎简并，"
 "条件数 ~1/Δ。",
 "DERIVED（限定补充）",
 "outputs/u056/U056_VERIFY_FIM_RANK.csv; scripts/u056/u056_verify.py; DEC-1460",
 "★★★★ 限定补充"),

("★★★ U051.2 Var(ν)/ν̄ 奇点：反例形式成立但物理不可达",
 "复核者反例 ν=[2,−2] ⇒ ν̄=0 ⇒ Var/ν̄=∞。但 ν 是配体数，"
 "中性配合物 ν=n≥1、自由金属 ν=0，负 ν 不对应任何配位化学物种 ⇒ 奇点不可达。"
 "关键发现：ν̄→0 本身不导致发散——对 ν=[0,3]：ν̄=3w₂、Var=9w₁w₂ ⇒ Var/ν̄=3w₁→0。"
 "精确判据：发散 ⟺ ν̄→0 且 Var↛0 ⟺ ν 变号。"
 "仍须硬断言：[2,3]→0.10 正常；[2,−2]→∞ 明显；[2,−0.1]→1.16 与正常同量级无法区分；"
 "[2,0.1]→0.86。已在 cpfe_multimetal.py __init__ 加三条硬断言。",
 "DERIVED（反例裁决）",
 "outputs/u051_2/U051_2_VARBAR_SINGULARITY.md; scripts/cpfe_multimetal.py; DEC-1461",
 "★★★★ 反例裁决"),

("★★★ 三类「验证工具的盲区」—— 方法论核心产出",
 "类型一测试覆盖不到 bug（U051.1）：Bug1 需高负载、Bug2 需多态，"
 "U045 测试用低负载+单态 ⇒ 都落盲区。类型二检验方法表达错约束（U055 三次）："
 "无约束梯度检验有约束问题、自由度算错、漏两项。"
 "类型三用了无定义指标（U056）：log det 在秩亏时是 −∞。"
 "共同点：都是验证工具的盲区，不是被验证对象的问题。"
 "检查清单：①测试覆盖 ②自由度 ③梯度 ④步长 ⑤指标定义域 "
 "⑥判据独有性（先算更简单模型是否也预言该现象）。",
 "DERIVED（方法论）",
 "outputs/u31/PLAN_U31_FINAL_REPORT.md 第8节; DEC-1462",
 "★★★★★★ 方法论核心"),

("★★★ PLAN U 3.1 总判定 PARTIALLY_SUPPORTED",
 "R1 修复 2 bug、rank=1 不变（PROVEN+COMPUTATIONALLY_SUPPORTED）；"
 "R2 rank(J)≤q、比值检验证实 M2（DERIVED）；R3 T1–T4 全过、酸耗 92.9%（COMPUTATIONALLY_SUPPORTED）；"
 "R4 单条件 14/28、双条件 28/28 但极弱（DERIVED）；"
 "R5 0 个 Type ①、修正为 APPROXIMATELY_TESTABLE（NOT_TESTED）；"
 "R6 绝对 K NOT_COMPUTABLE、δ(ln K)=3.19（NOT_COMPUTABLE）。"
 "不能说「CPFE 被验证」；只能说「数学基础被审计并修复，结构性预言未被推翻，"
 "但决定性实验检验仍缺失」。三个最重要的不知道：需要几个状态变量、"
 "分子尺度相对趋势是否可靠、活度系数影响。",
 "DERIVED（总判定）",
 "outputs/u31/PLAN_U31_FINAL_REPORT.md; outputs/u31/PLAN_U31_FINAL_VERDICT.json; DEC-1463",
 "★★★★★★ 总判定"),
]

lines = []
for i, (title, body, status, ev, stars) in enumerate(ROWS, start=929):
    txt = "| C%d | %s —— %s | %s | %s | %s |" % (i, title, body, status, ev, stars)
    txt = txt.replace("\n", " ")
    lines.append(txt)

with io.open('EVIDENCE_LEDGER.md', 'a', encoding='utf-8', newline='\n') as f:
    for ln in lines:
        f.write(ln + "\n")

print("appended %d ledger rows (C929 .. C%d)" % (len(ROWS), 928 + len(ROWS)))
