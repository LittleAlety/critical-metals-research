#!/usr/bin/env python3
# W56 口径卡合规审计：目标要求「全程遵守 CALIBER_CARD 七项口径」
#
# ## 口径卡
# 1. 量      ：审计对象 = 本项目全部计算脚本 + 分析文档的「口径卡」完整性
# 2. 比较方向：不涉及（本文件只做合规计数）
# 3. 符号约定：无
# 4. 统计    ：计数；按「7 项是否齐全」二元判定
# 5. 来源    ：`datasets/audit/` 下的 w*.py 与 W*.md
# 6. 独立 n  ：脚本 / 文档（每个算一个审计单位）
# 7. 阈值    ：7 项必须全部出现；正则匹配 `^# [1-7]\. (量|比较方向|符号约定|统计|来源|独立n|阈值)`
#
# 动机：
#   长期目标明确写「全程遵守 CALIBER_CARD 七项口径，每个结论必须带样本量/阈值/统计约定」。
#   本轮第一次真正核查合规率——而不是宣称做到了。
#
# 依赖：stdlib only

import os
import re
import json

HERE = os.path.dirname(os.path.abspath(__file__))

FIELDS = ["量", "比较方向", "符号约定", "统计", "来源", "独立", "阈值"]

PAT_PY = re.compile(r"^#\s*([1-7])\.\s*(量|比较方向|符号约定|统计|来源|独立|阈值)", re.M)
PAT_MD = re.compile(r"^\s*([1-7])\.\s*(量|比较方向|符号约定|统计|来源|独立|阈值)", re.M)


def audit(path, pat):
    with open(path, encoding="utf-8", errors="replace") as f:
        txt = f.read()
    found = set()
    for m in pat.finditer(txt):
        found.add(m.group(2))
    # 「独立」这一项文档写「独立 n」或「独立n」
    has_all = len(found) >= 7
    return has_all, sorted(found)


def main():
    py = sorted(f for f in os.listdir(HERE) if f.startswith("w") and f.endswith(".py"))
    md = sorted(f for f in os.listdir(HERE) if re.match(r"^W\d+.*\.md$", f))

    print("=" * 88)
    print("W56 口径卡合规审计（目标要求：全程遵守七项口径）")
    print("=" * 88)

    print()
    print("=== 计算脚本（%d 个）===" % len(py))
    ok_py = []
    bad_py = []
    for f in py:
        ok, found = audit(os.path.join(HERE, f), PAT_PY)
        (ok_py if ok else bad_py).append((f, found))
    print("  完整七项: %d / %d" % (len(ok_py), len(py)))
    print("  缺项    : %d / %d" % (len(bad_py), len(py)))
    if bad_py:
        print()
        print("  缺项的脚本（按编号）：")
        for f, found in bad_py:
            print("    %-34s 有: %s" % (f, ",".join(found) if found else "（无）"))

    print()
    print("=== 分析文档（%d 个）===" % len(md))
    ok_md = []
    bad_md = []
    for f in md:
        ok, found = audit(os.path.join(HERE, f), PAT_MD)
        (ok_md if ok else bad_md).append((f, found))
    print("  完整七项: %d / %d" % (len(ok_md), len(md)))
    print("  缺项    : %d / %d" % (len(bad_md), len(md)))
    if bad_md:
        print()
        print("  缺项的文档（前 25 个）：")
        for f, found in bad_md[:25]:
            print("    %-42s 有: %s" % (f, ",".join(found) if found else "（无）"))

    # 关键：W24 之后的脚本是否都合规（因为 CALIBER_CARD 是 W24 建立后引入的）
    print()
    print("=== 分界线：CALIBER_CARD 建立于 DEC-1xx（W24 之后）===")
    late = [f for f in py if re.match(r"^w(2[4-9]|[3-9]\d)", f)]
    late_ok = [f for f in late if audit(os.path.join(HERE, f), PAT_PY)[0]]
    print("  w24 之后的脚本: %d 个，其中合规 %d 个" % (len(late), len(late_ok)))
    if len(late) != len(late_ok):
        print("  ⚠ 不合规的:", sorted(set(late) - set(late_ok)))

    print()
    print("=" * 88)
    print("判读")
    print("=" * 88)
    print("  ⇒ 早期脚本（w1–w23）是在 CALIBER_CARD 建立**之前**写的，无口径卡。")
    print("  ⇒ CALIBER_CARD 建立后（w24 起）的新脚本应当全合规。")
    print("  ⇒ 但**文档**的合规率需要单独看——很多早期 W 文档也无口径卡。")


if __name__ == "__main__":
    main()
