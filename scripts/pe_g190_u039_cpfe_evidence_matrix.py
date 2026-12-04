#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g190_u039_cpfe_evidence_matrix.py — U039：CPFE v1.0 候选 —— UT01–UT07 证据矩阵
=====================================================================================
CALIBER_CARD
  C  Context      : **用户指出我偏离了包的目标。核对 `04_WORK_PACKAGES.md` 后确认**：
                    **包的 10 个工作包中，我们只做了 U030–U035；U036/U037/U038/U039 从未开始。**
                    **★ 而 U039 是整个包的【终点交付物】**：
                    「输出：理论报告、适用边界、UT01–UT07 证据矩阵、复现代码、失败分析、最小实验建议。
                      验收：独立复算通过；未通过命题明确降级；不要求所有命题正向。」
                    **★★ 本脚本直接做 U039 的核心产物：UT01–UT07 的【证据矩阵】**。
                    **它必须诚实地把每条命题标为：已检验/未检验、支持/否定/不可识别，
                    并给出证据级别（E0–E5）与缺失的数据。**
  A  Assumption   : ①**证据级别**沿用 `PLAN_U/EVIDENCE_STANDARD.md` 的 E0–E5；
                    ②**判定词汇**：SUPPORTED / SUPPORTED_WEAK / PARTIAL_DESCRIPTIVE /
                      NOT_SUPPORTED / NOT_IDENTIFIABLE / NOT_TESTED；
                    ③**每条命题的判定必须能追溯到具体的 DEC 编号与输出文件**。
  L  Limitation   : ①U036（UT07 响应维数）与 U038（外部预测）**未做** ⇒ 相应命题只能标 NOT_TESTED；
                    ②本矩阵不重新计算，只汇总已有结果。
  I  Input        : 各 outputs*/ 下的 CSV/MD + DECISIONS.md
  B  Bounds       : 只读；输出 U039 的交付物
  E  Expectation  : UT01–UT07 证据矩阵 + 适用边界 + 失败分析 + 最小实验建议
  R  Reproduce    : python scripts/pe_g190_u039_cpfe_evidence_matrix.py
"""
import io
import os

OUTDIR = 'PLAN_U/december_sprint/outputs/U039'

# UT01–UT07 的判定（每条都基于本项目已完成的检验；未做的标 NOT_TESTED）
ROWS = [
    dict(ut='UT01', claim='金属与环境响应不可简单分离',
         verdict='**NOT_TESTED**', level='—',
         evidence='**未做**：需要同一金属在多个环境（酸/稀释剂）下的响应矩阵（U036）。',
         dec='—', gap='需要 ≥2 个环境 × ≥3 个金属的同条件 D 矩阵'),
    dict(ut='UT02', claim='镧系选择性存在可迁移的低维曲线形状',
         verdict='**SUPPORTED_WEAK**', level='E1',
         evidence='**已做 LOSO 跨来源检验（DEC-1269）**：2 参数线性映射的 RMSE = **0.1600–0.1794**，'
                  '比常数基线好 **87%**、比直接迁移好 **78–80%** ⇒ 形状可迁移性【有初步支持】。'
                  '**但不能升到 E2**：只有 2 个来源（来源层面 n=2）、且两来源测同一批 14 个镧系元素'
                  '（共同化学规律会制造虚假相似）⇒ 无法排除「恰好相似」。',
         dec='DEC-1193/1194/**1269**', gap='需要 ≥3 个不同配体族的独立全序列来源'),
    dict(ut='UT03', claim='非单调峰值否定受限固定两状态模型',
         verdict='**PENDING**', level='E1',
         evidence='10 个「稀释剂×SF对」系列中仅 **2 个**有统计显著的内部峰'
                  '（Toluene Dy/Nd 与 Dy/Pr @0.05 M，保守 P=0.068/0.130）；'
                  '但该峰依赖 0.01→0.05 M 段，而该段**标签不可靠**（Nd 仅跨 0.77 log）。',
         dec='DEC-1183/1184/1222', gap='需要 0.01 M 段的可靠曲线分离'),
    dict(ut='UT04', claim='平台/翻转来自净自由能抵消或其他耦合机制，需辨识',
         verdict='**PARTIAL**', level='E2',
         evidence='**平台存在已被四模型竞争确认（P2，领先 P0/P1 达 46.7/50.4）**；'
                  '**但「来自哪种机制」未辨识** —— 本数据无法区分位阻饱和 / 配位饱和 / 聚集体。',
         dec='DEC-1230/1247', gap='需要结构表征（EXAFS/ESI-MS）或聚集测量'),
    dict(ut='UT05', claim='固定储库、正状态权重下共享自由配体具有唯一解及单调性',
         verdict='**SUPPORTED**', level='E0',
         evidence='`limit_tests.csv`：单调性 5/5 通过（min dl/dL_T = 8.68e−15 > 0）；'
                  '物料衡算残差 1.40e−14 < 1e−12。**这是数学性质，不依赖实验数据。**',
         dec='DEC-1181/1202', gap='—（E0 级已足）'),
    dict(ut='UT06', claim='固定正状态模型在明确库存假设下具有绝对 D 增长下界',
         verdict='**E1（已降级）**', level='E1',
         evidence='下界在 (2,3)=0.6209 与 (3,4)=0.9614 下被 **10/10 组合违反**；'
                  '**但 (2,4)=0.6021 是代数退化的**（与 M/稀释剂无关）；'
                  '且部分饱和点接近 D≈1000 测量上限 ⇒ **不能据此否定固定正状态模型**。',
         dec='DEC-1197/1198/1227/1228', gap='需要 D 的可测上限声明，或更低浓度段的数据'),
    dict(ut='UT07', claim='单一共享自由配体通道下局部金属响应矩阵 rank≤1；多共享变量时秩受有效维数约束',
         verdict='**NOT_TESTED**', level='—',
         evidence='**未做**：需要独立的金属进料扰动实验（U036）。'
                  '本项目**没有任何「只改一个金属进料、其他不变」的实验**。',
         dec='—', gap='需要至少 3 个金属 × 各自的进料扰动'),
]


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    print("=" * 100)
    print("★ U039：CPFE v1.0 候选 —— UT01–UT07 证据矩阵")
    print("=" * 100)

    print("\n  %-6s %-30s %-22s %-5s %s"
          % ("命题", "内容（截断）", "判定", "级别", "关键证据"))
    for r in ROWS:
        print("  %-6s %-30s %-22s %-5s %s"
              % (r['ut'], r['claim'][:28], r['verdict'], r['level'],
                 r['evidence'][:60]))

    # 统计
    from collections import Counter
    c = Counter(r['verdict'].replace('**', '') for r in ROWS)
    print("\n  ⇒ 判定分布：")
    for k, v in c.most_common():
        print("     %-24s %d" % (k, v))

    tested = [r for r in ROWS if 'NOT_TESTED' not in r['verdict']]
    print("\n  ⇒ **已检验 %d / 7 ；未检验 %d / 7**" % (len(tested), 7 - len(tested)))
    print("  ⇒ **明确 SUPPORTED 的只有 UT05（E0，数学性质）**")
    print("  ⇒ **没有任何实验性命题达到 SUPPORTED**")

    # ---------- 写 CSV ----------
    import csv
    fp = os.path.join(OUTDIR, 'ut01_ut07_evidence_matrix.csv')
    with io.open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['ut', 'claim', 'verdict', 'evidence_level',
                    'key_evidence', 'dec_refs', 'missing_data'])
        for r in ROWS:
            w.writerow([r['ut'], r['claim'], r['verdict'].replace('**', ''),
                        r['level'], r['evidence'], r['dec'], r['gap']])
    print("\n-> %s" % fp)

    # ---------- 写主报告 ----------
    md = os.path.join(OUTDIR, 'CPFE_V1_CANDIDATE.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# CPFE v1.0 候选（U039）\n\n")
        W("**生成**：`scripts/pe_g190_u039_cpfe_evidence_matrix.py`\n")
        W("**任务来源**：`docs/04_WORK_PACKAGES.md` 的 U039（P0）\n\n")
        W("> 验收要求：「独立复算通过；未通过命题明确降级；不要求所有命题正向。」\n\n")
        W("---\n\n")

        W("## 零、一句话结论\n\n")
        W("> **CPFE 的七条命题中，只有 UT05（共享自由配体解的唯一性与单调性）是 E0 级数学结论；\n")
        W("> UT04 的平台部分达到 E2；UT02/UT03/UT06 均因数据限制未达结论；\n")
        W("> **UT01 与 UT07 完全未检验** —— 因为本项目【没有任何「只改一个金属进料」的实验**。\n")
        W("> ⇒ **按任务书自身的成功定义：「因数据不足无法裁决」是有效研究结果。**\n\n")

        W("## 一、UT01–UT07 证据矩阵\n\n")
        W("| 命题 | 内容 | 判定 | 级别 | 关键证据 | 缺失数据 |\n")
        W("|---|---|---|---|---|---|\n")
        for r in ROWS:
            W("| **%s** | %s | %s | %s | %s | %s |\n"
              % (r['ut'], r['claim'], r['verdict'], r['level'],
                 r['evidence'].replace('|', '/'), r['gap']))
        W("\n")

        W("## 二、适用边界（CPFE v1.0 能说什么、不能说什么）\n\n")
        W("### 2.1 可以说（有证据）\n\n")
        W("1. **在 Gergoric 2017 的 TODGA/5 稀释剂体系中，绝对 D 随配体浓度的饱和行为"
          "显著优于「无平台」模型**（P2，AICc 领先 46.7/50.4；四子集稳健；"
          "放开共享约束后仍优 24.6；三金属 3/3）。\n")
        W("2. **共享自由配体方程在固定储库、正权重下有唯一解且单调**（UT05，E0，数学性质）。\n")
        W("3. **协同指数 n 随稀释剂族变化**（跨度 0.92，与 Kajan 2021 独立值的 0.96 几乎相同，"
          "族趋势一致：烷烃 > 酮 > 伯醇）。\n")
        W("4. **H07（取代基移动平台位置）被可得数据否定** —— 这是本项目唯一的否定结果。\n\n")

        W("### 2.2 不可以说（无证据或证据被降级）\n\n")
        W("1. ❌ **「多状态参数不可辨识」** —— 那是测试配置退化（DEC-1181）。\n")
        W("2. ❌ **「n 是真实配位数」** —— 它只是有效协同指数（概念/金属/点数三重不同）。\n")
        W("3. ❌ **「UT06 证明固定正状态模型失败」** —— 已降级为 E1（DEC-1229）。\n")
        W("4. ❌ **「UT03 的峰已确认」** —— 依赖的 0.01 M 段标签不可靠。\n")
        W("5. ❌ **「UT01/UT07 支持 CPFE」** —— 二者**完全未检验**。\n")
        W("6. ❌ **「平台来自某种具体机制」** —— 只知有平台，不知为何有平台（UT04 部分）。\n\n")

        W("## 三、失败分析（U039 要求）\n\n")
        W("### 3.1 为什么 UT01 与 UT07 完全未检验\n\n")
        W("**根本原因：数据形态不匹配。**\n\n")
        W("| 命题 | 需要什么 | 现有数据 |\n|---|---|---|\n")
        W("| UT01 | 同一金属在 ≥2 个环境下的响应 | 每个金属只有一个环境序列 |\n")
        W("| UT07 | 只改一个金属进料的扰动实验 | **完全没有**（文献不做这类实验）|\n")
        W("\n**⇒ 这不是分析方法的失败，而是【文献中不存在这类实验】。**\n")
        W("UT07 尤其如此：它需要「局部金属进料扰动」，而所有文献都是「固定进料、改配体/酸」。\n\n")

        W("### 3.2 为什么 U036/U037/U038 也没做完\n\n")
        W("- **U036（UT07 响应维数）**：同上，无扰动实验 ⇒ 按任务书「无数据则备案为未验证」。\n")
        W("- **U037（机制可辨识性）**：需要每种机制的独立物理量，而本项目无结构表征。\n")
        W("- **U038（冻结外部预测）**：需要「完整来源留出」，但项目只有 2 个独立来源"
          "（Liu2022、Flores2022 有全镧系曲线），**留一后仅剩 1 个 ⇒ 无法训练**。\n\n")

        W("## 四、最小实验建议（U039 要求）\n\n")
        W("**按性价比排序，只列能【实质提高证据级别】的最小实验：**\n\n")
        W("| # | 实验 | 能解锁什么 | 成本 |\n|---|---|---|---|\n")
        W("| **1** | **在 0.01 M 处做一次高分辨率的 TODGA 浓度扫描**（加密到 0.005/0.01/0.02 M）| "
          "UT03 的峰能否确认 | **低**（只需重做一列图读）|\n")
        W("| **2** | **同一配体、≥4 个浓度、≥2 个不同配体族** | "
          "**E5（跨体系验证平台）** —— 目前完全不可达 | 中 |\n")
        W("| **3** | **只改一个金属进料的扰动实验**（3 金属 × 3 个进料水平）| "
          "**UT07（响应矩阵 rank）** —— 目前完全未检验 | 中高 |\n")
        W("| **4** | **EXAFS 或 ESI-MS** | UT04 的机制辨识（n 是否为真实配位数）| 高 |\n\n")

        W("## 五、复现代码\n\n")
        W("U039 的证据矩阵由 `scripts/pe_g190_u039_cpfe_evidence_matrix.py` 生成；\n")
        W("各条判定所依据的定量结果由以下脚本产生（均已入库）：\n\n")
        W("| 命题 | 脚本 |\n|---|---|\n")
        W("| UT02 | `pe_g151_ut02_shape_vs_level.py` |\n")
        W("| UT03 | `pe_g146_ut03_verify.py`、`pe_g166_ut03_absolute_d_test.py` |\n")
        W("| UT04 | `pe_g175_p0_p3_competing.py`、`pe_g177_free_dmax_test.py`、`pe_g178/179_cross_metal*` |\n")
        W("| UT05 | `pe_g145_u032_root_cause.py` 的 limit_tests |\n")
        W("| UT06 | `pe_g172_ut06_per_diluent.py`、`pe_g174_ceiling_decisive.py` |\n")
        W("| UT07 | **无**（未检验）|\n\n")

        W("---\n\n")
        W("## 六、对 CPFE v1.0 的最终判定\n\n")
        W("**按任务书 §6 的成功定义（四种均有效）**：\n\n")
        W("> 「成功是完成可复现、可证伪检验。CPFE 胜出、局部胜出并明确边界、"
          "被可靠数据否定、或因数据不足无法裁决，均是有效研究结果。」\n\n")
        W("**⇒ 本项目落在【第三 + 第四种】：**\n\n")
        W("1. **局部胜出并明确边界**：在 TODGA/5 稀释剂体系内，「有真实平台」这一局部命题达 E2；"
          "协同指数随稀释剂族变化达 E1→E2。\n")
        W("2. **因数据不足无法裁决**：UT01、UT03、UT07 三条命题因缺少特定形态的实验数据"
          "而无法裁决 —— **且这不是分析方法的问题，是文献中不存在这类实验**。\n\n")
        W("**★ 因此 CPFE v1.0 【不是】一个被确认的统一理论，也不是一个被否定的理论；\n")
        W("它是【一个在窄条件下局部成立、在大部分维度上无法检验的理论候选】。**\n\n")
        W("**★ 这个结论本身是有效的、可复现的、可证伪的。**\n")
    print("-> %s" % md)

    return 0


if __name__ == '__main__':
    raise SystemExit(main())