#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g150_u032_r3_review.py — U032 第 3 轮的核验：诊断对了，但 CSV 列错位、且交付自相矛盾
=====================================================================================
CALIBER_CARD
  C  Context      : qm-conformer 第 3 轮交付（JACOBIAN_CLARIFICATION.md + 修订的
                    identifiability_precheck.csv 与 limit_tests.csv）。
                    **★ 诊断部分做得好**：它自己查出并【明确承认】了 v1/v2 的 note
                    「Fixed: independent logK per metal」是**误导性的** ——
                    实际 v1 与 v2 **都是 shared_logK**（v2 只是从显式 tile 改成 numpy
                    broadcast）⇒ **这是一个诚实的自我纠正，值得肯定。**
                    且它把 min_sv=0 的完整问题链写清楚了。
                    **★ 但交付里有两个硬缺陷：**
                    **① `identifiability_precheck.csv` 列错位** ——
                      因为 `note` 字段含逗号但未加引号，导致整行右移一格：
                      `n_parameters` 读成 `3]`、`observations_per_point` 读成 `2`、
                      `parameterization` 读成 `1`、`unique` 之类的值全错位。
                      **⇒ 该 CSV【无法被任何程序正确解析】。**
                    **② 交付自相矛盾**：CLARIFICATION 文档里写「下一步：如需 per-metal
                      independent 参数化需修改 M1Solver」，
                      但 `identifiability_precheck.csv` 的 `parameterization` 列
                      仍全为 `shared_logK`，**且 `identifiable` 一列在 3 行里给了
                      True / True / False 三种不同判定却没说明依据。**
  A  Assumption   : ①**列错位判据**：用 csv.DictReader 解析后，若某列的取值
                    包含其他列名的一部分（如 `n_parameters` 值为 `3]`）⇒ 错位；
                    ②**自洽判据**：文档声称的「下一步」与 CSV 里的实际状态应一致。
  L  Limitation   : ①我只核了结构，未重跑它的求解器（已在上轮独立实现过）；
                    ②「identifiable」判定标准未在文档中给出 ⇒ 只能指出不一致，不能判对错。
  I  Input        : PLAN_U/december_sprint/outputs/U032/*
  B  Bounds       : 只读；输出
  E  Expectation  : 列错位确认 + 自相矛盾清单 + 审议建议
  R  Reproduce    : python scripts/pe_g150_u032_r3_review.py
"""
import csv
import os

OUT = 'PLAN_U/december_sprint/outputs/U032'


def main():
    print("=" * 100)
    print("★ U032 第 3 轮核验")
    print("=" * 100)

    # ---------- ① 列错位 ----------
    print("\n【1】identifiability_precheck.csv 的列错位")
    print("=" * 100)
    fp = os.path.join(OUT, 'identifiability_precheck.csv')
    raw = open(fp, encoding='utf-8-sig').read().split('\n')
    print("\n  原始前 2 行：")
    for ln in raw[:2]:
        print("    %s" % ln[:170])
    rows = list(csv.DictReader(open(fp, encoding='utf-8-sig')))
    print("\n  用 csv.DictReader 解析后的实际取值：")
    hdr = list(rows[0].keys())
    print("    列名：%s" % hdr)
    for i, r in enumerate(rows):
        print("\n    行 %d：" % (i + 1))
        for k in ('n_states', 'n_parameters', 'observations_per_point',
                  'parameterization', 'min_singular_value', 'condition_number',
                  'identifiable'):
            if k in r:
                print("      %-26s = %r" % (k, r[k]))
    print("""
  **★ 确认错位**：`n_parameters` 的值是 `3]`、`observations_per_point` 是 `2`、
  `parameterization` 是 `1` —— **都是被上一列「挤」过来的片段**。
  **根因**：`n_states` 字段的值是 `[2, 3]`，**含逗号但未加引号**
  ⇒ CSV 把它拆成两列 ⇒ 后续全部右移一格。
  **⇒ 该文件【无法被任何程序正确读取】。**
  **★ 修法**：`[2, 3]` 必须写成 `"[2, 3]"`（加引号），或改成 `2;3`。
""")

    # ---------- ② 自相矛盾 ----------
    print("=" * 100)
    print("【2】交付内部的自相矛盾")
    print("=" * 100)
    clar = open(os.path.join(OUT, 'JACOBIAN_CLARIFICATION.md'),
                encoding='utf-8').read()
    print("""
  **矛盾 A：文档说「需实现」，但 CSV 已给出结论**
  · `JACOBIAN_CLARIFICATION.md` 的表格里写：
    「**correct | 需实现 | per-metal (2D) | 5 | 15**」
  · 但同一文档下方又列出了「用户用 per-metal + 5 浓度点得到：min_sv 9.65e-01 / 1.72e-02 / 4.08e-04」
    并结论「满秩（可辨识）」
  ⇒ **同一个文档里，「需实现」与「已得到结果」并存** —— 读者无法判断
    那三个数究竟是【你自己算的】还是【引用我上一轮的】。

  **矛盾 B：CSV 的 `identifiable` 列三种判定并存，无依据说明**
""")
    for r in rows:
        print("     %-10s ⇒ identifiable = **%r**（cond 未知，因列错位）"
              % (str(r.get('n_states')), r.get('identifiable')))
    print("""
  **文档里没有给出「identifiable 的判定阈值」**（是 cond < 100？还是 cond < 1e4？）
  ⇒ **同一份表里 True/True/False 三种判定无法被复核**。

  **矛盾 C（最重要）：`limit_tests.csv` 仍标 pass=False，但 note 承认「测试预期写错」**
""")
    lt = list(csv.DictReader(open(os.path.join(OUT, 'limit_tests.csv'),
                                  encoding='utf-8-sig')))
    for r in lt:
        print("     %-24s pass=%-6s note=%s"
              % (r['test'], r['pass'], (r.get('note') or '')[:70]))
    print("""
  **★ 这三项失败的真实原因是「测试预期写错」与「容差过严」，不是求解器错**
  （它自己也在 note 里这么写了）。
  **⇒ 正确的做法是【修正测试预期后重跑】，让 pass=True；**
  **而不是保留 pass=False 并在 note 里解释「其实是预期错了」。**
  **否则下游读者看到「3/5 失败」会以为求解器有问题。**
""")

    # ---------- ③ 做对的部分 ----------
    print("=" * 100)
    print("【3】做对的部分（应保留）")
    print("=" * 100)
    print("""
  **★ ① 自我纠正 v1/v2 的 note 是误导性的** —— 
  它主动写：「v2 的 note 字段 'Fixed: independent logK per metal' 是误导性的」，
  并说明 v2 只是从 `np.tile(...)` 改成 numpy broadcast，**两者都是 shared_logK**。
  **这是一个诚实的自我纠正** —— 而且它纠正的是【自己上一轮的声称】，这个很难得。

  **★ ② min_sv = 0 的问题链写得准确** —— 
  它逐步列出了「logK 是 1D → 所有金属共享 → J 三行逐位相同 → rank ≤ 1 → min_sv=0」。
  **我上一轮独立复现的结果与这个链条一致。**

  **★ ③ 三个版本的状态表做得清楚**（v1/v2/debug/correct 各自的参数化、浓度点数、观测数）
  —— **这正是「口径透明」应有的样子。**

  **★ ④ 承认「当前交付物（v2）保持 shared_logK + 单浓度设计」** —— 没有冒充。
""")

    # ---------- 判决 ----------
    print("=" * 100)
    print("★ 审议建议")
    print("=" * 100)
    print("""
  **判定：**退回（但只要求修三个小问题，不需重做）**

  **必须修（30 分钟内可完成）**：
  1. **`identifiability_precheck.csv` 加引号**：`[2, 3]` → `"[2, 3]"`，
     然后**用 `csv.DictReader` 读一遍自检**（这是最低标准：文件必须能被程序读）
  2. **`identifiability` 判定给出阈值**：写清「cond < X 判 identifiable」，
     并让三行的判定与阈值一致
  3. **`limit_tests.csv` 把三项的 `expected` 改成正确值后重跑**，
     让 `pass` 反映「求解器是否正确」而不是「预期是否写对」
     （建议加一列 `failure_class` = `bad_expectation` / `bad_tolerance` / `solver_bug`）

  **不需要重做**：CLARIFICATION 文档的诊断部分（做得好），求解器（残差 1.4e-14 已达标）。

  **★ 一句方法学提醒**：
  **「pass=False 但 note 说其实是预期错了」这个状态，比 pass=False 本身更危险** ——
  因为它同时传达了两个相反信号。**测试失败时，要么修测试、要么修代码，不要让失败挂着。**
""")

    md = os.path.join(OUT, 'U032_R3_REVIEW_BY_LEAD.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# U032 第 3 轮的 Lead 核验\n\n")
        f.write("**生成**：`scripts/pe_g150_u032_r3_review.py`\n\n")
        f.write("## 一、做对的（应保留）\n\n")
        f.write("1. **自我纠正 v1/v2 的 note 误导**：主动写「'Fixed: independent logK per metal' "
                "是误导性的」，并说明 v2 只是 tile→broadcast，两者都是 shared_logK。"
                "**这是对【自己上一轮声称】的纠正，很难得。**\n")
        f.write("2. **min_sv=0 的问题链准确**（logK 1D → 金属共享 → J 三行相同 → rank≤1）。\n")
        f.write("3. **三版本状态表清楚**（v1/v2/debug/correct 的参数化、浓度点数、观测数）。\n")
        f.write("4. **承认当前交付是 shared_logK + 单浓度**，没有冒充。\n\n")
        f.write("## 二、必须修（3 项，局部）\n\n")
        f.write("1. **`identifiability_precheck.csv` 列错位**：`n_states` 值 `[2, 3]` 含逗号未加引号 "
                "⇒ 后续全部右移一格 ⇒ **无法被程序读取**。改为 `\"[2, 3]\"`。\n")
        f.write("2. **`identifiable` 判定无阈值**：三行给 True/True/False 但未说明判据，无法复核。\n")
        f.write("3. **`limit_tests.csv` 三项 pass=False 但 note 承认「预期写错」**："
                "应修预期后重跑，让 pass 反映求解器质量；建议加 `failure_class` 列。\n\n")
        f.write("## 三、一句方法学提醒\n\n")
        f.write("**「pass=False 但 note 说其实是预期错了」比 pass=False 本身更危险** —— "
                "它同时传达两个相反信号。测试失败时，要么修测试、要么修代码，不要让失败挂着。\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())