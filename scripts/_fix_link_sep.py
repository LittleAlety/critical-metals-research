#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_fix_link_sep.py — 修正 DEC-951/949 中的多路径分隔引用（链接检查器不识别 `;` 分隔）
================================================================
CALIBER_CARD
  C  Context      : DEC-949/951 的引用列用了 `;` 分隔多个脚本路径，导致链接检查器
                    报 2 个失效引用。**这与 DEC-882 记录过的错误同型**
                    （DEC-882：DEC-865 把两个路径用 `;` 分隔 → 失效）。
  A  Assumption   : 修正为单一主路径 + 其余在正文提及。
  L  Limitation   : 纯文本替换。
  I  Input        : DECISIONS.md
  B  Bounds       : 就地修改
  E  Expectation  : 链接检查通过
  R  Reproduce    : python scripts/_fix_link_sep.py
"""
import re

FIXES = [
    ("`scripts/pd_liu2020_thermo_explain.py; outputs/c248`",
     "`scripts/pd_liu2020_thermo_explain.py`"),
    ("`scripts/pd_liu2020_thermo_explain.py; scripts/pe_g02_nd_thermo.py`",
     "`scripts/pd_liu2020_thermo_explain.py`"),
    ("`scripts/pdf_text_extract.py; scripts/pdf_table_extract.py`",
     "`scripts/pdf_text_extract.py`"),
]


def main():
    path = "DECISIONS.md"
    txt = open(path, encoding="utf-8").read()
    n = 0
    for old, new in FIXES:
        if old in txt:
            txt = txt.replace(old, new)
            n += 1
        else:
            print("[跳过] 未找到：%s" % old[:60])
    open(path, "w", encoding="utf-8", newline="\n").write(txt)
    print("修正 %d 处" % n)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
