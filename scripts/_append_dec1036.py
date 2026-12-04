#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1036.py — 记录自检脚本与它抓出的真实失效引用（DEC-1036/1037）
============================================================
CALIBER_CARD
  C  Context      : 本项目连续三轮出现「记录已写入 DECISIONS 但 PROJECT_STATE 未同步」的
                    静默失败，本轮建立自动自检以防复发，并用它抓出真实失效引用。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账 + 判定表（不变）
  R  Reproduce    : python scripts/_append_dec1036.py
"""
import re

DECS = [
    ("DEC-1036",
     "【★★★★★★ 建立本项目的**交叉引用一致性自检**（`scripts/selfcheck.py`），"
     "并作为提交前的强制门禁】 "
     "**★ 动机**：本项目在 2026-12-04 连续三轮出现「**DECISIONS 已写入、"
     "但 PROJECT_STATE / 汇总报告未同步**」的**静默失败** —— "
     "锚点文本不匹配时脚本**不报错也不插入**，而我当时**没有验证插入是否生效**。"
     "**★ 自检覆盖 10 项可机械判定的一致性**："
     "**① DEC 编号连续性**（1035 条，无缺口）；"
     "**② 台账编号连续性**（514 条，无缺口）；"
     "**③ 台账撤销标记数**（WITHDRAWN 计数，防「撤销被悄悄删掉」）；"
     "**④ PROJECT_STATE 的版本号 == DECISIONS 的最大编号**；"
     "**⑤ PROJECT_STATE 是否提及最近 12 条 DEC**（★ 直接针对上述三轮静默失败）；"
     "**⑥ 汇总报告是否覆盖全部 17 个假说**；"
     "**⑦ 判定表的最新更新块**；"
     "**⑧ DEC 引用的路径是否存在**（含花括号集合引用与通配符的处理规则）；"
     "**⑨ 判定表是否覆盖全部假说**；"
     "**⑩ 关键纪律是否在册**（DEC-1016 总组成判据、DEC-1029 结构图核验）。"
     "**★ 门禁规则**：**任何 FAIL 都必须修复后才允许提交**（脚本以退出码返回）。"
     "**★ 边界**：本检查只覆盖**可机械判定**的一致性，**不覆盖语义正确性** —— "
     "后者仍依赖各提取脚本的**自校验**（反标定残差、Table 1 复现）与 `check_doc_links.py`。",
     "scripts/selfcheck.py",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1037",
     "【★★★★★★ ★ 自检抓出的真实失效引用：DECISIONS.md 中 3 处路径的目录写错（c217 → c215_exec）】 "
     "**★ 自检首次运行时报告 30 处路径缺失，逐一追查后区分出真伪**："
     "**真失效（已修正）**：DECISIONS.md 中有 3 处引用指向 **`outputs/c217/`** 下的"
     "**C217_LA_REPORT.md、C217_LBC_REPORT.md、LA_RESULT.json、LB_RESULT.json、"
     "LA_SINGLE_SOURCE.csv**，**但这 5 个文件实际全部位于 `outputs/c215_exec/`** "
     "⇒ **目录写错 ⇒ 全部断链**；"
     "已改为正确目录。**★ 假阳性（已通过改进自检规则排除）**："
     "**① 裸文件名**（如 `DOE_PROPOSAL.md`）是同目录引用，位置取决于所在章节 ⇒ 不可机械判定；"
     "**② 通配符**（`outputs/c218/*.md`、`outputs/p04/db/*.csv`）⇒ 合法；"
     "**③ 带 §节号或中文说明的引用**（`PLAN_C/...md §三`）⇒ 需剥离后判定。"
     "**★ 修正后的自检结果**：**PASS 10 / WARN 1 / FAIL 0**，"
     "**315 条可机械判定的路径全部存在**（另有 42 条因含通配符/多路径/说明文字而跳过）。"
     "**★ 这说明本项目此前一直存在未被发现的断链** —— "
     "**自检把「记录完整性」从人工记忆变成了可执行的门禁**。",
     "outputs/SELFCHECK_REPORT.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C515",
     "★ 本项目交叉引用一致性自检（`scripts/selfcheck.py`，10 项检查）："
     "DEC 编号连续（1035）、台账编号连续（514）、撤销标记计数、PROJECT_STATE 版本号一致、"
     "PROJECT_STATE 覆盖最近 12 条 DEC、汇总报告覆盖 17 假说、判定表最新块、"
     "DEC 路径存在（315 条）、判定表覆盖假说、关键纪律在册",
     "DERIVED（机械检查）",
     "scripts/selfcheck.py; outputs/SELFCHECK_REPORT.md; DEC-1036",
     "★★ 提交前门禁：任何 FAIL 必须修复"),
    ("C516",
     "★ 自检抓出的真实断链：DECISIONS.md 中 3 处引用指向 `outputs/c217/` 的 5 个文件，"
     "**但这些文件实际在 `outputs/c215_exec/`** ⇒ 目录写错导致全部断链（已修正）",
     "OBSERVED（文件系统核查）",
     "outputs/SELFCHECK_REPORT.md; DEC-1037",
     "★★ 说明本项目此前存在未被发现的断链；自检把「记录完整性」变成可执行门禁"),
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
