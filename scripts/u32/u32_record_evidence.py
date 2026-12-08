# -*- coding: utf-8 -*-
"""u32_record_evidence.py — PLAN U 3.2 证据登记"""
import io

ROWS = [
("★★★ PLAN U 3.2 基线冻结：远端 3a71d24 / tree 0bc72b2",
 "git ls-remote 实测确认仍是最新；DEC 1463 无缺口；台账 944行/938唯一/6处冲突（C457-C461,C552）"
 "均已标重复标记，未重编号；16 个关键输入已哈希；工作包编号无真冲突。",
 "VERIFIED（基线）", "outputs/u32/baseline/BASELINE.json; DEC-1464", "★★★★ 基线"),

("★★★ M01–M12 全部裁决，回归 12 PASS / 0 FAIL / 0 ERROR",
 "原交付为 9 PASS / 3 ERROR / 1 FAIL 且 Agent 未汇报；Lead 修缺 brentq 导入 + FD 步长"
 "（h=1e-2 时 rel=2.2e-5，比 h=1e-5 改善 575 倍）后 12/12。"
 "核心：M06 Var/ν̄=3w₁→3（不是0）；M01 反向不成立；M08 非嵌套 7/20 负增益。",
 "OBSERVED（全通过）", "outputs/u059/U059_LEAD_ACCEPTANCE.md; DEC-1464", "★★★★★ 12/12"),

("★★★ ρ* = 0.9508 复现；但相对量不自动更准",
 "解析 0.950767；brentq 0.950767281250，差 0.0e+00。"
 "σ(Δ)=σ√(2(1−ρ))：ρ=0 时相对误差是绝对的 1.4142 倍，方向准确率 57%（n=20000）。"
 "ρ>0.5 才有精度优势。7.9 若为 3σ 上界则只需 ρ≥0.5569。",
 "DERIVED + COMPUTATIONALLY_SUPPORTED",
 "outputs/u061/LEAD_RHO_THRESHOLD.md; outputs/u061/LEAD_RELATIVE_VS_ABSOLUTE.md; DEC-1465",
 "★★★★★ 推翻假设"),

("★★★ L_T 梯度优于 C0：条件数跨 6 个数量级",
 "2× 时好 3.1e8 倍；1000× 时仍好 5288 倍。条件数 C0_2level 6.495e+06 → LT_27level 6.793e+00。"
 "机制：C0 只能降 l 且有上界（l 升 50% 需 C0 为负，无解）；L_T 是直接控制变量。"
 "两套独立实现一致到 1–3%。Reviewer 补：高负载优势降至 93.8。",
 "COMPUTATIONALLY_SUPPORTED",
 "outputs/u062/LEAD_FAIR_COMPARISON.csv; outputs/u062/LEAD_FIM_SPECTRUM_LT.csv; DEC-1466",
 "★★★★★ 实用"),

("★★★ 1970 酸度扫描单独无法区分 M1/M2（设计秩亏）",
 "corr(ln l,ln H)=-0.999675；条件数 3.09e3；功效 σ=0.01 时仅 0.103。"
 "不是样本量或精度问题，是设计维度不足。必须同时有组成方向。"
 "1970 资料真实（3752649B/133页/SHA256 3ed2426.../引用 2/2 命中），但文件在仓库外。",
 "COMPUTATIONALLY_SUPPORTED（负结果）",
 "outputs/u060/POWER_SIMULATION.csv; outputs/u060/U060_SOURCE_PROVENANCE.md; DEC-1467",
 "★★★★★ 精确化"),

("★★★ Lead 自我撤回「D01 拒绝 rank-1」——拼接假象",
 "三浓度（0.0236/0.5/1.0 M）pH 区间完全不重叠（+0.45~+0.91 vs −0.48~0.00 vs −0.60~0.00），"
 "且来自不同来源图（Fig3_Kubota/Fig2_0.5M/Fig2_1M）。严格重做后 4 组全不合格（共同金属 0 或 1）。"
 "错误根源：条件数 6.16 好看恰因拼接把分离区间强行连在一起。"
 "有效保留：σ(lnD)=0.0879（191 组残差）⇒ 若有合法数据功效够。",
 "RETRACTED（原 EXPLORATORY 删除）",
 "outputs/u32/MAJOR_FINDING_D01_RANK_TEST.md; outputs/u060/D01_RANK_TEST_STRICT.csv; DEC-1468",
 "★★★★★★ 自我撤回"),

("★★★ 三类工具缺陷 + Lead 四类错误",
 "Agent：①伪验证（return q<=q，恒真）②只数 CSV 行数 ③摘要与数据不符。"
 "Lead：①9 个 Type1 假阳性 ②12 个梯度高估为 1 ③D01 结论错 ④撤回未同步交付物。"
 "共同根源：用表层信号做判断，未核查血缘与区间重叠。已固化 u32_consistency_audit.py（0 残留）。",
 "DESCRIPTIVE（方法论）",
 "outputs/u063/LEAD_REAL_RANK_VERIFY.csv; outputs/u062/TYPE3_RECOUNT.md; "
 "outputs/u32/CONSISTENCY_AUDIT.md; DEC-1469", "★★★★★★ 方法论"),

("★★★ PLAN U 3.2 总判定 PARTIAL",
 "五轴：工程 PARTIAL / 数学 PASS_WITH_CORRECTIONS / 计算 COMPUTATIONALLY_SUPPORTED / "
 "实验 NONE / 跨家族 DERIVED。门禁 G0 PASS、G59 PASS_WITH_CORRECTIONS、G60-G63 PARTIAL、"
 "G64-R BLOCKED_BY_DESIGN、G64-E BLOCKED、G64-I BLOCKED_BY_DATA。"
 "Reviewer PARTIAL（六项计算独立，逐包 verdict 照抄模板=背书）。"
 "计数：真实数据集 1、独立来源 0、HPC 0、撤回 2、门禁未满足 3。",
 "DERIVED（总判定）",
 "outputs/u32/PLAN_U32_FINAL_REPORT.md; outputs/u32/PLAN_U32_FINAL_VERDICT.json; DEC-1470",
 "★★★★★★ 总判定"),
]

lines = []
start = 939
for i, (title, body, status, ev, stars) in enumerate(ROWS, start=start):
    txt = "| C%d | %s —— %s | %s | %s | %s |" % (i, title, body, status, ev, stars)
    txt = txt.replace("\n", " ")
    lines.append(txt)

with io.open('EVIDENCE_LEDGER.md', 'a', encoding='utf-8', newline='\n') as f:
    for ln in lines:
        f.write(ln + "\n")

print("appended %d ledger rows (C%d .. C%d)"
      % (len(ROWS), start, start + len(ROWS) - 1))
