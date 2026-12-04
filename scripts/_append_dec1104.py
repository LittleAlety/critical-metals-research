#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1104.py — 记录门禁负向测试（DEC-1104/1105）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 对门禁 11 项检查逐项做负向测试（PE-G98），
                    结果 9 项可测全部正确阻断、2 项非门禁、并修复 1 项「只 WARN」缺陷。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账
  R  Reproduce    : python scripts/_append_dec1104.py
"""
import re

DECS = [
    ("DEC-1104",
     "【★★★★★★ ★★★ ★★ 门禁 11 项检查的**逐项负向测试**完成："
     "**9 项可测全部正确阻断提交、2 项确认为非门禁·信息项**】 "
     "**★ 方法（`scripts/pe_g98_negative_test.py`）**：**对每项检查注入一个已知缺陷** "
     "（删一条 DEC 行 / 删一条台账行 / 改版本号 / 抹掉最近 DEC / 删一个假说条目 / "
     "改计数 / 加一条不存在的路径引用 / 抹掉 H13 / 抹掉 DEC-1016+DEC-1029），"
     "**断言该项必须报 FAIL**；**每项测试后立即恢复文件并校验字节一致**，"
     "**最后再跑一次全绿校验**（防止测试本身破坏仓库）。"
     "**★ 结果（第一轮曾误判，见下）**："
     "| 检查项 | 结论 |"
     "|---|---|"
     "| DEC 编号连续性 | **OK**（缺口 [500] → FAIL）|"
     "| 台账编号连续性 | **OK**（缺口 [300] → FAIL）|"
     "| PROJECT_STATE 版本号 | **OK**（写 DEC-1080 vs 最新 1103 → FAIL）|"
     "| PROJECT_STATE 覆盖最近 DEC | **OK**（未提及 DEC-1102/1103 → FAIL）|"
     "| 汇总报告覆盖全部假说 | **OK**（缺 H17 → FAIL）|"
     "| 汇总报告判定计数行 | **OK**（5 改 8 → FAIL）|"
     "| DEC 引用的路径存在 | **OK**（不存在路径 → FAIL）|"
     "| **判定表覆盖全部假说** | **OK（★ 修复后）**（未提及 H13 → **原只 WARN，已升级 FAIL**）|"
     "| 关键纪律已登记 | **OK**（抹掉 DEC-1016/1029 → FAIL）|"
     "**★ 两项确认为非门禁**（按设计只能 WARN、**不可能阻断提交**）："
     "**① 台账撤销标记**（`PASS if ≤6 else WARN`）；"
     "**② 判定表最新更新块**（未识别 PE-G 编号时只 WARN）"
     "⇒ **已在输出中显式标注「非门禁·信息项」**，避免与真正的门禁混淆。"
     "**★ ⇒ 结论：11 项检查 = 9 项真门禁 + 2 项信息项；"
     "9 项真门禁全部通过负向测试。**",
     "scripts/pe_g98_negative_test.py",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1105",
     "【★★★★★★ ★★ 负向测试过程中的**三次自我纠错** —— 若不纠错就会误判检查器】 "
     "**★ 第一轮结果曾是「OK 6 / WEAK 2 / SKIP 1」**，我一度准备据此判定"
     "「2 项检查不可靠」。**逐一回查后发现三项都是我的注入器缺陷，不是检查器缺陷**："
     "**① DEC 编号连续性 SKIP** —— 我用锚点 `| DEC-0500 |`，"
     "但**DECISIONS 的行格式是 `| DEC-500 |`（3 位数不带前导零）** ⇒ 锚点根本没匹配。"
     "**② 判定表覆盖全部假说 WEAK** —— 该检查看的是「H13 是否在 PCR 文本中出现过」，"
     "而我**只替换了第一处**（共 6 处）⇒ 检查器正确地仍认为存在。"
     "**★ 进一步发现**：即使用 `re.sub(r'\\bH13\\b', ...)` 仍只替换 4/6 处 —— "
     "**因为 CJK 字符也算 `\\w`，中文旁的 `H13` 不构成词边界** "
     "⇒ **改用 `str.replace` 后才全部替换**。"
     "**③ 关键纪律已登记 WEAK** —— 该检查读的是 **DECISIONS.md**，"
     "而我注入到了 `PLAN_C_COMPLETION_REPORT.md` ⇒ **注入目标错了文件**。"
     "**★ ⇒ 教训（本轮最重要的一条）**：**负向测试失败时，"
     "首先要怀疑「测试本身」，而不是「被测对象」** —— "
     "与 DEC-1065（离群点先查输入）同族；"
     "**若不是逐一回查，我会基于错误测试得出「门禁有 2 项不可靠」的错误结论。**",
     "PLAN_E/g98_negative_test/NEGATIVE_TEST_REPORT.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C580",
     "★ **门禁 11 项检查的负向测试完成**：**9 项可测全部正确阻断提交**、"
     "**2 项确认为非门禁·信息项**（台账撤销标记 / 判定表最新更新块，"
     "按设计只能 WARN）；过程中修复 1 项「只 WARN 不阻断」缺陷"
     "（判定表覆盖全部假说，已升级 FAIL）；**恢复后全绿校验通过**",
     "OBSERVED（逐项注入缺陷 + 恢复校验）",
     "scripts/pe_g98_negative_test.py; DEC-1104",
     "★★★ 11 项 = 9 项真门禁（全部通过负向测试）+ 2 项信息项"),
    ("C581",
     "★ **负向测试中的三次自我纠错**：①DEC 行格式为 `| DEC-500 |`（无前导零）；"
     "②`\\bH13\\b` 因 CJK 算 `\\w` 只替换 4/6 处；③关键纪律检查读 DECISIONS.md 而我注入到 PLAN_C；"
     "**⇒ 负向测试失败时先怀疑测试本身，而不是被测对象**（DEC-1065 同族）",
     "DERIVED（纠错记录）",
     "PLAN_E/g98_negative_test/NEGATIVE_TEST_REPORT.md; DEC-1105",
     "★★ 若不纠错会误判「门禁有 2 项不可靠」"),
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