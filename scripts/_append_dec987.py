#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec987.py — 记录 Ravi 2016 的 C/O 比对照实验（DEC-987~989）+ 台账 C464-C466
============================================================
CALIBER_CARD
  C  Context      : Ravi 2016 提供「相同 C/O 比」的对照实验，对 H03 构成性质性改变；
                    同时反查 Kolesar 的引文获得 10 篇 DGA 数据源文献的 DOI。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec987.py
"""
import re

DECS = [
    ("DEC-987",
     "【★★★★★★ Ravi et al. 2016：「相同 C/O 比」的对照实验 ⇒ H03 获得反例，判定依据性质性改变】 "
     "**Ravi, Venkatesan, Antony, Srinivasan, Vasudeva Rao, 「Solvent extraction behavior of "
     "trivalent metal ions in diglycolamides having **same carbon to oxygen ratio**」, "
     "*Sep. Sci. Technol.* 2016, 51(1), 32–40, DOI `10.1080/01496395.2015.1085874`**"
     "（BARC 印度；scihub 获取）。"
     "**★ 实验设计**：**5 个 DGA 是结构同分异构体**（分子式相同 ⇒ **C/O 比完全相同** ⇒ "
     "**亲脂性被严格控制**），仅酰胺氮上烷基的种类不同："
     "**TODGA**（4×正辛基）、**D²DHDGA**（二癸基+二己基）、**DEHDODGA**（2-乙基己基+辛基，支化不对称）、"
     "**DBD³DGA**（二丁基+二十二烷基）、**TEHDGA**（4×2-乙基己基）。"
     "**★ 摘要原文**：「Our results revealed that **despite having the same carbon to oxygen "
     "ratio in these DGAs, the third phase formation behavior and extractions achieved in these "
     "DGAs are significantly different**」"
     "**★ D_Am(III) 排序：TODGA > D²DHDGA > DEHDODGA > DBD³DGA > TEHDGA**；"
     "**同为正构时：TODGA > D²DHDGA > DBD³DGA**。"
     "**★ ⇒ 亲脂性（以 C/O 比度量）不足以决定萃取行为/选择性。**"
     "**★ ⇒ 本项目 H03 此前「疏水性维度无变异、无法分离」的困境由此变成一个可判定的实验，"
     "且答案是否定的。**",
     "PLAN_E/g10_ravi2016/",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-988",
     "【★★★★★ ★ H03 的表述需要修正：不是「亲脂性 vs 位阻」的二选一，而是「烷基的具体结构」】 "
     "H03 的原始表述「亲脂性 vs 位阻」暗示二者是**竞争的两个解释**。"
     "**Ravi 2016 的实验证明**：**即使亲脂性被完全控制（同 C/O 比），结果依然显著不同**。"
     "**⇒ 真正的变量是「烷基的具体结构」**——支化位置、链长、两端组合。"
     "**★ 这与本项目 DEC-956/957 的发现完全一致**（「支化」不是一个变量而是至少两个：端数、基团性质）；"
     "**也印证了 DEC-972 的机理**（吗啉环位阻更小反而 D 更低 ⇒ 机理是自由配体浓度而非位阻）。"
     "**⇒ H03 维持 PENDING，但依据发生性质性变化**："
     "从「**无证据**」变为「**已有反例排除了『亲脂性主导』的简单解释**」。"
     "**★ 同时为 H01/H02 提供本项目判定所需的「干净对照」**："
     "**DEHDODGA（不对称+支化）vs TODGA（对称正构）vs TEHDGA（对称支化）** 在同 C/O 比下比较 "
     "⇒ **支化效应被隔离**；"
     "**「同为正构时 TODGA > D²DHDGA > DBD³DGA」⇒ 链长效应也被隔离**。"
     "**★ 这是本项目 H02「支化与链长不可分离」困境的外部解法示范。**",
     "PLAN_E/g10_ravi2016/RAVI2016_FINDINGS.md",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-989",
     "【★★★★ 反查 Kolesar 2024 的引文：10 篇 DGA 实验数据源的 DOI 全部定位】 "
     "从 Kolesar 2024 的 Europe PMC 全文 XML（PMC11635462）提取 **67 条参考文献**，"
     "并按 Table 1 的标注定位出 **10 篇 DGA 实验数据源**（编号 21/22/24/28/29/30/31/32/33/34）："
     "**21** Mossand（法语文献，无 DOI）；**22** `10.1080/07366299.2011.539421`；"
     "**24** `10.1007/s10967-012-1905-9`（Ravi 2012，modifier-free）；"
     "**28** `10.1007/s10967-020-07368-2`（Tokheim 2020，已在库）；"
     "**29** `10.1021/acs.inorgchem.0c02861`（Stamberga 2020，SAR 方法）；"
     "**30** `10.1039/D1RA07020G`（Liu 2022，**即本项目 LI/LII 的原始文献**）；"
     "**31** `10.1080/01496395.2015.1085874`（Ravi 2016，C/O 比对照）；"
     "**32** `10.1080/01496395.2016.1274760`；**33** `10.1515/ract-2014-2189`；"
     "**34** `10.1016/j.jece.2013.07.002`。"
     "**★ 已用 scihub 取得 3/10**（Ravi 2012、Stamberga 2020、Ravi 2016）；"
     "**★ 这是 H01「需镧系 SF」的完整候选清单** —— 每个 DOI 对应一批不对称 DGA 的实验数据。"
     "**★ 工具复用确认**：`scripts/fetch_fulltext.py` 对非 OA 期刊如期失败，"
     "而 scihub 插件在镜像刷新后成功率显著恢复（3/3）⇒ **两路必须并行**（DEC-981 的结论）",
     "PLAN_E/g09_kolesar2024/kolesar2024_dga_source_refs.csv",
     "★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C464",
     "★ 同 C/O 比的 5 个 DGA 同分异构体（TODGA/D²DHDGA/DEHDODGA/DBD³DGA/TEHDGA）"
     "的 D_Am(III) 排序：TODGA > D²DHDGA > DEHDODGA > DBD³DGA > TEHDGA；"
     "同为正构时 TODGA > D²DHDGA > DBD³DGA",
     "OBSERVED（正文明示排序，L2）",
     "PLAN_E/g10_ravi2016/ravi2016_isomer_set.csv; DEC-987",
     "★ **亲脂性（C/O 比）相同但行为显著不同** ⇒ H03 的反例；"
     "★ 支化与链长效应均被隔离"),
    ("C465",
     "★ 「即使 C/O 比相同，三相形成行为与萃取结果仍显著不同」（Ravi 2016 摘要原句）",
     "OBSERVED（摘要明示，L2）",
     "PLAN_E/g10_ravi2016/ravi2016_key_quotes.csv; DEC-987",
     "★ H03 从「无证据」变为「已有反例」"),
    ("C466",
     "★ Kolesar 2024 的 10 篇 DGA 实验数据源 DOI 全部反查定位（含 Liu 2022 = 本项目 LI/LII 原文）",
     "OBSERVED（结构化全文 XML 参考文献提取，L2）",
     "PLAN_E/g09_kolesar2024/kolesar2024_dga_source_refs.csv; DEC-989",
     "★ H01「需镧系 SF」的完整候选清单；已取得 3/10"),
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
    for cid, claim, kind, src, note in ROWS:
        add2 += "| %s | %s | %s | %s | %s |\n" % (cid, claim, kind, src, note)
    t2 = t2.rstrip("\n") + "\n" + add2
    open(p2, "w", encoding="utf-8", newline="\n").write(t2)

    p3 = "PLAN_C/PLAN_C_COMPLETION_REPORT.md"
    t3 = open(p3, encoding="utf-8").read()
    anchor = "#### 新增可引用事实（不改变判定，但可供后续引用）"
    new = """#### 判定更新（PE-G10，2026-12-04，DEC-987~989）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H03 亲脂性 vs 位阻** | **PENDING（维持；但依据发生性质性变化）** | **★★ Ravi et al. 2016 的「相同 C/O 比」对照实验构成反例**：5 个 DGA 是**结构同分异构体**（**C/O 比完全相同 ⇒ 亲脂性被严格控制**），但 D_Am 排序为 **TODGA > D²DHDGA > DEHDODGA > DBD³DGA > TEHDGA**，「**the third phase formation behavior and extractions … are significantly different**」⇒ **亲脂性（以 C/O 比度量）不足以决定萃取行为/选择性**。**⇒ H03 的表述须修正**：不是「亲脂性 vs 位阻」的二选一，而是「**烷基的具体结构**（支化位置/链长/两端组合）」。**依据从「无证据」变为「已有反例排除『亲脂性主导』的简单解释」** |
| **H02 支化/链长** | **NOT_IDENTIFIABLE（维持）** | Ravi 2016 在同 C/O 比下同时隔离了**支化**（DEHDODGA vs TODGA vs TEHDGA）与**链长**（「同为正构时 TODGA > D²DHDGA > DBD³DGA」）⇒ **★ 本项目 H02 判定所需的「分离支化与链长」的外部解法示范** |
| **H01 两端取代基均衡** | **PENDING（维持）** | 获得 **10 篇 DGA 实验数据源的完整 DOI 清单**（含 Liu 2022 = 本项目 LI/LII 原文），**已取得 3/10** ⇒ H01「需镧系 SF」的候选来源已全部定位 |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H03 反例、H02 示范、H01 清单）")
    else:
        print("[警告] 判定表锚点未找到")

    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d{3})", txt)))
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
