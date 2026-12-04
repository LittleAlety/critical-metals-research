import io
import re

DECS = [
    ("DEC-1240",
     "【★★★★★★ ★★★ ★★ **n 不是常数：逐稀释剂的 n 跨度 0.92，与 Kajan 2021 独立测得的 0.96 几乎相同** "
     "—— 且族趋势完全一致（烷烃 > 酮 > 伯醇）】 "
     "**★ 检验设计**：**Langmuir 的 n 若为真实协同指数，则应随稀释剂变化**（Kajan 2021 的核心结论："
     "「n 不是配体的固有属性，而是配体 × 金属 × 稀释剂的三元函数」）。"
     "**⇒ 我放开为【逐稀释剂独立的 K 与 n】（11 参数 / 25 点）重新拟合。**"
     "**★★ 结果（Nd）**：**Hexane 3.081 / Cyclohexanone 2.724 / Solvent 70 2.715 / "
     "Toluene 2.625 / 1-Octanol 2.166** "
     "⇒ **跨度 2.17–3.08 = 0.92**。"
     "**★ 与 Kajan 2021（Eu，23 个稀释剂）对比**："
     "**Kajan 的稀释剂效应跨度 = 0.96（Eu）/ 1.45（Am）** "
     "⇒ **本拟合的 0.92 与 Kajan 的 0.96 几乎相同。**"
     "**★★ 更关键：族趋势完全一致**："
     "**Kajan：烷烃（3.3–3.7）> 仲酮（2.84–3.00）> 伯醇（2.74–2.80）**；"
     "**本拟合：烷烃 Hexane 3.08 > 酮 Cyclohexanone 2.72 > 伯醇 1-Octanol 2.17** "
     "⇒ **两个独立数据集（不同金属 Eu vs Nd、不同实验室、不同方法）给出一致的族序。**",
     "PLAN_U/december_sprint/outputs_auditor/n3_vs_kajan.csv",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1241",
     "【★★★★★★ ★★★ **但必须严格限定：这是【趋势一致】，不是【配位数已被识别】** —— "
     "三条限制使 E4 不能成立】 "
     "**★ 限制一（概念不同）**：**Kajan 的 n 是 log-log 斜率**（某浓度区间的表观阶数）；"
     "**本拟合的 n 是 Langmuir 协同指数**（全曲线的饱和形状参数）。**两者不是同一个量。**"
     "**★ 限制二（金属不同）**：**Kajan 测 Eu/Am（f 区后半），本数据是 Nd/Pr/Dy（f 区前半）**；"
     "**配位数随离子半径变化** ⇒ 跨金属比较本身有系统差。"
     "**★ 限制三（参数饱和）**：**逐稀释剂 n 是 11 参数 / 25 点**，**AICc 会大幅惩罚**"
     "（AICc = −56.1，与共享 n 的 −57.0 几乎相同 ⇒ **自由拟合【不】比共享更好**）"
     "⇒ **这个自由拟合不能用来主张「模型改进」，只能用来【看 n 的族依赖是否出现】。**"
     "**★★ ⇒ 正确表述**："
     "**「Langmuir 拟合给出的 n 在 2.17–3.08 之间，跨度 0.92，与 Kajan 2021 独立测得的"
     "表观配位数跨度（0.96）几乎相同，且族趋势一致（烷烃 > 酮 > 伯醇）。"
     "但两者的定义不同（全曲线指数 vs log-log 斜率）、金属不同（Nd vs Eu）、"
     "且本数据只有 5 个浓度 ⇒ n=3 应被视为【有效协同指数】，而非【真实配位数】。」**"
     "**★ ⇒ 证据级别**：**这是对「n 随稀释剂变化」的【独立趋势确认】（E1→E2 之间），"
     "不是 E4（机制识别）** —— 因为 E4 要求【直接测量配位数】，而这里只是两个间接指标的定性一致。",
     "PLAN_U/december_sprint/outputs_auditor/n3_vs_kajan.csv",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1242",
     "【★★★★★★ ★★★ **一个重要的正面结论：本数据与 Kajan 的一致性【打破了「Gergoric 数据集特有」的怀疑】** "
     "—— 这是本项目第一次跨数据集验证】 "
     "**★★ 背景**：DEC-1239 曾指出，「三种金属一致」**不能排除该数据集的共同系统误差**，"
     "因为它们是同一配体、同一批实验、同一浓度序列的三个探针。"
     "**★ 本轮的结果部分解决了这个问题**："
     "**Kajan 2021 是完全独立的数据集**（不同实验室、不同金属 Eu/Am、不同配体族、23 个稀释剂）。"
     "**而本拟合的 n 跨度（0.92）与族趋势（烷烃>酮>伯醇）与它一致** ⇒ "
     "**「n 随稀释剂变化」这个规律不是 Gergoric 数据集的伪影。**"
     "**★★ 但必须说清它【解决了什么、没解决什么】**："
     "**· 解决了**：「n 依赖稀释剂」这一【规律】的跨数据集一致性 ⇒ 稀释剂效应是真实的；"
     "**· 没解决**：「存在平台（P2）」这一【结论】的跨数据集验证 —— "
     "**因为 Kajan 的 n 是低浓度斜率，与「高浓度是否饱和」无关。**"
     "**⇒ 要验证「平台」是否跨数据集存在，需要【另一个配体在宽浓度范围的 D 数据】，"
     "而本项目的候选是 Narita 2013 / Kajan 2021 / OSTI 1831687 —— 下一个任务应做这个。**",
     "PLAN_U/december_sprint/outputs_auditor/n3_vs_kajan.csv",
     "★★★★★★ 已记录（2026-12-05）"),
]

ROWS = [
    ("C715",
     "★★★ **n 不是常数：逐稀释剂 n 跨度 0.92，与 Kajan 2021 的 0.96 几乎相同** —— "
     "放开为逐稀释剂 K 与 n（11 参数/25 点）得 **Hexane 3.081 / Cyclohexanone 2.724 / Solvent 70 2.715 / "
     "Toluene 2.625 / 1-Octanol 2.166**，**跨度 0.92**；**Kajan（Eu，23 稀释剂）跨度 0.96/1.45** ⇒ "
     "**几乎相同**；**且族趋势完全一致：Kajan 烷烃>仲酮>伯醇 vs 本拟合 3.08>2.72>2.17** ⇒ "
     "**两个独立数据集（不同金属、不同实验室、不同方法）给出一致的族序**",
     "DERIVED（跨数据集趋势对比）",
     "PLAN_U/december_sprint/outputs_auditor/n3_vs_kajan.csv; DEC-1240",
     "★★★ 跨数据集一致"),
    ("C716",
     "★★★ **但只是趋势一致，不是配位数已被识别（三条限制）**：①**概念不同**（Kajan 的 n 是 log-log 斜率，"
     "本拟合 n 是 Langmuir 全曲线协同指数）②**金属不同**（Eu/Am vs Nd/Pr/Dy，配位数随离子半径变）"
     "③**参数饱和**（11 参数/25 点，AICc −56.1 与共享 n 的 −57.0 几乎相同 ⇒ 自由拟合不比共享更好）⇒ "
     "**只能看族依赖，不能主张模型改进** ⇒ **正确表述：「n 在 2.17–3.08、跨度 0.92，与 Kajan 0.96 几乎相同、"
     "族趋势一致，但定义/金属/点数三重不同 ⇒ n=3 是【有效协同指数】而非【真实配位数】」** ⇒ "
     "**证据级别：独立趋势确认（E1→E2 之间），不是 E4（机制识别）**",
     "DERIVED（证据限定）",
     "PLAN_U/december_sprint/outputs_auditor/n3_vs_kajan.csv; DEC-1241",
     "★★★ 不越级声称"),
    ("C717",
     "★★★ **部分打破「Gergoric 数据集特有」的怀疑**：DEC-1239 曾指出三金属一致不能排除数据集共同系统误差；"
     "**Kajan 2021 是完全独立数据集（不同实验室、Eu/Am、23 稀释剂）**，"
     "**本拟合 n 跨度 0.92 与族趋势（烷烃>酮>伯醇）与之一致** ⇒ "
     "**「n 依赖稀释剂」这一【规律】不是 Gergoric 的伪影**；"
     "**但【没】验证「存在平台（P2）」—— Kajan 的 n 是低浓度斜率、与高浓度饱和无关** ⇒ "
     "**要验证平台需另一个配体在宽浓度范围的 D 数据（Narita 2013 / Kajan 2021 / OSTI 1831687）**",
     "DERIVED（跨数据集验证）",
     "PLAN_U/december_sprint/outputs_auditor/n3_vs_kajan.csv; DEC-1242",
     "★★★ 首次跨数据集验证")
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