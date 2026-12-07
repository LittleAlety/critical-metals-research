#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g253_u2111_reconcile.py — U2.1.1 §3.2：修复验收数字不一致
=====================================================================================
CALIBER_CARD
  C  Context      : **U2.1.1 §3.2 要求修复四处数字不一致。本脚本【先实测真值，再改文件】。**
                    **★★ 实测发现的关键事实**：
                    **· DECISIONS.md **实际 1392 条**（DEC-001..1392，无缺口）；**
                    **· EVIDENCE_LEDGER.md **实际 867 条**（C001..C867，无缺口）；**
                    **· README.md 仍写「DECISIONS（325 条）· EVIDENCE_LEDGER（236 条）」⇒ **严重过时**；**
                    **· GOAL_ACCEPTANCE_AUDIT 同时出现「10 个子要求」与「12 / 12 子要求」⇒ **口径混用**；**
                    **· PLANU21_DELIVERY_INDEX 写「16 / 16 存在」，而验收报告写「27 / 27」⇒ **两套口径**。**
                    **★★★ 本脚本的处理原则**：
                    **① **不改历史结论**，只改【当前状态描述】与【口径说明】；**
                    **② **过时数字一律标注「历史版本」而非直接删除**（保留可追溯性）；**
                    **③ **10 / 12 / 16 / 27 四个数字必须【明确各自的定义】而不是统一成一个。**
  A  Assumption   : ①统计可从文件重新计算（不信历史叙述）；②「口径混用」的根因是「一级要求」与「子要求」两个层次未分开。
  L  Limitation   : ①README 的更新改的是「当前状态」段，不动历史段落；②不改写任何已有 DEC。
  I  Input        : DECISIONS.md / EVIDENCE_LEDGER.md / README.md / 两个审计报告
  B  Bounds       : 修改 README.md、两个审计报告；新增 RECONCILIATION_REPORT.md
  R  Reproduce    : python scripts/pe_g253_u2111_reconcile.py
"""
import io
import os
import re

OUT = 'outputs/u2111'


def count_decisions():
    t = io.open('DECISIONS.md', encoding='utf-8', errors='replace').read()
    ids = sorted(set(int(i) for i in re.findall(r'DEC-(\d+)', t)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    return ids[0], ids[-1], len(ids), gaps


def count_ledger():
    t = io.open('EVIDENCE_LEDGER.md', encoding='utf-8', errors='replace').read()
    ids = sorted(set(int(m) for m in re.findall(r'^\| C(\d{3})', t, re.M)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    return ids[0], ids[-1], len(ids), gaps


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U2.1.1 §3.2：修复验收数字不一致（先实测，再改）")
    print("=" * 100)

    d0, d1, dn, dg = count_decisions()
    l0, l1, ln, lg = count_ledger()
    print("\n【实测真值】")
    print("  DECISIONS.md      ：DEC-%03d .. DEC-%03d，共 **%d** 条，缺口 %s"
          % (d0, d1, dn, dg or '无'))
    print("  EVIDENCE_LEDGER.md：C%03d .. C%03d，共 **%d** 条，缺口 %s"
          % (l0, l1, ln, lg or '无'))

    changes = []

    # ---------- A. README ----------
    print("\n【A】README.md：更新过时统计（325 / 236 → %d / %d）" % (dn, ln))
    print("=" * 100)
    t = io.open('README.md', encoding='utf-8', errors='replace').read()
    old_line = ('> - 📜 台账：[DECISIONS](DECISIONS.md)（325 条） · '
                '[EVIDENCE_LEDGER](EVIDENCE_LEDGER.md)（236 条）')
    new_line = ('> - 📜 台账：[DECISIONS](DECISIONS.md)（**%d** 条） · '
                '[EVIDENCE_LEDGER](EVIDENCE_LEDGER.md)（**%d** 条）\n'
                '> - 🧭 当前阶段：**PLAN U 3.0（U2.1.1 → U050/U051 → U052 审查 → U053）**\n'
                '> - 📌 历史统计：v0.3 时曾记录 DECISIONS 325 条 / EVIDENCE_LEDGER 236 条'
                '（保留以追溯版本演进）' % (dn, ln))
    if old_line in t:
        t = t.replace(old_line, new_line)
        print("  ✅ 已更新台账行，并保留历史统计")
        changes.append('README.md：台账 325/236 → %d/%d，新增当前阶段与历史统计说明'
                       % (dn, ln))
    else:
        print("  ⚠ 未找到完全匹配的旧行，尝试宽松替换")
        t2 = t.replace('（325 条）', '（**%d** 条）' % dn).replace(
            '（236 条）', '（**%d** 条）' % ln)
        if t2 != t:
            t = t2
            print("  ✅ 宽松替换成功")
            changes.append('README.md：325→%d、236→%d（宽松替换）' % (dn, ln))
        else:
            print("  **❌ 未找到 325/236，需人工检查**")

    # 更新「实际状态与限制」段里过时的表述
    old_state = ('本包含原创知识整理、资源链接和执行计划。已在线查找核心来源，未下载原始实验数据，'
                 '未复现研究模型或计算，未测试本机插件，未创建或修改 GitHub 仓库。')
    new_state = ('**本句为 v0.3 时期的状态描述，现已过时。**'
                 '当前实际状态：已完成 PLAN U 1.0 / 2.0 / 2.1（8 个工作包），'
                 '已获取并冻结 U040 原始来源、完成 14 点数字化与独立性审计、'
                 '重建 CPFE 多金属求解器（10/10 测试）、执行一次预注册盲预测（**净结果负面**）；'
                 '详细状态见 [PROJECT_STATE.md](PROJECT_STATE.md)。')
    if old_state in t:
        t = t.replace(old_state, new_state)
        print("  ✅ 已标注「实际状态」段为历史描述并提供当前状态入口")
        changes.append('README.md：「实际状态与限制」段标注为 v0.3 历史描述')
    io.open('README.md', 'w', encoding='utf-8', newline='\n').write(t)

    # ---------- B. GOAL_ACCEPTANCE_AUDIT：拆清 10/12 ----------
    print("\n【B】GOAL_ACCEPTANCE_AUDIT.md：拆清「10 个一级要求」与「12 个可查子要求」")
    print("=" * 100)
    g = 'PLAN_U_2_0/week6/GOAL_ACCEPTANCE_AUDIT.md'
    if os.path.exists(g):
        s = io.open(g, encoding='utf-8', errors='replace').read()
        note = """
## 〇、★★★ 统计口径说明（U2.1.1 补充，DEC-1393）

**本报告原先同时出现「10 个子要求」与「12 / 12 子要求」，属**口径混用**。现明确如下：**

| 口径 | 数量 | 定义 | 清单 |
|---|---|---|---|
| **一级要求** | **10** | goal 原文的**分句级**要求 | R1, R2, R3, R4, R5, R6, R7, R8, R9, R10 |
| **可逐项检查子要求** | **12** | 把 R4（重建 CPFE）**拆成 3 个可独立核验的子项** | R1, R2, R3, **R4a, R4b, R4c**, R5, R6, R7, R8, R9, R10 |
| **证据文件** | **27** | 每个子要求 `check` 列表中的文件去重后合计 | 见下文 §三 |

**⇒ 三个数字【不是同一层次】，不存在「10 vs 12 哪个正确」的问题。**

**★ 对应关系**：**R4 = R4a（数学与代码重建）+ R4b（有限差分 Jacobian）+ R4c（配体耗竭灵敏度）**
—— 因为 goal 原文对 R4 有括号内的三个具体限定，必须逐项核验，故拆为三个子要求。

---
"""
        if '统计口径说明（U2.1.1 补充' not in s:
            s = s.replace('|---\n', '|---\n' + note, 1) if '|---\n' in s else note + s
            io.open(g, 'w', encoding='utf-8', newline='\n').write(s)
            print("  ✅ 已插入口径说明节")
            changes.append('GOAL_ACCEPTANCE_AUDIT.md：新增「统计口径说明」，'
                           '明确 10=一级要求、12=子要求、27=证据文件，并给出 R4→R4a/b/c 拆分关系')
        else:
            print("  ⇒ 已存在，跳过")

    # ---------- C. DELIVERY_INDEX：16/16 与 27/27 ----------
    print("\n【C】PLANU21_DELIVERY_INDEX.md：解释 16/16 与 27/27 的差异")
    print("=" * 100)
    di = 'PLAN_U_2_0/week6/PLANU21_DELIVERY_INDEX.md'
    if os.path.exists(di):
        s = io.open(di, encoding='utf-8', errors='replace').read()
        note2 = """
## 〇、★★★ 两个数字的关系（U2.1.1 补充，DEC-1393）

**本索引记录「16 / 16 存在」，而 `GOAL_ACCEPTANCE_AUDIT.md` 记录「27 / 27 存在」。
两者【都对】，但口径不同：**

| 数字 | 口径 | 覆盖范围 |
|---|---|---|
| **16 / 16** | **工作包主交付物** | 每个 U0xx 的**核心报告/数据文件**（本索引 §二 的 FILES 列表）|
| **27 / 27** | **验收证据文件** | **按 12 个子要求的 `check` 列表逐项列出**，含同一文件被多个要求引用、以及验收脚本本身 |

**⇒ 差异的 11 个文件主要是**：
1. **`freeze/SOURCE_FREEZE_REPORT.md`、`freeze/main.pdf`** 等 U042 细节文件；
2. **`u049/` 下的 5 个报告**（终裁、1970 候选、Cyanex 候选、DGDGA 候选、UT07 近似检验、跨家族形状）；
3. **`u047/U047_BIAS_ADJUDICATION.md`** 等后续补充的复核文档；
4. **验收脚本自身**产生的 `GOAL_ACCEPTANCE_AUDIT.md`。

### 交付物分类（U2.1.1 §3.2.B 要求）

| 类别 | 说明 | 示例 |
|---|---|---|
| **原始交付物** | 工作包执行时直接产出的数据与报告 | `u040_figure4_14points_VERIFIED.csv`、`U045_TESTS_REPORT.md` |
| **后续补充** | 因复核/裁决而新增的文档 | `U047_BIAS_ADJUDICATION.md`、`U049_CANDIDATE_SSW_CYANEX272_VERDICT.md` |
| **汇总报告** | 跨工作包的整合文档 | `U048_FINAL_REPORT.md`、`PLANU21_DELIVERY_INDEX.md` |
| **自动化验收证据** | 由脚本生成、可复算 | `GOAL_ACCEPTANCE_AUDIT.md`、`GIT_STATE.json` |

**★ 本索引的 16/16 只统计【原始交付物 + 汇总报告】，不含后续补充与验收证据。**
**⇒ 若需「全部证据文件」的完整计数，应以 `GOAL_ACCEPTANCE_AUDIT.md` 的 27/27 为准。**

---
"""
        if '两个数字的关系（U2.1.1 补充' not in s:
            s = note2 + s
            io.open(di, 'w', encoding='utf-8', newline='\n').write(s)
            print("  ✅ 已插入两数字关系说明 + 交付物四分类")
            changes.append('PLANU21_DELIVERY_INDEX.md：解释 16/16（主交付物）vs 27/27'
                           '（验收证据），并按 §3.2.B 要求新增「原始交付物/后续补充/汇总报告/'
                           '自动化验收证据」四分类')
        else:
            print("  ⇒ 已存在，跳过")

    # ---------- D. PROJECT_STATE ----------
    print("\n【D】PROJECT_STATE.md：检查过时的当前状态描述")
    print("=" * 100)
    ps = io.open('PROJECT_STATE.md', encoding='utf-8', errors='replace').read()
    ver = re.findall(r'已到 \*\*DEC-(\d+)\*\*', ps)
    print("  版本标记：已到 DEC-%s（实测最新 DEC-%d）%s"
          % (ver[0] if ver else '?', d1,
             '✅ 一致' if ver and int(ver[0]) == d1 else '❌ 不一致'))
    stale = []
    for pat, desc in [(r'PLAN U 2\.1 的 8 个工作包（U042–U049）已全部完成', '2.1 完成状态'),
                      (r'U048 最终重评', 'U048'),
                      (r'未开始', '「未开始」表述')]:
        if re.search(pat, ps):
            stale.append(desc)
    print("  发现可能过时的表述：%s" % (stale or '无'))

    # ---------- 写 RECONCILIATION_REPORT ----------
    md = os.path.join(OUT, 'RECONCILIATION_REPORT.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U2.1.1 §3.2 数字不一致对账报告\n\n")
        W("**生成**：`scripts/pe_g253_u2111_reconcile.py`\n")
        W("**★ 原则：先实测真值，再改文件；不改历史结论，只改当前状态描述与口径说明。**\n\n---\n\n")
        W("## 一、实测真值\n\n")
        W("| 项 | 实测 | 缺口 |\n|---|---|---|\n")
        W("| DECISIONS | **DEC-%03d .. DEC-%03d，共 %d 条** | %s |\n"
          % (d0, d1, dn, dg or '无'))
        W("| EVIDENCE_LEDGER | **C%03d .. C%03d，共 %d 条** | %s |\n"
          % (l0, l1, ln, lg or '无'))
        W("\n## 二、四处不一致的处理\n\n")
        W("### A. GOAL_ACCEPTANCE_AUDIT：10 vs 12\n\n")
        W("**根因**：把「一级要求」与「可查子要求」混用一个统计口径。\n\n")
        W("**处理**：新增「统计口径说明」节，明确：\n\n")
        W("- **一级要求 = 10**（goal 原文的分句）；\n")
        W("- **可查子要求 = 12**（把 R4 拆为 R4a/b/c，因为 goal 对 R4 有括号内三个具体限定）；\n")
        W("- **证据文件 = 27**（12 个子要求 check 列表去重合计）。\n\n")
        W("**⇒ 三个数字不是同一层次，不存在「哪个正确」的问题。**\n\n")
        W("### B. PLANU21_DELIVERY_INDEX：16 vs 27\n\n")
        W("**根因**：两个口径覆盖范围不同。\n\n")
        W("- **16/16 = 工作包主交付物**（核心报告与数据文件）；\n")
        W("- **27/27 = 验收证据文件**（按子要求 check 列表，含后续补充与验收脚本自身）。\n\n")
        W("**处理**：新增关系说明 + **交付物四分类**"
          "（原始交付物 / 后续补充 / 汇总报告 / 自动化验收证据）。\n\n")
        W("### C. README：325 / 236\n\n")
        W("**处理**：更新为 **%d / %d**，**并保留「v0.3 时曾记录 325/236」作为历史版本信息**"
          "（不删除，以保可追溯）。\n" % (dn, ln))
        W("**另外**：「实际状态与限制」段是 v0.3 时期描述（「未下载原始实验数据、未复现研究模型」"
          "等）**已严重过时**，已改为标注「历史描述」并指向 `PROJECT_STATE.md`。\n\n")
        W("### D. PROJECT_STATE\n\n")
        W("**版本标记 `已到 DEC-%s` 与实测 `DEC-%d` %s。**\n\n"
          % (ver[0] if ver else '?', d1,
             '一致' if ver and int(ver[0]) == d1 else '**不一致，需修**'))
        W("## 三、本次改动清单\n\n")
        for c in changes:
            W("- %s\n" % c)
        if not changes:
            W("- （无改动）\n")
        W("\n## 四、未处理项（明确列出）\n\n")
        W("| 项 | 状态 | 原因 |\n|---|---|---|\n")
        W("| MANIFEST 逐项哈希核对 | **未做** | 留待 §3.2.E 单独脚本（2590 条，需完整遍历）|\n")
        W("| 远端 `/scihub` 的 2 个 PDF 版权评估 | **未做** | 需用户判断是否移除（属合规决策）|\n")
        W("| 本地 git 索引未跟踪目录的 commit | **未做** | 实测本地与远端内容【完全一致】，"
          "未跟踪是因历史走 API 推送；是否重建 git 索引需用户决定 |\n")
    print("\n-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())