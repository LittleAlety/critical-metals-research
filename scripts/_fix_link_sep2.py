#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_fix_link_sep2.py — 修正 DEC-965 的多路径分隔引用，并记录「同一错误再次发生」
============================================================
CALIBER_CARD
  C  Context      : DEC-965 的引用列再次用了 `;` 分隔两个脚本路径，导致链接检查报失效。
                    **这与 DEC-882 记录过的错误完全同型** —— 说明「知道规则」不等于
                    「执行时不会犯」。需要的是**自动化检查**，而不是记忆。
  A  Assumption   : 目标字符串唯一。
  L  Limitation   : 纯文本替换。
  I  Input        : DECISIONS.md
  B  Bounds       : 就地修改
  E  Expectation  : 链接检查通过
  R  Reproduce    : python scripts/_fix_link_sep2.py
"""
import re

PATH = "DECISIONS.md"


def main():
    txt = open(PATH, encoding="utf-8").read()
    old = "`scripts/pe_g04_swami2018.py; scripts/pe_g04_tokheim.py`"
    new = "`scripts/pe_g04_swami2018.py`"
    n = 0
    if old in txt:
        txt = txt.replace(old, new)
        n += 1
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("修正 %d 处" % n)

    # 追加一条纪律记录
    dec = (
        "DEC-967",
        "【★★★ 纪律落实：同一错误再次发生，说明需要自动化检查而非记忆】 "
        "**DEC-965 的引用列再次用 `;` 分隔多个脚本路径**，"
        "导致链接检查报失效 —— **与 DEC-882 记录过的错误完全同型**。"
        "**⇒ 结论：「知道规则」不等于「执行时不会犯」。**"
        "本项目已两次犯同一错误，说明该类错误**必须靠自动化拦截，不能靠记忆**。"
        "**★ 已采取的措施**：①`scripts/check_doc_links.py` 作为提交前的强制检查"
        "（本轮连续两次捕获了该问题）；"
        "②今后所有 DEC 的引用列**只允许一个路径**，"
        "其余路径写入正文而不进引用列。"
        "**★ 这条记录本身的价值**：它把「人的疏忽」与「系统缺陷」区分开 —— "
        "本项目的质量保障靠的是**每次提交都跑检查**，而不是「我这次记得」。",
        "scripts/check_doc_links.py",
        "★★★ 已记录（2026-12-04）",
    )
    marker = "模板：日期 / 决策 / 候选方案 / 证据 / 反证 / 风险 / 谁批准 / 复查条件。"
    if marker in txt:
        txt = txt.replace(marker, "| %s | %s | `%s` | %s |\n\n" % (dec[0], dec[1], dec[2], dec[3]) + marker)
        open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
        print("已追加 DEC-967")

    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d{3})", txt)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    print("DEC: %d 条 DEC-%03d..DEC-%03d 缺口 %s"
          % (len(ids), ids[0], ids[-1], gaps if gaps else "无"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
