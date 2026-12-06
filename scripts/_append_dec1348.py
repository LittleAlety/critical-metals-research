import io
import re

DECS = [
    ("DEC-1348",
     "【★★★★★★ ★★★ ★★ **U049 候选 2 成功获取：1970 年 Iowa State 博士论文（OSTI 4102449，"
     "3,752,649 字节、133 页），是【迄今最接近 UT07 的数据集】**】 "
     "**★ 获取路径**：精确词组检索 → `10.2172/4102449` → Unpaywall `is_oa=true, oa_status=green` "
     "→ **`https://www.osti.gov/servlets/purl/4102449`** ⇒ **%PDF 成功。**"
     "**★ 论文**：**「Prediction of Equilibrium Data for the Solvent Extraction of "
     "Di-(2-ethylhexyl) Phosphoric Acid in Amsco」**，IS-T-412，Iowa State University，1970 年 8 月。"
     "**★★ 核心事实（逐字）**：**「The total aqueous lanthanide concentration, XT, was **kept constant** "
     "and the mole fraction of samarium in the aqueous phase was varied from **0.1 to 0.9**. "
     "The aqueous acidity was also varied from **0.35 M to 0.9 M**.」**"
     "**⇒ **总浓度固定 + 摩尔分数扫描 + 酸度扫描，三元 Sm/Nd/Ce 体系。**"
     "**★ 数据表**：**Table 2/3（二元 Sm-Nd @ 0.64/0.11 M）、Table 4（Sm-Nd 交互效应）、"
     "Table 8（三元 @ xSm/(xSm+xNd)≈0.9）、Table 9（二元子体系）、Table 10/11/12（三元交互效应 @ 0.1/0.5/0.9）。**"
     "**★★★ 结论章明写：「总交互效应 ΔYT 等于各单独交互效应之和」（ΔYT = ΔYSm + ΔYNd）"
     "⇒ **这正是「可加性 = 无高阶耦合」的表述，与 UT07 的 rank ≤ 1 直接相关。**",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE2_1970_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1349",
     "【★★★★★★ ★★★ ★★ **UT07 验收首次出现「3/7 满足」—— 第 6 条「足够独立扰动方向」【首次满足】**】 "
     "**★★ 与之前所有候选的对比**："
     "**· 2.0 包审计的 7 条：确认满足 = **0 个**；**"
     "**· Thakur 1993（我上轮核对）：完全满足 **2/7**；**"
     "**· **1970 三元体系（本轮）：完全满足 **3/7**，其中【第 6 条首次满足】。**"
     "**★ 逐条**："
     "**【1】混合金属 ≥3 镧系 → **✅**（三元 Sm/Nd/Ce）；**"
     "**【2】一个金属进料多水平 → **⚠ 部分**（变的是摩尔分数，不是绝对浓度）；**"
     "**【3】其他金属固定 → **❌ 严格不满足**（总浓度固定 ⇒ 其他金属反向变化）；**"
     "**【4】条件固定或明示 → **⚠ 部分**（酸度是变量，但每张表内恒定）；**"
     "**【5】每金属都测 D → **✅**（Table 8/9）；**"
     "**【6】足够独立扰动方向 → **✅（首次！）**三元体系有 2 个独立组成变量（xCe、xSm）"
     "⇒ 足以确定 2×2 Jacobian；**"
     "**【7】不确定度与重复 → 待查。**",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE2_1970_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1350",
     "【★★★★★★ ★★★ ★★ **UT07 仍为 NOT_TESTED，但依据【必须再次精确化】** —— "
     "从「找不到数据」变为「有近似数据，但设计偏离定义」】 "
     "**★★★ 该论文【不能】直接用于 UT07 的正式秩检验，三个偏离**："
     "**① **不是「单一金属扰动」**：总浓度固定 ⇒ 改 Sm 时 Nd 必然反向变化；**"
     "**② **酸度是变量而非固定**（0.35–0.9 M）；**"
     "**③ **测的是「有机相总浓度 YT」与「分离因子 β」，不是逐金属 D 矩阵**"
     "（虽可由 YT 与 β 反推，但需额外假设）。**"
     "**★ 但它是【迄今最接近】的数据集**："
     "**· 三元体系 + 2 个独立组成变量 ⇒ 可构造 2×2 Jacobian；**"
     "**· Table 10/11/12 明确给「交互效应」⇒ 这几乎就是响应矩阵的原始形式；**"
     "**· 结论章的「ΔYT = ΔYSm + ΔYNd」可加性表述 ⇔ rank ≤ 1 的含义。**"
     "**★★★ ⇒ CEIL-1 的表述改为**："
     "**「文献中存在【近似】数据（1970 三元体系，3/7 满足），但不满足『单一金属扰动』这一条；"
     "UT07 仍 NOT_TESTED，依据从『找不到数据』变为『有近似数据但设计偏离定义』。」**",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE2_1970_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1351",
     "【★★★★★★ ★★★ **一个方法论验证：我上轮写的「纪律第二十七条」被【本轮实证】了** "
     "—— 同一批数据库，精确词组让我找到了 teammate 漏掉的最接近数据】 "
     "**★ 事实链**："
     "**① `literature-scout` 用 20 条裸关键词，命中 107–58,167 条，结论「UT07 数据不存在」；**"
     "**② 我用 `\"entire lanthanide series\" extraction D2EHPA`（4 条）、"
     "`\"all lanthanides\" AND \"distribution ratio\"`（96 条）、`\"14 lanthanides\" extraction`（153 条）；**"
     "**③ 从中找到 4 个候选，其中 **1970 三元体系已成功获取，且是 UT07 迄今最接近的数据（3/7）**。**"
     "**★★★ ⇒ 这直接验证了 DEC-1344（纪律第二十七条）**："
     "**「把检索任务交给 agent 时，必须给出【检索式规范】：①精确词组 ②命中数上限（>500 即失败）"
     "③逐条筛选记录 ④候选必须定论。」** "
     "**★ 若我上轮接受了「未找到」，UT07 的 CEIL-1 就会被错误地固化为「文献中确实不存在」"
     "—— **而实际上存在一个 3/7 满足的近似数据集。** "
     "**⇒ 这是「检索强度差异」导致的【结论实质性改变】的实例，不是形式问题。**",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE2_1970_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
]

ROWS = [
    ("C823",
     "★★★ **U049 候选 2 成功获取：1970 Iowa State 博士论文（OSTI 4102449，3,752,649 字节、133 页）** —— "
     "**路径：精确词组 → 10.2172/4102449 → Unpaywall green → osti.gov/servlets/purl/4102449**；"
     "**核心：总浓度固定（0.64/0.11 M）+ Sm 摩尔分数 0.1→0.9 + 酸度 0.35–0.9 M，三元 Sm/Nd/Ce**；"
     "**表：Table 2/3 二元、Table 4 交互、Table 8 三元、Table 9 二元子体系、Table 10/11/12 三元交互**；"
     "**★ 结论章「ΔYT = ΔYSm + ΔYNd」⇒ 可加性 ⇔ rank ≤ 1**",
     "OBSERVED（来源获取）",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE2_1970_VERDICT.md; DEC-1348",
     "★★★ 最接近的数据"),
    ("C824",
     "★★★ **UT07 验收首次 3/7 满足，第 6 条「足够独立扰动方向」首次满足** —— "
     "**对比：2.0 包审计 7 条=0 满足、Thakur=2/7、1970 三元=3/7**；"
     "**逐条：①≥3 镧系✅ ②一个金属多水平 ⚠部分（摩尔分数非绝对浓度）③其他金属固定 ❌严格不满足 "
     "④条件固定 ⚠部分（酸度是变量）⑤每金属都测 D✅ ⑥足够独立扰动方向✅首次（三元有 2 个独立组成变量 xCe、xSm）"
     "⑦不确定度待查**",
     "OBSERVED（验收判定）",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE2_1970_VERDICT.md; DEC-1349",
     "★★★ 首次 3/7"),
    ("C825",
     "★★★ **UT07 仍 NOT_TESTED 但依据再精确化** —— **三处偏离：①非单一金属扰动（总浓度固定⇒改 Sm 时 Nd 反向变）"
     "②酸度是变量 ③测的是有机相总浓度 YT 与分离因子 β 而非逐金属 D 矩阵（需额外假设反推）** ⇒ "
     "**CEIL-1 改为「文献中存在近似数据（3/7），但不满足『单一金属扰动』；依据从『找不到数据』"
     "变为『有近似数据但设计偏离定义』」**",
     "DERIVED（判定精确化）",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE2_1970_VERDICT.md; DEC-1350",
     "★★★ 依据变了"),
    ("C826",
     "★★★ **纪律第二十七条被本轮实证** —— **teammate 20 条裸关键词判「UT07 数据不存在」；"
     "我用精确词组（4/96/153 条）找到 4 候选，其中 1970 三元体系已获取且是 UT07 迄今最接近数据（3/7）** ⇒ "
     "**若我上轮接受「未找到」，CEIL-1 会被错误固化为「文献中确实不存在」——而实际存在 3/7 的近似数据集** ⇒ "
     "**这是「检索强度差异」导致【结论实质性改变】的实例，不是形式问题**",
     "DERIVED（方法论验证）",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE2_1970_VERDICT.md; DEC-1351",
     "★★★ 实证了纪律")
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