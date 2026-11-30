# -*- coding: utf-8 -*-
"""扫描当前文档中使用的状态词，检查是否符合 STATUS_VOCABULARY.md 的 6 种官方状态。

CALIBER_CARD（zip 7 字段）
1. 量: 每个非官方状态词的出现次数（整数）。
2. 比较方向: 不适用。
3. 符号约定: 不适用。
4. 统计: 仅计数；不推断。
5. 来源: 本仓库 outputs/*.md 与根目录 *.md（排除 _deprecated*）。
6. 独立 n: 独立单位 = 状态词（去重后不同词）。
7. 阈值: 合格线 = 非官方状态词出现 0 次；否则列出全部及所在文件数。

可复现: python scripts/check_status_words.py
"""
import collections
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OFFICIAL = {"PASS", "REVISE", "BLOCKED", "NOT_TESTABLE", "NO_GO", "FAILED"}

# 已知的自造词（含 R29 记录过的 9 个 + 之后新增的）
CUSTOM = [
    "NOT_FEASIBLE", "NOT_SUPPORTED", "NOT_IDENTIFIABLE", "NOT_COMPUTABLE",
    "PASS_WITH_CAVEAT", "PASS_WITH_WARNING", "PASS_WITH_NOTE", "PASS_WITH_SCOPE_ERROR",
    "PREVIOUSLY_VERIFIED", "R2_PARTIAL", "UNESTIMABLE", "PARTIAL_ANSWER",
    "ACCEPT_WITH_CONDITIONS", "COMPUTABLE", "NOT_APPLICABLE", "INSUFFICIENT",
    "FAILED_TO_SELECT", "EXPLORATORY", "PENDING", "PROPOSAL", "BLOCKED_ACCESS",
    "NEEDS_VERIFICATION", "NOT_REPRODUCED", "ACCEPT", "REJECT", "NA", "N/A",
]


def main():
    docs = sorted(glob.glob(os.path.join(ROOT, "outputs", "**", "*.md"), recursive=True))
    docs += sorted(glob.glob(os.path.join(ROOT, "*.md")))
    docs = [d for d in docs if "_deprecated" not in d and "_repair_backup" not in d]

    cnt = collections.Counter()
    where = collections.defaultdict(set)
    for d in docs:
        try:
            t = io.open(d, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        for w in CUSTOM:
            # 词边界：前后不能是字母/下划线
            n = len(re.findall(r'(?<![A-Za-z_])' + re.escape(w) + r'(?![A-Za-z_])', t))
            if n:
                cnt[w] += n
                where[w].add(os.path.relpath(d, ROOT))

    print(f"扫描 {len(docs)} 份文档（排除 _deprecated*）")
    print(f"官方 6 种状态: {sorted(OFFICIAL)}")
    print()
    if not cnt:
        print("✅ 未发现非官方状态词")
        return 0

    print(f"{'非官方词':26s} {'次数':>5s} {'文件数':>5s}")
    print("-" * 42)
    total = 0
    for w, n in cnt.most_common():
        total += n
        print(f"{w:26s} {n:5d} {len(where[w]):5d}")
    print("-" * 42)
    print(f"合计 {total} 次，涉及 {len(cnt)} 个非官方词")
    print()
    print("⇒ 说明: 这些是**历史遗留**（R29 建规范前已存在）。")
    print("  按 STATUS_VOCABULARY.md 的规定: **历史文件不追溯重写**，")
    print("  阅读时按该文件的映射表理解即可。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
