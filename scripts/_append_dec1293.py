import io
import re

DECS = [
    ("DEC-1293",
     "【★★★★★★ ★★★ ★★ **Thakur 1993 经 Sci-Hub 获取（416 KB）：UT07 审计的最后一个待定条目已裁决 —— "
     "【不能满足 UT07】】** "
     "**★ 背景**：**2.0 包 `ut07_intervention_audit.csv` 里，Thakur 1993 是唯一标 `Needs full-text check` 的条目。**"
     "**★ 本轮经 Sci-Hub 获取全文（416 KB、10 页、17,947 字符）并严格核对 `UT07_ACCEPTANCE.md` 的 7 条**："
     "**✅ 满足 2 条**："
     "**【2】一个金属的初始进料浓度在多个水平变化**：Nd 0.05/0.10/0.20/0.30 M 四个水平；"
     "**【4】条件固定或明示**：1.0 M 20% 皂化 PC 88A + 5% isodecanol，O/A=1.0，HCl，Hi 已校正。"
     "**❌ 不满足 3 条**："
     "**【3】其他金属进料固定**：Table 1 的实验【只有 Nd】，其他金属【不在体系中】；"
     "**【5】每个追踪金属在每个扰动水平都测 D**：**La/Ce/Pr/Sm 的 D 是「computed theoretically」不是实测**；"
     "**【6】足够多的独立扰动方向**：只有 1 个方向（Nd），秩检验需 ≥3。"
     "**⚠ 部分 2 条**：【1】追踪 3 个镧系（论文涉及 5 个但实测只 Nd）、【7】不确定度（未见 triplicate）。"
     "**★★★ 决定性排除理由（原文逐字）**："
     "**「Similar data (D vs Hi) for La, Ce, Pr and Sm, were **computed (Table 2) theoretically** "
     "using the data of Table 1 and the following relationship reported by Thakur [3]」** "
     "⇒ **Table 2 是从 Nd 的单金属数据【理论推算】的，没有任何跨金属耦合信息。**"
     "**★★ 且它触犯 `UT07_ACCEPTANCE.md` 的两条明确禁止项**："
     "**「单金属饱和」（Table 1 就是）、「模拟 Jacobian」（Table 2 就是）。**",
     "PLAN_U_2_0/week3/THAKUR_UT07_VERDICT.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1294",
     "【★★★★★★ ★★★ ★★ **Thakur 不能用于 UT07，但它的 Table 1 意外填补了 M4（酸竞争）的空白** "
     "—— 而 M4 是 Week 2 约束图里唯一无强约束的机制】 "
     "**★ 转折**：**Thakur 的 Table 1 是【单金属 Nd 的 D vs 校正初始酸度 Hi】在 4 个浓度下的 20 个实测点。**"
     "**★ 数据（逐字转录）**："
     "**Nd=0.05 M：−0.10→7.50；−0.05→2.00；0.00→0.89；0.20→0.05；0.20→0.03；**"
     "**Nd=0.10 M：−0.20→3.39；−0.15→1.65；−0.10→1.02；0.00→0.36；0.20→0.03；**"
     "**Nd=0.20 M：−0.20→0.67；−0.15→0.52；−0.10→0.37；0.00→0.18；0.20→0.02；**"
     "**Nd=0.30 M：−0.20→0.39；−0.15→0.30；−0.10→0.23；0.00→0.12；0.20→0.02。**"
     "**★ 拟合 `log D` vs `Hi`（线性）的结果**："
     "**Nd=0.05 M：斜率 −7.280、R²=0.9875；**"
     "**Nd=0.10 M：−5.046、R²=0.9980；**"
     "**Nd=0.20 M：−3.859、R²=0.9822；**"
     "**Nd=0.30 M：−3.252、R²=0.9873。**"
     "**★★ ⇒ 四个浓度下 D 都随 Hi 严格递减，R² 均 > 0.98 ⇒ M4 得到半定量强约束。**"
     "**★★★ 但必须守住一条**：**不能声称「3 H⁺/M³⁺」** —— "
     "**原文的 Hi 是【校正后的初始酸度】（M）且可为负值（负 = 溶剂仍部分皂化）** ⇒ "
     "**在 Hi ≤ 0 处 `log[H⁺]` 无定义 ⇒ 无法算出标准的 `d logD/d log[H⁺]` 斜率** ⇒ "
     "**不能定量确认 3 H⁺/M³⁺ 计量。**",
     "PLAN_U_2_0/week3/M4_ACID_CONSTRAINT.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1295",
     "【★★★★★★ ★★ **一个值得注意的模式：斜率随 Nd 浓度系统性变化（−7.28 → −3.25）** "
     "—— 但我不把它解释成「负载效应」，因为无法排除其他解释】 "
     "**★ 观测**：**Nd 从 0.05 M 到 0.30 M，`d logD/d Hi` 从 **−7.28** 变为 **−3.25**"
     "（单调、跨 2.2 倍）。**"
     "**★ 直觉解释**：**高金属负载下，自由 PC 88A 减少 ⇒ 酸度变化对 D 的影响被压缩** "
     "⇒ **这与「负载效应」一致。**"
     "**★★ 但我不采用这个解释，理由**："
     "**① 只有一个金属（Nd）⇒ 无法与「浓度相关的活度系数变化」区分；**"
     "**② Hi 是【初始】而非平衡酸度 ⇒ 高负载时「实际 Hi 变化幅度」可能与标称不同；**"
     "**③ 斜率与浓度的关系可能只是【回归区间不同】造成的（不同浓度用了不同的 Hi 区间）。**"
     "**★★ ⇒ 正确表述**：**「观测到 `d logD/d Hi` 随 Nd 浓度单调减弱（−7.28 → −3.25），"
     "与负载效应定性一致，但【不能确认】其机制（需平衡酸度与自由配体数据）。」** "
     "**★ 这与本项目一贯的纪律一致：**描述性的单调关系不等于机制**。**",
     "PLAN_U_2_0/week3/M4_ACID_CONSTRAINT.md",
     "★★★★★★ 已记录（2026-12-05）"),
]

ROWS = [
    ("C768",
     "★★★ **Thakur 1993 经 Sci-Hub 获取（416 KB）并裁决 UT07**：7 条验收中 **✅2（Nd 4 个浓度、条件明示）"
     "❌3（其他金属不在体系、5 金属 D 是理论推算、仅 1 个扰动方向）⚠2**；"
     "**决定性理由（原文逐字）：「La, Ce, Pr and Sm, were computed (Table 2) theoretically using the data of "
     "Table 1」** ⇒ **Table 2 是从 Nd 推算的、无跨金属耦合信息**；"
     "**且触犯两条禁止项：单金属饱和、模拟 Jacobian** ⇒ **不能满足 UT07**",
     "OBSERVED（全文核对）",
     "PLAN_U_2_0/week3/THAKUR_UT07_VERDICT.md; DEC-1293",
     "★★★ UT07 最后待定项已裁决"),
    ("C769",
     "★★★ **Thakur Table 1 意外填补 M4（酸竞争）的空白** —— M4 是 Week 2 约束图里唯一无强约束的机制；"
     "**20 个实测点（Nd 4 浓度 × 5 酸度）**；**拟合 logD vs Hi：Nd=0.05 M 斜率 −7.280(R²=0.9875)、"
     "0.10 M −5.046(R²=0.9980)、0.20 M −3.859(R²=0.9822)、0.30 M −3.252(R²=0.9873)** ⇒ "
     "**四浓度均严格递减、R²>0.98 ⇒ M4 得半定量强约束**；"
     "**但守住：不能声称「3 H⁺/M³⁺」—— Hi 可为负、非平衡 [H⁺]，log[H⁺] 在 Hi≤0 处无定义**",
     "DERIVED（约束填补）",
     "PLAN_U_2_0/week3/M4_ACID_CONSTRAINT.md; DEC-1294",
     "★★★ 意外收获"),
    ("C770",
     "★★ **斜率随 Nd 浓度单调变化（−7.28→−3.25，跨 2.2 倍）但【不解释为负载效应】** —— "
     "**三理由：①只有一个金属，无法与活度系数变化区分 ②Hi 是初始非平衡酸度 ③斜率-浓度关系可能只是回归区间不同** ⇒ "
     "**正确表述：「观测到 d logD/d Hi 随 Nd 浓度单调减弱，与负载效应定性一致，但不能确认机制（需平衡酸度与自由配体数据）」** ⇒ "
     "**描述性单调关系 ≠ 机制**",
     "DERIVED（防过度解释）",
     "PLAN_U_2_0/week3/M4_ACID_CONSTRAINT.md; DEC-1295",
     "★★ 不越界解释")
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