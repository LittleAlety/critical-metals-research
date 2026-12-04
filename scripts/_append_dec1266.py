import io
import re

DECS = [
    ("DEC-1266",
     "【★★★★★★ ★★★ ★★ **团队的独立核实：发现新来源 Zhao 2025，但同时提出决定性警告（同源）** "
     "—— 两者结合使 U038 的结论【保持正确】】 "
     "**★ literature-scout 的核实成果**：**本机 PDF 中还有 Zhao 2025"
     "（`zhao2025_net_branched.pdf`），声称「La–Lu (14 lanthanides)」、正文提及 10 个金属。**"
     "**★★ 但它同时给出一个决定性的警告**：「**Zhao 2025 可能与 Liu2022 同源**」。"
     "**★ 我独立核实了署名（本轮）**："
     "**· Liu2022（d1ra07020g）：Yaoyang Liu, **Chuang Zhao**, ..., **Yang Gao\\***（通讯）, "
     "... Yu Zhou, Caishan Jiao, Meng Zhang ...**；**机构 = Harbin Engineering University**；"
     "**· Zhao2025：**Chuang Zhao**（第一作者）, ..., **Yang Gao\\***（通讯）, ..., "
     "Yu Zhou, Meng Zhang, Caishan Jiao ...**；**机构 = 同一学院**。"
     "**⇒ 6 位共同作者 + 同一机构 + 同一通讯作者 ⇒ 同一课题组 ⇒ 【不计为独立来源】。**"
     "**★★ ⇒ U038 的判定【不变】（外部预测不可行），但理由精确化**："
     "**修正前（不准确）**：「含全镧系曲线的独立来源只有 3 个（Liu2022、Flores2022、Gergoric2017）」；"
     "**修正后（准确）**：「**声称全序列（≥10 金属）的来源有 3 个：Liu2022(14)、Flores2022(14)、"
     "Zhao2025(10)；但其中 2 个同组同源 ⇒ 真正独立的只有 2 个 ⇒ 留一后训练集 1 个**"
     "（若把 Zhao 当独立则 2 个，但那会重复计数）。」",
     "PLAN_U/december_sprint/outputs/U038/FULL_SERIES_SOURCES_AUDITED.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1267",
     "【★★★★★★ ★★ **团队核实间接暴露了我自己的一个分类错误：Gergoric2017 只有 3 个金属，"
     "不是「全序列」**】 "
     "**★ 我先前的表述**：把 Gergoric2017 列为「3 个全序列来源」之一。"
     "**★ 事实**：**Gergoric2017 只有 Nd / Pr / Dy 三个金属** —— **这显然不是「全镧系曲线」。**"
     "**★★ 为什么我会犯这个错**：**Gergoric2017 是本项目 U030 的主数据集，"
     "我在其它分析里反复用它，于是【下意识地把它当成了「重要的 = 全序列的」】。**"
     "**⇒ 这是一个很典型的错误：把一个数据集的【重要性】混淆成了它的【覆盖范围】。**"
     "**★ ⇒ 教训**：**在「来源计数」这类分类任务中，每个来源必须按【客观属性】入表"
     "（金属数、浓度数、是否全序列），而不能凭「它在项目里多重要」来判断。**"
     "**这也说明为什么需要【独立的人】来做计数 —— 亲历者会不自觉地高估自己熟悉的数据。**",
     "PLAN_U/december_sprint/outputs/U038/FULL_SERIES_SOURCES_AUDITED.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1268",
     "【★★★★★★ ★★★ **本轮团队协作的实际成效：4 项独立核实，3 项改变或精确化了我的结论**】 "
     "**★ 我派给团队两项任务，全部完成**："
     "**① independent-auditor 复核 U039 的 7 条判定**："
     "**· 6 条同意、1 条不同意（UT03 应判 SUPPORTED）**；"
     "**· 它独立复算了 UT04 的 ΔAICc（46.7 / 50.39）【与我一致】；**"
     "**· 它指出 UT06 的「10/10」在它可见的文件中【找不到】** —— "
     "**核实后确实在 `ut06_per_diluent.csv`（10 行 = 5 稀释剂 × 2 金属），数字正确，但文件位置不直观。**"
     "**② literature-scout 核实全序列来源**："
     "**· 发现新来源 Zhao 2025（10 金属）；**"
     "**· 同时警告它与 Liu2022 同源 ⇒ 我核实署名后确认 ⇒ U038 结论保持正确、理由精确化；**"
     "**· 间接暴露我的分类错误（Gergoric2017 只有 3 金属）。**"
     "**★★ ⇒ 结论：4 项核实中，3 项实质性改善了我的结论**"
     "（UT03 理由修正、U038 理由精确化、Gergoric 分类错误修正），"
     "**1 项确认无误（UT04 的 ΔAICc）。**"
     "**★ ⇒ 这印证了「独立复核」的价值不在「发现错误」，而在"
     "【把『我确信』变成『可被他人验证』】。**",
     "PLAN_U/december_sprint/outputs_auditor/U039_INDEPENDENT_AUDIT.md",
     "★★★★★★ 已记录（2026-12-05）"),
]

ROWS = [
    ("C741",
     "★★★ **团队核实发现 Zhao 2025 但指出其与 Liu2022 同源**：Zhao 2025 声称「La–Lu (14 lanthanides)」"
     "正文 10 金属；**但两篇有 6 位共同作者（Chuang Zhao/Yu Zhou/Caishan Jiao/Meng Zhang/Yang Gao 等）、"
     "同一机构（Harbin Engineering Univ.）、同一通讯作者（Yang Gao）** ⇒ **同课题组 ⇒ 不计独立来源** ⇒ "
     "**U038 判定不变但理由精确化：声称全序列的有 3 个，真正独立只有 2 个，留一后训练集 1 个**",
     "OBSERVED（署名核实）",
     "PLAN_U/december_sprint/outputs/U038/FULL_SERIES_SOURCES_AUDITED.md; DEC-1266",
     "★★★ 警告救了结论"),
    ("C742",
     "★★ **我的分类错误（被团队间接暴露）**：我把 Gergoric2017 列为「3 个全序列来源」之一，"
     "**但它只有 Nd/Pr/Dy 三个金属**；**错因：它是本项目 U030 主数据集、反复使用，"
     "下意识把「重要的」当成「全序列的」** ⇒ "
     "**教训：来源计数必须按客观属性（金属数/浓度数/是否全序列）入表，不能凭「它在项目里多重要」** —— "
     "**这也说明为何需要独立的人做计数：亲历者会不自觉高估自己熟悉的数据**",
     "DERIVED（分类错误）",
     "PLAN_U/december_sprint/outputs/U038/FULL_SERIES_SOURCES_AUDITED.md; DEC-1267",
     "★★ 重要性≠覆盖范围"),
    ("C743",
     "★★★ **团队协作的实际成效：4 项独立核实，3 项改善结论** —— "
     "**independent-auditor**：6✓/1✗（UT03）、独立复算 ΔAICc 46.7/50.39 与我一致、指出 UT06「10/10」在其可见文件中找不到"
     "（核实后确在 ut06_per_diluent.csv，数字正确但位置不直观）；"
     "**literature-scout**：发现 Zhao 2025、警告同源（保住了 U038 正确性）、间接暴露我的 Gergoric 分类错误 ⇒ "
     "**价值不在「发现错误」，而在【把「我确信」变成「可被他人验证」】**",
     "DERIVED（协作成效）",
     "PLAN_U/december_sprint/outputs_auditor/U039_INDEPENDENT_AUDIT.md; DEC-1268",
     "★★★ 独立复核的价值")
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