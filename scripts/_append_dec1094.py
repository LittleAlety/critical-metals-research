#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1094.py — 记录 Liu 2021 正式登记 + 终态总表刷新（DEC-1094/1095）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 收尾动作：把 Liu 2021 登记为正式数据源，并把终态总表刷新到
                    包含最近五轮的全部新增证据。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账
  R  Reproduce    : python scripts/_append_dec1094.py
"""
import re

DECS = [
    ("DEC-1094",
     "【★★★★★★ Liu 2021 正式登记为本项目数据源（含记号与独立性标注）】 "
     "**★ 登记**：**Liu et al. 2021, RSC Adv. 11, 27969–27977**"
     "（Yaoyang Liu, Sheng Liu, Zhibin Liu, Chuang Zhao, Chunhui Li, Yu Zhou, "
     "Caishan Jiao, Yang Gao, Hui He, Shaowen Zhang；Harbin 组；"
     "开放获取，scihub 缓存文件名「A comparative study on the coordination…」）"
     "⇒ **数据**：Table 1 的 **30 个 D_Nd 点**（[L] = 0.024/0.072/0.12 M × "
     "[HNO₃] = 1/2/3/4/6 M × LI/LII），**全文本层提取（L2）**。"
     "**★ 记号（DEC-1068）**：Liu2021-LI = 本项目 Lᴵ（DMDODGA）；"
     "Liu2021-LII = 本项目 Lᴵᴵ（该文新合成）。"
     "**★ 独立性标注（必须随数据引用）**："
     "**LI 数据引自 Liu 2020 ⇒ 非独立；LII 为该文新测但同组 ⇒ 可能共享批次 ⇒ "
     "「同组复现」而非「独立复现」**。"
     "**★ 用途**：①本项目核心数据的同组内部一致性确认（Δlog ≤ 0.0011）；"
     "②LI/LII 比的酸度/浓度二维非单调性；③H07 的第二对确认。"
     "**★ 脚本**：`scripts/pe_g91_liu2021_verify.py`、`pe_g92_liu2021_analysis.py`；"
     "**产物**：`PLAN_E/g91_liu2021/`。",
     "PLAN_E/g91_liu2021/LIU2021_ANALYSIS.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1095",
     "【★★★★★★ 终态总表全面刷新：纳入最近五轮的全部新增证据】 "
     "**★ 本轮刷新把以下新增证据并入 `outputs/HYPOTHESIS_TERMINAL_TABLE.md`**："
     "**① H04**：Mowafy 2014 的**原文依据**（C4→C6 升、C6→C8 降、C8→C12 持平；"
     "正文排序 TBDGA > THDGA > TDDGA ≈ TODGA）+ 口径核对（Table 1 甲苯 vs Figure 4 正十二烷）；"
     "**② H07**：**第二对确认**（Liu 2021 的 LI/LII 峰值都在 3 M；C521+C569）；"
     "**③ H01**：表述限定（同一配体族内）+ 核心数据同组内部一致性确认（PE-G91）；"
     "**④ H08**：三处外部印证（Stamberga/Swami/Mowafy 的「不聚集」自述）+ 第四处 1:3 印证；"
     "**⑤ H12**：原文级自证（Swami 的「In contrast to this」）；"
     "**⑥ H14**：外部三相实例（Stamberga 配体 9）+ 方向性收敛；"
     "**⑦ H16**：表述限定（La–Sm 段）。"
     "**★ 终态分布（刷新后不变）**：SUPPORTED_WEAK **4**（H01/H06/H08/H15）、"
     "PARTIAL_DESCRIPTIVE **1**（H05）、PENDING **9**（H02/H03/H04/H06/H07/H10/H13/H14/H16）、"
     "**NOT_IDENTIFIABLE 4**（H09/H11/H12/H17）。"
     "**★ 证据等级结构**：每条判据标注 L1/L2 与独立性；"
     "**★ 全部引用经 `scripts/commit_gate.sh` 校验（11 项机械检查）**。",
     "outputs/HYPOTHESIS_TERMINAL_TABLE.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C570",
     "★ **Liu 2021 正式登记**：RSC Adv. 11, 27969–27977（Harbin 组，开放获取）；"
     "Table 1 的 30 个 D_Nd 点（全文本层提取，L2）；"
     "**记号**：Liu2021-LI = 本项目 Lᴵ、Liu2021-LII = 本项目 Lᴵᴵ；"
     "**独立性标注：LI 非独立（引自 Liu 2020）、LII 为同组复现**",
     "OBSERVED（登记记录）",
     "PLAN_E/g91_liu2021/LIU2021_ANALYSIS.md; DEC-1094",
     "★★ 数据引用时必须附带独立性标注"),
    ("C571",
     "★ **终态总表刷新**：纳入最近五轮的全部新增证据"
     "（H04 原文依据 / H07 第二对确认 / H01 限定+一致性 / H08 三处+一处印证 / "
     "H12 原文自证 / H14 外部实例+收敛 / H16 限定）；"
     "终态分布不变：SUPPORTED_WEAK 4 / PARTIAL_DESCRIPTIVE 1 / PENDING 9 / NOT_IDENTIFIABLE 4",
     "DERIVED（总表刷新）",
     "outputs/HYPOTHESIS_TERMINAL_TABLE.md; DEC-1095",
     "★★ 全部引用经 11 项机械门禁校验"),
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
