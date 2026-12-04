#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1174.py — 十二月冲刺包的 agent team 编排（DEC-1174/1175）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 用户指示「使用 agent team 完成该包的持续进行」。
                    包 = PLAN_U_December_Sprint_Package.zip（U030–U039，五周计划）。
                    本轮把 7 名队员全部派出，形成 6 条并行战线。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账
  R  Reproduce    : python scripts/_append_dec1174.py
"""
import re

DECS = [
    ("DEC-1174",
     "【★★★★★★ ★★★ 十二月冲刺包的 **agent team 编排**：7 名队员、6 条并行战线，"
     "**关键路径 = U030 双人数字化**】 "
     "**★ 包的状态**：`PLAN_U_December_Sprint_Package.zip`（65 条目，解压 49 个源文件，"
     "**47/47 sha256 一致**，**8/8 测试通过**）已并入 `PLAN_U/december_sprint/`。"
     "**★ 编排原则**（基于包内 RUNBOOK 的「总执行顺序」）："
     "**「先冻结规范，再并行提取；先数据准入，再拟合；先锁定模型，再解 Blind 外部测试」** "
     "⇒ **本轮只做 Week 1（U030/U031）+ 可并行的理论自检（U032 求解器/U033 UT03/U034 UT02/U035 UT06）**，"
     "**不启动拟合、不解盲外部测试集**。"
     "**★ 六条战线与分工**："
     "**① U030-A（t27，table-extractor）**：Gergoric Fig.3 数字化 → `outputs/`；"
     "**② U030-B（t28，figure-extractor）**：**独立**第二人重读 → `outputs_auditor/`；"
     "**③ U031（t29，identity-curator）**：来源注册 + 实验注册 + **单位换算审计** + 数据字典（含 `D?` 类别）；"
     "**④ U033（statistician）**：UT03 峰值审计（用已有 50 个 SF，含保守误差判据）；"
     "**⑤ U034（independent-auditor）**：UT02 低维曲线（SVD + **按来源留出**）+ **独立复核 H02 的同分子式组**；"
     "**⑥ U032（qm-conformer）**：M1 求解器 + **5 项极限测试** + **Jacobian 可辨识性预检**（不拟合）；"
     "**⑦ U035（literature-scout）**：UT06 下界的**不确定性传播 + 情景网格**"
     "（遵守「不制造置信区间」红线）。"
     "**★ 关键设计：U030 必须是双人独立** —— 因为本项目在 PLAN_D 的 D01 上已经栽过一次"
     "（单人数字化 57 点，采样列全错、读到拟合线本身，形成循环测量，整批作废）⇒ "
     "**双人的价值不是互相印证，而是暴露各自的系统性偏差**。",
     "PLAN_U/december_sprint/docs/01_EXECUTION_RUNBOOK.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1175",
     "【★★★★★★ ★★ **本轮对每条战线都预设了「防重复犯错」的具体指令** —— 因为本项目已累积 8 类反复错误】 "
     "**★ 逐条对应（这是本轮编排的核心方法）**："
     "**① D01 的循环测量（DEC-908）** ⇒ 给 U030-A/B 都写了「**必须先独立测定数据点像素列，"
     "不得用假设浓度序列反推 x 位置**」；"
     "**② 零自由度检查（DEC-1102/1156/1157/1168/1172，共 5 次）** ⇒ 给 U033 写了"
     "「**保守判据：峰值取 SF_peak−err、两侧取 SF_side+err，若 P≤0 则该峰在不确定度内不成立**」；"
     "**③ 同源重复计数（DEC-1138「同物被当成两对」）** ⇒ 给 U031 写了"
     "「**independence_group 是本任务的核心价值**」，并列出两次已发生的实例；"
     "**④ 跨口径拼接（DEC-024 同族）** ⇒ 给 U035 写了「**不得把输入传播的分位数称为 95% 置信区间**」；"
     "**⑤ 拟合改善 ≠ 机制成立（包内红线）** ⇒ 给 U032 写了「**先做求解器与极限测试，不要拟合**」，"
     "并明确「不得声称拟合改善说明机制成立」；"
     "**⑥ 把伪影当物理（DEC-1164→1170 的撤回）** ⇒ 给 U033 写了「**把峰与高浓度下降分开**」；"
     "**⑦ PCA 低维 ≠ 物理机制（包内「响应秩不等于物种数」）** ⇒ 给 U034 写了"
     "「**不得把 PCA 低维当物理发现，若只有 2–3 个来源则如实写「低维是数据太少的必然」**」；"
     "**⑧ 单人独立性的自我欺骗** ⇒ 给 U034 写了「**独立复算 DEC-875 的 PC03 结论，不要直接引用**」。"
     "**★ ⇒ 编排的实质不是「分活」，而是「把已知的错误模式预先编码进每份简报」。**",
     "PLAN_U/december_sprint/",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C649",
     "★★★ **十二月冲刺包已并入并通过完整性校验**：65 条目 → 解压 49 源文件，"
     "**47/47 sha256 一致**，**8/8 测试通过**（含 test_ppm_is_not_lod、test_rank_one、"
     "test_ligand_balance_closes）；`censored_likelihood_placeholder` 故意 raise NotImplementedError "
     "（设计正确：未知报告规则时不得编造删失模型）",
     "OBSERVED（解压 + 哈希 + 手工执行测试）",
     "PLAN_U/december_sprint/MANIFEST.sha256; DEC-1174",
     "★★ 包本身干净"),
    ("C650",
     "★★★ **7 名队员、6 条并行战线已派出**：U030-A（tab）/ U030-B（fig，独立）/ U031（ident）/"
     "U033（stat）/ U034（aud，含 H02 独立复核）/ U032（qm，求解器+极限测试）/ U035（lit，UT06 传播）；"
     "**按 RUNBOOK「先数据准入再拟合」只做 Week 1 + 理论自检，不启动拟合、不解盲**；"
     "**★ 每份简报都预先把一个已知错误模式编码进去（8 类对应 8 条指令）** ⇒ "
     "**编排的实质是把已犯过的错误变成流程约束**",
     "DERIVED（编排决策）",
     "PLAN_U/december_sprint/; DEC-1174/1175",
     "★★ 双人独立数字化是针对 D01 教训的直接设计"),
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