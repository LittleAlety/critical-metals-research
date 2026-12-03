#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec943.py — 把 DEC-943 写入 DECISIONS.md
========================================================
CALIBER_CARD
  C  Context      : 稀释剂文献检索完成，需要把结论记入 DECISIONS.md。
                    用独立脚本避免 shell 对反引号的解析。
  A  Assumption   : 目标段落唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : DECISIONS.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功且编号连续
  R  Reproduce    : python scripts/_append_dec943.py
"""
import re

DEC = (
    "DEC-943",
    "【★★★★★ 稀释剂文献确定性检索（Crossref，10/10 查询成功，285 条去重）】 "
    "针对 PLAN D 遗留缺口「稀释剂对 Lu/La 选择性」，用 Crossref REST API（带 mailto 走 polite pool，"
    "429/503 退避重试）执行 **10 条查询全部成功**，得 285 条去重结果。"
    "**★ 找到 2 条标题直接命中的 2025 年高相关候选**："
    "**① `10.1080/07366299.2025.2511130`** — 「The Effect of Diluents **and Phase Modifiers** on "
    "**Lanthanide(III) and Actinide(III)** Extraction」（Nobley & Jensen, *Solvent Extraction and Ion "
    "Exchange* 2025）——**同时命中稀释剂 + 相改性剂 + 镧系**，与 PM24 的相改性剂效应直接相关；"
    "**② `10.1016/j.molliq.2025.128619`** — 「Influence of diluents and Hofmeister series on "
    "diglycolamide **aggregation**」（Bawankule & Howarter, *J. Mol. Liquids* 2025）——"
    "**从聚集角度解释稀释剂效应**，与 PC05 的物种证据互补。"
    "**但两篇均无 PMC 收录、无开放许可（Crossref 无 license 字段）⇒ 全文不可得**。"
    "**另排除 3 条**：`10.1524/ract.2006.94.8.469`（Ln 硝酸盐稳定常数，非萃取剂研究）、"
    "`10.1080/10610278.2013.833335`（锕系）、`10.1039/d1ra07534a`（已知基准）。"
    "**⇒ 结论：存在高度相关的新文献，但受出版商付费墙限制；"
    "「稀释剂对 Lu/La 选择性」的缺口**仍无法用可获取的文献补上**，"
    "只能作为**明确的负面结论**写入判定表",
    "PLAN_D/raw/literature/diluent_candidates_check.csv",
    "★★★★★ 已记录（2026-12-03）",
)


def main():
    path = "DECISIONS.md"
    txt = open(path, encoding="utf-8").read()
    dec, body, src, status = DEC
    entry = "| %s | %s | `%s` | %s |\n\n" % (dec, body, src, status)
    marker = "模板：日期 / 决策 / 候选方案 / 证据 / 反证 / 风险 / 谁批准 / 复查条件。"
    if marker not in txt:
        print("[失败] 找不到模板行")
        return 1
    txt = txt.replace(marker, entry + marker)
    open(path, "w", encoding="utf-8", newline="\n").write(txt)
    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d{3})", txt)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    print("DEC 总数:", len(ids), "范围: DEC-%03d - DEC-%03d" % (ids[0], ids[-1]),
          "缺口:", gaps if gaps else "无")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
