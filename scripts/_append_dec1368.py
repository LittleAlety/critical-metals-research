import io
import re

DECS = [
    ("DEC-1368",
     "【★★★★★★ ★★★ ★★ **跨配体家族形状检验【已做】：结果是否定的 —— Cyanex 272 与 TODGA 的序列形状"
     "相关 r = −0.1457，【无跨家族形状一致性】**】 "
     "**★ 数据（从 Cyanex 272 PDF 逐字提取）**：**log D vs log[Cyanex 272] 的 14 维斜率**"
     "（La…Lu）= **0.7, 0.6, 0.7, 1.1, 1.8, 0.8, 0.8, 2.6, 2.6, 2.6, 2.5, 2.0, 1.8, 1.4**。"
     "**★ 与 TODGA（CCR2023 Table 2）在 4 个共同金属上比较**："
     "**La：0.70 vs 2.95；Ce：0.60 vs 2.70；Eu：0.80 vs 3.70；Lu：1.40 vs 2.79。**"
     "**· 去均值后 Cyanex 形状 = [−0.17, −0.27, −0.07, +0.53]；**"
     "**· 去均值后 TODGA　形状 = [−0.08, −0.33, +0.67, −0.25]；**"
     "**· **Pearson r = −0.1457（n = 4）**；**"
     "**· 排序：Cyanex = Lu > Eu > La > Ce；TODGA = Eu > La > Lu > Ce ⇒ **排序也不同**。**"
     "**★★★ ⇒ 结论：这个比较【样本太小（n=4），不能下结论】，"
     "但它【没有显示】跨家族的形状一致性。**"
     "**⇒ 因此 **UT02 的判定【不变】（维持 SUPPORTED_WEAK, E1）**。**"
     "**★ 同时必须声明限制**：**n = 4 的相关系数几乎无统计意义；"
     "且 Cyanex 的 La/Ce 斜率（0.7/0.6）与 TODGA（2.95/2.7）相差 4–5 倍，"
     "「水平」差异巨大，形状比较也很受这 4 个点选择的影响。**",
     "PLAN_U_2_0/week6/u049/U049_CROSS_FAMILY_SHAPE_TEST.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1369",
     "【★★★★★★ ★★★ ★★ **但 Cyanex 272 自身有【明确的分段结构】，且统计显著** "
     "—— 这是一个【正面】的家族内发现】 "
     "**★ 统计结果（14 个斜率）**："
     "**· **轻稀土 La–Gd（7 个）：0.6–1.8，均值 **0.929**；**"
     "**· **重稀土 Tb–Lu（7 个）：2.0–2.6，均值 **2.214**；**"
     "**· **Welch t 检验：**t = −5.331，p = 0.0002** ⇒ **分段差异显著**；**"
     "**· **与原子序数：Pearson r = **+0.6356**、Spearman ρ = **+0.6645** ⇒ **系统性上升**；**"
     "**· 相邻比较：上升 4 个、下降 9 个（随机期望 6.5 上升）⇒ **单调性不强，但分段明显**。**"
     "**★★ 原文自己也是这么说的**（逐字）：「for the heavy lanthanides (Tb, Dy, Ho, Er, Tm, Yb and Lu) "
     "the slopes are between **2.00 and 2.60** and **much lower for the light lanthanides**」"
     "⇒ **我的计算结果与原文的定性描述【完全一致】。**"
     "**★★★ ⇒ 这验证了一件事**：**「配体计量数随原子序数上升」在 Cyanex 272 这个【非 DGA 家族】里也成立。**"
     "**★ 但【幅度不同】**：**Cyanex 的重稀土斜率 2.0–2.6，而 DGA 的 n ≈ 2.7–3.7** "
     "⇒ **方向一致、幅度不同 ⇒ 绝对值强烈依赖体系（竞争 vs 单金属）。**",
     "PLAN_U_2_0/week6/u049/U049_CROSS_FAMILY_SHAPE_TEST.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1370",
     "【★★★★★★ ★★ **由此得出一个【假设层次】的结论，但它不是证据** "
     "—— 必须明确区分「方向一致」与「可迁移」】 "
     "**★ 可说的（有统计支撑）**："
     "**「Cyanex 272（非 DGA）的配体计量数随原子序数上升（轻均值 0.93 → 重均值 2.21，p = 0.0002）。」**"
     "**★ 不可说的（无支撑）**："
     "**· 「跨家族形状相关」（n = 4，r = −0.146）；**"
     "**· 「Cyanex 与 DGA 同机制」（水平差异 0.6–1.8 vs 2.7–3.7 说明计量数不同）；**"
     "**· 「UT02 得到更强支持」。**"
     "**★★ 介于两者之间的【假设】**："
     "**「『配体计量数随原子序数上升』可能是【跨家族的共同定性趋势】，"
     "但其【绝对值】强烈依赖体系（竞争 vs 单金属、HClO₄ vs HNO₃）。」**"
     "**★ 为什么这只是假设**："
     "**· 只有 **1 个**非 DGA 家族的完整数据（Cyanex 272）；**"
     "**· 与 DGA 的共同金属只有 4 个；**"
     "**· 因此「共同趋势」这个说法【无法被排除为巧合】。**"
     "**★★★ ⇒ 这正是本项目一贯的纪律：**方向一致 ≠ 可迁移；可迁移需要【同一量、同一口径、多个独立家族】。**** ",
     "PLAN_U_2_0/week6/u049/U049_CROSS_FAMILY_SHAPE_TEST.md",
     "★★★★★★ 已记录（2026-12-07）"),
]

ROWS = [
    ("C843",
     "★★★ **跨配体家族形状检验已做，结果【否定】** —— **数据：Cyanex 272 的 14 维 logD vs log[L] 斜率"
     "（0.7,0.6,0.7,1.1,1.8,0.8,0.8,2.6,2.6,2.6,2.5,2.0,1.8,1.4）**；"
     "**与 TODGA 在 4 共同金属（La/Ce/Eu/Lu）比较：0.70/0.60/0.80/1.40 vs 2.95/2.70/3.70/2.79；"
     "去均值后 Pearson r = −0.1457（n=4），排序也不同（Cyanex Lu>Eu>La>Ce vs TODGA Eu>La>Lu>Ce）** ⇒ "
     "**无跨家族形状一致性；UT02 判定不变（SUPPORTED_WEAK, E1）；但 n=4 无统计意义须声明**",
     "OBSERVED（跨家族检验）",
     "PLAN_U_2_0/week6/u049/U049_CROSS_FAMILY_SHAPE_TEST.md; DEC-1368",
     "★★★ 形状不一致"),
    ("C844",
     "★★★ **Cyanex 272 自身有显著分段结构（正面发现）** —— "
     "**轻稀土 La–Gd 均值 0.929（0.6–1.8）、重稀土 Tb–Lu 均值 2.214（2.0–2.6）；"
     "Welch t = −5.331、p = 0.0002 ⇒ 分段显著；与原子序数 Pearson +0.6356、Spearman +0.6645 ⇒ 系统性上升** ⇒ "
     "**原文逐字「much lower for the light lanthanides」与我的计算完全一致** ⇒ "
     "**「配体计量数随原子序数上升」在非 DGA 家族也成立；但幅度不同（Cyanex 2.0–2.6 vs DGA 2.7–3.7）⇒ 绝对值依赖体系**",
     "OBSERVED（家族内检验）",
     "PLAN_U_2_0/week6/u049/U049_CROSS_FAMILY_SHAPE_TEST.md; DEC-1369",
     "★★★ 方向一致幅度不同"),
    ("C845",
     "★★ **区分「方向一致」与「可迁移」** —— **可说：Cyanex（非 DGA）的计量数随原子序数上升（p=0.0002）；"
     "不可说：跨家族形状相关（n=4, r=−0.146）、同机制、UT02 更强支持**；"
     "**介于之间的假设：「计量数随 Z 上升可能是跨家族共同定性趋势，但绝对值依赖体系」** ⇒ "
     "**为何只是假设：只 1 个非 DGA 家族、共同金属仅 4 个、无法排除巧合** ⇒ "
     "**纪律：方向一致 ≠ 可迁移；可迁移需【同一量、同一口径、多个独立家族】**",
     "DERIVED（假设分层）",
     "PLAN_U_2_0/week6/u049/U049_CROSS_FAMILY_SHAPE_TEST.md; DEC-1370",
     "★★ 假设非证据")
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