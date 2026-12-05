import io
import re

DECS = [
    ("DEC-1281",
     "【★★★★★★ ★★★ ★★ **PLAN U 2.0 包已解压并核验：33 文件、包自带的 `validate_package.py` 通过、"
     "带来 6 个本项目此前未使用的新来源**】 "
     "**★ 包结构**：`README.md` + `docs/`（5 个：AGENT_TEAM_PLAN / EXTRACTION_SCHEMA / "
     "FOUR_WEEK_WORKPLAN / REPRODUCIBILITY_AND_LICENSE / UT07_ACCEPTANCE）+ "
     "`data/`（4 个索引 + 13 个 curated 表，共 196 行）+ `reports/`（3 个）+ "
     "`scripts/`（3 个）+ `MANIFEST.json` / `MANIFEST.sha256`。"
     "**★ 已解压至 `PLAN_U_2_0/PLAN_U_2_0_Evidence_Discovery_Package/`。**"
     "**★ 包自带的 `scripts/validate_package.py` 运行结果：`PASS: required package tables exist "
     "and are non-empty.`（退出码 0）。**"
     "**★★ 六个新来源（本项目此前未使用）**："
     "**Turgeon 2023（5 萃取剂 × 14 金属平衡常数，70 行）；Petraglia 2026（Nd/Pr/Dy/Fe 多元 D/SF）；"
     "Belfqueh 2024（TODGA 真实 NdFeB 浸出液 + **显式 ICP-OES/ICP-MS LOQ**）；"
     "Allahkarami 2022（Cyanex 572 pH 序列）；**Baldwin 2018（正交：水共萃取 + 外球硝酸根）**；"
     "Salehi 2025（开放获取，SI 待获取）。**"
     "**★ 包的自我声明（与本研究纪律完全一致）**：「**This is not a merged model-ready dataset**」、"
     "「**Blank values remain blank. ND is not zero. ... Figure data not digitized are not "
     "numerical points.**」",
     "PLAN_U_2_0/PLAN_U_2_0_Evidence_Discovery_Package/README.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1282",
     "【★★★★★★ ★★★ ★★ **UT07 判定得到【独立确认】：PLAN U 2.0 自己的 7 条审计中，"
     "确认满足「独立单金属进料扰动」的是 0 个**】 "
     "**★ 2.0 包的 `data/ut07_intervention_audit.csv`（7 条）**："
     "**· Petraglia 2026：变 D2EHPA 浓度 / 变 A/O ⇒ 都**No**（「feed composition fixed」）；**"
     "**· Belfqueh 2024：变 A/O 与稀释剂 ⇒ **No**（「feed metal proportions not independently "
     "perturbed」）；**"
     "**· Baldwin 2018：单金属逐一的浓度变化 ⇒ 标为 `Potentially partial`，"
     "但解读明确「may provide single-metal saturation/LOC response, **not cross-metal Jacobian "
     "because other metals are absent**」；**"
     "**· ORNL-DGA-2021：树脂体系 ⇒ `Potentially partial`，但「different phase architecture」；**"
     "**· Thakur 1993：`Needs full-text check`。**"
     "**★★ ⇒ 确认满足的：【0 个】。这与我在 PLAN U 1.0 的判定（DEC-1259/1277）完全一致。**"
     "**★ 且 2.0 的 `docs/UT07_ACCEPTANCE.md` 给出了【7 条「Not sufficient」清单】**："
     "**总 REE 进料一起缩放 / 变配体浓度 / 变 A/O / 变 pH·硝酸根 / 单金属饱和 / "
     "模拟 Jacobian / 无平衡接触数据的工艺流表 —— 全部不够。** "
     "**⇒ 这 7 条把本项目此前所有候选都排除了。**",
     "PLAN_U_2_0/PLAN_U_2_0_Evidence_Discovery_Package/data/ut07_intervention_audit.csv",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1283",
     "【★★★★★★ ★★★ ★★ **Turgeon 2023 的「5 萃取剂 × 14 金属」是一个必须拒绝的诱惑 —— "
     "它看似解决 G5，实则三个理由全部不成立**】 "
     "**★ 诱惑**：**5 个萃取剂 × 14 金属，同温度（25 °C）、同稀释剂（kerosene）** "
     "⇒ 看起来像「4 个以上独立来源的不同配体族」，正好能解 G5 的严格锁箱。"
     "**★★ 三个理由全部否定**："
     "**① 【同一个来源】**：5 个萃取剂全部来自 **Turgeon 2023 Table 1（同一篇论文、同一 equilibrium "
     "model 拟合）** ⇒ **这是 1 个来源，不是 5 个**（DEC-1138 的「同源不重复计数」）；"
     "**② 【是估计参数，不是原始数据】**：`data_status = reported_estimated_parameter`、"
     "`unit = as_defined_in_source_equilibrium_model` ⇒ **作者拟合出的平衡常数，不是实测 D**；"
     "**③ 【配体族不全】**：D2EHPA / Cyanex 572 / Cyanex 272 / P507 / P507 dimer "
     "**全部是酸性磷系** ⇒ **不是「不同配体族」，而是同一族的 5 个成员**。"
     "**★★ ⇒ G5 的「严格锁箱」【仍不可行】。** "
     "**★ 这与 2.0 包自己的 Stop rule 完全一致**：「**若没有独立来源族或 UT07 扰动设计，"
     "报告证据天花板，不得降低标准。**」",
     "PLAN_U_2_0/assessment/P2_IMPACT_ASSESSMENT.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1284",
     "【★★★★★★ ★★★ **一个跨数据集一致的数字：Turgeon 5 萃取剂的有效秩也是 2/5，PC1 = 95.5%，"
     "与 1.0 的 2/5 与 97.8% 几乎相同 —— 但【不能】当独立证据】** "
     "**★ 1.0 的数据**：Liu LI/LII + Flores 3 配体 = 5 条曲线 ⇒ **有效秩 2/5，PC1 97.80%**；"
     "**★ 2.0 的数据**：Turgeon 5 萃取剂 × 14 金属（log10K）⇒ **有效秩 2/5，PC1 95.52%** "
     "（奇异值 12.5066 / 2.2832 / 1.2581 / 0.6310 / 0.3718）。"
     "**★★ 两个完全不同的数据集给出【相同的秩和几乎相同的 PC1】。**"
     "**★★★ 但必须立即指出一个致命混淆**："
     "**Turgeon 的 70 个 K 是【同一个 equilibrium model】对 5 个萃取剂的拟合结果** ⇒ "
     "**若该模型的函数形式固定（如 K = f(Z, 配体参数)），则 5 个萃取剂的序列形状【必然相似】** ⇒ "
     "**这是【模型结构】的产物，不是【数据】的特征。**"
     "**⇒ 因此这里的「秩=2」【不能】作为「镧系序列本身低维」的独立证据。**"
     "**★ ⇒ 正确表述**：**「2.0 的新数据在数值上与 1.0 的低维结论一致（秩 2/5、PC1 95–98%），"
     "但由于它是同源估计参数且模型形式固定，这个一致【不能独立支持】该结论。"
     "要独立支持，仍需【不同来源的实测 D 曲线】。」**",
     "PLAN_U_2_0/assessment/TURGEON_SHAPE_CHECK.md",
     "★★★★★★ 已记录（2026-12-05）"),
]

ROWS = [
    ("C756",
     "★★★ **PLAN U 2.0 包已核验**：33 文件、包自带 `validate_package.py` PASS（退出码 0）、解压至 `PLAN_U_2_0/`；"
     "**带来 6 个新来源**（Turgeon2023 / Petraglia2026 / Belfqueh2024 / Allahkarami2022 / Baldwin2018 / Salehi2025）；"
     "**包自我声明「not a merged model-ready dataset」「ND is not zero」「figure data not digitized are not numerical points」"
     "⇒ 与本项目纪律完全一致**",
     "OBSERVED（包核验）",
     "PLAN_U_2_0/PLAN_U_2_0_Evidence_Discovery_Package/README.md; DEC-1281",
     "★★★ 新包已接入"),
    ("C757",
     "★★★ **UT07 得到独立确认：2.0 包自己的 7 条审计中确认满足「独立单金属进料扰动」的为 0** —— "
     "Petraglia（变配体/变A/O，feed fixed）No、Belfqueh（变A/O与稀释剂，proportions not perturbed）No、"
     "Baldwin（单金属逐一，标 Potentially partial 但明确「**not cross-metal Jacobian because other metals are absent**」）、"
     "ORNL（树脂体系 different phase architecture）、Thakur（needs full-text）⇒ "
     "**与 1.0 判定（DEC-1259/1277）完全一致**；**且 2.0 给出 7 条「Not sufficient」清单，把此前所有候选都排除了**",
     "OBSERVED（独立确认）",
     "PLAN_U_2_0/PLAN_U_2_0_Evidence_Discovery_Package/data/ut07_intervention_audit.csv; DEC-1282",
     "★★★ 独立确认"),
    ("C758",
     "★★★ **Turgeon 5 萃取剂的诱惑必须拒绝**：看似 5 配体族×14 金属能解 G5，但**①同一篇论文同一模型=1个来源**、"
     "**②`data_status=reported_estimated_parameter`是拟合的平衡常数非实测 D**、"
     "**③D2EHPA/Cyanex572/272/P507/P507dimer 全部酸性磷系=同一族** ⇒ **G5 严格锁箱仍不可行**；"
     "**与 2.0 包自己的 Stop rule 一致（无独立来源族就报告证据天花板，不得降低标准）**",
     "DERIVED（拒绝诱惑）",
     "PLAN_U_2_0/assessment/P2_IMPACT_ASSESSMENT.md; DEC-1283",
     "★★★ 三理由全不成立"),
    ("C759",
     "★★★ **跨数据集一致的数字：Turgeon 5 萃取剂有效秩 2/5、PC1 95.52%，与 1.0 的 2/5、97.80% 几乎相同** "
     "（奇异值 12.51/2.28/1.26/0.63/0.37）；**但致命混淆：Turgeon 的 70 个 K 是同一 equilibrium model 对 5 萃取剂的拟合结果，"
     "若模型形式固定则形状必然相似 ⇒ 是【模型结构】的产物不是【数据】特征** ⇒ "
     "**「秩=2」不能作为「镧系序列本身低维」的独立证据** ⇒ "
     "**正确表述：数值上一致但不能独立支持，仍需不同来源的实测 D 曲线**",
     "DERIVED（跨数据集对比）",
     "PLAN_U_2_0/assessment/TURGEON_SHAPE_CHECK.md; DEC-1284",
     "★★★ artifact 风险")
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

    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d+)", txt)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    cids = sorted(set(int(m) for m in re.findall(r"^\| C(\d{3})", t2, re.M)))
    cgaps = [n for n in range(cids[0], cids[-1] + 1) if n not in cids]
    print("DEC: %d 条 DEC-%03d..DEC-%03d 缺口 %s"
          % (len(ids), ids[0], ids[-1], gaps if gaps else "无"))
    print("台账: %d 条 C%03d..C%03d 缺口 %s"
          % (len(cids), cids[0], cids[-1], cgaps if cgaps else "无"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())