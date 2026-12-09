import io
import re

DECS = [
    ("DEC-1408",
     "【★★★★★★ ★★★ ★★ **U051：用真实数据检验「响应矩阵秩 1」的可行性 —— **结论是【0 个数据集可行】**** "
     "**★★ 算 J 的【硬性数据要求】**：**同一体系下、至少 k 个独立的【金属进料扰动】、"
     "每个扰动下测全部 k 个金属的 D。**"
     "**★ 扫描全库（%d 个含 ≥3 金属且有 D 列的 CSV）**："
     "**· **重点数据集 `PLAN_C/normalized/extraction_measurements.csv`（108 行、14 金属）**："
     "**只有 3 个 condition_id（Liu2020 / Liu2022 / Mowafy2014），每个条件下【一种配体、一个酸度、一个进料】** "
     "⇒ **它们是【不同配体/不同研究】，不是【同一体系的组成扰动】** ⇒ **无法构成响应矩阵**；**"
     "**· **`PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv`（80 行、8 金属）**："
     "**有 `feed_mM` 列，但【唯一值只有 `5`】** ⇒ **没有任何进料扰动**；**"
     "**★★★ ⇒ 真正能支持秩检验的数据集 = **0 个**。**"
     "**★ 这不是「数据处理不够」，而是【数据本身不含那种信息】。**",
     "outputs/u051/REAL_DATA_RANK_FEASIBILITY.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1409",
     "【★★★★★★ ★★★ ★★ **检查器误报：我自己的检查器把「换配体」当成了「组成扰动」"
     " —— 5 个「4/4 通过」中 4 个是误报**】 "
     "**★★★ 事实**：**上一步的检查器报「5 / 22 数据集四项全通过」，"
     "但复核发现 **4 个是误报**：**"
     "**· `fig2_logD.csv`：只有 `ligand`（3 水平）与 `element`（14 水平）⇒ **无任何进料列**；**"
     "**· `gregoric_absolute_d.csv`、`extracted_points.csv`、`gregoric_absolute_d_FABRICATED.csv`：同样无进料列；**"
     "**· `mowafy2014_table1_D_transcribed.csv`：有 `feed_mM` 但唯一值只有 `5` ⇒ 无扰动。**"
     "**★★★ ⇒ 检查器的逻辑缺陷**：**R2 的条件是「找一个列，它有 ≥2 个水平、"
     "每个水平含 ≥3 金属」—— 但满足这个条件的列可能是 `ligand`、`source`、`acid`，"
     "【全都不是「金属进料」】。**"
     "**★ 正确的 R2 应是**：**「存在一个列，其【语义】是金属进料浓度，且有 ≥2 个水平。」**"
     "**⇒ 检查器缺的不是逻辑，而是【语义判断】。**"
     "**★★ 这与本项目一贯的教训同族**（DEC-1312 四类载体、DEC-1316 标记数≠数据点数、"
     "DEC-1399 字符串规则想当然）：**检查器本身也会错，遇异常先怀疑检查器。**"
     "**★ 而这次的特殊性在于**：**我是在【相信了检查器结果之后】才想起「那个文件应该是单条件数据」** —— "
     "**若没有这个先验知识，5 个误报会直接进入结论。**",
     "outputs/u051/CHECKER_FALSEPOSITIVE_REVIEW.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1410",
     "【★★★★★★ ★★★ ★★ **UT07 的最终判定：一个【可判定的、双向的】不可行性**】 "
     "**★★★ 两个层面同时不可行**："
     "**| 层面 | 判定 | 依据 |**"
     "**| **理论层面** | **在 CPFE 内不可证伪** | **J = ν̄ ⊗ (du/dε)ᵀ 是外积 ⇒ 秩恒 1（数学恒等式，"
     "200 组随机验证 σ2/σ1 ~ 1e−17）；rank ≤ 1 是【建模前提】不是【经验预测】（DEC-1404）|**"
     "**| **数据层面** | **在现有数据上不可检验** | **0 个数据集含金属进料扰动（DEC-1408/1409）；"
     "所有「4/4 通过」均为检查器误报（DEC-1409）|**"
     "**★★★ ⇒ UT07 的最终状态：`NOT_FALSIFIABLE`，且【原因可判定】。**"
     "**· 不是「我们还没找到数据」（那暗示数据可能存在）；**"
     "**· 而是「(a) 在 CPFE 内按定义不可能测出相反结果，(b) 现有 52 个 PDF / 14 个数据集里"
     "【一个都没有】含金属进料扰动」。**"
     "**★★ 这正是 PLAN U 3.0 §11 要求的「失败边界」** —— **而且是【双向标注】的失败边界，"
     "比单向的「未测试」信息量大得多。**"
     "**★ ⇒ CEIL-1 的解除条件【现在可以精确写成】**："
     "**「需要 ≥k 个金属进料扰动水平（每个水平测全部 k 个金属 D）的【同条件多金属实验】；"
     "这样的数据目前在本地 52 篇文献中【0 篇】具备。」**",
     "outputs/u051/CHECKER_FALSEPOSITIVE_REVIEW.md",
     "★★★★★★ 已记录（2026-12-07）"),
]

ROWS = [
    ("C883",
     "★★★ **U051：真实数据检验秩 1 的可行性 —— 0 个数据集可行** —— "
     "**硬性要求：同体系下≥k 个金属进料扰动、每次测全 k 金属 D**；"
     "**extraction_measurements.csv（108行/14金属）只有 3 个 condition_id（不同配体/研究）不是组成扰动；"
     "mowafy2014（80行/8金属）有 feed_mM 但唯一值只有 5 ⇒ 无扰动** ⇒ "
     "**真正支持秩检验的数据集 = 0** ⇒ **不是数据处理不够，是数据本身不含该信息**",
     "OBSERVED（可行性判定）",
     "outputs/u051/REAL_DATA_RANK_FEASIBILITY.md; DEC-1408",
     "★★★ 0个可行"),
    ("C884",
     "★★★ **检查器误报：5 个「4/4 通过」中 4 个是误报** —— "
     "**fig2_logD.csv 只有 ligand(3水平)+element(14水平)、无进料列；gregoric_absolute_d.csv、"
     "extracted_points.csv、gregoric_absolute_d_FABRICATED.csv 同样无进料列；mowafy2014 的 feed_mM 唯一值只有 5** ⇒ "
     "**检查器 R2 缺陷：「找有≥2水平且每水平含≥3金属的列」会被 ligand/source/acid 满足，全不是金属进料 ⇒ "
     "缺的不是逻辑而是语义判断** ⇒ **先验知识救了这次（我事先知道 fig2 是单条件数据）**",
     "DERIVED（检查器误报）",
     "outputs/u051/CHECKER_FALSEPOSITIVE_REVIEW.md; DEC-1409",
     "★★★ 4/5误报"),
    ("C885",
     "★★★ **UT07 最终判定：可判定的双向不可行性** —— "
     "**理论层面：J=ν̄⊗(du/dε)ᵀ 外积⇒秩恒1（200组验证 σ2/σ1~1e−17）⇒ rank≤1 是建模前提非经验预测 ⇒ 不可证伪；"
     "数据层面：0 个数据集含金属进料扰动、所有「4/4」均误报 ⇒ 不可检验** ⇒ "
     "**最终状态 NOT_FALSIFIABLE 且原因可判定：不是「还没找到数据」而是「(a)按定义不可能测出相反结果 "
     "(b)本地 52 篇/14 数据集一个都没有」** ⇒ "
     "**CEIL-1 解除条件精确化：需≥k 个金属进料扰动水平的同条件多金属实验，目前本地 0 篇具备**",
     "DERIVED（最终判定）",
     "outputs/u051/CHECKER_FALSEPOSITIVE_REVIEW.md; DEC-1410",
     "★★★ 双向不可行")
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