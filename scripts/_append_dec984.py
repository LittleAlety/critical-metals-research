#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec984.py — 记录 Kolesar 2024 与 DGA 取代基矩阵（DEC-984~986）+ 台账 C460-C463
============================================================
CALIBER_CARD
  C  Context      : 取得 Kolesar et al. 2024 (ACS Omega, 开放获取) 全文，
                    其 Table 1 给出 16 种不对称 DGA 的「取代基 × 链长」完整设计矩阵，
                    且正文含一条对本项目 H01 至关重要的独立证据。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 四条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec984.py
"""
import re

DECS = [
    ("DEC-984",
     "【★★★★★ 取得 Kolesar et al. 2024 (ACS Omega，开放获取) 全文，其 Table 1 是 H01/H02 的完整设计矩阵】 "
     "**Kolesar et al., 「Improving Americium/Curium Separation Factors in the AmSel Process "
     "through Symmetry Lowering of the Diglycolamide Extractant」, *ACS Omega* 2024, "
     "DOI `10.1021/acsomega.4c06426`**（**完全开放获取**；"
     "经 Europe PMC `PMC11635462` 全文 XML 取得，181 KB，已入库 "
     "`PLAN_E/g09_kolesar2024/`）。"
     "**★ Table 1（L2，结构化全文 XML 逐格提取）**：**16 种 DGA 的「R1/R2 取代基 × 链长」矩阵**，"
     "**全部为不对称（R1≠R2）**："
     "**支化端**：吡咯烷基 / 哌啶基 / 吗啉基 / 甲基 / 己基 / 2-乙基己基；"
     "**另一端**：辛基 / 癸基 / 十二烷基；"
     "涵盖 pyrODGA、pipODGA、morODGA、**MODGA(=本项目 LI=DMDODGA)**、HODGA、EHODGA、HDDGA、"
     "ODDGA、EDdDGA、**iPDdDGA**、PyrrDdDGA、BDdDGA、HDdDGA、EHDdDGA、ODdDGA、DDdDGA；"
     "**每种都标注了原始文献编号**（Tokheim / Stamberga / Liu / Ravi / Mossand）。"
     "**⇒ 这正是 H01（两端取代基均衡）与 H02（支化）所需的完整设计矩阵 + 文献地图。**",
     "PLAN_E/g09_kolesar2024/",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-985",
     "【★★★★★ ★ 模式级的独立证实：「取代基不对称改变选择性，而不改变配位数」】 "
     "**Kolesar 2024 摘要原文**：「**Slope analysis indicates similar average stoichiometries "
     "for iPDdDGA and TODGA complexes, but the extraction efficiency of iPDdDGA is orders of "
     "magnitude higher.**」"
     "**⇒ 对称性降低改变的是「结合亲和力」，而不是「化学计量」。**"
     "**★ 这与本项目 H01 的核心观察完全同型**："
     "本项目 LI(=DMDODGA) 与 LII 的 **n 基本相同**（都在 2–3 区间），"
     "但 **Lu/La 选择性差 9.47×** ⇒ **两端取代基的对称性/均衡度影响选择性，而不影响配位数**。"
     "**⇒ H01 从「1 对配体的相关性观察」升级为「有独立文献证实的模式」。**"
     "**★ 同时给出 H01 判定仍不升级的理由**："
     "该文是**锕系（Am/Cm）**且有机相含辛醇，**不是镧系 SF** ⇒ "
     "**只证实「模式」，不提供本项目所需的镧系数值**；"
     "**H01 维持 PENDING**，但缺口被再次精确化为"
     "「需在**本项目条件**下的**镧系 SF**」。",
     "PLAN_E/g09_kolesar2024/kolesar2024_key_quotes.csv",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-986",
     "【★★★★ ★ 「C/O 比」作为三相与亲脂性的可计算指标（H03/H17 的新维度）】 "
     "**Kolesar 2024 正文**：「Third-phase formation is caused by poor solubility of polar "
     "acid–extractant or metal–extractant complexes in apolar diluents, such as n-dodecane, "
     "and is **influenced by the C/O ratio in the molecule**」；"
     "并给出具体观测：「At 0.1 mol·L–1 DGA, **HODGA formed a third phase at trace levels of "
     "Nd(III) in 3 M HNO₃**, whereas **ODdDGA did not form a third phase until 105 mmol·L–1 of "
     "Nd(III) in 5 M HNO₃**」。"
     "**⇒ C/O 比（碳数/氧数）是三相倾向的定量调控变量**，而氧数对同一 DGA 骨架恒为 3 "
     "⇒ **C/O 比 ≡ 亲脂性的可计算代理量**。"
     "**★ 本项目已据此算出 16 个 C/O 比估计值**"
     "（MODGA 8.00 → EHODGA 12.67 → DDdDGA 16.67），"
     "**这为 H03「亲脂性 vs 位阻」提供了此前完全缺失的可计算维度** —— "
     "本项目此前的困境是「疏水性描述符在 LI/LII 上完全相同，无法分离」。"
     "**★ 另记一条链长效应的归因差异**：Kolesar 2024 说「Longer alkyl chains gave lower "
     "distribution ratios … likely due to **increased steric**」，"
     "与本项目「链长↑ ⇒ SF↓」方向一致但**响应量不同（D vs SF）⇒ 不可互推**（DEC-921）。",
     "PLAN_E/g09_kolesar2024/kolesar2024_table1_dga_matrix.csv",
     "★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C460",
     "★ DGA 取代基设计矩阵 16 种（全部不对称）：支化端 吡咯烷基/哌啶基/吗啉基/甲基/己基/"
     "2-乙基己基 × 另一端 辛基/癸基/十二烷基；含 MODGA(=DMDODGA=本项目 LI) 与 iPDdDGA 等",
     "OBSERVED（结构化全文 XML 表格逐格提取，L2）",
     "PLAN_E/g09_kolesar2024/kolesar2024_table1_dga_matrix.csv; DEC-984",
     "★ H01/H02 的完整设计矩阵 + 原始文献地图"),
    ("C461",
     "★ 「斜率相同但 D 高数个量级」：iPDdDGA 与 TODGA 的平均化学计量相近，"
     "但 iPDdDGA 萃取效率高数个量级",
     "OBSERVED（摘要明示，L2）",
     "PLAN_E/g09_kolesar2024/kolesar2024_key_quotes.csv; DEC-985",
     "★ 模式级独立证实：取代基不对称改变结合亲和力而非化学计量（与本项目 LI/LII 同型）"),
    ("C462",
     "★ C/O 比是三相的定量调控变量；HODGA 在 3 M HNO₃ 痕量 Nd 即三相，"
     "ODdDGA 在 5 M HNO₃ + 105 mmol/L Nd 才三相",
     "OBSERVED（正文明示，L2）",
     "PLAN_E/g09_kolesar2024/kolesar2024_key_quotes.csv; DEC-986",
     "⇒ 亲脂性的可计算代理量（本项目已算 16 个 C/O 比：MODGA 8.00 → DDdDGA 16.67）"),
    ("C463",
     "★ 链长↑ ⇒ 分配比↓（归因位阻），与本项目「链长↑ ⇒ SF↓」方向一致但响应量不同",
     "OBSERVED（正文引述，L2）",
     "PLAN_E/g09_kolesar2024/kolesar2024_key_quotes.csv; DEC-986",
     "★ D 与 SF 不可互推（DEC-921）"),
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
    new = """#### 判定更新（PE-G09，2026-12-04，DEC-984~986）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H01 两端取代基均衡** | **PENDING（维持；★ 获模式级独立证实）** | **★ Kolesar et al. 2024 (ACS Omega, 开放获取)**：「**Slope analysis indicates similar average stoichiometries for iPDdDGA and TODGA complexes, but the extraction efficiency of iPDdDGA is orders of magnitude higher**」⇒ **取代基不对称改变结合亲和力，而不改变化学计量** —— 与本项目「LI/LII 的 n 相近但选择性差 9.47×」**完全同型**。另获 **16 种不对称 DGA 的完整设计矩阵**（支化端 × 链长，每种标注原始文献）。**但该文是锕系且含辛醇，不是镧系 SF ⇒ 判定不升级** |
| **H03 亲脂性 vs 位阻** | **PENDING（维持；获得可计算维度）** | **★ C/O 比被明确指为三相的定量调控变量**（HODGA 在 3 M HNO₃ 痕量 Nd 即三相；ODdDGA 在 5 M HNO₃+105 mmol/L Nd 才三相）⇒ **C/O 比 ≡ 亲脂性的可计算代理量**，本项目已算出 16 个估计值（MODGA 8.00 → DDdDGA 16.67）⇒ 突破此前「疏水性描述符在 LI/LII 上完全相同、无法分离」的困境 |
| **H04 链长** | **PENDING（维持）** | Kolesar 2024 记「链长↑ ⇒ D↓（归因位阻）」⇒ 与本项目「链长↑ ⇒ SF↓」方向一致但**响应量不同（D vs SF）⇒ 不可互推** |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H01 模式证实、H03 新维度、H04 归因差异）")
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
