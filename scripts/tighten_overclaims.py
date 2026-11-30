# -*- coding: utf-8 -*-
"""按 reviewer 独立审计结论文档收紧三处过强表述。

CALIBER_CARD
1. 目的: reviewer 独立复算指出三处表述过强，本脚本按实测收紧:
         ①「来源身份主导方差」—— 全数据集 ICC 仅 0.4919（49.2%，<50%），不能说"主导"
         ②「条件不可跨源迁移」—— 只在 **5/31** 个存在外推的来源里成立（外推比例中位 **0%**），
            不能当普遍规律
         ③「有效独立单位 31 来源」—— 正确，但要同时给两个 ICC
2. 输入: outputs/c217/C217_MODEL_REPORT.md, C217_VERDICT.md, PROJECT_STATE.md,
         outputs/c218/DECISION_SUMMARY.md, outputs/NAMING_MAP.md
3. 输出: 原地替换（逐条精确匹配）
4. 单位: 不涉及。
5. 口径（三口径不可混用）:
   全部 STRICT 4,761 对 / 31 来源 → ICC **0.4919**
   Nd/Dy 全配体 65 对 / 23 来源   → ICC **0.7450**
   Nd/Dy+酰胺 55 对 / 18 来源     → ICC **0.7832**
6. 局限: 只改列出的 5 处；其他文件若有类似表述需另行处理。
7. 可复现: python scripts/tighten_overclaims.py
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REPL = [
    # (文件, 原文, 新文)
    ("outputs/c217/C217_MODEL_REPORT.md",
     "1. **有效样本不是 4,761 个独立样本，而是 31 个来源**（ICC 0.783 表明来源间差异主导总变异）",
     "1. **有效样本不是 4,761 个独立样本，而是 31 个来源**"
     "（全数据集 ICC = **0.4919**，即来源间方差占 49.2%、来源内 50.8%；"
     "Nd/Dy+酰胺子集 ICC = 0.7832，来源间占 78.3%。**两者不可混用**）"),

    ("outputs/c217/C217_VERDICT.md",
     "| **有效独立单位 = 31 来源** | 来源身份主导（ICC 0.783），来源内配体差异相对稳定 | L-B 层已证明暴露效应不可识别 |",
     "| **有效独立单位 = 31 来源** | 全数据集 ICC **0.4919**（来源间 49.2%）；"
     "Nd/Dy+酰胺子集 ICC **0.7832**（78.3%） | L-B 层在**该子集**上证明暴露效应不可识别 |"),

    ("outputs/c217/C217_VERDICT.md",
     "**C217 继承了 L-B 的限制**：在来源身份主导的数据上，任何条件响应模型的解释都受限于来源混淆。",
     "**C217 继承了 L-B 的限制**：在来源间方差占比可观的子集上"
     "（Nd/Dy+酰胺 78.3%；全数据集 49.2%），任何条件响应模型的解释都受限于来源混淆。"),

    ("outputs/c217/C217_VERDICT.md",
     "由于物种平衡参数缺失（B5/B6 NOT_FEASIBLE）和来源身份主导（ICC 0.783），"
     "C217 无法检验「醚氧存在影响稀土分离选择性」这一核心假说。",
     "由于物种平衡参数缺失（B5/B6 NOT_FEASIBLE）和来源间方差占相当比例"
     "（全数据集 ICC 0.4919；Nd/Dy+酰胺子集 0.7832），"
     "C217 无法检验「醚氧存在影响稀土分离选择性」这一核心假说。"),

    ("PROJECT_STATE.md",
     "⇒ **「条件不可迁移」是结构性外推，不是建模伪影。**",
     "⇒ **「条件不可迁移」是结构性外推，不是建模伪影。**\n\n"
     "> ⚠ **范围限制（reviewer 独立审计后收紧）**：该结论只在 **5/31** 个存在条件外推的来源里成立。"
     "外推比例的平均值为 10.5%、**中位数为 0%**。\n"
     "> 准确表述应为：「**在条件外推出训练范围的少数来源中**，条件信息会恶化预测」，"
     "**不能**写成「条件信息普遍不可跨源迁移」。"),

    ("outputs/c218/DECISION_SUMMARY.md",
     "| **条件不可跨源迁移** | B1 条件模型在来源留出上 MAE **0.847**，比常数基线 0.634 **还差 34%** | 从文献汇总条件规律，结构性失败 |",
     "| **条件外推会恶化预测** | B1 条件模型在来源留出上 MAE **0.847**，比常数基线 0.634 **差 34%**；"
     "恶化集中在 **5/31** 个条件外推出训练范围的来源（外推比例中位 **0%**） | "
     "**在条件值超出文献范围时**，线性外推失败；不能推广为「条件无用」 |"),
]


def main():
    n_ok = 0
    for rel, old, new in REPL:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            print(f"  [SKIP] {rel} 不存在")
            continue
        s = io.open(p, encoding="utf-8").read()
        if old not in s:
            if new in s:
                print(f"  [DONE] {rel} 已是新表述")
                n_ok += 1
            else:
                print(f"  [MISS] {rel} 未找到原句: {old[:50]}…")
            continue
        io.open(p, "w", encoding="utf-8").write(s.replace(old, new, 1))
        print(f"  [OK  ] {rel}")
        n_ok += 1
    print(f"\n收紧 {n_ok}/{len(REPL)} 处")


if __name__ == "__main__":
    main()
