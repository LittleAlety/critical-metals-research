import io
import re

DECS = [
    ("DEC-1255",
     "【★★★★★★ ★★★ ★★ **我偏离了包的目标 —— 用户指出后核对，发现 U036/U037/U038/U039 从未开始**】 "
     "**★ 事实**：`docs/04_WORK_PACKAGES.md` 定义了 **10 个工作包**（U030–U039）。"
     "**而我们（我 + agent team）实际只做了 U030–U035 —— 6 个。**"
     "**U036（UT07 响应维数）、U037（机制可辨识性）、U038（冻结外部预测）、"
     "U039（CPFE v1.0 候选）【从未开始】。**"
     "**★★ 而 U039 是【整个包的终点交付物】**："
     "「输出：理论报告、适用边界、UT01–UT07 证据矩阵、复现代码、失败分析、最小实验建议。"
     "验收：独立复算通过；未通过命题明确降级；不要求所有命题正向。」"
     "**★ 我此前多轮在做「自己的深入分析」（偏置诊断、跨金属、Kajan 对比、门禁），"
     "虽然都产生了有效结果，但【没有对齐包的交付物清单】。**"
     "**★★ ⇒ 教训（纪律第二十三条）**：**长任务中必须【定期回到原始任务书核对交付物清单】，"
     "而不是只在当前分析上深挖** —— "
     "**因为「做得深」和「做完了没」是两个正交的维度，前者不会自动满足后者。**"
     "**★ 本项目的成功定义明写「因数据不足无法裁决也是有效结果」，"
     "所以【完成那 10 个交付物】比【把某个分析做得更精美】更接近目标。**",
     "PLAN_U/december_sprint/docs/04_WORK_PACKAGES.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1256",
     "【★★★★★★ ★★★ ★★ **U039 的核心交付物完成：UT01–UT07 证据矩阵** —— "
     "结果是「只有 1 条达到 SUPPORTED，2 条完全未检验」】 "
     "**★ 七条命题的最终判定**："
     "**UT01（金属与环境响应不可分离）：NOT_TESTED** —— 需要同一金属多环境响应矩阵；"
     "**UT02（可迁移低维形状）：NOT_IDENTIFIABLE（E1）** —— 仅 2 个独立来源；"
     "**UT03（非单调峰否定两状态）：PENDING（E1）** —— 仅 2/10 显著，且依赖的 0.01 M 段标签不可靠；"
     "**UT04（平台来自耦合机制）：PARTIAL（E2）** —— **平台存在已确认（P2 领先 46.7/50.4），"
     "但「来自哪种机制」未辨识**；"
     "**UT05（共享自由配体唯一解与单调性）：SUPPORTED（E0）** —— 数学性质，不依赖实验数据；"
     "**UT06（绝对 D 增长下界）：E1（已降级）** —— 10/10 违反但 (2,4) 退化、且部分点接近测量上限；"
     "**UT07（响应矩阵 rank≤1）：NOT_TESTED** —— **本项目没有任何「只改一个金属进料」的实验**。"
     "**★★ ⇒ 分布：SUPPORTED 1 / PARTIAL 1 / PENDING 1 / E1降级 1 / NOT_IDENTIFIABLE 1 / NOT_TESTED 2。**"
     "**⇒ 【没有任何实验性命题达到 SUPPORTED】；唯一 SUPPORTED 的 UT05 是数学性质。**",
     "PLAN_U/december_sprint/outputs/U039/CPFE_V1_CANDIDATE.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1257",
     "【★★★★★★ ★★★ **U039 验收：「独立复算通过」—— 12 项全部一致（12/12）** "
     "—— 且过程中又修了一个 CSV 错位 bug】 "
     "**★ 复算方式**：**不复用任何原有分析脚本，从原始 CSV 重新计算**。"
     "**★ 12 项检查全部一致**："
     "数据点数 73=73；UT05 单调性 5=5；UT05 物料衡算残差 2.78e−17 < 1e−12；"
     "UT04 ΔAICc(P0−P2) 46.7 vs 46.72；ΔAICc(P1−P2) 50.4 vs 50.39；"
     "UT06 下界(2,3) 0.6209 vs 0.6209；(3,4) 0.9614 vs 0.9614；"
     "UT06 违反数 10=10（两个组合）；UT03 显著峰数 2=2；"
     "UT02 level RMSE 0.6705 vs 0.6705；shape RMSE 0.3201 vs 0.3201。"
     "**★★ 过程中发现并修复一个 CSV 错位 bug**："
     "`p0_p3_competing.csv` 的 `model` 列含逗号（如 `P0 多状态 n=[1, 2, 3, 4]`）但未加引号 "
     "⇒ **读回时列被拆错（`k` 读成 ` 2`、`aicc` 读成 ` 4]`）** "
     "⇒ **这与 DEC-1192 记录的 U032 问题【完全同类】**。"
     "**★ 修复两处**：①已损坏的 CSV 重新写正确；②生成脚本 `pe_g175` 的写入语句加 `.replace(',', ';')` "
     "（`pe_g177` 早已这样处理，是 pe_g175 漏了）。"
     "**★★ ⇒ 说明「CSV 中文本字段含分隔符」这个坑【会重复出现】，必须靠检查而非记忆防范。**",
     "PLAN_U/december_sprint/outputs/U039/INDEPENDENT_RECOMPUTE.md",
     "★★★★★★ 已记录（2026-12-05）"),
]

ROWS = [
    ("C730",
     "★★★ **我偏离了包的目标**：`04_WORK_PACKAGES.md` 定义 10 个工作包（U030–U039），"
     "**我们只做了 U030–U035 共 6 个；U036/U037/U038/U039 从未开始**，而 **U039 是整个包的终点交付物**；"
     "**我此前多轮做「自己的深入分析」（偏置诊断/跨金属/Kajan对比/门禁），虽都产生有效结果，但没对齐交付物清单** ⇒ "
     "**纪律第二十三条：长任务中必须定期回到原始任务书核对交付物清单，而非只在当前分析上深挖** —— "
     "**「做得深」与「做完了没」是正交维度**；**本项目成功定义明写「因数据不足无法裁决也是有效结果」，"
     "所以完成 10 个交付物比把某分析做精美更接近目标**",
     "DERIVED（目标偏离纠正）",
     "PLAN_U/december_sprint/docs/04_WORK_PACKAGES.md; DEC-1255",
     "★★★ 纪律第二十三条"),
    ("C731",
     "★★★ **U039 核心交付物：UT01–UT07 证据矩阵完成** —— "
     "**UT01 NOT_TESTED / UT02 NOT_IDENTIFIABLE(E1) / UT03 PENDING(E1) / UT04 PARTIAL(E2，平台存在已确认但机制未辨) / "
     "UT05 SUPPORTED(E0，数学性质) / UT06 E1(已降级) / UT07 NOT_TESTED** ⇒ "
     "**分布：SUPPORTED 1、PARTIAL 1、PENDING 1、E1降级 1、NOT_IDENTIFIABLE 1、NOT_TESTED 2** ⇒ "
     "**【没有任何实验性命题达到 SUPPORTED】；唯一 SUPPORTED 的 UT05 是数学性质**",
     "DERIVED（证据矩阵）",
     "PLAN_U/december_sprint/outputs/U039/CPFE_V1_CANDIDATE.md; DEC-1256",
     "★★★ 终点交付物"),
    ("C732",
     "★★★ **U039 验收「独立复算」通过：12 项全部一致**（数据点数、UT05 单调性与残差、UT04 两个 ΔAICc、"
     "UT06 两个下界与两个违反数、UT03 显著峰数、UT02 两种口径 RMSE）；"
     "**复算不复用任何原有脚本，从原始 CSV 重算**；"
     "**过程中修复 p0_p3_competing.csv 错位 bug**（model 列含逗号未加引号 ⇒ k 读成 ` 2`、aicc 读成 ` 4]`），"
     "**与 DEC-1192 的 U032 问题完全同类**；已修数据文件 + 生成脚本 `pe_g175` 加 `.replace(',',';')`"
     "（`pe_g177` 早已处理，pe_g175 漏了）⇒ **说明「CSV 文本字段含分隔符」会重复出现，必须靠检查而非记忆防范**",
     "OBSERVED（独立复算）",
     "PLAN_U/december_sprint/outputs/U039/INDEPENDENT_RECOMPUTE.md; DEC-1257",
     "★★★ 12/12 通过")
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