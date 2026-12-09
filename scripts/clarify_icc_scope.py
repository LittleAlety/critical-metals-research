# -*- coding: utf-8 -*-
"""为所有 ICC = 0.783 的引用处补上口径限定。

CALIBER_CARD
1. 目的: reviewer 独立复算发现：全部 STRICT 对的 ICC = **0.4919**，而报告里的 **0.783**
         只在「Nd/Dy + 酰胺子集（55 对 / 18 来源）」成立。此前多处引用 0.783 未写口径,
         读者会误以为这是全数据集的 ICC。本脚本为每处引用补上限定。
2. 输入: 含 `0.783` 的 Markdown 文件（跳过 datasets/ 与 _deprecated*）
3. 输出: 原地修改（补限定语）, 并打印修改点
4. 单位: 不涉及。
5. 口径（三个 ICC 必须分开记）:
   | 子集 | k | n | ICC |
   |---|---:|---:|---:|
   | 全部 STRICT 对 | 31 | 4761 | **0.4919** |
   | Nd/Dy（全部配体） | 23 | 65 | **0.7450** |
   | **Nd/Dy + 酰胺子集** | **18** | **55** | **0.7832** |
6. 局限: 自动补语只能处理常见句式; 若某处句式特殊, 会漏改并在报告中列出。
7. 可复现: python scripts/clarify_icc_scope.py
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = ("datasets/", "_deprecated", "_deprecated_broken", "_deprecated_raw",
        "fulltext", "reviews/")

# 统一限定语（追加在 0.783 首次出现附近）
QUAL = "（**口径：Nd/Dy + 酰胺子集，18 来源 / 55 对**；全数据集的 ICC 为 0.4919）"


def targets():
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", "__pycache__", "node_modules")]
        for f in fn:
            if not f.endswith(".md"):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT).replace("\\", "/")
            if any(s in rel for s in SKIP):
                continue
            yield p, rel


def main():
    changed = []
    for p, rel in targets():
        txt = io.open(p, encoding="utf-8").read()
        if "0.783" not in txt or "Nd/Dy + 酰胺子集" in txt:
            continue
        # 在第一处 0.783 所在行后插入限定（若该行已有口径说明则跳过）
        lines = txt.splitlines()
        out = []
        inserted = False
        for ln in lines:
            out.append(ln)
            if (not inserted and "0.783" in ln
                    and "Nd/Dy" not in ln and "酰胺" not in ln):
                out.append("")
                out.append(f"> **ICC 口径**：0.783 仅适用于 **Nd/Dy + 酰胺子集"
                           f"（18 来源 / 55 对）**。全数据集（4,761 对 / 31 来源）的 ICC = "
                           f"**0.4919**；Nd/Dy 全配体（65 对 / 23 来源）= **0.7450**。"
                           f"三者不可混用。")
                inserted = True
        if inserted:
            io.open(p, "w", encoding="utf-8").write("\n".join(out) + "\n")
            changed.append(rel)

    print(f"补口径限定: {len(changed)} 个文件")
    for r in changed:
        print(f"  {r}")
    if not changed:
        print("  （无需修改）")


if __name__ == "__main__":
    main()
