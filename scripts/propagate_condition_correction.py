# -*- coding: utf-8 -*-
"""把「D16 几乎没有组内变化条件」这一更正传播进核心文档。

CALIBER_CARD
1. 目的: R44–R46 发现——(a) `Ln c.c./mM` 等 5 个「条件」在 84–98% 的来源内是常量;
         (b) 逐特征叠加显示 `lnc` 单独贡献 +31.6pp 的 MAE 恶化;
         (c) 只用唯一真正变化的酸浓度, 条件模型仅比基线差 6.9%。
         现有文档仍写「条件不可跨源迁移」, 暗示是模型/方法问题。本脚本把这处更正写进核心文档。
2. 输入: outputs/c218/DECISION_SUMMARY.md, PROJECT_STATE.md,
         outputs/TASK_REPORT_CARDS.md
3. 输出: 同上文件（原地替换）+ 每处加口径限定
4. 单位: 不涉及。
5. 口径: 三个数字不可混用 ——
         +34%（原 B1, 含 solvent 特征, logα 口径）
         +49.2%（Lead 复现, 少 solvent 特征, 同口径）
         +6.9%（B1_acid_only, 同口径）
6. 局限: 只改这 3 个文件; 其他文件（reviews/、DECISIONS 历史条目）不追溯。
7. 可复现: python scripts/propagate_condition_correction.py
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NOTE = ("**⚠ 更正（2026-12-01）**：D16 的温度/溶剂配比/金属负载在 **98%** 的来源内是常量、"
        "配体浓度 **84%** 是常量 ⇒ **唯一真正组内变化的实验条件是酸浓度（39% 来源有变化）**。"
        "只用酸浓度时，条件模型仅比常数基线差 **6.9%**（不是 34%）。"
        "**⇒ 本结论的准确表述应是「D16 里几乎没有可迁移的条件信息」，而不是「条件信息有害」。**"
        "详见 `outputs/c217/COLUMN_CONDITION_VS_SOURCE.md` 与 `B1_DECOMPOSITION.md`。")

FIXES = [
    ("outputs/c218/DECISION_SUMMARY.md",
     "| **条件外推会恶化预测** | B1 条件模型在来源留出上 MAE **0.847**，比常数基线 0.634 **差 34%**；恶化集中在 **5/31** 个条件外推出训练范围的来源（外推比例中位 **0%**） | **在条件值超出文献范围时**，线性外推失败；不能推广为「条件无用」 |",
     "| **D16 里几乎没有可迁移的条件** | 温度/溶剂配比/金属负载在 **98%** 来源内是常量、配体浓度 84%；**唯一真正变化的酸浓度** 单独用时仅比基线差 **6.9%**。原 B1 的 **+34%** 主要来自把 `lnc` 等**来源标签**当条件特征（`lnc` 单独贡献 +31.6pp） | **「这批数据不是为条件分析设计的」** —— 不能推广为「条件无用」 |\n"
     "| | | " + NOTE + " |"),

    ("PROJECT_STATE.md",
     "⇒ **「条件不可迁移」是结构性外推，不是建模伪影。**",
     "⇒ **「条件不可迁移」是结构性外推，不是建模伪影。**\n\n"
     "> " + NOTE),

    ("outputs/TASK_REPORT_CARDS.md",
     "| **局限** | 外推诊断仅 **5/31 来源**存在外推（外推比例中位 **0%**）⇒ 「条件不可迁移」只是**线性外推失败**，非「条件无用」 |",
     "| **局限** | ①外推诊断仅 **5/31 来源**存在外推（中位 **0%**）②**更深层：D16 的温度/溶剂/负载在 98% 来源内是常量，配体浓度 84%，唯一真正变化的是酸浓度**（39%）⇒ 逐特征叠加：`B1_acid_only` 仅 +6.9%，而加入 `lnc` 后 → +49.2%（`lnc` 单独 +31.6pp）。⇒ 准确表述是「D16 几乎没有可迁移的条件信息」，非「条件无用」 |"),
]


def main():
    n = 0
    for rel, old, new in FIXES:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            print(f"  [SKIP] {rel}")
            continue
        s = io.open(p, encoding="utf-8").read()
        if old not in s:
            print(f"  [MISS] {rel}: 锚点未找到")
            continue
        io.open(p, "w", encoding="utf-8").write(s.replace(old, new, 1))
        print(f"  [OK  ] {rel}")
        n += 1
    print(f"\n传播 {n}/{len(FIXES)} 处")


if __name__ == "__main__":
    main()
