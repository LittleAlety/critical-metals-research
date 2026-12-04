#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1039.py — 记录核心成果文件（DEC-1039）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 生成 `outputs/CORE_FINDINGS.md`（可独立阅读的核心成果文件），
                    并把本项目的成果从「散落在 1038 条 DEC」整理为一份可独立传播的文本。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 一条 DEC + 一条台账
  R  Reproduce    : python scripts/_append_dec1039.py
"""
import re

DEC = ("DEC-1039",
       "【★★★★★★ 生成可独立阅读的核心成果文件 `outputs/CORE_FINDINGS.md`（253 行）】 "
       "**★ 动机**：本项目的成果散落在 1038 条 DEC、517 条台账与 17 个假说条目中，"
       "**任何读者都无法从这些逐条记录中直接看出「究竟确立了什么」**。"
       "**★ 编写纪律（三条）**："
       "**① 每个数字现算** —— 由 `scripts/pe_g39_core_gather.py` 从原始数据现算并落 "
       "`core_facts.json`，文件生成脚本只做排版，**杜绝凭叙述转述**；"
       "**② 每条结论写清边界** —— 在什么条件下成立、在什么条件下不成立；"
       "**③ 不夸大** —— 「未达成的」与「已达成但有限的」同样显著。**"
       "**★ 文件结构（八节）**："
       "**〇 一句话结论**；**一 研究范围与自我定位**（明确写出不做什么）；"
       "**二 统一结论及其四次独立观察**（含「不能由此推出什么」表）；"
       "**三 一个可操作的正面结论：结构需要三个正交坐标**（δ/γ/绝对基团属性，"
       "附形式化残差分析）；**四 17 个假说的判定与「假设完全结论」的确切含义**"
       "（按三类缺口划分 + H01 完整走查）；"
       "**五 第二个走通的样例：H06 的机制答案**；"
       "**六 方法学贡献**（六条形式化纪律 + 自我纠错工作流 + 图像级提取的可复用经验）；"
       "**七 诚实的边界与未完成的部分**（含**撤回过的结论清单**）；"
       "**八 如果只记住三件事**。"
       "**★ 自带数字一致性校验**：生成脚本核对 4 个关键数值是否与现算结果一致，"
       "不一致即以非零码退出（本次通过）。"
       "**★ 性质说明**：该文件是**成果综述**，**不替代** DECISIONS.md 的逐条证据链；"
       "文件内已显式指向证据索引。",
       "outputs/CORE_FINDINGS.md",
       "★★★★★★ 已记录（2026-12-04）")

ROW = ("C518",
       "★ 核心成果文件 `outputs/CORE_FINDINGS.md`（253 行，八节）：一句话结论 / 研究范围与"
       "自我定位 / 统一结论与四次独立观察 / 三个正交坐标 / 17 假说判定与「假设完全结论」的"
       "确切含义 / H01 与 H06 两个走通样例 / 方法学贡献 / 诚实的边界与撤回清单 / 三件事",
       "DERIVED（现算 + 排版，含数字一致性自校验）",
       "outputs/CORE_FINDINGS.md; scripts/pe_g40_core_write.py; DEC-1039",
       "★★ 可独立阅读；每个数字现算、每条结论写边界、撤回清单同样显著")


def main():
    path = "DECISIONS.md"
    txt = open(path, encoding="utf-8").read()
    marker = "模板：日期 / 决策 / 候选方案 / 证据 / 反证 / 风险 / 谁批准 / 复查条件。"
    assert marker in txt
    txt = txt.replace(marker,
                      "| %s | %s | `%s` | %s |\n\n" % (DEC[0], DEC[1], DEC[2], DEC[3])
                      + marker)
    open(path, "w", encoding="utf-8", newline="\n").write(txt)

    p2 = "EVIDENCE_LEDGER.md"
    t2 = open(p2, encoding="utf-8").read()
    t2 = t2.rstrip("\n") + "\n" + "| %s | %s | %s | %s | %s |\n" % ROW
    open(p2, "w", encoding="utf-8", newline="\n").write(t2)

    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d+)", txt)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    cids = sorted(set(int(m) for m in re.findall(r"^\| C(\d{3})", t2, re.M)))
    cgaps = [n for n in range(cids[0], cids[-1] + 1) if n not in cids]
    print("DEC: %d 条 DEC-%03d..DEC-%03d 缺口 %s"
          % (len(ids), ids[0], ids[-1], gaps if gaps else "无"))
    print("台账: %d 条 C%03d..C%03d 缺口 %s"
          % (len(cids), cids[0], cids[-1], cgaps if cgaps else "无"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
