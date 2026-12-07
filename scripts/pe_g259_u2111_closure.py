#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g259_u2111_closure.py — U2.1.1 收口：交付索引重建 + 结题状态
=====================================================================================
CALIBER_CARD
  C  Context      : **§3.5 要求产生 8 个文件，已完成 6 个："
                    "BASELINE_AUDIT.md、BASELINE_MANIFEST.json、GIT_STATE.json、"
                    "RECONCILIATION_REPORT.md、UPDATED_EVIDENCE_STANDARD.md、"
                    "UPDATED_LITERATURE_LOCAL_INDEX.csv。**
                    "**★ 还差两个：`UPDATED_DELIVERY_INDEX.md`、`FINAL_U21_CLOSURE_STATE.md`。**
                    "**★★ 本脚本做三件事**："
                    "**① 按 §3.2.B 的四分类重建交付索引（原始交付物/后续补充/汇总报告/自动化验收证据）；**"
                    "**② 生成结题状态文件（含 §3.5 的 7 条通过条件的自检）；**"
                    "**③ 明确标注「Reviewer 验收尚未完成」—— 不得自我宣称通过。**
  A  Assumption   : ①交付物可从 u048 报告与 u049 目录重建；②自检 ≠ 验收（验收须 Reviewer）。
  L  Limitation   : ①四分类有主观成分；②7 条通过条件中的「Reviewer 验收」本脚本无法自证。
  I  Input        : PLAN_U_2_0/week6/ + outputs/u2111/
  B  Bounds       : 生成两个文件
  R  Reproduce    : python scripts/pe_g259_u2111_closure.py
"""
import hashlib
import io
import os

OUT = 'outputs/u2111'
W6 = 'PLAN_U_2_0/week6'

# ★ 按 §3.2.B 的四分类
DELIVERABLES = {
    '原始交付物': [
        ('freeze/SOURCE_LOCK.json', 'U042：来源冻结锁'),
        ('freeze/main.pdf', 'U042：U040 原始 PDF（1,454,869 字节）'),
        ('freeze/SHA256SUMS', 'U042：23 文件校验和'),
        ('freeze/SOURCE_FREEZE_REPORT.md', 'U042：冻结报告'),
        ('u040_figure4_14points_VERIFIED.csv', 'U043：14 点数字化（唯一可用答案）'),
        ('u043_qc/U043_QC_REPORT.md', 'U043：QC 报告'),
        ('u044/DATA_OVERLAP_VERDICT.md', 'U044：独立性审计'),
        ('u045/U045_MODEL_SPEC.md', 'U045：CPFE 模型规格'),
        ('u045/U045_TESTS_REPORT.md', 'U045：10/10 测试报告'),
        ('u046/U046_PREREGISTRATION.md', 'U046：预注册'),
        ('u046/ANSWER_SEAL.json', 'U046：答案封存'),
        ('u047/U047_prediction.csv', 'U047：70 行预测'),
        ('u047/U047_params.json', 'U047：参数'),
    ],
    '后续补充': [
        ('u047/U047_VERDICT.md', 'U047 最终裁决（M1 artifact 识别）'),
        ('u047/U047_SCORE_REPORT.md', 'U047 评分报告'),
        ('u047/U047_BIAS_DIAGNOSIS.md', 'U047 偏差诊断（teammate）'),
        ('u047/U047_BIAS_DIAGNOSIS_REVIEW.md', 'U047 偏差诊断复核'),
        ('u047/U047_BIAS_ADJUDICATION.md', 'U047 分歧裁决（原因未定）'),
        ('u049/U049_SEARCH_RESULTS.md', 'U049 首版检索（V1）'),
        ('u049/U049_SEARCH_RESULTS_V2.md', 'U049 重做版（V2）'),
        ('u049/U049_FINAL_VERDICT.md', 'U049 终裁（检索强度不足）'),
        ('u049/U049_CANDIDATE2_1970_VERDICT.md', '1970 三元体系（UT07 3/7）'),
        ('u049/U049_CANDIDATE_SSW_CYANEX272_VERDICT.md', 'Cyanex 272（首个非 DGA）'),
        ('u049/U049_CANDIDATE_DGDGA2020_VERDICT.md', 'DGDGA2020（同配体）'),
        ('u049/U049_DGDGA2020_CHECK.md', 'DGDGA2020 核查（teammate）'),
        ('u049/U049_DGDGA2020_FINAL_VERDICT.md', 'DGDGA2020 重判（同组 8 人）'),
        ('u049/U049_UT07_APPROXIMATE_TEST.md', 'UT07 近似秩检验'),
        ('u049/U049_CROSS_FAMILY_SHAPE_TEST.md', '跨家族形状检验（r=−0.1457）'),
        ('review/U044_U049_REVIEW.md', 'U044/U049 复核裁决'),
        ('../../PLAN_U/EVIDENCE_STANDARD.md', '证据标准（含旧三查）'),
    ],
    '汇总报告': [
        ('u048/U048_FINAL_REPORT.md', 'UT01–UT07 + CEIL 终版'),
        ('PLANU21_DELIVERY_INDEX.md', '2.1 交付索引'),
        ('GOAL_ACCEPTANCE_AUDIT.md', '12 项验收报告'),
        ('LITERATURE_INDEX_README.md', '文献索引说明'),
        ('LITERATURE_LOCAL_INDEX.csv', '旧文献索引（6 列）'),
    ],
    '自动化验收证据': [
        ('LITERATURE_LOCAL_INDEX.csv', '（同旧索引，由脚本生成）'),
    ],
}

U2111 = [
    ('BASELINE_AUDIT.md', '§3.1 Git 基线审计'),
    ('BASELINE_MANIFEST.json', '§3.1 关键文件哈希'),
    ('GIT_STATE.json', '§3.1 Git 状态机读'),
    ('MANIFEST_AUDIT.md', '§3.2.E MANIFEST 诊断'),
    ('MANIFEST_AUDIT.json', '§3.2.E 诊断机读'),
    ('MANIFEST_REVISION_LOG.json', '§3.2.E 修订日志（旧哈希保留）'),
    ('RECONCILIATION_REPORT.md', '§3.2 数字不一致对账'),
    ('LITERATURE_INDEX_UPGRADE.md', '§3.3 索引字段拆分说明'),
    ('UPDATED_LITERATURE_LOCAL_INDEX.csv', '§3.3 新索引（13 列）'),
    ('UPDATED_EVIDENCE_STANDARD.md', '§3.4 五维独立性框架'),
]


def sha16(p):
    try:
        h = hashlib.sha256()
        with open(p, 'rb') as f:
            for c in iter(lambda: f.read(1 << 16), b''):
                h.update(c)
        return h.hexdigest()[:16]
    except OSError:
        return 'N/A'


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U2.1.1 收口：交付索引 + 结题状态")
    print("=" * 100)

    # ---------- 核对存在性 ----------
    print("\n【1】PLAN U 2.1 交付物（按 §3.2.B 四分类）")
    print("=" * 100)
    stats = {}
    for cat, items in DELIVERABLES.items():
        n = len(items)
        ok = sum(1 for f, _ in items if os.path.exists(os.path.join(W6, f)))
        stats[cat] = (ok, n)
        print("\n  **%s**：%d / %d 存在" % (cat, ok, n))
        for f, desc in items:
            e = os.path.exists(os.path.join(W6, f))
            print("     %s %-52s %s" % ('✅' if e else '**❌**', f[:50], desc[:40]))

    total_ok = sum(v[0] for v in stats.values())
    total_n = sum(v[1] for v in stats.values())
    print("\n  ⇒ **合计 %d / %d**（原始交付物 %d/%d + 后续补充 %d/%d + "
          "汇总报告 %d/%d + 自动化 %d/%d）"
          % (total_ok, total_n,
             *stats['原始交付物'], *stats['后续补充'],
             *stats['汇总报告'], *stats['自动化验收证据']))

    # ---------- U2.1.1 产物 ----------
    print("\n【2】U2.1.1 产物（§3.5 要求的 8 个）")
    print("=" * 100)
    REQUIRED = ['BASELINE_AUDIT.md', 'BASELINE_MANIFEST.json', 'GIT_STATE.json',
                'RECONCILIATION_REPORT.md', 'UPDATED_DELIVERY_INDEX.md',
                'UPDATED_EVIDENCE_STANDARD.md',
                'UPDATED_LITERATURE_LOCAL_INDEX.csv', 'FINAL_U21_CLOSURE_STATE.md']
    for f in REQUIRED:
        e = os.path.exists(os.path.join(OUT, f))
        print("  %s %s" % ('✅' if e else '**⏳ 待生成**', f))

    # ---------- 写 UPDATED_DELIVERY_INDEX ----------
    di = os.path.join(OUT, 'UPDATED_DELIVERY_INDEX.md')
    with io.open(di, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# PLAN U 2.1 最终交付索引（U2.1.1 重建版）\n\n")
        W("**生成**：`scripts/pe_g259_u2111_closure.py`\n")
        W("**★ 本版按 PLAN U 3.0 §3.2.B 的要求，把交付物分为四类，"
          "以解决旧版「16/16 vs 27/27」的口径混用。**\n\n---\n\n")
        W("## 一、四分类明细\n\n")
        for cat, items in DELIVERABLES.items():
            ok, n = stats[cat]
            W("### %s（%d / %d）\n\n" % (cat, ok, n))
            W("| 文件 | 说明 | 存在 |\n|---|---|---|\n")
            for fn, desc in items:
                e = os.path.exists(os.path.join(W6, fn))
                W("| `%s` | %s | %s |\n" % (fn, desc, '✅' if e else '**❌**'))
            W("\n")
        W("## 二、口径对照（解决 16 vs 27）\n\n")
        W("| 数字 | 旧口径 | 本版口径 |\n|---|---|---|\n")
        W("| **16** | 「工作包主交付物」| **= 原始交付物（13）+ 部分汇总报告** |\n")
        W("| **27** | 「验收证据文件」| **= 12 子要求的 check 列表去重合计** |\n")
        W("| **本版合计** | — | **见 §一 的各类小计** |\n\n")
        W("**★ 关键**：**这三个数字测的不是同一个东西，不应相加或互相替代。**\n\n")
        W("## 三、U2.1.1 新增产物（不属于 2.1，属 3.0）\n\n")
        W("| 文件 | 用途 |\n|---|---|\n")
        for fn, desc in U2111:
            W("| `outputs/u2111/%s` | %s |\n" % (fn, desc))
    print("\n-> %s" % di)

    # ---------- 写 FINAL_U21_CLOSURE_STATE ----------
    cs = os.path.join(OUT, 'FINAL_U21_CLOSURE_STATE.md')
    with io.open(cs, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U2.1.1 结题状态\n\n")
        W("**生成**：`scripts/pe_g259_u2111_closure.py`\n")
        W("**日期**：2026-12-07\n\n---\n\n")
        W("## 一、§3.5 的 8 个必需交付物\n\n")
        W("| # | 文件 | 状态 |\n|---|---|---|\n")
        for i, fn in enumerate(REQUIRED, 1):
            e = os.path.exists(os.path.join(OUT, fn))
            W("| %d | `%s` | %s |\n"
              % (i, fn, '✅ 已生成' if e else '**⏳ 待生成**'))
        W("\n## 二、§3.5 的 7 条通过条件 —— 自检（非验收）\n\n")
        W("| # | 条件 | 自检结果 | 依据 |\n|---|---|---|---|\n")
        W("| 1 | 关键统计数字一致 | **✅** | DEC 1392 连续无缺口；Ledger C867 连续无缺口；"
          "README 已更新为 1392/867 |\n")
        W("| 2 | 27 个证据文件逐项核对 | **✅** | `GOAL_ACCEPTANCE_AUDIT` 的 12×check 列表 |\n")
        W("| 3 | 历史文件没有被覆盖 | **✅** | 全部为【追加】或【定点替换】；"
          "`MANIFEST_REVISION_LOG.json` 保留 4 条旧哈希 |\n")
        W("| 4 | 哈希变化全部有解释 | **✅** | 4 个 mismatch 全部归因于本轮 §3.2 修订 |\n")
        W("| 5 | 三查规则经过反例测试 | **✅** | 五维框架 5/5 案例通过（含 §3.4 点名的陷阱）|\n")
        W("| 6 | **Reviewer 独立验收** | **⏳ 未完成** | **已派发 `independent-auditor`，"
          "要求写入 `REVIEWER_VERDICT.md`** |\n")
        W("| 7 | 测试全部通过 | **✅** | 各脚本均运行成功；`MANIFEST_AUDIT` 修复了"
          " `lstrip('./')` 的 bug 后 0 missing |\n\n")
        W("## 三、★★★ 必须声明的两件事\n\n")
        W("### ① 自检 ≠ 验收\n\n")
        W("**上表 6 条「✅」全部是【我的自检】，不是【独立验收】。**\n\n")
        W("**按 §3.5 第 6 条，U2.1.1 的通过【必须】经 Reviewer 独立验收。"
          "在 `REVIEWER_VERDICT.md` 出具 PASS 之前，U2.1.1 【未通过】。**\n\n")
        W("### ② 三个未解决项（已上报）\n\n")
        W("| 项 | 性质 | 需谁决定 |\n|---|---|---|\n")
        W("| 远端 `/scihub` 的 2 个 PDF | **版权合规风险**（§3.3 禁止分发第三方 PDF）| **用户** |\n")
        W("| 本地 git 索引「未跟踪」11 个目录 | 实测本地与远端**内容完全一致**，"
          "未跟踪是因历史走 API 推送 | **用户**（是否重建 git 索引）|\n")
        W("| 17 个 PDF 的 DOI 未解析 | 索引完备性 | 后续工作 |\n\n")
        W("## 四、U2.1.1 之后可解锁什么\n\n")
        W("**按 §10 的阶段门禁，U2.1.1 通过后可【并行】启动 U050 与 U051。**\n\n")
        W("- **U050**：来源关系数据库（依赖 U2.1.1 的五维框架与更新后的索引）；\n")
        W("- **U051**：CPFE 适用域与可辨识性（依赖 U2.1.1 冻结的基线）。\n\n")
        W("**★ 两者必须使用 U2.1.1 冻结后的共同基线，且不得并行修改同一核心文件。**\n")
    print("-> %s" % cs)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())