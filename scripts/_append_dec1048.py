#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1048.py — 记录终态总表的生成与自校验（DEC-1048/1049）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 生成本项目「假设完全结论」的可交付形态：17 个假说的终态总表。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账 + 判定表（不变，引用总表）
  R  Reproduce    : python scripts/_append_dec1048.py
"""
import re

DECS = [
    ("DEC-1048",
     "【★★★★★★ ★ 生成「假设完全结论」的可交付形态："
     "`outputs/HYPOTHESIS_TERMINAL_TABLE.md`（17 个假说的终态总表，254 行）】 "
     "**★ 设计**：每行给出 **终态 / 判定依据（可复算）/ 证据出处（台账或 DEC 编号）/ "
     "还缺什么 / 谁能补上 / 若不可识别则其成因** 六项，"
     "与 `CORE_FINDINGS.md`（成果综述）、`H01_H17_CONSOLIDATED_REVIEW.md`（逐条详情）、"
     "`DECISIONS.md`/`EVIDENCE_LEDGER.md`（证据链）配套。"
     "**★ 终态分布**：**SUPPORTED_WEAK 3**（H01、H08、H15）、"
     "**PARTIAL_DESCRIPTIVE 1**（H05）、**PENDING 8**（H03、H04、H06、H07、H10、H13、H14、H16）、"
     "**NOT_IDENTIFIABLE 5**（H02、H09、H11、H12、H17）。"
     "**★ 生成时内置两项自动校验（本轮实际触发并修正了问题）**："
     "**① 引用可追溯性** —— 每行引用的台账/DEC 编号必须真实存在（**本轮通过**）；"
     "**② 定义单一来源** —— 17 个假说的原始定义必须与 `H01_H17_PLAN_D_frozen.csv` 完全一致"
     "（**本轮不通过**：我硬编码的 6 条定义有漂移，其中 **H07 被误贴成 H16 的定义**；"
     "已改为**以冻结登记表为唯一权威来源自动校正**，现通过）。"
     "**★ 这两���校验的价值**：它防止「总表与证据链脱节」—— "
     "**总表里每一条引用都必须指得到真实的证据行**。",
     "outputs/HYPOTHESIS_TERMINAL_TABLE.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1049",
     "【★★★★★★ ★ 「假设完全结论」在本项目约束下的正式定义与边界】 "
     "**★ 结论的形态**（不是「17 个假说全部证实或证伪」）："
     "> **17 个假说各自被定位到可判定的（或结构性不可判定的）终态，"
     "并附具体的隔离条件、缺口清单与可交付形态；"
     "同时其中 4 个假说析出了已被证据支持的子命题。**"
     "**★ 四个已析出并成立的子命题**："
     "**① H12**「结构/条件 → 聚集量与性能量均非单调」"
     "（Swami 2018 同体系内「自聚集倾向」与「载金属后聚集尺寸」方向相反）；"
     "**② H17 的 ①②**「水相溶解度随链长/支化严格单调（跨 4 数量级）」与「聚集随链长/支化」；"
     "**③ H15**「三类结构改变是不同变量 + 效应可能非单调」；"
     "**④ H01**「分布均衡 ⇒ 重端相对富集提高（且 D 同时下降）」。"
     "**★ 本项目约束下的可达边界**（纯数据/计算，不做湿实验）："
     "**文献可得 9 个**（H01、H03、H04、H06、H07、H08、H14、H15、H16）、"
     "**口径澄清 1 个**（H05）、"
     "**需新实验 6 个**（H09、H10、H11、H12、H13、H17）"
     "⇒ **其中 H12、H17 虽需新实验才能闭合原命题，但其可判定子命题已成立**。"
     "**★ 配套交付物**："
     "**① `outputs/CORE_FINDINGS.md`**（成果综述，8 节）；"
     "**② `outputs/HYPOTHESIS_TERMINAL_TABLE.md`**（终态总表）；"
     "**③ `scripts/selfcheck.py` + `scripts/commit_gate.sh`**（提交门禁，11 项检查）。",
     "outputs/HYPOTHESIS_TERMINAL_TABLE.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C527",
     "★ 17 个假说的终态总表 `outputs/HYPOTHESIS_TERMINAL_TABLE.md`（254 行，6 项/行）；"
     "终态分布：SUPPORTED_WEAK 3、PENDING 8、PARTIAL_DESCRIPTIVE 1、NOT_IDENTIFIABLE 5；"
     "内置两项自校验（引用可追溯性 ✓、定义单一来源 ✓）",
     "DERIVED（现读 + 自动校验）",
     "outputs/HYPOTHESIS_TERMINAL_TABLE.md; PLAN_E/g47_terminal/TABLE_hypothesis_terminal.csv; DEC-1048",
     "★★ **校验实际触发并修正了 6 条定义漂移（含 H07 误贴 H16 定义）**"),
    ("C528",
     "★ 「假设完全结论」的正式定义：17 个假说各自定位到可判定或结构性不可判定的终态 + "
     "隔离条件 + 缺口清单 + 可交付形态；其中 4 个析出已成立的子命题；"
     "约束下可达边界：文献可得 9 / 口径澄清 1 / 需新实验 6",
     "DERIVED（结论形态定义）",
     "outputs/HYPOTHESIS_TERMINAL_TABLE.md; DEC-1049",
     "★★ 三个配套交付物：核心成果综述 + 终态总表 + 提交门禁"),
]


def main():
    path = "DECISIONS.md"
    txt = open(path, encoding="utf-8").read()
    marker = "模板：日期 / 决策 / 候选方案 / 证据 / 反证 / 风险 / 谁批准 / 复查条件。"
    assert marker in txt
    add = ""
    for dec, body, src, status in DECS:
        add += "| %s | %s | `%s` | %s |\n\n" % (dec, body, src, status)
    txt = txt.replace(marker, add + marker)
    open(path, "w", encoding="utf-8", newline="\n").write(txt)

    p2 = "EVIDENCE_LEDGER.md"
    t2 = open(p2, encoding="utf-8").read()
    add2 = ""
    for cid, claim, kind, src, note in ROWS:
        add2 += "| %s | %s | %s | %s | %s |\n" % (cid, claim, kind, src, note)
    t2 = t2.rstrip("\n") + "\n" + add2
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
