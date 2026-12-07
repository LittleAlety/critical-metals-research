import io
import re

DECS = [
    ("DEC-1401",
     "【★★★★★★ ★★★ ★★ **U050 准备：发现 7 处【状态矛盾】—— fetch_log 说 FAILED，"
     "但文件实际存在】** "
     "**★★ 实测（`scripts/pe_g261_u050_source_registry.py`）**："
     "**把 `PLAN_E/fetch_log.csv`（16 行）与归一化后的本地索引（52 行）比对，"
     "发现 **7 处矛盾**：**"
     "**· `10.1016/j.net.2024.103379`：fetch_log=FAILED 但本地有 **2 个文件**；**"
     "**· `10.1039/d1ra07020g`（Liu2022）：FAILED 但有 2 个文件；**"
     "**· `10.1080/07366299.2015.1087209`：FAILED 但有 2 个；**"
     "**· `10.1007/s10967-012-1905-9`：FAILED 但有 2 个；**"
     "**· `10.1080/01496395.2015.1085874`：FAILED 但有 2 个；**"
     "**· `10.1515/ract-2014-2189`、`10.1016/j.jece.2013.07.002`：FAILED 但各有 1 个。**"
     "**★★★ ⇒ 正确的解读【不是「表错了」】**："
     "**· `fetch_log` 的 FAILED 是【那一次抓取尝试】的状态（某些通道如 koreascience 失败）；**"
     "**· 后来通过 Sci-Hub 或人工放置拿到了文件 ⇒ **文件在，但 fetch_log 未更新**；**"
     "**· ⇒ **根因是【把两种不同性质的状态用了同一个字段】**："
     "「抓取尝试是否成功」与「文件当前是否存在」。**"
     "**★★ 这与 §3.3 那条原则【完全同族】**："
     "**§3.3 说「不要把文件是否在仓库中、能否获取、是否允许重新分发混成一个字段」；"
     "本轮发现【同一条原则在时间维度上的应用】—— 也不能把「历史抓取状态」与「当前文件状态」混为一谈。**",
     "outputs/u050/SOURCE_REGISTRY_REPORT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1402",
     "【★★★★★★ ★★★ ★★ **U050 准备：五维信号只填【可自动判定】的两维，"
     "其余三维全部 UNCERTAIN —— 这不是缺陷而是诚实**】 "
     "**★ 实际填写的维度**："
     "**· **维度① Publication identity**：**✅ 已填**（DOI 归一化后唯一，27→25）；**"
     "**· **维度④ Local file identity**：**✅ 已填**（同一 DOI 多文件 = 副本）；**"
     "**· **维度② Experimental independence**：**❌ 全部 UNCERTAIN**"
     "（需要实验批次证据：共享样品声明、相同实验日期、相同装置编号）；**"
     "**· **维度③ Chemical system**：**❌ 全部 UNCERTAIN**（需要配体结构，多数未提取）；**"
     "**· **维度⑤ Data lineage**：**❌ 全部 UNCERTAIN**（需核查是否转录/引用）。**"
     "**★★★ ⇒ 关键判断**：**三个 UNCERTAIN 的维度里，有两个（②⑤）正是【决定独立性的关键维度】。**"
     "**⇒ 因此本阶段【不给出任何独立性结论】** —— "
     "**若强行给出，就会重犯 DEC-1397 已纠正的那个错误（用可判定的维度代替不可判定的维度）。**"
     "**★ 这也说明 U050 的真正工作量【不在数据结构，而在维度②⑤的证据收集】**："
     "**· 维度②：需逐篇读实验部分，找「同一批实验」的证据（日期、样品编号、装置）；**"
     "**· 维度⑤：需查引用关系与数据来源声明。**"
     "**⇒ **这两项都是【人力密集】的，无法自动化。**",
     "outputs/u050/SOURCE_REGISTRY_REPORT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1403",
     "【★★★★★★ ★★★ **U050 准备：作者重叠矩阵确认 P1×P3 = 8 人重叠；"
     "并明确「这是信号不是判决」**】 "
     "**★ 四篇的已知作者来源（均从 PDF 首页核实）**："
     "**· **P1 `10.1007/s10967-020-07242-1`**（DGDGA2020）：10 人，**Harbin Engineering University**；**"
     "**· **P2 `10.1016/j.seppur.2011.09.015`**（Cyanex272）：2 人，**Indiana University Southeast**；**"
     "**· **P3 `10.1039/d1ra07020g`**（Liu2022）：10 人，**Harbin Engineering University**；**"
     "**· **P4 `10.1039/d2nj05663a`**（U040）：8 人，**FZ Jülich IEK-6 + U Twente**。**"
     "**★★ 矩阵结果**：**P1×P3 = **8 人重叠**（同机构）；其余所有对 = **0 人**。**"
     "**★★★ ⇒ 两点必须同时说清**："
     "**① **P1 与 P3 确实同组** ⇒ 这是【维度② 的强风险信号】；**"
     "**② **但按 DEC-1397 的五维框架，作者重叠【不能单独判 DEPENDENT】** —— "
     "**因为缺实验批次的直接证据。**"
     "**★ 而 P2（Cyanex272）与 P4（U040）与其余所有来源【零作者重叠】，"
     "这为它们的独立性提供了【正面信号】。**"
     "**⇒ 正确的表述是：**「P1 与 P3 同组（8 人重叠）⇒ 独立性存疑，需查实验批次；"
     "P2、P4 与其余来源无共同作者 ⇒ 独立性有正面证据但仍需查批次。」**",
     "outputs/u050/SOURCE_REGISTRY_REPORT.md",
     "★★★★★★ 已记录（2026-12-07）"),
]

ROWS = [
    ("C876",
     "★★★ **U050 准备：发现 7 处状态矛盾（fetch_log=FAILED 但文件存在）** —— "
     "**10.1016/j.net.2024.103379（FAILED 但有2文件）、10.1039/d1ra07020g（2文件）、"
     "10.1080/07366299.2015.1087209（2）、10.1007/s10967-012-1905-9（2）、10.1080/01496395.2015.1085874（2）、"
     "10.1515/ract-2014-2189（1）、10.1016/j.jece.2013.07.002（1）** ⇒ "
     "**解读不是「表错了」而是「抓取尝试状态」与「文件当前状态」被混为一个字段 ⇒ "
     "同族于 §3.3：不同性质状态不能混在一个字段（这次是时间维度上的应用）**",
     "OBSERVED（数据矛盾）",
     "outputs/u050/SOURCE_REGISTRY_REPORT.md; DEC-1401",
     "★★★ 7处矛盾"),
    ("C877",
     "★★★ **U050 准备：五维信号只填两维，其余三维全部 UNCERTAIN** —— "
     "**①Publication✅（DOI归一化27→25）④LocalFile✅（同DOI多文件=副本）；"
     "②Experimental❌全UNCERTAIN（需批次证据）③Chemical❌（需配体结构）⑤Lineage❌（需查转录/引用）** ⇒ "
     "**★ 三个 UNCERTAIN 中两个（②⑤）正是决定独立性的关键维度 ⇒ 本阶段【不给出任何独立性结论】，"
     "否则重犯 DEC-1397 已纠正的错误** ⇒ "
     "**U050 真正工作量不在数据结构而在维度②⑤的证据收集，且都是人力密集无法自动化**",
     "DERIVED（诚实边界）",
     "outputs/u050/SOURCE_REGISTRY_REPORT.md; DEC-1402",
     "★★★ 不越界"),
    ("C878",
     "★★★ **作者重叠矩阵确认 P1×P3=8 人重叠，其余全为 0** —— "
     "**P1 DGDGA2020（10人 Harbin）、P2 Cyanex272（2人 Indiana）、P3 Liu2022（10人 Harbin）、"
     "P4 U040（8人 FZ Jülich/Twente）** ⇒ **矩阵：P1×P3=8人、其余全 0** ⇒ "
     "**两点同时说清：①P1 与 P3 同组=维度②强风险信号 ②但按五维框架作者重叠不能单独判 DEPENDENT（缺批次证据）；"
     "而 P2、P4 与其余零重叠为独立性提供正面信号但仍需查批次**",
     "OBSERVED（重叠矩阵）",
     "outputs/u050/SOURCE_REGISTRY_REPORT.md; DEC-1403",
     "★★★ 8人重叠")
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