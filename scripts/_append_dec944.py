#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec944.py — 记录 OSTI 检索与新发现（DEC-944）
====================================================
CALIBER_CARD
  C  Context      : DEC-943 的两条候选受付费墙限制。改查 OSTI.gov（美国政府实验室的
                    作者接受版本），发现一篇 ORNL 的高价值开放获取论文，直接关系
                    「结构 → 选择性」的机制问题。需要记入 DECISIONS.md。
  A  Assumption   : 目标段落唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : DECISIONS.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功且编号连续
  R  Reproduce    : python scripts/_append_dec944.py
"""
import re

DEC = (
    "DEC-944",
    "【★★★★★ OSTI.gov 检索：两条候选确实无 OA，但找到一篇 ORNL 高价值开放获取论文】 "
    "**精确核实**（`pd_osti_verify.py`，doi 字段 / 加引号 / 裸串三种查询）："
    "**`10.1080/07366299.2025.2511130`（Nobley & Jensen）与 "
    "`10.1016/j.molliq.2025.128619`（Bawankule & Howarter）在 OSTI 均无收录**"
    "⇒ 确认「未命中 = 该库未收录」，不是检索式问题。"
    "**★ 但同批检索发现 `10.1021/acs.jpcb.6c03936`（osti_id 17419961）有公开全文**"
    "（3,550,796 B，OSTI purl 200）："
    "**Sun, Premadasa, Walark, Bu, Doughty,「Lanthanide-Dependent Self-Assembly of "
    "Ion-Extractant Complexes at Liquid Interfaces: Inversion or Exclusion?」"
    "(*J. Phys. Chem. B* 2026, 130, 11002–11010，**CC BY 4.0**，ORNL/Iowa State）**。"
    "**★ 该文直接对应 PLAN C 的核心问题**：用 **SFG 振动光谱 + X 射线散射**研究"
    "**界面自组装**，结论为「**轻稀土（La–Dy）在界面形成有序单层**（强 CH、弱 OH 信号）、"
    "**重稀土（Er–Lu）形成更无序的界面组装**（更强 OH 信号），"
    "并明确「**界面组织是控制镧系萃取化学的关键因素**」"
    "——**与 PLAN C 的「外球/超分子」假设高度吻合，且给出了机制层面（界面组织）的正面证据**。"
    "**⇒ 这为本项目补上了 PLAN C/PLAN D 一直缺的「机制层」文献支撑**："
    "选择性差异可能源于**界面结构有序性**而非内球配位。"
    "**★ 限制**：该文用 HDEHP（酸性磷萃取剂）而非 DGA，**体系不同 ⇒ 只能作为机制类比，"
    "不能直接外推到本项目的选择性数值**",
    "PLAN_D/raw/literature/osti_17419961_10.1021_acs.jpcb.6c03936.pdf",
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
