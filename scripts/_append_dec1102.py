#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1102.py — 记录门禁假 PASS bug 与 H04 跨文档同步（DEC-1102/1103）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 用户提问「其它都做好了吗」触发全面核查，发现了
                    **门禁的一个假 PASS bug** 与 **H04 的跨文档不同步**。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账
  R  Reproduce    : python scripts/_append_dec1102.py
"""
import re

DECS = [
    ("DEC-1102",
     "【★★★★★★ ★★★ ★★ 发现并修复门禁的一个**假 PASS bug**："
     "汇总报告的判定计数从未被真正核对过】 "
     "**★ 触发**：用户问「其它都做好了吗」⇒ 全面核查 ⇒ 发现"
     "**汇总报告的「一、判定计数」小节写 SUPPORTED_WEAK 2 / PENDING 8 / NOT_IDENT 6**，"
     "而**实际条目分布是 5 / 7 / 1 / 4** ⇒ 严重过期（停留在很久以前的版本）。"
     "**★ 但门禁一直报「✔ 汇总报告判定计数行 与实际条目分布一致」。**"
     "**★ 根因（这是本项目最危险的一类缺陷）**：门禁的逐行核对正则 "
     "`\\|\\s*(\\d+)\\s*\\|` **匹配不了表格里加粗的数字**（`| **2** |`）"
     "⇒ **逐行核对循环从未执行过一次**；"
     "而「每个状态词是否出现在小节里」这一半仍然通过（状态词确实都在）"
     "⇒ `rows_ok` 保持 True ⇒ **报告 PASS**。"
     "**★ 修复**：①正则改为 `\\|\\s*\\**([A-Z_]+)\\**\\s*\\|[^|]*?\\*\\*?(\\d+)\\*\\*?\\s*\\|`，"
     "支持加粗数字；②**该项不符时由 WARN **升级为 FAIL**（不再可被忽略）**；"
     "③计数小节按其条目标题为唯一真相源**现算重写**。"
     "**★ 负向测试（验证验证器本身，DEC-951/952 纪律）**："
     "故意把 5 改成 3 后重跑门禁 ⇒ **门禁正确报出**"
     "「✘ 汇总报告判定计数行 SUPPORTED_WEAK 计数写 3，实际 5」⇒ **FAIL 1** "
     "⇒ **检查器现在真的在工作**（已恢复）。"
     "**★ 教训**：**「检查通过」只有在检查器被负向测试验证过之后才有意义** —— "
     "本项目此前的 11 项检查中，**只有这一项做过负向测试**，"
     "**其余 10 项是否存在同类假 PASS 尚未验证** ⇒ 已登记为待办。",
     "scripts/selfcheck.py; outputs/H01_H17_CONSOLIDATED_REVIEW.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1103",
     "【★★★★★★ H04 升级的**跨文档同步**完成 + 暴露一个检查盲区】 "
     "**★ 问题**：H04 已升级 SUPPORTED_WEAK（DEC-1100，判定表已更新），"
     "但**汇总报告的 H04 标题仍写 PENDING、正文无升级块** ⇒ 跨文档不一致。"
     "**★ 修复**：①标题改为「SUPPORTED_WEAK（★ 2026-12-04 升级，PE-G95）」；"
     "②正文补入完整升级块（验证后的 8 金属 D 序列表、C6 峰、与 SF 的并列关系、"
     "精确表述、独立印证、四条边界、两处修正）；③计数小节同步为 **5 / 7 / 1 / 4**。"
     "**★ 暴露的检查盲区**：现有门禁**不检查「汇总报告条目状态 vs 判定表条目状态」的一致性** "
     "⇒ 判定表已升级而汇总报告未跟随时，门禁不会报警。"
     "**★ 当前的实际分布（以 17 个条目标题为真相源现算）**："
     "**SUPPORTED_WEAK 5**（H01、**H04**、H06、H08、H15）、"
     "**PARTIAL_DESCRIPTIVE 1**（H05）、**PENDING 7**（H02、H03、H07、H10、H13、H14、H16）、"
     "**NOT_IDENTIFIABLE 4**（H09、H11、H12、H17）。",
     "outputs/H01_H17_CONSOLIDATED_REVIEW.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C578",
     "★ **门禁假 PASS bug**：汇总报告判定计数的逐行核对**从未执行**"
     "（正则匹配不了加粗的 `| **2** |`）⇒ 计数小节长期写 2/8/1/6 而实际 5/7/1/4，"
     "门禁却一直报「一致」；已修正正则 + 升级为 FAIL + **负向测试验证生效**",
     "OBSERVED（缺陷发现与负向测试）",
     "scripts/selfcheck.py; DEC-1102",
     "★★★ **「检查通过」只在检查器被负向测试验证过之后才有意义**；"
     "★ 其余 10 项检查是否存在同类假 PASS 尚未验证"),
    ("C579",
     "★ **H04 跨文档同步完成**：汇总报告标题 SUPPORTED_WEAK + 正文升级块（8 金属 D 序列、"
     "C6 峰、与 SF 并列关系、四条边界、两处修正）；计数小节同步为 5/7/1/4；"
     "**暴露盲区：门禁不检查「汇总报告状态 vs 判定表状态」的一致性**",
     "DERIVED（同步 + 盲区登记）",
     "outputs/H01_H17_CONSOLIDATED_REVIEW.md; DEC-1103",
     "★★ 当前分布：SUPPORTED_WEAK 5 / PARTIAL 1 / PENDING 7 / NOT_IDENT 4"),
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