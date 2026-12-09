# -*- coding: utf-8 -*-
"""给 4 份含旧样品数的 c218 文档加显式「过时声明」块（低风险，不删原文）。

CALIBER_CARD（zip 7 字段）
1. 量: 加声明的文件数（整数）。
2. 比较方向: 不适用。
3. 符号约定: 不适用。
4. 统计: 仅计数；每文件插入后校验「声明块存在」且文件未截断。
5. 来源: R65–R72 的样本量重算（SAMPLE_SIZE_RECALC.csv / EXPERIMENT_MATRIX_POWERED.csv / DECISION_METRICS_GAP.md）。
6. 独立 n: 独立单位 = 文件（4 个）。
7. 阈值: 合格线 = 4/4 插入成功且原文长度只增不减。

可复现: python scripts/mark_stale_sample_numbers.py
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BANNER = '''> ## ⚠ 本文档的部分样品数已过时（2026-12-01）
>
> 本文档写于 **R65–R72 的样本量重算之前**。其中出现的旧样品数
> （**24 / 27 / 54 / 66 / 72 / 78**）**已作废** —— 它们对项目目标效应
> （Nd/Dy 的 logα ≈ 0.048）**欠功效**（RSD 10% 时检出力仅 20–30%）。
>
> **现行权威数字：**
>
> | 档 | 样品数 | 说明 |
> |---|---:|---|
> | **P0 预实验** | **42** | 找匹配 pH，与主实验三档不重叠 |
> | **最小档** | **30** | 只回答核心假说 |
> | **推荐档** | **42** | 覆盖 5/6 项 zip 决策指标 |
> | **完整档** | **≈68** | 覆盖 6/6 项 |
>
> **权威出处：** `DESIGN_SPEC_FROM_DATA.md` §三/§九、`DECISION_METRICS_GAP.md` §三、
> `EXPERIMENT_MATRIX_POWERED.csv`（30 行）、`USER_APPROVAL.md`（A3/A12）。
> **读者应以这些文件为准，本文档的旧数字仅作历史记录。**

---

'''

TARGETS = [
    "outputs/c218/DECISION_SUMMARY.md",
    "outputs/c218/DOE_PROPOSAL.md",
    "outputs/c218/COST_SAFETY.md",
    "outputs/c218/C218_CROSS_DOC_CONSISTENCY.md",
]
MARK = "本文档的部分样品数已过时"


def main():
    ok = 0
    for rel in TARGETS:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            print(f"  [MISS] {rel}")
            continue
        s = io.open(p, encoding="utf-8").read()
        if MARK in s:
            print(f"  [SKIP] {rel}: 已有声明")
            ok += 1
            continue
        before = len(s)
        # 插到第一个标题行之后
        lines = s.split("\n")
        ins_at = 0
        for i, l in enumerate(lines):
            if l.startswith("# "):
                ins_at = i + 1
                break
        out = "\n".join(lines[:ins_at] + ["", BANNER] + lines[ins_at:])
        io.open(p, "w", encoding="utf-8").write(out)
        after = len(io.open(p, encoding="utf-8").read())
        good = MARK in io.open(p, encoding="utf-8").read() and after > before
        print(f"  [{'OK  ' if good else 'FAIL'}] {rel}  ({before} → {after} B)")
        if good:
            ok += 1
    print(f"\n{ok}/{len(TARGETS)} 已加过时声明")
    return 0 if ok == len(TARGETS) else 1


if __name__ == "__main__":
    sys.exit(main())
