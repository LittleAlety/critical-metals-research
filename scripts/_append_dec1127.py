#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1127.py — 记录核心文件 §二 的五层证据重写（DEC-1127/1128）+ 台账
============================================================
CALIBER_CARD
  C  Context      : CORE_FINDINGS.md 的 §二 仍是旧「四次观察」版本，
                    与实际证据（五层结构）严重脱节 ⇒ 本轮重写并同步 H08。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账
  R  Reproduce    : python scripts/_append_dec1127.py
"""
import re

DECS = [
    ("DEC-1127",
     "【★★★★★★ ★★ `CORE_FINDINGS.md` 的 §二 重写：「统一结论」由【四次定性观察】"
     "升级为【五层证据结构】（361→483 行）】 "
     "**★ 动机**：核心成果文件是**主要交付物**，而它的 §二 仍是旧版本，"
     "**与 PE-G99~G115 取得的证据严重脱节**。"
     "**★ 新 §二 的结构（七小节）**："
     "**2.1 层一：四次定性观察**（保留，并**新增「层一的局限」**："
     "四次观察各自都有多维同时变化 ⇒ 只能证明「不是单变量函数」，不能定位是哪个维度）；"
     "**2.2 层二：两个单变量隔离**（酸根 = Narita 2013；稀释剂 = Kajan 2021 的 n 1.52×）"
     "—— **强度远高于层一：可归因**；"
     "**2.3 层三：实测的二阶交互**（Gergoric 2017 的 5×5 矩阵：**Solvent70 第1→第5、"
     "Toluene 第5→第1**；17/40 反转、9 个超不确定度）—— **最强的一条证据**；"
     "**2.4 层四：化学计量不是结构常数**（n 2.43→3.70；金属依赖性随稀释剂出现/消失；"
     "含三处「不聚集」前提的外部印证与最终立场）；"
     "**2.5 层五：形式化支持的分层效力**（L1 确定性 / L2 无功效 / L3 做不到）；"
     "**2.6 三条统计纪律 → 四条**（**新增「报告 ΔH/ΔS 前必须查焓熵补偿」**，r=+0.997 的教训）；"
     "**2.7 这条结论不意味着什么**（保留四条，**新增「层三的二阶交互不可外推到本项目体系」**"
     "—— Gergoric 是 NdFeB 真实料液）。"
     "**★ 同时更新 §〇（一句话结论后加五层表）与 §八（第 1 条改引层三的最强证据）**，"
     "确保全文无残留的「四次独立观察」过期表述（已核验为 0）。",
     "outputs/CORE_FINDINGS.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1128",
     "【★★★★★ H08 的终态条目同步更新（DEC-1117 的执行）】 "
     "**★ 更新内容**：在 `HYPOTHESIS_TERMINAL_TABLE.md` 的 H08 条目中补入："
     "**① 三处「不聚集」前提的外部印证**（Stamberga 2020 / Swami 2018 / Mowafy 2014，"
     "含 Mowafy 附带的「活度系数近 1」限定）；"
     "**② n 不是结构常数**（Kajan 2021：1.52×；金属依赖性随稀释剂出现/消失，"
     "烷烃 +0.02 vs 仲醇 +0.35）；"
     "**③ 最终立场**：**n 只能作为「该介质下的表观化学计量」，不可跨介质迁移**；"
     "**④ 但 H08 的核心不受损** —— 其断言是「物种分布随条件改变」，"
     "而 n 从 2.43 到 3.70 正是该点的标志。"
     "**★ 同时把缺口表述加强**：原先写「n 与选择性只解释 31%」，"
     "现补「**且 n 本身非结构常数 ⇒ 该映射更难成立**」。",
     "outputs/HYPOTHESIS_TERMINAL_TABLE.md",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C602",
     "★ **CORE_FINDINGS.md §二 重写为五层证据结构**（361→483 行）："
     "层一四次定性观察（+局限）/ 层二两个单变量隔离 / **层三实测二阶交互（最强）** / "
     "层四化学计量非恒定 / 层五形式化效力；统计纪律 3→4 条（新增焓熵补偿检查）；"
     "边界新增「层三不可外推」；§〇 与 §八 同步，全文无残留过期表述",
     "DERIVED（成果文件重写）",
     "outputs/CORE_FINDINGS.md; DEC-1127",
     "★★ 核心交付物与实际证据重新对齐"),
    ("C603",
     "★ **H08 终态条目同步**：补入三处「不聚集」外部印证、n 非结构常数（1.52× + 金属依赖性）、"
     "最终立场（n 只能作表观化学计量）、以及「H08 核心不受损」的说明；"
     "缺口加强为「n 与选择性映射更难成立」",
     "DERIVED（终态表同步）",
     "outputs/HYPOTHESIS_TERMINAL_TABLE.md; DEC-1128",
     "★★ DEC-1117 的执行"),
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