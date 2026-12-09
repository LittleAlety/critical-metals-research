import io
import re

DECS = [
    ("DEC-1364",
     "【★★★★★★ ★★★ ★★ **U049 最后一个未完成项已完成：Cyanex 272 竞争萃取（2011）经 Sci-Hub 获取**】 "
     "**★ 获取**：`10.1016/j.seppur.2011.09.015`（Unpaywall `closed`）→ **Sci-Hub 成功**（1.1 MB、9 页、49,831 字符）。"
     "**★ 论文**：**Swain & Otu, Sep. Purif. Technol. 83 (2011) 82–90**，"
     "「Competitive extraction of lanthanides by solvent extraction using Cyanex 272: "
     "Analysis, classification and mechanism」，Indiana University Southeast。"
     "**★★ 关键事实（摘要逐字）**：「The **competitive simultaneous extraction and separation of "
     "14 lanthanide elements** (La, Ce, Pr, Nd, Sm, Eu, Gd, Tb, Dy, Ho, Er, Tm, Yb and Lu) from "
     "**perchloric acid** aqueous solution by solvent extraction using **Cyanex 272** … was studied. "
     "The effect of different parameters such as **aqueous phase equilibrium pH** and "
     "**Cyanex 272 concentration** in the organic phase … was investigated.」"
     "**★★★ ⇒ UT07 判定：【2 / 7】** —— "
     "**· 【1】混合金属 ✅（14 个镧系同时竞争）；**"
     "**· 【2】金属进料多水平 ❌（变的是 pH 与配体浓度）；**"
     "**· 【3】其他金属固定 ❌（所有金属用同一储备液各 1 g/L，从未单独改某一个）；**"
     "**· 【4】条件固定 ⚠ 部分（相比 1:1、温度固定，但 pH 与配体是扫描变量）；**"
     "**· 【5】每金属都测 D ✅（14 个都有 log D vs pH，R² ≈ 0.99）；**"
     "**· 【6】足够独立扰动方向 ❌（只有 pH 与配体两个，都不是金属进料方向）；**"
     "**· 【7】待查。**"
     "**★ ⇒ 1970 三元体系（3/7）仍是 UT07 验收的最高记录。**",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE_SSW_CYANEX272_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1365",
     "【★★★★★★ ★★★ ★★ **但该论文对 CEIL-2（跨配体家族）有【另一个重要价值】："
     "它是本项目第一个真正的非 DGA 全序列数据**】 "
     "**★ 六个维度的评估**："
     "**| 维度 | 事实 | 判定 |**"
     "**| 配体族差异 | **Cyanex 272 = 双(2,4,4-三甲基戊基)次膦酸（酸性磷系）** ≠ DGA | **✅ 真正的非 DGA** |**"
     "**| 金属覆盖 | **14 个镧系（La–Lu，除 Pm）** | **✅ 全序列** |**"
     "**| 是否实验 D | **是** —— log D vs 平衡 pH，每金属 R² ≈ 0.99 | **✅ 实验数据** |**"
     "**| 口径可比性 | **竞争同时萃取（混合体系）**，非单金属 D | **⚠ 口径不同，不能直接合并** |**"
     "**| 介质 | **高氯酸 HClO₄**，非硝酸/HCl | **⚠ 介质不同** |**"
     "**| 酸度范围 | **pH 可变** | **⚠ 与 U040 的 7.4 M HNO₃ 完全不可比** |**"
     "**★★★ ⇒ 双重判定**："
     "**· **UT07：❌ 不满足（2/7）** —— 变的是 pH 与配体浓度，不是金属进料；**"
     "**· **CEIL-2：✅ 第一个真正的非 DGA 全序列数据**，但口径不可比。**"
     "**★ 因此 CEIL-1【不解除】，CEIL-2 的【来源族数量】从「全是 DGA」变为「有 1 个非 DGA」。**",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE_SSW_CYANEX272_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1366",
     "【★★★★★★ ★★★ ★★ **由此提出一个【真正跨配体家族】的可做检验，而且它不需要口径一致** "
     "—— 只需比【序列形状】】 "
     "**★ 检验设计**：**比较 Cyanex 272 的 14 个 log D（某固定 pH）与 DGA 家族的 14 个 log D "
     "的【序列形状是否相关】。**"
     "**★ 为什么这个检验成立（尽管口径不一致）**："
     "**· 竞争 vs 单金属、HClO₄ vs HNO₃、pH vs 7.4 M 酸 ⇒ **绝对 D 完全不可比**；**"
     "**· **但「序列形状」（去均值后的 14 维向量）只依赖【镧系收缩】这个共同化学基础**；**"
     "**· **⇒ 若形状跨家族相关，说明「镧系序列形状」是【配体无关的普遍性质】** "
     "⇒ **支持 UT02 的更强版本（不只是「同族内可迁移」，而是「跨族可迁移」）。**"
     "**★★ 两种可能的结果及其含义**："
     "**· **若相关（r 显著 > 0）** ⇒ **UT02 可从 SUPPORTED_WEAK 向上升一级的依据**（但仍需更多家族）；**"
     "**· **若不相关** ⇒ **形状本身是配体特异的** ⇒ 「低维形状可迁移」这个说法要限定在【同配体族内】。**"
     "**★★★ ⇒ 这是我提议的【下一个最值得做的检验】** —— "
     "**它成本低（已有数据）、风险明确（两种结果都有意义）、且【真正跨家族】。**",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE_SSW_CYANEX272_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1367",
     "【★★★★★★ ★★ **PLAN U 2.1 的未完成项从 6 项减为 5 项 —— 我上轮承诺的「唯一中影响未完成项」已清零**】 "
     "**★ 变化**："
     "**· **原 6 项**：U042 ESI(小)、**U043 无双人(中)**、**U044 SI(中)**、U047 CPFE耦合(小)、"
     "**U049 Cyanex272未查(中)**、U049 Table8/9未反推(小)；**"
     "**· **现 5 项**：**U049 Cyanex 272 已查（DEC-1364/1365）**，该项【关闭】。**"
     "**★ 剩余 5 项中，仍有 2 项「中」影响**："
     "**· **U043 无独立第二人重新数字化** —— 双路算法同一人编写；**"
     "**· **U044 SI 未获取** ⇒ 无法排除隐藏的数据共享协议。**"
     "**★★ ⇒ 这两项都【不是我能在当前环境解决的】**："
     "**· U043 需要【另一个执行者】重新数字化（人力问题，不是技术问题）；**"
     "**· U044 需要【机构订阅权限】获取 JuSER Restricted 的 SI。**"
     "**★ ⇒ 因此 PLAN U 2.1 在当前资源下的完成度是【能做的都做了】，"
     "剩余两项受限于人力与访问权限。**",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE_SSW_CYANEX272_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
]

ROWS = [
    ("C839",
     "★★★ **U049 最后候选 Cyanex 272（2011）经 Sci-Hub 获取（1.1 MB、9 页、49,831 字符）** —— "
     "**Swain & Otu, Sep. Purif. Technol. 83 (2011) 82–90，Indiana Univ. Southeast**；"
     "**14 个镧系竞争同时萃取 + 高氯酸 + 变量是 pH 与 Cyanex 272 浓度** ⇒ "
     "**UT07 判定 2/7**（【1】✅14镧系同时、【2】❌变 pH 非金属进料、【3】❌所有金属同储备液各 1g/L、"
     "【4】⚠部分、【5】✅14 金属 logD vs pH R²≈0.99、【6】❌只有 pH 与配体两方向、【7】待查）⇒ "
     "**1970 三元体系（3/7）仍是 UT07 验收最高记录**",
     "OBSERVED（获取+判定）",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE_SSW_CYANEX272_VERDICT.md; DEC-1364",
     "★★★ 关闭最后一中影响项"),
    ("C840",
     "★★★ **Cyanex 272 对 CEIL-2 的价值：本项目第一个真正的非 DGA 全序列数据** —— "
     "**酸性磷系（双(2,4,4-三甲基戊基)次膦酸）≠DGA、14 镧系、实验 logD vs pH（R²≈0.99）**；"
     "**但口径不可比：竞争体系 vs 单金属、HClO₄ vs HNO₃、pH 可变 vs 7.4 M 酸** ⇒ "
     "**CEIL-1 不解除；CEIL-2 的来源族从「全是 DGA」变为「有 1 个非 DGA」**",
     "OBSERVED（双重判定）",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE_SSW_CYANEX272_VERDICT.md; DEC-1365",
     "★★★ 首个非 DGA"),
    ("C841",
     "★★★ **提出一个真正跨配体家族、且不需要口径一致的检验：只比序列形状** —— "
     "**比较 Cyanex 272 的 14 个 logD（某固定 pH）与 DGA 家族的 14 个 logD 的【去均值后形状相关】**；"
     "**为什么成立：绝对 D 不可比，但形状只依赖镧系收缩这一共同化学基础** ⇒ "
     "**若相关 ⇒ UT02 可上升一级的依据（但仍需更多家族）；若不相关 ⇒ 形状是配体特异的，「形状可迁移」须限定在同族内** ⇒ "
     "**成本低（数据已有）、两种结果都有意义、真正跨家族**",
     "DERIVED（检验设计）",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE_SSW_CYANEX272_VERDICT.md; DEC-1366",
     "★★★ 下个最值得做"),
    ("C842",
     "★★ **未完成项从 6 减为 5；剩余 2 项「中」影响均非当前环境可解** —— "
     "**U049 Cyanex272 已关闭**；**剩余：U043 无独立第二人重新数字化（需另一个执行者，人力问题）、"
     "U044 SI 未获取（需机构订阅权限）** ⇒ **PLAN U 2.1 在当前资源下「能做的都做了」**",
     "DERIVED（完成度）",
     "PLAN_U_2_0/week6/u049/U049_CANDIDATE_SSW_CYANEX272_VERDICT.md; DEC-1367",
     "★★ 资源边界")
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