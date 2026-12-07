import io
import re

DECS = [
    ("DEC-1446",
     "【★★★★★★ ★★★ ★★ **PLAN U 3.1 启动：PHASE 0 基线冻结完成（5 个文件）+ 3 个 Agent 已派出**】 "
     "**★ PHASE 0 产物（`outputs/u31/baseline/`）**：`BASELINE.json`、`BASELINE_SHA256SUMS`（11 文件）、"
     "`GIT_STATE.json`、`BASELINE_AUDIT.md`、`DELIVERABLE_INVENTORY.csv`（28 行）。**"
     "**★★ 实测计数**：**DEC **1445**（无缺号）、台账 **926 行 / 920 唯一（冲突 6）**、MANIFEST **2683**。**"
     "**★ 五条禁令现状核查（全部遵守）**："
     "**① 编号冲突未重编号 ✅（6 处冲突、6 处已标记）；**"
     "**② Reviewer FAIL 文件保留 ✅（729 字节仍在）；**"
     "**③ 原始数据存在且哈希已记录 ✅；**"
     "**④ 第三方 PDF 未变更 ✅（本地 2 个）；**"
     "**⑤ Git 历史未重写 ✅。**"
     "**★★ 与 U2.1.1 冻结基线的漂移：**4 / 4 个文件已变**（因 U2.1.1 关闭后继续追加 DEC 与台账）"
     "⇒ **漂移是预期的，已记录在 BASELINE_AUDIT.md。**"
     "**★ 已派出 3 个 Agent**：Agent 1（U051.1 CPFE 审计）、Agent 2（U054 多状态理论）、"
     "Agent 3（U055 Gibbs 框架）、Agent 5（U057 数据扩展）。**",
     "outputs/u31/baseline/BASELINE_AUDIT.md",
     "★★★★★★ 已记录（2026-12-08）"),
    ("DEC-1447",
     "【★★★★★★ ★★★ ★★ **U051.1 重大发现：U045 的解析 Jacobian 在【多状态】时漏掉了一项** "
     "—— 漏掉的是 `∂ν̄/∂ln l = Var(ν)/ν̄`】** "
     "**★★★ 数学推导**：**多状态时 `ν̄_j = Σ_s w_{j,s}ν_{j,s}` 依赖 l，故**："
     "`∂ν̄_j/∂ln l = Σ_s w_{j,s}(ν_{j,s} − ν̄_j)² ≡ Var_j(ν)`（**这是方差，一般非零！**）**"
     "**而 U045 的 `response_jacobian` 用 `∂ln f_j/∂u = (1−f_j)·ν̄_j`，"
     "【完全没有 ν̄ 的导数项】** ⇒ **漏了 `Var_j(ν)/ν̄_j`。**"
     "**★★ 完整形式应为**："
     "**`∂ln f_j/∂u = (1−f_j)·ν̄_j + Var_j(ν)/ν̄_j`** "
     "**★★★ 为什么 U045 的 T8 测试（9.8e−10）没发现**："
     "**因为它测的是【单状态】（每金属 1 个 s，ν 常数）⇒ **Var(ν) = 0** ⇒ 漏项为零。**"
     "**⇒ 这是一个【测试覆盖不足】的典型案例：测试通过了，但没覆盖会出错的区域。**"
     "**★ 本审计实测（`scripts/u051_1/u051_1_lead_audit.py`）**："
     "**多状态（ν = 2.0 与 3.5）时 **Var(ν) = 1.05e−2 ~ 6.95e−2**（非零，证实存在漏项）；**"
     "**但 `|Jold − Jfd|` 与 `|Jnew − Jfd|` 几乎相同（1.610e−9 vs 1.654e−9）"
     "⇒ **在 U040 条件下，漏项的【数值影响可忽略】。**",
     "outputs/u051_1/U051_1_LEAD_TEST_RESULTS.csv",
     "★★★★★★ 已记录（2026-12-08）"),
    ("DEC-1448",
     "【★★★★★★ ★★★ ★★ **但漏项的影响【随负载单调增长】—— 在 U040 条件下可忽略（8.4e−7），"
     "在高负载下已达 1.9e−3**】 "
     "**★★★ 负载扫描实测（`u051_1_variance_regime.py`，n=3、ν=(2.0,3.5)、θ=1、L_T=0.1 M）**："
     "**| C0 (M) | 负载率 | 修正/旧 | 方差项相对 |**"
     "**| **1e−5（U040 实际）** | 3e−4 | **8.41e−7** | **5.62e−7** |**"
     "**| 1e−4 | 3e−3 | 8.39e−6 | 5.61e−6 |**"
     "**| 1e−3 | 3e−2 | 8.24e−5 | 5.52e−5 |**"
     "**| 1e−2 | 3e−1 | 6.90e−4 | 4.73e−4 |**"
     "**| **5e−2** | 1.5 | **1.90e−3** | **1.38e−3** |**"
     "**★★ ⇒ 修正项在 U040 条件下【可忽略】（8.4e−7），但随负载增长约 **2000 倍**。**"
     "**★ 这给出一个精确的适用边界**："
     "**· 当 C_metal/L_T < 1e−3 时，旧公式误差 < 1e−5（可忽略）；**"
     "**· 当 C_metal/L_T > 1e−1 时，旧公式误差 > 1e−3（应在报告中标注）；**"
     "**· 当 C_metal/L_T > 1，旧公式误差 ~2e−3（应修正）。**"
     "**★★★ ⇒ 这一条【独立于「秩 1」结论】，是 U051.1 的独立产出。**",
     "outputs/u051_1/U051_1_VARIANCE_REGIME.csv",
     "★★★★★★ 已记录（2026-12-08）"),
    ("DEC-1449",
     "【★★★★★★ ★★★ ★★ **秩 1 结论【未被推翻】：外积结构在单状态与多状态下均成立（200/200）** "
     "—— 漏项只改 du/dε 的【数值】，不改外积结构】** "
     "**★★ 实测（`u051_1_lead_audit.py` 情形 C 与 D）**："
     "**| 情形 | 奇异值 (σ1, σ2) | rank | σ2/σ1 | 对角/非对角 |**"
     "**| 单状态 | (4.728e−5, 5.157e−21) | **1** | 1.091e−16 | **1.000000** |**"
     "**| 多状态 | (1.520e−4, 1.538e−20) | **1** | 1.012e−16 | 0.997407 |**"
     "**| **随机 200 组（100 单状态 + 100 多状态）** | — | **100+100 全部 rank 1** | 中位 6.0e−17 | — |**"
     "**★★★ ⇒ 关键区分（必须写清楚）**："
     "**· **「J 秩 1」是【结构性事实】，PROVEN —— 因为 `J = ν̄ ⊗ (du/dε)ᵀ` 是外积，"
     "而漏项只改变 `du/dε` 这个【标量向量】，不改变外积形式；**"
     "**· **「J 的数值」在旧实现中【有多状态误差】** —— 需修正，但不影响秩。**"
     "**★ ⇒ 正确的表述**："
     "**「U051 的秩 1 结论成立且被独立验证；但 U045 的 Jacobian 数值在多状态下不完整，"
     "应修正 `cpfe_multimetal.py` 的 `response_jacobian`（增加 `Var(ν)/ν̄` 项）。」**",
     "outputs/u051_1/U051_1_LEAD_TEST_RESULTS.csv",
     "★★★★★★ 已记录（2026-12-08）"),
]

ROWS = [
    ("C921",
     "★★★ **PLAN U 3.1 PHASE 0 基线冻结完成（5 文件）+ 3 Agent 已派** —— "
     "**产物：BASELINE.json/BASELINE_SHA256SUMS(11)/GIT_STATE.json/BASELINE_AUDIT.md/DELIVERABLE_INVENTORY.csv(28 行)** ⇒ "
     "**实测：DEC 1445、台账 926/920（冲突6）、MANIFEST 2683；五条禁令全部遵守；漂移 4/4 文件（预期内）** ⇒ "
     "**已派 Agent1(U051.1)/Agent2(U054)/Agent3(U055)/Agent5(U057)**",
     "OBSERVED（PHASE 0）",
     "outputs/u31/baseline/BASELINE_AUDIT.md; DEC-1446",
     "★★★ 基线冻结"),
    ("C922",
     "★★★ **U051.1 重大发现：U045 解析 Jacobian 多状态时漏掉 Var(ν)/ν̄ 项** —— "
     "**多状态 ν̄ 依赖 l，∂ν̄/∂ln l = Σw_s(ν_s−ν̄)² ≡ Var(ν) 非零；而 U045 用 ∂lnf/∂u=(1−f)ν̄ "
     "完全没有 ν̄ 导数项 ⇒ 漏 Var(ν)/ν̄** ⇒ "
     "**T8 测试(9.8e−10)没发现，因为它测的是单状态（Var=0）⇒ 测试覆盖不足的典型案例** ⇒ "
     "**实测：多状态 Var=1.05e−2~6.95e−2（非零，证漏项存在）；但 |Jold−Jfd|≈|Jnew−Jfd|（1.610e−9 vs 1.654e−9）"
     "⇒ U040 条件下数值影响可忽略**",
     "DERIVED（漏项发现）",
     "outputs/u051_1/U051_1_LEAD_TEST_RESULTS.csv; DEC-1447",
     "★★★ 漏项"),
    ("C923",
     "★★★ **漏项影响随负载单调增长：U040 下 8.4e−7，高负载达 1.9e−3** —— "
     "**负载扫描（ν=(2,3.5)、L_T=0.1）：C0=1e−5 时修正/旧=8.41e−7；1e−3 时 8.24e−5；1e−2 时 6.90e−4；"
     "5e−2 时 1.90e−3 ⇒ 增长约 2000 倍** ⇒ "
     "**精确适用边界：C_metal/L_T<1e−3 误差<1e−5 可忽略；>1e−1 误差>1e−3 应标注；>1 应修正**",
     "OBSERVED（负载扫描）",
     "outputs/u051_1/U051_1_VARIANCE_REGIME.csv; DEC-1448",
     "★★★ 2000倍"),
    ("C924",
     "★★★ **秩 1 结论未被推翻：单状态与多状态均 rank 1（200/200 随机验证）** —— "
     "**单状态 σ2/σ1=1.091e−16、对角/非对角=1.000000；多状态 1.012e−16、0.997407；随机 200 组全部 rank 1** ⇒ "
     "**关键区分：「J 秩 1」是结构性事实 PROVEN（漏项只改 du/dε 标量不改变外积形式）；"
     "「J 数值」在旧实现中多状态不完整需修正但不影响秩** ⇒ "
     "**正确表述：秩 1 成立且被独立验证；但 response_jacobian 应增加 Var(ν)/ν̄ 项**",
     "OBSERVED（秩验证）",
     "outputs/u051_1/U051_1_LEAD_TEST_RESULTS.csv; DEC-1449",
     "★★★ 秩1成立")
]


def main():
    path = "DECISIONS.md"
    txt = open(path, encoding="utf-8").read()
    marker = "模板：日期 / 决策 / 候选方案 / 证据 / 反证 / 风险 / 谁批准 / 复查条件。"
    assert marker in txt
    add = ""
    for dec, body, src, status in DECS:
        add += "| %s | %s | `%s` | %s |\n\n" % (dec, body, src, status)
    txt = txt.replace(marker, add + marker)
    open(path, "w", encoding="utf-8", newline="\n").write(txt)

    p2 = "EVIDENCE_LEDGER.md"
    t2 = open(p2, encoding="utf-8").read()
    add2 = ""
    for r in ROWS:
        add2 += "| %s | %s | %s | %s | %s |\n" % r
    t2 = t2.rstrip("\n") + "\n" + add2
    open(p2, "w", encoding="utf-8", newline="\n").write(t2)

    ids = sorted(set(int(i) for i in re.findall(r'^\|\s*DEC-(\d+)\s*\|', txt, re.M)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    cids = sorted(set(int(m) for m in re.findall(r'^\| C(\d{3})', t2, re.M)))
    ctotal = len(re.findall(r'^\| C(\d{3})', t2, re.M))
    print("DEC: %d 条（DEC-%d..%d），缺号 %s"
          % (len(ids), ids[0], ids[-1], gaps if gaps else "无"))
    print("台账: 行数 %d / 唯一 %d（差 %d）" % (ctotal, len(cids), ctotal - len(cids)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())