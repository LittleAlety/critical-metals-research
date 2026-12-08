# -*- coding: utf-8 -*-
"""u32_record_ledger.py — 把 PLAN U 3.2 的成果登记进项目台账"""
import io
import re

DECS = [
("PLAN U 3.2 启动：冻结基线 + 6 工作包 + 1 Reviewer，M01–M12 全部裁决",
 "★★★ 基线：远端 `3a71d24` / tree `0bc72b2`（`git ls-remote` 实测确认仍是最新）。"
 "DEC 1463 条无缺口；台账 944 行 / 938 唯一 / 6 处冲突（C457–C461、C552，均已标重复）。"
 "★★★ **M01–M12 全部裁决**：M01 `rank>q ⇒ 直接项存在`（逆否成立，反向不成立）；"
 "M02 秩 1 非各向同性（响应范数差 1.95 倍）；M03 crossover 非 M2 独有（单态 M1 有交点 l*=0.2636）；"
 "M04 rank 1 只说明不能拒绝 M1（M2 可退化为 2ν⊗a）；M05 固定 L_T 使 R(L,H) 不可算；"
 "**M06 `Var/ν̄ = 3w₁ → 3`（w₁→1），不是 0**；M07 完整 F_u/F_εj 形式；M08 秩不同 logdet 不可比"
 "（非嵌套 20 次抽样 7 次负增益）；M09 92.9% 是示例参数；M10 需核实量定义；"
 "M11 M1/M2 定义冲突；M12 U047 失败≠CPFE 失败。"
 "★★ 回归测试 **12 PASS / 0 FAIL / 0 ERROR**（原交付为 9 PASS / 3 ERROR / 1 FAIL 且未汇报）。",
 "outputs/u059/CORRECTION_MATRIX.csv; outputs/u059/U059_LEAD_ACCEPTANCE.md; "
 "outputs/u059/LEAD_CORE_COUNTEREXAMPLES.csv; scripts/u059/u059_math_audit.py",
 "★★★★★★ 全裁决"),

("ρ ≥ 0.9508 独立复现；并证明「相对量不自动更准」",
 "★★★ `ρ* = 1 − 1/(2σ²)`，`σ = 7.9/RT = 3.186824` ⇒ **ρ* = 0.950767**；"
 "brentq 数值求根 = 0.950767281250，差 **0.0e+00**。"
 "★★★ **但「相对比绝对更准」是无条件错误的**：`σ(Δ) = σ·sqrt(2(1−ρ))`，"
 "`ρ=0` 时相对误差是绝对的 **1.4142 倍**（更差），蒙特卡洛 n=20000 方向准确率仅 **57%**。"
 "只有 `ρ > 0.5` 才有精度优势；`ρ=0.99` 时方向准确率 90%。"
 "★★ 关键限定：7.9 的量定义未知 ⇒ 若 1σ 需 ρ≥0.9508，若 3σ 上界只需 ρ≥0.5569。"
 "★ 金属对共享端点：14 金属 91 对，有效独立上限仅 13（高估 6.5 倍）。",
 "outputs/u061/LEAD_RHO_THRESHOLD.md; outputs/u061/LEAD_RELATIVE_VS_ABSOLUTE.md",
 "★★★★★ 推翻隐含假设"),

("L_T 梯度远优于 C0 梯度：条件数跨 6 个数量级",
 "★★★ 等跨度对比（真实 CPFE 模型，14 金属）：2× 时 L_T 好 **3.1e8** 倍；"
 "1000× 时仍好 **5288** 倍 ⇒ 机制性结论。"
 "条件数：C0_2level **6.495e+06** → LT_27level **6.793e+00**（跨 6 个数量级）。"
 "★★★ **机制**：C0 增加只让更多金属被萃取从而**消耗**配体 ⇒ `l` 只能降，不能升；"
 "要让 `l` 上升 50%，C0 必须为负 ⇒ **无解**（brentq 确实失败）。L_T 是 `l` 的直接控制变量。"
 "★ 两套独立实现（Agent D 与 Lead）在 2/3/5 水平上一致到 **1–3%**。"
 "★ Reviewer 补充发现：高负载下优势从 4.5e5 降至 **93.8**（真实限定，已采纳）。",
 "outputs/u062/LEAD_FAIR_COMPARISON.csv; outputs/u062/LEAD_DESIGN_COMPARISON_SUPPLEMENT.csv; "
 "outputs/u062/LEAD_FIM_SPECTRUM_LT.csv",
 "★★★★★ 实用结论"),

("1970 酸度扫描单独无法区分 M1/M2：设计秩亏，与噪声无关",
 "★★★ 合成功效模拟：`corr(ln l, ln H) = −0.999675`，设计条件数 **3.09e3**；"
 "功效 σ=0.01 时仅 **0.103**，σ=0.30 时 0.046 ⇒ **远低于 0.8 门槛**。"
 "⇒ 不是「样本量不够」也不是「精度不够」，而是**设计维度不足**："
 "二阶子式需要两个独立方向，酸度扫描只提供一个（`l` 由 `H` 决定）。"
 "★★ 必须同时有**组成方向**（固定总浓度、改变摩尔分数）与酸度形成二维覆盖。"
 "★ 1970 资料真实性已验证：3,752,649 字节 / 133 页 / SHA256 `3ed2426...` / 2 条引用 2/2 命中"
 "（U057 不是伪造，但文件在仓库外 `../scihub/`，不在 MANIFEST 中）。",
 "outputs/u060/POWER_SIMULATION.csv; outputs/u060/DESIGN_SUPPORT.csv; "
 "outputs/u060/U060_SOURCE_PROVENANCE.md",
 "★★★★★ 精确化阻塞"),

("★ Lead 自我撤回：「D01 拒绝 rank-1」是拼接假象",
 "★★★ **我先前声称**：D01/EHEHPA 提供二维支持（条件数 6.16，比 1970 的 3.09e3 改善 500 倍），"
 "二阶子式 +3.17/−1.25/−4.05，零模型校准后 σ=0.01~0.30 全部拒绝 rank-1（p≤0.001）。"
 "★★★ **该结论已撤回**。复查发现："
 "① 三个浓度（0.0236 / 0.5 / 1.0 M）的 pH 区间**完全不重叠**"
 "（`[+0.45,+0.91]` vs `[−0.48,0.00]` vs `[−0.60,0.00]`）；"
 "② 来自**不同来源图**（`Fig3_Kubota` / `Fig2_0.5M` / `Fig2_1M`）。"
 "⇒ `∂lnD/∂lnL_T` 混杂了 pH 效应。"
 "★★ 严格重做（要求 pH 重叠 AND ≥2 共同金属，每金属每浓度 ≥3 点）："
 "4 个候选组**全部不合格**（共同金属 0 或 1）⇒ **无可检验组**。"
 "★★ **为什么会错**：条件数 6.16 好看，**恰恰因为拼接把本来分离的区间强行连在一起**，"
 "让设计矩阵显得良态。我从表层指标下了判断，没先核查「被比较的各水平是否真的可比」。"
 "★ 有效保留：`σ(lnD) = 0.0879`（191 组拟合残差）⇒ 若有合法二维数据，功效是够的。",
 "outputs/u32/MAJOR_FINDING_D01_RANK_TEST.md（顶部撤回声明）; "
 "outputs/u061/D01_ERROR_AND_CORRECTION.md; outputs/u060/D01_STRICT_SUPPORT.csv; "
 "outputs/u060/D01_RANK_TEST_STRICT.csv",
 "★★★★★★ 自我撤回"),

("三类「工具缺陷」+ Lead 自己的四类错误",
 "★★★ **Agent 侧的三类工具缺陷**："
 "① **伪验证**（U063）：`rank_bound_verification(model,q)` 实现为 `return q <= bounds[q]`，恒真；"
 "用错误的 q 测试，它对 M1/q=0、M2/q=1、M3/q=2 全返回 True；"
 "② **只数行数**（U063）：脚本只统计 CSV 有多少行标了 PROVEN，不验证那些 PROVEN 是否成立；"
 "③ **摘要与数据不符**（U062）：报告说「~10⁴ 倍」但 CSV 是准确的 5288–3.1e8；"
 "说「不存在配体梯度」但清单没扫 D01。"
 "★★★ **Lead 自己的四类错误**："
 "① 报「9 个 Type 1 候选」⇒ 全假阳性（`feed_mM` 等记录字段被误判）；"
 "② 报「12 个配体梯度数据集」⇒ 实为 1 个真实测量（6 元数据 + 3 派生 + 2 废弃）；"
 "③ **宣称 D01 拒绝 rank-1** ⇒ 拼接假象，已撤回；"
 "④ 撤回只写在公告未同步交付物 ⇒ 全仓库扫描修正 3 处。"
 "★★ 共同根源：**用表层信号（文件名、列名、条件数、公告文字）做判断，"
 "没做系统性核查（血缘、区间重叠、跨文件一致性）**。"
 "★ 已固化为 `u32_consistency_audit.py`：扫描已撤回结论的残留（实测 0 处）。",
 "outputs/u063/LEAD_REACTION_MANUAL_AUDIT.md; outputs/u063/LEAD_REAL_RANK_VERIFY.csv; "
 "outputs/u062/TYPE3_RECOUNT.md; outputs/u32/CONSISTENCY_AUDIT.md",
 "★★★★★★ 方法论核心"),

("PLAN U 3.2 总判定 PARTIAL：数学可靠、实验证据为零、三门禁阻塞",
 "★★★ 五轴：工程 `PARTIAL` / 数学 `PASS_WITH_CORRECTIONS`（12/12）/ "
 "计算 `COMPUTATIONALLY_SUPPORTED` / **实验 `NONE`** / 跨家族 `DERIVED`。"
 "★★★ 门禁：G0 `PASS`；**G59 `PASS_WITH_CORRECTIONS`**；G60/G61/G62/G63 `PARTIAL`；"
 "**G64-R `BLOCKED_BY_DESIGN`**（设计秩亏）/ **G64-E `BLOCKED`**（ρ 不可辨识）/ "
 "**G64-I `BLOCKED_BY_DATA`**（缺真实 L_T 梯度）。"
 "★★ 三种阻塞性质不同，不能笼统写「数据不够」。"
 "★★★ **Independent Reviewer = `PARTIAL`**：它真的自己算了六项"
 "（4 CONFIRMED + 1 有效关切 `gradient_ratio` + 1 自身单位错误 `rho_star`），"
 "但**逐包 verdict 是照抄 Lead 提供的模板（6/6 完全相同）⇒ 是背书而非独立推导**。"
 "★★★ **不能说「CPFE 被验证」**，只能说「数学基础被审计，M01–M12 反例成立，"
 "L_T 优于 C0 成立，但决定性的实验检验仍缺失」。"
 "★ 计数：真实实验数据集 **1**（D01，且不满足二维支持）；独立来源 **0**；"
 "HPC/DFT **0**；被撤回结论 **2**（C32-21/C32-22）；门禁未满足 **3**。",
 "outputs/u32/PLAN_U32_FINAL_REPORT.md; outputs/u32/PLAN_U32_FINAL_VERDICT.json; "
 "outputs/u32/PLAN_U32_LIMITATIONS.md; outputs/u32/REVIEW_INDEX.json",
 "★★★★★★ 总判定"),
]

lines = []
start = 1464
for i, (title, body, ev, stars) in enumerate(DECS, start=start):
    txt = "| DEC-%d | 【%s】%s | `%s` | %s 已记录（2026-12-08） |" % (
        i, title, body, ev, stars)
    txt = txt.replace("\n", " ")
    lines.append(txt)

with io.open('DECISIONS.md', 'a', encoding='utf-8', newline='\n') as f:
    f.write("\n")
    for ln in lines:
        f.write(ln + "\n\n")

print("appended %d DEC entries (DEC-%d .. DEC-%d)"
      % (len(DECS), start, start + len(DECS) - 1))
