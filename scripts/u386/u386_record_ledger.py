# -*- coding: utf-8 -*-
"""u386_record_ledger.py — PLAN U3.86 台账登记"""
import io

DECS = [
 ("PLAN U3.86 启动：U386-A 独立重算 5 组双差，4/5 翻转确认（含独立复核逐位一致）",
  "**基线**：远端 main `79055e82`（U3.7）+ 研究分支 u38/u385 历史文件（API 拉取，git fetch 失败）。"
  "**U386-A**：从冻结原始数据（Stamberga 宽表 186 格 + Mowafy 转录 80 行）重算 5 组预注册双差，"
  "与 U37 报告**偏差 ≤0.0005 kJ（0 不一致）**。"
  "**★ 独立复核**：Reviewer 自写脚本、不读 Lead 报告，独立算出 10 个数值**逐位相同（Δ=0e+00）**，"
  "`n_flip=4`，`disagreement=NONE`，置信 HIGH。"
  "**★★ 符号约定对抗性检验**：约定 A / 取反 / 交换配体 三种情况下符号一致率**均为 1/5**"
  "⇒ **翻转与符号定义无关，不能用重定义掩盖**。"
  "**两 CSV 口径澄清**：`CROSS_LIGANDPAIR`（单一配体对，1/5 一致）≠ `CROSS_SOURCE`（全配体平均，2/5），"
  "两者不可互换。",
  "outputs/u386/U386_U37_RECONCILIATION.md ; outputs/u386/U386_INDEPENDENT_REVIEW_LOG.md ; "
  "outputs/u386/reviews/REVIEWER_U386A_INDEPENDENT.json",
  "★★★★★★ 独立复核通过"),

 ("U386-B 条件台账 271 行；两来源判定 C3（不可定量比较）",
  "**271 行**（Stamberga 191 含 6 删失 + Mowafy 80），25 字段。"
  "**判定 C3**：S1(3M HCl/Isopar L+Exxal13) 与 S0(1.5M HNO3/甲苯) "
  "**酸身份与稀释剂同时不同** ⇒ 不可做定量热力学比较。"
  "**★ 这一判定从制度上禁止把 4/5 翻转归因于酸效应或稀释剂效应。**"
  "**字段缺失诚实清单**：`equilibrium_min`/`acid_loading`/`water_loading` **100% 缺失**；"
  "`phase_ratio` 70%。缺 acid/water loading ⇒ M3/M4 加合物模型**根本无法检验**。",
  "outputs/u386/U386_CONDITION_LEDGER.csv ; outputs/u386/U386_CONDITION_LEDGER.md",
  "★★★★★ 制度化 C3"),

 ("U386-C 酸与稀释剂不可分离：设计矩阵秩=2，自由度=0",
  "描述符 2×14 矩阵，**秩=2，DOF=0**，奇异值 69.516/16.939，条件数 4.104。"
  "**合成恢复实验**：两组完全不同的 β 给出**相同预测（偏差 2.84e-14）** ⇒ 参数不可唯一恢复。"
  "⇒ **酸效应与稀释剂效应在本数据下均不可独立估计；至少需 3 个独立来源块。**"
  "★ Lead 独立复现了成员的全部数字（秩/奇异值/条件数/DOF 完全一致）。",
  "outputs/u386/U386_DESIGN_IDENTIFIABILITY.md ; outputs/u386/U386_SYNTHETIC_RECOVERY.json",
  "★★★★★ 可识别性"),

 ("U386-D 低秩重审：Rank2/3 显著优于 Rank1（P=100%），但 Rank4 过拟合",
  "**复现 U37**：LOLO CV 0.1259→0.0996→0.0772→0.0534，与 U37 偏差 ≤0.0004。"
  "**新增留一金属 CV**：0.1170→0.0882→0.0668→0.0400（金属维度也需多秩）。"
  "**Bootstrap**：P(Rank2>Rank1)=**100%**（差 CI [0.0039,0.0708]）；P(Rank3>Rank1)=**100%**。"
  "**★ 但 Rank4 CI 下界 = 0.0000，自由参数占 57%** ⇒ **过拟合，不可报告为支持 Rank4**。"
  "★ 全程用 LOLO/LOMO，**未做随机单元格拆分**；源内与跨来源**分开报告**（跨来源不可评估）。",
  "outputs/u386/U386_LOW_RANK_REASSESSMENT.md ; outputs/u386/U386_LOW_RANK_METRICS.json",
  "★★★★★ 描述性支持"),

 ("U386-E/F 物种与热力学：ML2/ML3 不可检验；标准态 ΔG° 不可计算；循环全阻断",
  "**U386-E**：全部观测仅在**单一配体浓度 0.1 M** ⇒ `D=K2aL²+K3aL³` 中 aL 固定 ⇒ "
  "**K2/K3 不可分离**。合成测试确认需 aL 跨 ≥5×(最好 20×) 且 ≥5–7 点。"
  "**★ 明确否定「实验证明 ML2/ML3 共存」。**"
  "**L_total≠L_free 实测**：D≈10 时配体消耗 **13–19%**，D≈100 时 **14–21%** "
  "（远大于数字化误差 0.011）⇒ **高 D 端存在系统性偏差（假说）**。"
  "**U386-F**：4/4 反应严格配平（元素+电荷）；**离子对与聚集机制拒绝写反应式**（无证据不编造）；"
  "**配体计量 3 vs 2 ⇒ 条件常数不可直接相减**，已给正确闭合循环形式；"
  "**无活度系数 ⇒ 只能得 K′ 不是 K°**，`ΔG°=-RT lnK°` **不可计算**；5 个循环全阻断。",
  "outputs/u386/U386_SPECIES_IDENTIFIABILITY.md ; outputs/u386/U386_THERMODYNAMIC_CYCLES.md ; "
  "outputs/u386/U386_REACTION_CATALOG.csv",
  "★★★★★★ 核心阻断"),

 ("U386-G/H 最小实验设计与总判定 PARTIALLY_SUPPORTED",
  "**U386-G**：文献缺口矩阵 12 项（7 项 CRITICAL）；**最小设计 144 测量**"
  "（2 配体×2 酸×2 稀释剂×6 配体浓度×3 金属）；**P0 降级仅 36 测量**"
  "（2 配体×1 酸×1 稀释剂×6 浓度×3 金属）即可解决最大缺口 K2/K3。"
  "**★ 每个增量测量都对应一个明确的参数混淆。**"
  "**U386-H 总判定 `PARTIALLY_SUPPORTED`**："
  "独立矩阵 SUPPORTED / 双差可重算且已独立复核 SUPPORTED / **交互方向跨介质不变 NOT_SUPPORTED** / "
  "源内低秩 PARTIALLY_SUPPORTED（描述性）/ **酸与稀释剂 NOT_IDENTIFIABLE** / "
  "**ML2/ML3 NOT_TESTABLE** / **标准态 ΔG° NOT_COMPUTABLE** / **循环闭合 BLOCKED**。"
  "**4 个可证伪预测 P1–P4**（级数过渡 / 固定稀释剂变酸 / 固定酸变稀释剂 / 加负载后残差）。"
  "★ 明令禁止 6 类过度表述。"
  "★ 本轮 Lead 自我修正 3 处：反应配平错误、高 D 配体消耗误判、D_Nd 敏感性误判。",
  "outputs/u386/U386_MINIMUM_EXPERIMENT_DESIGN.md ; outputs/u386/U386_INTEGRATED_CPFE.md ; "
  "outputs/u386/U386_FINAL_VERDICT.md",
  "★★★★★★ 总判定"),
]

start = 1477
lines = []
for i, (title, body, ev, stars) in enumerate(DECS, start=start):
    lines.append(("| DEC-%d | 【%s】%s | `%s` | %s 已记录（2026-12-09） |"
                  % (i, title, body, ev, stars)).replace("\n", " "))

with io.open('DECISIONS.md', 'a', encoding='utf-8', newline='\n') as f:
    f.write("\n")
    for ln in lines:
        f.write(ln + "\n\n")
print("DEC-%d .. DEC-%d" % (start, start + len(DECS) - 1))

LED = [
 ("★★★ U386-A 5 组双差独立复核逐位一致（Δ=0），4/5 翻转确认",
  "Reviewer 自写脚本、不读 Lead 报告，独立算出 10 个数值与 Lead 逐位相同；"
  "三符号约定下一致率均 1/5 ⇒ 翻转与符号定义无关。", "PASS（已独立复核）", "DEC-1477"),
 ("★★★ U386-B 两来源 C3 判定：酸+稀释剂同时不同 ⇒ 不可定量比较",
  "271 行台账；acid_loading/water_loading 100% 缺失 ⇒ M3/M4 不可检验。",
  "PASS", "DEC-1478"),
 ("★★★ U386-C 秩=2 DOF=0：酸与稀释剂不可分离，至少需 3 独立来源",
  "两组不同 β 给出相同预测（2.84e-14）。Lead 独立复现全部数字。",
  "PASS", "DEC-1479"),
 ("★★★ U386-D Rank2/3>Rank1 P=100%；Rank4 过拟合（CI 下界 0）",
  "LOLO 复现 U37（偏差≤0.0004）；新增 LOMO；全程 LOLO/LOMO 无随机拆分。",
  "PARTIALLY_SUPPORTED", "DEC-1480"),
 ("★★★ U386-E ML2/ML3 不可检验：单一配体浓度 0.1 M；高 D 配体消耗 14–21%",
  "明确否定「实验证明共存」；L_total≠L_free 已量化。",
  "BLOCKED_INSUFFICIENT_COMPARABLE_DATA", "DEC-1481"),
 ("★★★ U386-F 4/4 反应配平；标准态 ΔG° 不可计算；5 循环全阻断",
  "配体计量 3 vs 2 ⇒ 条件常数不可直接相减；无活度系数 ⇒ 只得 K′。",
  "BLOCKED", "DEC-1482"),
 ("★★★ U386 总判定 PARTIALLY_SUPPORTED",
  "统一的是热力学约束，不是参数数值；4 个可证伪预测 P1–P4。",
  "PARTIALLY_SUPPORTED", "DEC-1482"),
]
with io.open('EVIDENCE_LEDGER.md', 'a', encoding='utf-8', newline='\n') as f:
    for i, (title, body, st, dec) in enumerate(LED, start=953):
        f.write("| C%d | %s —— %s | %s | %s | ★★★★★ |\n" % (i, title, body, st, dec))
print("C953 .. C959")
