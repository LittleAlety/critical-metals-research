import io
import re

DECS = [
    ("DEC-1341",
     "【★★★★★★ ★★★ ★★ **U049 的终裁：teammate 的「未找到」【被我的独立检索部分否证】** "
     "—— 不是文献不存在，而是检索强度不足】 "
     "**★★★ 我用【精确词组查询】独立验证，四处证据**："
     "**① **「OpenAlex 429」不成立**：**「\"all lanthanides\" AND \"distribution ratio\"」"
     "命中 96 条并正常返回**；**"
     "**② **精确词组确实有效**：「\"entire lanthanide series\" extraction D2EHPA」→ **4 条**；"
     "「\"all lanthanides\" extraction \"phosphoric acid\"」→ **98 条**；"
     "「\"14 lanthanides\" extraction」→ **153 条**；**"
     "**③ **V2 的 19 条查询全部标「未深入筛选」** ⇒ **等于没做**；**"
     "**④ **V2 的 5 个候选与 V1 完全相同**（仍标「需进一步核查全文」）⇒ **未改进**。**"
     "**★★ 关键差别就是【加不加引号】**：加引号 = 精确词组 = 把「分词后的 OR」变成「连续短语的 AND」"
     "⇒ **命中数从 12,269–58,167 降到 4–153（2–3 个数量级），但每条都可能相关。**",
     "PLAN_U_2_0/week6/u049/U049_FINAL_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1342",
     "【★★★★★★ ★★★ ★★ **我用精确词组检索发现了 4 个 teammate 完全漏掉的候选，"
     "其中 2 个直接关系到 CEIL-1（UT07）**】 "
     "**★ 候选 1：`10.1016/j.seppur.2011.09.015`（2011，closed）** —— "
     "**「Competitive extraction of lanthanides by solvent extraction using Cyanex 272: "
     "Analysis, classification...」** "
     "**· 配体：Cyanex 272（酸性磷系，**非 DGA**）；**"
     "**· **★ 「Competitive extraction」+「classification」暗示其含多金属竞争数据；"
     "若其设计是「改变单一金属浓度」，**这可能就是 UT07 的第一个命中**。**"
     "**★ 候选 2：`1970 SmCl3-NdCl3-CeCl3-HCl-H2O`** —— "
     "**「Prediction of equilibrium data for the solvent extraction system SmCl3-NdCl3-CeCl3-HCl-H2O」** "
     "**· **★ 三元体系（Sm/Nd/Ce）正是 UT07 需要的「多金属共存」**；"
     "若含「改变一个金属浓度、测三个金属 D」的数据，**可能命中 UT07**。**"
     "**★ 候选 3：`10.1007/s10967-020-07242-1`（2020，closed）** —— "
     "**「Extraction and stripping behaviors of **14 lanthanides** from nitric acid medium by "
     "N,N'-dimethyl-N,N'-dioctyl diglycolamide」** "
     "**· **是 DGA（DGDGA）⇒ 不满足「非 DGA」**，"
     "**但它是**第 4 个「14 镧系」来源候选**，若能获取，可用于 **CEIL-2 的数量**而非家族。**"
     "**★ 候选 4：1964「Extraction of metallic cations by mono-acidic orthophosphate esters」** —— "
     "**非 DGA，但 1964 年、可获取性低。**",
     "PLAN_U_2_0/week6/u049/U049_FINAL_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1343",
     "【★★★★★★ ★★ **CEIL-1 与 CEIL-2 的状态【不变】，但依据必须改 —— 从「已穷尽」改为「有未查候选」**】 "
     "**★ 状态变化（不是解除，是依据精确化）**："
     "**| CEIL | 原依据 | 现在的依据 |**"
     "**| **CEIL-1（UT07）** | 「8 个候选已排除」 | "
     "**「8 个已排除 + 2 个新的高优先级候选待查」**（Cyanex 272 竞争萃取、三元 Sm/Nd/Ce 体系）|**"
     "**| **CEIL-2（外部预测）** | 「只有 2 个独立全序列来源」 | "
     "**「2 个已获取 + 1 个存在但受限（DiazGomez）+ 1 个新发现（DGDGA 2020）」**|**"
     "**★★ ★ ⇒ 这意味着：**我们之前说「文献中不存在」是【过强的表述】** —— "
     "**正确的表述是「在当前检索范围内未找到，但检索未穷尽」。**"
     "**★ 两个新候选【必须查】，不能留作「待查」**（这是本轮的行动项）。"
     "**★ 但必须声明**：**两者都很可能 closed 且年代久远**（2011 与 1970）"
     "⇒ **核查成本高、成功率不确定。**",
     "PLAN_U_2_0/week6/u049/U049_FINAL_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1344",
     "【★★★★★★ ★★★ **纪律第二十七条：把检索任务交给 agent 时，必须给出【检索式规范】，"
     "否则「未找到」是无效结论**】 "
     "**★ 本轮暴露的教训**：我把「找非 DGA 全序列 + UT07 扰动数据」交给 literature-scout，"
     "**但【没有规定检索式】** ⇒ 它用了 20 条裸关键词，命中 107–58,167 条，"
     "**然后得出「未找到」—— 这个结论【无法验证也无法反驳】，因为不知道它筛掉了什么。**"
     "**★★★ ⇒ 纪律第二十七条**："
     "**「把文献检索交给 agent 时，必须同时规定四件事："
     "①**精确词组**（加引号，不是裸关键词）；②**命中数上限**（超过 500 条即视为查询失败，需细化）；"
     "③**逐条筛选记录**（筛掉多少、依据什么）；④**候选必须定论**（不得留「待查」）。」** "
     "**★ 三条支撑理由**："
     "**· 裸关键词的命中数是【分词后的 OR】，与「相关」几乎无关；**"
     "**· 「在 58,167 条里没找到」和「在 153 条里没找到」的【证据力差 2 个数量级】；**"
     "**· 没有筛选记录的检索【无法被复核】—— 这是本项目一贯强调的「可复现性」的直接应用。**"
     "**★ 这与 DEC-1312（四类载体）、DEC-1316（标记数≠数据点数）同族："
     "都是【把工具的输出直接当结论】。**",
     "PLAN_U_2_0/week6/u049/U049_FINAL_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
]

ROWS = [
    ("C816",
     "★★★ **U049 终裁：teammate 的「未找到」被独立检索部分否证** —— "
     "**①「OpenAlex 429」不成立（我用「\"all lanthanides\" AND \"distribution ratio\"」命中 96 条正常返回）"
     "②精确词组有效（\"entire lanthanide series\" extraction D2EHPA→4 条、\"14 lanthanides\" extraction→153 条）"
     "③V2 的 19 条查询全标「未深入筛选」④5 候选与 V1 相同未改进** ⇒ "
     "**关键差别是【加不加引号】：命中数从 12,269–58,167 降到 4–153（2–3 个数量级）**",
     "DERIVED（终裁）",
     "PLAN_U_2_0/week6/u049/U049_FINAL_VERDICT.md; DEC-1341",
     "★★★ 部分否证"),
    ("C817",
     "★★★ **Lead 用精确词组发现 4 个 teammate 漏掉的候选，2 个直接关系 CEIL-1** —— "
     "**①`10.1016/j.seppur.2011.09.015`（Cyanex 272 Competitive extraction，非 DGA，closed）⇒ "
     "若含「改变单一金属浓度」可能是 UT07 首个命中；"
     "②`1970 SmCl3-NdCl3-CeCl3-HCl-H2O`（三元体系）⇒ 正是 UT07 需的多金属共存；"
     "③`10.1007/s10967-020-07242-1`（DGDGA，14 镧系，closed）⇒ 是 DGA 故排除非DGA条件，"
     "但为 CEIL-2 的第 4 个「14 镧系」候选；④1964 mono-acidic orthophosphate（非 DGA、可获取性低）**",
     "OBSERVED（独立检索）",
     "PLAN_U_2_0/week6/u049/U049_FINAL_VERDICT.md; DEC-1342",
     "★★★ 新候选"),
    ("C818",
     "★★ **CEIL-1/CEIL-2 状态不变但依据改为「检索未穷尽」** —— "
     "**CEIL-1：从「8 个已排除」→「8 个已排除 + 2 个新高优先级待查」；"
     "CEIL-2：从「只有 2 个独立来源」→「2 个已获取 + 1 个受限 + 1 个新发现」** ⇒ "
     "**「文献中不存在」是过强表述，正确表述是「当前检索范围内未找到，但检索未穷尽」** ⇒ "
     "**两新候选必须查（2011 与 1970，均可能 closed、核查成本高）**",
     "DERIVED（依据精确化）",
     "PLAN_U_2_0/week6/u049/U049_FINAL_VERDICT.md; DEC-1343",
     "★★ 乐观化修正"),
    ("C819",
     "★★★ **纪律第二十七条：委派检索任务必须给出【检索式规范】** —— "
     "**四件事：①精确词组（加引号）②命中数上限（>500 即查询失败需细化）③逐条筛选记录 "
     "④候选必须定论（不得留「待查」）**；**三理由：裸关键词命中数是分词 OR 与相关性几乎无关、"
     "「58,167 条里没找到」与「153 条里没找到」证据力差 2 个数量级、无筛选记录的检索无法复核** ⇒ "
     "**与 DEC-1312/1316 同族：把工具的输出直接当结论**",
     "DERIVED（纪律建立）",
     "PLAN_U_2_0/week6/u049/U049_FINAL_VERDICT.md; DEC-1344",
     "★★★ 纪律第二十七条")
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