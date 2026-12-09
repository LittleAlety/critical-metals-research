# -*- coding: utf-8 -*-
"""
u32_fix_report_d01_retraction.py — 修正主报告中已撤回的 D01 结论
=====================================================================================
CALIBER_CARD
  C  Context      : **严重一致性缺陷**：Lead 已撤回「D01 拒绝 rank-1」的结论
                    （见 `outputs/u32/MAJOR_FINDING_D01_RANK_TEST.md` 顶部的撤回声明
                    与 `FINAL_VERDICT.json` 的 `self_retraction`），
                    **但主报告 `PLAN_U32_FINAL_REPORT.md` 仍在声称该结论**，
                    且 G64-R 仍写 `PARTIAL_EVIDENCE_EXPLORATORY`（实为 `BLOCKED_BY_DESIGN`）。
                    ★ 这违反了「不得让已撤回的结论继续作为交付物依据」的纪律。
                    本脚本做**就地修正**，并保留修订痕迹。
  A  Assumption   : 主报告结构已知（Q1 补充段 + 门禁表）。
  L. Limitation   : 只改这两处；其他段落若提及 D01 需人工再查。
  I  Input        : outputs/u32/PLAN_U32_FINAL_REPORT.md
  B  Bounds       : 就地改写该文件
  E  Expectation  : 主报告不再声称 D01 拒绝 rank-1；G64-R 与 GATE_STATUS 一致。
  R  Reproduce    : python scripts/u32/u32_fix_report_d01_retraction.py
"""
import io
import os

P = os.path.join('outputs', 'u32', 'PLAN_U32_FINAL_REPORT.md')


def main():
    s = io.open(P, encoding='utf-8').read()
    n_changes = 0

    # ---------- 修正 1：Q1 补充段的小标题 ----------
    old1 = '### Q1 的重要补充：**找到了另一个数据集，它拒绝 rank-1**'
    new1 = ('### Q1 的重要补充：**曾尝试用另一个数据集检验 rank-1 —— 该结论已撤回**')
    if old1 in s:
        s = s.replace(old1, new1, 1)
        n_changes += 1

    # ---------- 修正 2：在第 88 行段落后插入撤回块 ----------
    anchor = '**★ 这是本轮最重要的科学发现。**'
    retract = '''**★ 但该结论已撤回。以下是撤回记录与保留的教训。**

> ### 🔴 撤回声明（2026-12-08）
>
> **我先前声称「D01/EHEHPA 提供二维支持，拒绝 rank-1」，这个结论是【错的】。**
>
> **错误原因**：我没有检查两件事——
> 1. **各浓度的 pH 区间是否重叠**；
> 2. **各浓度是否来自同一实验批次**。
>
> **复查结果**：
> | 浓度 | pH 区间 | 来源图 |
> |---|---|---|
> | 0.0236 M | `[+0.45, +0.91]` | `Fig3_Kubota` |
> | 0.5 M | `[−0.48, 0.00]` | `Fig2_0.5M` |
> | 1.0 M | `[−0.60, 0.00]` | `Fig2_1M` |
>
> **⇒ 三个浓度的 pH 区间完全不重叠，且来自不同的图**
> **⇒ 不能当「同一实验的浓度梯度」**
> **⇒ `∂lnD/∂lnL_T` 的估计混杂了 pH 效应，「二维支持」是拼接假象**
>
> **严格重做**（要求 pH 区间重叠 AND ≥2 个共同金属，每金属每浓度 ≥3 点）：
> 4 个候选组**全部不合格**（共同金属数为 0 或 1）
> ⇒ **没有任何组可做二阶子式检验。**
>
> **⇒ 撤回：`G64-R` 回退为 `BLOCKED_BY_DESIGN`。**
>
> **★ 为什么会犯这个错**：条件数 6.16 看起来很好，**恰恰因为拼接把本来分离的
> 区间强行连在一起**，反倒让设计矩阵显得良态。我从表层指标下了判断，
> 没有先核查「被比较的各水平在其他变量上是否真的可比」。
>
> **★ 保留下来的有效结果**：σ(lnD) = 0.0879（从 191 组拟合残差估计，
> 见 `outputs/u061/D01_ERROR_ESTIMATE.csv`）——**说明若真有合法二维数据，
> 检验功效是够的**。缺的是数据设计，不是精度。
>
> **证据文件**：`outputs/u061/D01_ERROR_AND_CORRECTION.md`、
> `outputs/u060/D01_STRICT_SUPPORT.csv`、`outputs/u060/D01_RANK_TEST_STRICT.csv`

---

**以下是【已撤回】的原分析，保留仅供追溯错误链条，不得作为结论依据。**
'''
    if anchor in s and '撤回声明（2026-12-08）' not in s:
        s = s.replace(anchor, anchor + '\n\n' + retract, 1)
        n_changes += 1

    # ---------- 修正 3：门禁表 G64-R ----------
    old3 = '| **G64-R** | **`PARTIAL_EVIDENCE_EXPLORATORY`** | **找到 D01 二维数据，拒绝 rank-1，但限制重大** |'
    new3 = ('| **G64-R** | **`BLOCKED_BY_DESIGN`** | '
            '**酸度扫描只有一个方向；D01 的多浓度组 pH 区间不重叠** |')
    if old3 in s:
        s = s.replace(old3, new3, 1)
        n_changes += 1

    if n_changes:
        io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
        print("PLAN_U32_FINAL_REPORT.md 修正 %d 处" % n_changes)
    else:
        print("无需修改（可能已修正过）")

    # 验证
    s2 = io.open(P, encoding='utf-8').read()
    print("\n验证：")
    print("  含撤回声明: %s" % ('撤回声明（2026-12-08）' in s2))
    print("  G64-R 为 BLOCKED_BY_DESIGN: %s"
          % ('| **G64-R** | **`BLOCKED_BY_DESIGN`** |' in s2))
    print("  仍有 PARTIAL_EVIDENCE_EXPLORATORY: %s"
          % ('PARTIAL_EVIDENCE_EXPLORATORY' in s2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
