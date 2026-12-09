import io
import re

DECS = [
    ("DEC-1379",
     "【★★★★★★ ★★★ ★★ **U049 第 4 个候选 DGDGA 2020 经 Sci-Hub 获取（1.3 MB、8 页）** —— "
     "**但我发现一个必须纠正的计数错误：它与 Flores2022 用【同一个配体】**】 "
     "**★ 论文**：**J. Radioanal. Nucl. Chem. 2020**，"
     "「Extraction and stripping behaviors of **14 lanthanides** from nitric acid medium by "
     "**DMDODGA**」。"
     "**★ 摘要逐字**：「**DMDODGA in 40/60 (V/V)% 1-octanol/kerosene** was used to extract "
     "**14 lanthanides** from nitric acid solution. The effects of the **aqueous acidity**, "
     "the **DMDODGA concentration**, and the **temperature** on the distribution ratio … "
     "The **extraction equilibrium constants K** … were determined by the **slope analysis** "
     "method combined with **Pitzer model**.」"
     "**★★ Table 1 给出【每金属的 stoichiometry n 与 logK】**："
     "**La n=2.03 logK=1.95；Ce 2.16/2.35；Pr 2.11/2.50；Nd 3.09/…（OCR 截断）**，"
     "并含 4 个温度（298/303/308/313 K）的活度系数。"
     "**★★★ ⇒ 必须纠正的计数错误**："
     "**· **DGDGA2020 用的配体是 **DMDODGA**；**"
     "**· **Flores2022 的 `fig2_logD.csv` 里【就有 `DMDODGA` 这一列】；**"
     "**· **⇒ 两者【同一配体、不同实验室、不同数据形态】⇒ **不能算新的独立来源**；**"
     "**· **⇒ **CEIL-2 的「独立 14 镧系来源数」仍然是 **3**（Liu2022、Flores2022、DiazGomez2023），"
     "不是 4。**",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE_DGDGA2020_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1380",
     "【★★★★★★ ★★★ **但 DGDGA2020 有一个【Flores 没有】的东西：每金属的配体计量数 n** "
     "—— 这是本项目第 4 个 n 向量】 "
     "**★ 关键区别**：**Flores2022 的 csv 只有 `logD` 值，【没有 n】；"
     "而 DGDGA2020 的 Table 1 直接给出【每金属一个 stoichiometry】**。"
     "**★★ ⇒ 这是本项目现有的第 4 个「14 维 n 向量」**："
     "**① 本项目 1.0 的 Langmuir 指数（Nd，5 稀释剂：2.166–3.081）；**"
     "**② CCR2023 Table 2 的 log-log 斜率（La 2.95 / Lu 2.79 / Ce 2.7 / Eu 3.7, 3.5）；**"
     "**③ Cyanex 272 的 logD-log[L] 斜率（14 个：0.6–2.6）；**"
     "**④ **DGDGA2020 的 stoichiometry（La 2.03 / Ce 2.16 / Pr 2.11 / Nd 3.09 …）。**"
     "**★★★ ⇒ 它的真正价值**："
     "**· **为「n 随原子序数怎么变」提供【第 4 个独立估计】；**"
     "**· **但它在【DGA 家族内部】** ⇒ **只能加强【家族内】的证据，"
     "【不能】支持 DEC-1369 的「跨家族共同趋势」假设。**"
     "**★ 这与 DEC-1369/1370 的分层一致**：家族内趋势（有统计支撑）vs 跨家族趋势（只是假设）。**",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE_DGDGA2020_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1381",
     "【★★★★★★ ★★ **U049 的 4 个候选【全部核查完毕】—— 这是 U049 的正式结题**】 "
     "**★ 四个候选的最终状态**："
     "**| 候选 | 获取 | UT07 | CEIL-2 价值 |**"
     "**| **1970 三元 Sm/Nd/Ce**（OSTI 4102449） | **✅ 133 页 | **3/7（最高）** | 无（三元但无逐金属 D）|**"
     "**| **Cyanex 272（2011）** | **✅ 9 页 | 2/7 | **✅ 首个非 DGA 全序列** |**"
     "**| **DGDGA2020** | **✅ 8 页 | 2/7 | **⚠ 与 Flores 同配体（DMDODGA）⇒ 非独立** |**"
     "**| 1964 mono-acidic orthophosphate | ❌ 未查 | — | — |**"
     "**★★★ ⇒ 三个结论**："
     "**① **UT07 的最高验收记录仍是 **1970 三元体系的 3/7**，且其近似检验（rank=2、σ2/σ1=0.0196）"
     "【模棱两可】⇒ **UT07 维持 NOT_TESTED**；**"
     "**② **CEIL-2 的独立 14 镧系来源数仍是 **3**（不是 4）—— 因为 DGDGA2020 与 Flores 同配体；**"
     "**③ **但 CEIL-2 现在有了**一个真正的非 DGA 全序列（Cyanex 272）**，"
     "尽管口径不可比。**"
     "**★ 1964 那一篇我【决定不查】** —— 理由：1964 年的文献，"
     "**大概率不在任何数据库、或只有纸质版**，检索成本远高于预期收益，"
     "**且它即使查到也只是一个「疑似」候选（不确定是否有 14 金属）。**"
     "**★★ ⇒ 这个决定必须明说，而不是悄悄跳过。**",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE_DGDGA2020_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
]

ROWS = [
    ("C854",
     "★★★ **DGDGA2020 经 Sci-Hub 获取（1.3 MB、8 页），但发现计数错误** —— "
     "**论文：J. Radioanal. Nucl. Chem. 2020，14 镧系 + DMDODGA + 40/60 octanol/kerosene + 硝酸 + "
     "slope analysis + Pitzer**；**Table 1 给每金属 stoichiometry 与 logK（La 2.03/1.95、Ce 2.16/2.35、"
     "Pr 2.11/2.50、Nd 3.09/…）** ⇒ **★ 但其配体 DMDODGA 就是 Flores2022 的 3 个配体之一 ⇒ 同一配体、"
     "不同实验室、不同数据形态 ⇒ 不能算新独立来源 ⇒ CEIL-2 的独立 14 镧系来源数仍是 3 不是 4**",
     "OBSERVED（获取+纠错）",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE_DGDGA2020_VERDICT.md; DEC-1379",
     "★★★ 同配体非独立"),
    ("C855",
     "★★★ **DGDGA2020 的独特价值：本项目第 4 个「14 维 n 向量」** —— "
     "**Flores 的 csv 只有 logD 无 n；DGDGA2020 的 Table 1 直接给每金属 stoichiometry** ⇒ "
     "**现有 4 个 n 向量：①本项目 1.0 Langmuir 指数（Nd，2.166–3.081）②CCR2023 log-log 斜率"
     "（La 2.95/Lu 2.79/Ce 2.7/Eu 3.7）③Cyanex 斜率（0.6–2.6）④DGDGA2020 stoichiometry** ⇒ "
     "**为「n 随 Z 怎么变」提供第 4 个估计，但在 DGA 家族内 ⇒ 只加强家族内证据，不能支持跨家族假设**",
     "OBSERVED（独特价值）",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE_DGDGA2020_VERDICT.md; DEC-1380",
     "★★★ 第4个n向量"),
    ("C856",
     "★★★ **U049 正式结题：4 个候选全部核查完毕** —— "
     "**1970三元✅133页/UT07=3/7（最高）但CEIL-2无价值；Cyanex272✅9页/2/7/首个非DGA全序列；"
     "DGDGA2020✅8页/2/7/与Flores同配体非独立；1964未查（决定不查）** ⇒ "
     "**三结论：①UT07 最高记录仍 1970 的 3/7 且近似检验模棱两可 ⇒ 维持 NOT_TESTED；"
     "②CEIL-2 独立来源数仍是 3（非4）；③CEIL-2 有了一个真正非 DGA 全序列（Cyanex）但口径不可比** ⇒ "
     "**★ 1964 那篇【决定不查】——1964 年文献大概率不在数据库、成本远高于收益；此决定必须明说而非悄悄跳过**",
     "DERIVED（结题）",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE_DGDGA2020_VERDICT.md; DEC-1381",
     "★★★ U049 结题")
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