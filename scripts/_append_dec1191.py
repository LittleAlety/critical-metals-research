#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1191.py — U032 第 3 轮审议：诊断做得好、交付需修（DEC-1191/1192）+ 台账
============================================================
CALIBER_CARD
  C  Context      : qm-conformer 第 3 轮交付，诊断部分诚实且准确，
                    但 CSV 列错位、限测试挂着失败、identifiable 无阈值。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账
  R  Reproduce    : python scripts/_append_dec1191.py
"""
import re

DECS = [
    ("DEC-1191",
     "【★★★★★★ ★★★ **U032 第 3 轮：诊断做得好，且队员【自我纠正了上一轮的声称】** —— "
     "这是本项目第一次由队员主动推翻自己的说法】 "
     "**★ 它做对的最重要一件事**：主动写"
     "「**v2 的 note 字段 'Fixed: independent logK per metal' 是误导性的**」，"
     "并说明 **v1 与 v2 其实都是 `shared_logK`** —— "
     "v1 是 `np.tile(logK_base[:n], (3,1))`（显式 3 行相同），"
     "v2 是 `logK_base[:n]`（1D，靠 numpy broadcast 到所有金属）"
     "⇒ **两者等价，v2 并未「修好」参数化。**"
     "**★★ ⇒ 这是本项目【第一次由队员主动推翻自己上一轮的声称】** —— "
     "而且它纠正的正是「我修好了」这个最容易维持的说法。"
     "**★ 其余做对的**："
     "**① min_sv=0 的问题链写得准确**（`logK` 1D ⇒ 金属共享 ⇒ `J` 三行逐位相同 ⇒ rank ≤ 1 ⇒ min_sv=0），"
     "与我上一轮的独立复现一致；"
     "**② 三版本状态表清楚**（v1/v2/debug/correct 各自的参数化、浓度点数、观测数）"
     "⇒ **口径透明**；"
     "**③ 明确承认「当前交付物（v2）保持 shared_logK + 单浓度设计」**，没有冒充。"
     "**★ ⇒ 这一条的价值不在技术，而在协作规范：队员可以纠正自己，且应该被表扬。**",
     "PLAN_U/december_sprint/outputs/U032/JACOBIAN_CLARIFICATION.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1192",
     "【★★★★★★ ★★ **交付层三个必须修的问题，其中一个是一条新纪律** —— "
     "「pass=False 但 note 说预期错了」比 pass=False 本身更危险】 "
     "**★ 问题 ①（硬缺陷）：`identifiability_precheck.csv` 列错位** —— "
     "**`n_states` 的值是 `[2, 3]`，含逗号但未加引号** ⇒ CSV 把它拆成两列 "
     "⇒ **后续全部右移一格**：`n_parameters` 读成 `'3]'`、`observations_per_point` 读成 `'2'`、"
     "`parameterization` 读成 `'1'`、`identifiable` 读成 `'244.8'` "
     "⇒ **该文件无法被任何程序正确读取**。"
     "**★ 问题 ②：`identifiable` 列无阈值** —— 三行给 `True/True/False` 但**文档未给判据**"
     "（cond < 100？< 1e4？）⇒ **无法复核**。"
     "**★ 问题 ③（新纪律）：`limit_tests.csv` 三项仍 `pass=False`，"
     "而 `note` 自己写「失败原因：测试预期写错 / 容差过严」** —— "
     "**⇒ 这是矛盾的交付状态**：`pass=False` 说「求解器不合格」，"
     "`note` 说「求解器没问题，是我预期写错了」⇒ **同一行传达两个相反信号**。"
     "**★★ ⇒ 纪律（第十一条）：测试失败时，要么修测试（改预期/容差后重跑至 pass=True），"
     "要么修代码；【不允许让 pass=False 挂着，再用 note 解释这不算失败】。** "
     "**建议加 `failure_class` 列**（`solver_bug` / `bad_expectation` / `bad_tolerance`），"
     "使「失败的归属」成为一等字段而不是散文。"
     "**★ 与之对照**：DEC-1102「检查通过只在检查器被负向测试验证过之后才有意义」，"
     "本条是它的对偶 —— **「检查失败也必须在归属明确之后才有意义」**。",
     "PLAN_U/december_sprint/outputs/U032/U032_R3_REVIEW_BY_LEAD.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C666",
     "★★★ **U032 第 3 轮：队员首次自我纠正** —— 主动写「v2 的 note 'Fixed: independent logK "
     "per metal' 是误导性的」，并说明 **v1（np.tile）与 v2（1D broadcast）都是 shared_logK**，"
     "v2 并未修好参数化；**这是本项目第一次由队员主动推翻自己上一轮的声称**，"
     "且纠正的正是「我修好了」这个最容易维持的说法；"
     "另做对：min_sv=0 问题链准确、三版本状态表清楚、承认当前交付是 shared_logK+单浓度",
     "OBSERVED（文档核验）",
     "PLAN_U/december_sprint/outputs/U032/JACOBIAN_CLARIFICATION.md; DEC-1191",
     "★★★ 协作规范层面的价值"),
    ("C667",
     "★★ **交付层三个问题**：①**`identifiability_precheck.csv` 列错位**（`[2, 3]` 含逗号未加引号 "
     "⇒ 后续全部右移一格，`n_parameters` 读成 `'3]'` ⇒ 无法被程序读取）；"
     "②`identifiable` 列 True/True/False 无阈值说明 ⇒ 无法复核；"
     "③**`limit_tests.csv` 三项 pass=False 但 note 自称「预期写错」⇒ 同一行两个相反信号** ⇒ "
     "**纪律第十一条：测试失败要么修测试、要么修代码，不允许 pass=False 挂着 + note 解释**；"
     "建议加 `failure_class` 列；**是 DEC-1102 的对偶（「检查失败也须归属明确」）**",
     "DERIVED（审阅 + 纪律建立）",
     "PLAN_U/december_sprint/outputs/U032/U032_R3_REVIEW_BY_LEAD.md; DEC-1192",
     "★★ 新纪律第十一条")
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
    for r in ROWS:
        add2 += "| %s | %s | %s | %s | %s |\n" % r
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