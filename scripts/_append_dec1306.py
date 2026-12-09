import io
import re

DECS = [
    ("DEC-1306",
     "【★★★★★★ ★★★ ★★ **继续推进 CEIL-2 的结果：没有找到第 3 个全序列来源，"
     "但找到了【52 页的领域权威综述】CCR 2023**】 "
     "**★ 攻击路径**：从 Liu2022 / Flores2022 / Baldwin2018 的【施引文献网络】出发"
     "（OpenAlex `filter=cites:`），而非关键词检索 —— **因为关键词检索信噪比太低**"
     "（如「lanthanide extraction distribution ratio」返回 18,478 条）。"
     "**★ 找到并获取的 3 篇新文献**："
     "**① Kolesar et al., RSC Adv. 2025（`10.1039/d5ra00815h`，1,158,035 字节）** —— "
     "**排除**：聚焦 Am/Cm 分离，镧系仅 9 个且【无 D 值表】；"
     "**② Peroutka, Galley & Shafer, Coord. Chem. Rev. 2023（`10.1016/j.ccr.2023.215071`，"
     "OSTI 2422093，1,975,341 字节、52 页、205,320 字符、15 个镧系、30 处 EXAFS、29 处 1:3）** —— "
     "**是综述不是数据源，但极其重要（见 DEC-1307）**；"
     "**③ `d2nj05663a`（NJ 2023）** —— **RSC 403 + Utwente 403，未获取 ⇒ 无法判定**。"
     "**★★ ⇒ CEIL-2【没有被解除】**：仍然只有 2 个独立全序列 D 来源。"
     "**★ 但本轮新增两个「排除项」，使天花板的论证更完整。**"
     "**★★ 必须如实记录一个「已知的未知」**：`d2nj05663a` 未获取 ⇒ **不能算作「已排除」**。**",
     "PLAN_U_2_0/week5/CEILING_AUTHORITY.md",
     "★★★★★★ 已记录（2026-12-06）"),
    ("DEC-1307",
     "【★★★★★★ ★★★ ★★ **CCR 2023 综述从【领域层面】独立确认了我们的三个 CEIL 中的两个** "
     "—— 这是本轮最重要的收获】 "
     "**★★★ 五条关键权威陈述（逐字）**："
     "**① 「there is **insufficient evidence to support a structural change across the Ln series**」；**"
     "**② 「although it would be ideal to collect EXAFS data across the entire series, "
     "**it has not been done in a systematic manner**. In particular, **there is a lack of data on "
     "the light Ln** in these systems」；**"
     "**③ 「The contradictions within the literature exist largely because of the "
     "**limited number of physical, spectroscopic and small angle scattering investigations "
     "with multiple Ln**」；**"
     "**④ 「the values ... **merely describes the average number of molecules** and "
     "**does not account for whether they coordinate within the inner- or outer-spheres**」；**"
     "**⑤ Table 5 列出【六组已发表的文献矛盾】**：硝酸根内球 vs 外球、EXAFS 歧义"
     "（[Ln(T2EHDGA)2(H2O)3]3+ 与 [Ln(T2EHDGA)3]3+ 拟合相同）、DLS 折射率是假设、"
     "Ln 对聚集尺寸影响自相矛盾、电荷中性未达成。"
     "**★★★ ⇒ 三个 CEIL 的依据强度变化**："
     "**· CEIL-1（UT07）：从「我检索不到」→「领域综述也说多金属研究少」（Q3）；**"
     "**· CEIL-3（机制分离）：从「我们分不开」→「领域也分不开」（Q1+Q2）；**"
     "**· CEIL-2（来源数量）：【不变】** —— 综述不关心「有几个全序列来源」这个问题，"
     "**其依据仍然是「我们的检索」，必须如实说明。**",
     "PLAN_U_2_0/week5/CEILING_AUTHORITY.md",
     "★★★★★★ 已记录（2026-12-06）"),
    ("DEC-1308",
     "【★★★★★★ ★★★ ★★ **CCR 2023 的 Table 2 是对我们 1.0 的【独立第三方佐证】，"
     "同时也给出了一个必须接受的【限定】**】 "
     "**★ 独立佐证（n 随稀释剂族变化）**："
     "**· 本方 1.0（Langmuir 全曲线拟合，Nd）**：Hexane 3.081 / Cyclohexanone 2.724 / "
     "Solvent70 2.715 / Toluene 2.625 / 1-Octanol 2.166 ⇒ **跨度 0.915**；"
     "**· CCR 2023 Table 2（log-log 斜率，多文献汇总）**：Dodecane **2.7–3.7**（Eu 3.7/3.5、"
     "La 2.95、Lu 2.79、Ce 2.7）、2-ketone **2.9**、1-alcohol **2.8**、2-alcohol 2.8、"
     "Chloroform 2.6、Dichloroethane 2.2 ⇒ **跨度 0.90**；"
     "**★★ ⇒ 两者都是「烷烃 > 酮 > 醇」，跨度几乎相同（0.915 vs 0.90）。**"
     "**★ 但必须诚实列出三点不同**："
     "**① 绝对值不同（2.17–3.08 vs 2.48–3.70）；**"
     "**② 文献的烷烃内部差异很大（2.7–3.7）⇒ 说明「金属」本身带来约 1.0 的散布，"
     "而本方只测了 Nd；**"
     "**③ ⇒ 因此「跨度 0.915 vs 0.90」的吻合可能部分是巧合，因为文献的跨度里混了金属效应。**"
     "**★★★ ⇒ 由此引出一个重要限定（见 DEC-1309）。**",
     "PLAN_U_2_0/week5/CCR2023_CROSSCHECK.md",
     "★★★★★★ 已记录（2026-12-06）"),
    ("DEC-1309",
     "【★★★★★★ ★★★ ★★ **UT04 的表述必须再精确化：1:3 是【平均值】，金属间有约 1.0 的散布，"
     "且综述明确指出证据不足以支持跨镧系的【结构性变化】**】 "
     "**★ C1「1:3 配位饱和」现在有【三条】独立证据**："
     "**① LOC（Baldwin，液-液）：理论饱和 0.083 = 0.25/3；**"
     "**② EXAFS（ORNL，固相）：CN = 6 Oa + 3 Oe；**"
     "**③ log-log 斜率（CCR 2023 汇总）：La 2.95 / Lu 2.79 / Ce 2.7 / Eu 3.7, 3.5。**"
     "**★★ 但综述的 Q1 给出关键警告：「insufficient evidence to support a structural change "
     "across the Ln series」；且 Table 2 自身显示 La 2.95 → Eu 3.7 跨度 1.0。**"
     "**★★★ ⇒ 因此不能声称「所有镧系都是 1:3」。正确的表述是**："
     "**「1:3 是【平均】化学计量，获三条独立证据支持；"
     "但金属间有约 1.0 的散布，且领域综述明确指出证据不足以支持跨镧系的结构性变化。」** "
     "**★ 这使 UT04 的判定【维持 PARTIAL (E2)】—— C1 证据更强了，但 C2 仍未被否定，"
     "且「1:3 的普适性」本身也受到限定。**",
     "PLAN_U_2_0/week5/CCR2023_CROSSCHECK.md",
     "★★★★★★ 已记录（2026-12-06）"),
]

ROWS = [
    ("C781",
     "★★★ **继续推进 CEIL-2：未找到第 3 个全序列来源，但获得 CCR 2023 权威综述** —— "
     "**攻击路径改为【施引文献网络】而非关键词检索**（关键词信噪比太低：18,478 条）；"
     "**RSC Adv 2025（1,158,035 字节）排除**（Am/Cm 专题、仅 9 镧系、无 D 值表）；"
     "**CCR 2023（1,975,341 字节、52 页、205,320 字符）获取成功但是综述非数据源**；"
     "**`d2nj05663a` RSC/Utwente 双 403 未获取 ⇒ 已知的未知，不能算已排除** ⇒ **CEIL-2 未解除**",
     "OBSERVED（检索推进）",
     "PLAN_U_2_0/week5/CEILING_AUTHORITY.md; DEC-1306",
     "★★★ CEIL-2 未解"),
    ("C782",
     "★★★ **CCR 2023 从领域层面独立确认了 CEIL-1 与 CEIL-3** —— "
     "**Q1「insufficient evidence to support a structural change across the Ln series」**、"
     "**Q2「EXAFS across entire series has not been done in a systematic manner; lack of data on light Ln」**、"
     "**Q3「limited number of investigations with multiple Ln」**、"
     "**Q4「values merely describe average number, do not account for inner/outer-sphere」**、"
     "**Q5 Table 5 六组文献矛盾（硝酸根内外球、EXAFS 歧义、DLS 折射率假设、聚集尺寸矛盾）** ⇒ "
     "**CEIL-1/CEIL-3 从「本项目的结论」升为「与领域权威独立判断一致」；但 CEIL-2 未获支持**",
     "OBSERVED（权威确认）",
     "PLAN_U_2_0/week5/CEILING_AUTHORITY.md; DEC-1307",
     "★★★ 领域层面确认"),
    ("C783",
     "★★★ **CCR 2023 Table 2 是对 n 稀释剂依赖的独立佐证，但也带限定** —— "
     "**本方（Langmuir，Nd）：3.081/2.724/2.715/2.625/2.166，跨度 0.915**；"
     "**文献（log-log 斜率）：Dodecane 2.7–3.7（Eu 3.7/3.5、La 2.95、Lu 2.79、Ce 2.7）、"
     "酮 2.9、醇 2.8/2.48、氯代 2.6/2.2，跨度 0.90** ⇒ **排序一致（烷烃>酮>醇）、跨度几乎相同**；"
     "**但①绝对值不同 ②文献烷烃内部跨 1.0（金属效应）⇒ 「跨度吻合」可能部分是巧合**",
     "DERIVED（第三方佐证）",
     "PLAN_U_2_0/week5/CCR2023_CROSSCHECK.md; DEC-1308",
     "★★★ 独立但带限定"),
    ("C784",
     "★★★ **UT04 表述再精确化：1:3 是平均值、金属间散布约 1.0、综述称证据不足以支持跨镧系结构变化** —— "
     "**C1 现有三条独立证据（LOC 0.083=0.25/3、EXAFS CN 6,3,6,6、log-log La 2.95/Lu 2.79/Ce 2.7/Eu 3.7,3.5）**；"
     "**但 Q1 警告 + Table 2 自身跨度 1.0 ⇒ 不能声称「所有镧系都是 1:3」** ⇒ "
     "**正确表述：「1:3 是平均化学计量、获三条独立证据，但金属间约 1.0 散布，"
     "且综述明确指出证据不足以支持跨镧系结构性变化」** ⇒ **UT04 维持 PARTIAL (E2)**",
     "DERIVED（精确化）",
     "PLAN_U_2_0/week5/CCR2023_CROSSCHECK.md; DEC-1309",
     "★★★ 平均≠普适")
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