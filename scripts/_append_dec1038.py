#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1038.py — 记录提交门禁（DEC-1038）+ 台账修订
============================================================
CALIBER_CARD
  C  Context      : DEC-1036/1037 建立了自检；本轮把自检 + 链接检查整合为**提交门禁脚本**。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 一条 DEC + 一条台账
  R  Reproduce    : python scripts/_append_dec1038.py
"""
import re

DEC = ("DEC-1038",
       "【★★★★★★ 提交门禁固化：`scripts/commit_gate.sh`（链接检查 + 一致性自检，"
       "任一 FAIL 即不得提交）】 "
       "**★ 内容**：①`scripts/check_doc_links.py`（仓库内路径引用有效性）；"
       "②`scripts/selfcheck.py`（11 项交叉引用一致性检查）。"
       "**★ 机制**：脚本以**退出码**判定，任一检查失败即整体非零 ⇒ "
       "**把「提交前必须通过」从流程约定变成可执行的门禁**。"
       "**★ 当前状态**：**PASS 11 / WARN 0 / FAIL 0**（链接检查 0 失效引用）。"
       "**★ 本轮自检在开发过程中反复发挥了作用**："
       "**每次我写入新 DEC 或修正引用后，自检都立即报出随之产生的不一致**"
       "（如「PROJECT_STATE 版本号落后」「覆盖最近 DEC 缺口」「新引用路径失效」），"
       "**这正是此前三轮静默失败未被发现的同一类问题** ⇒ "
       "**门禁把「写完就忘」的失败模式变成了即时可见的 FAIL**。"
       "**★ 自检同时抓出了真实的断链（DEC-1037）**："
       "DECISIONS.md 中 3 处引用指向 `outputs/c217/` 的 5 个文件，"
       "**但文件实际在 `outputs/c215_exec/`** ⇒ 已修正。",
       "scripts/commit_gate.sh",
       "★★★★★★ 已记录（2026-12-04）")

ROW = ("C517",
       "★ 提交门禁 `scripts/commit_gate.sh`（链接检查 + 11 项一致性自检，退出码判定）；"
       "当前 PASS 11 / WARN 0 / FAIL 0；自检在开发中反复即时报出不一致（含 3 处真实断链）",
       "DERIVED（机械门禁）",
       "scripts/commit_gate.sh; outputs/SELFCHECK_REPORT.md; DEC-1038",
       "★★ 把「提交前必须通过」从流程约定变为可执行门禁")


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
