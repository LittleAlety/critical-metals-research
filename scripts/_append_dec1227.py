import io
import re

DECS = [
    ("DEC-1227",
     "【★★★★★★ ★★★ ★★ **UT06 逐稀释剂检验：10/10 组合全部违反下界，但「违反原因」不能唯一归因**】 "
     "**★ 检验设置**：`ΔlogD = logD(0.40) − logD(0.20)`，逐稀释剂逐金属，"
     "对比三种参数组合的下界：**(2,4) = 0.6021（退化）**、**(2,3) = 0.6209**、**(3,4) = 0.9614**。"
     "**★ 结果：三种组合下都是【违反 10/10】**："
     "**Nd 的 ΔlogD = −0.005 / 0.009 / 0.187 / 0.360 / 0.000**；"
     "**Dy 的 ΔlogD = −0.004 / −0.011 / −0.009 / −0.048 / 0.000** "
     "⇒ **全部远低于 0.6209。**"
     "**★★ 但必须立即区分两件事**："
     "**① (2,4) 组合是【退化】的**（DEC-1198：下界 = n_min·log10(L2/L1) = 0.6021，与 M 和稀释剂无关）"
     "⇒ **「逐稀释剂违反」在退化组合下【没有区分力】**；"
     "**② (2,3) 与 (3,4) 是非退化的**，才真正使用了金属负载信息 ⇒ **这两个组合下的违反才是有效结论。**"
     "**★ ⇒ 之前的「Dy 违反下界 0.6015」（DEC-1197）只依赖「L 翻倍」这个实验设计，"
     "不依赖任何数据 —— 本轮把它升级为「用非退化组合也违反」。**",
     "PLAN_U/december_sprint/outputs_auditor/ut06_per_diluent.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1228",
     "【★★★★★★ ★★★ ★★ **「违反」的原因是真实饱和还是测量天花板？—— 用饱和点 D 值的 26.7 倍跨度否证天花板假说】** "
     "**★ 替代解释**：原文自述「reaching values up to **1000**」，"
     "而我提取的 Dy 有 4 个点落在 logD ≈ 2.99–3.06（D ≈ 970–1160）⇒ "
     "**可能不是物理平台，而是「D > 1000 测不准」的测量天花板**（这正是 PLAN U 的 P0/P1 之争）。"
     "**★★ 天花板假说有一个【可证伪的硬预测】**："
     "**若饱和来自同一个仪器上限，则所有稀释剂的饱和点应落在同一个 D（±0.15 log）。**"
     "**★ 实测各组的饱和点**："
     "**Hexane-Nd：logD 2.70（D 500）**；**Cyclohexanone-Nd：2.54（347）**；"
     "**1-Octanol-Nd：1.64（D ≈ 44）**；**Hexane-Dy：3.06（1160）**；"
     "**Cyclohexanone-Dy：2.99（974）**；**Solvent 70-Dy 与 Toluene-Dy：均 2.99（969）**；"
     "**1-Octanol-Dy：2.17（147）**。"
     "**★★ ⇒ 饱和点 D 从 44 到 1160，跨越 26.7 倍（logD 跨 1.43）** "
     "⇒ **面对同一个仪器上限不可能有这么大的跨度 ⇒ 天花板假说【被否证】。**"
     "**★ 决定性反例**：**1-Octanol 的 Nd 在 D ≈ 44 就饱和**，"
     "而 **Hexane 的 Dy 一直涨到 D ≈ 1160** ⇒ **低值处的饱和不可能是仪器上限造成的。**"
     "**★★ ⇒ 正确结论是【两种机制并存且可分离】**："
     "**· 低 D 处的饱和（如 1-Octanol 的 Nd 在 D≈44、Dy 在 D≈147）⇒ 真实化学饱和（P0）；**"
     "**· 高 D 处的饱和（logD ≈ 3.0，D ≈ 1000）⇒ 可能含测量上限成分（P1），无法排除。**",
     "PLAN_U/december_sprint/outputs_auditor/ut06_saturation_points.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1229",
     "【★★★★★★ ★★ **UT06 的最终表述：它可以否定「n=2–4 的幂律」，但不能否定「固定正状态模型」**】 "
     "**★ 表观幂律指数（`ΔlogD / log10(L2/L1)`）的逐浓度对平均值**："
     "**Nd：0.01→0.05 = 2.30；0.05→0.10 = 3.35；0.10→0.20 = 2.20；0.20→0.40 = 0.37（骤降）**；"
     "**Dy：1.70 / 2.58 / 1.00 / −0.05（骤降）** "
     "⇒ **低浓度段确实接近 n = 2–3（与 UT05 的 2≤n≤4 一致），高浓度段骤降到 ≈0。**"
     "**★★ ⇒ 严格表述（替换此前的「Dy 违反下界」）**："
     "**「UT06 的下界检验在 0.20→0.40 M 段失效（10/10 组合违反），"
     "且表观幂律指数从 2.2–3.4 降到 ≈0 ⇒ 存在真实的饱和过程。"
     "但由于部分饱和点接近原文声明的 D ≈ 1000 上限，不能排除测量天花板的贡献。"
     "⇒ UT06 不能用来【否定】固定正状态模型 —— "
     "它只能说明【在 0.20 M 以上，D 的增长已远低于 n=2–4 的幂律预期】。」**"
     "**★ ⇒ 这把 UT06 从「否定性证据」降级为「限定适用范围」的证据**，"
     "**与 PLAN U 的证据分级（E0–E5）一致**：**这是 E1（描述性）而非 E2（结构性反驳）。**",
     "PLAN_U/december_sprint/outputs_auditor/UT06_PER_DILUENT.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C702",
     "★★★ **UT06 逐稀释剂：三种组合下均违反 10/10**（ΔlogD(0.20→0.40)：Nd −0.005/0.009/0.187/0.360/0.000、"
     "Dy −0.004/−0.011/−0.009/−0.048/0.000，全部远低于 0.6209）；"
     "**(2,4) 组合退化（=0.6021，与 M/稀释剂无关）⇒ 无区分力**；"
     "**(2,3) 与 (3,4) 非退化 ⇒ 才真正使用金属负载信息 ⇒ 其违反才是有效结论**；"
     "**这把此前的「Dy 违反 0.6015」（只依赖 L 翻倍）升级为「非退化组合也违反」**",
     "DERIVED（逐稀释剂检验）",
     "PLAN_U/december_sprint/outputs_auditor/ut06_per_diluent.csv; DEC-1227",
     "★★★ 退化与非退化须分开"),
    ("C703",
     "★★★ **天花板假说被否证（饱和点 D 跨 26.7 倍）**：天花板预测「所有稀释剂同一 D 处截断」；"
     "**实测饱和点：1-Octanol-Nd D≈44、Hexane-Nd 500、Cyclohexanone-Nd 347、"
     "1-Octanol-Dy 147、Solvent70-Dy 与 Toluene-Dy 969、Cyclohexanone-Dy 974、Hexane-Dy 1160** ⇒ "
     "**D 跨 44–1160（26.7 倍）、logD 跨 1.43** ⇒ 同一仪器上限不可能有此跨度 ⇒ **假说否证**；"
     "**决定性反例：1-Octanol 的 Nd 在 D≈44 就饱和，而 Hexane 的 Dy 到 1160** ⇒ "
     "**低 D 处饱和必是真实化学饱和（P0）；高 D 处（≈1000）可能含测量上限（P1）⇒ 两机制并存可分离**",
     "OBSERVED（饱和点对比）",
     "PLAN_U/december_sprint/outputs_auditor/ut06_saturation_points.csv; DEC-1228",
     "★★★ 决定性反例"),
    ("C704",
     "★★ **UT06 从「否定性证据」降级为「限定适用范围」**：表观幂律指数 Nd 2.30/3.35/2.20/**0.37**、"
     "Dy 1.70/2.58/1.00/**−0.05** ⇒ **低浓度段接近 n=2–3（与 UT05 的 2≤n≤4 一致）、高浓度骤降** ⇒ "
     "**严格表述：「UT06 在 0.20→0.40M 段失效且存在真实饱和，但部分饱和点接近 D≈1000 上限，"
     "不能排除测量天花板 ⇒ 不能用来【否定】固定正状态模型，只能说明【0.20M 以上 D 增长远低于 n=2–4 幂律预期】」** ⇒ "
     "**证据级别 = E1（描述性）而非 E2（结构性反驳）**",
     "DERIVED（证据降级）",
     "PLAN_U/december_sprint/outputs_auditor/UT06_PER_DILUENT.md; DEC-1229",
     "★★ 与 E0–E5 分级一致")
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