#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g216_week4_freeze_split.py — Week 4 ①：冻结来源级切分与哈希
=====================================================================================
CALIBER_CARD
  C  Context      : **Week 4 任务（`FOUR_WEEK_WORKPLAN.md`）**：
                    「**Freeze source-level split and hashes**; external prediction on untouched
                    sources/families **if enough exist**; independent clean-environment recomputation;
                    **re-grade UT01–UT07**. **Deliver: CPFE v2 candidate report and evidence matrix.**」
                    **★ 本脚本做第一项：冻结来源级切分与哈希。**
                    **★★ 关键判断**：「external prediction on untouched sources **if enough exist**」"
                    "**—— 条件是 `if enough exist`，而 Week 3 已证明：真正独立的同口径来源 = 0 个，
                    独立全序列 logD 来源 = 2 个。**
                    **⇒ 因此本脚本要做的是【冻结一个诚实但不可执行的切分】，并记录为什么不可执行。**
                    **★ 这与 1.0 的 U038「预注册 + 不可行声明」同构，
                    但 2.0 的要求更严格：要给出**哈希**，使冻结可验证。**
  A  Assumption   : ①**切分单位 = 来源**（不是数据行），因为 UT07 与外部预测都以来源为独立单位；
                    ②**冻结内容**：训练/测试集合、每个来源的数据文件 SHA256、冻结时间、
                      以及【不可执行的判定理由】；
                    ③**哈希算法**：SHA256（与包内 `hash_manifest.py` 一致）。
  L  Limitation   : ①冻结一个不可执行的切分仍有价值（将来数据到位即可执行）；
                    ②但绝不能说「已经做了外部预测」。
  I  Input        : 各来源数据文件
  B  Bounds       : 只读；输出冻结清单
  R  Reproduce    : python scripts/pe_g216_week4_freeze_split.py
"""
import csv
import hashlib
import io
import os
import time

OUT = 'PLAN_U_2_0/week4'

# 候选来源及其数据文件（用于哈希）
SOURCES = [
    dict(id='Gergoric2017', role='**训练（唯一有浓度序列的来源）**',
         file='PLAN_U/december_sprint/outputs_auditor/gregoric_absolute_d_B.csv',
         n_rows=73, full_series=False,
         note='单配体 TODGA、5 稀释剂 × 5 浓度 × 3 金属'),
    dict(id='Liu2022', role='**训练（全序列来源 A）**',
         file='PLAN_D/normalized/li_lii_table1.csv',
         n_rows=14, full_series=True,
         note='LI + LII，14 金属'),
    dict(id='Flores2022', role='**测试候选（全序列来源 B）**',
         file='PLAN_E/g99_osti_dga/fig2_logD.csv',
         n_rows=None, full_series=True,
         note='TODGA/DEHPDGA/DMDODGA，14 金属（同源 3 配体）'),
    dict(id='Zhao2025', role='**排除（与 Liu2022 同组同源）**',
         file='PLAN_U_2_0/PLAN_U_2_0_Evidence_Discovery_Package/data/source_registry.csv',
         n_rows=16, full_series=True,
         note='6 位共同作者 + 同机构 + 同通讯作者（DEC-1266）'),
    dict(id='Turgeon2023', role='**排除（同篇论文的估计参数，非实测 D）**',
         file='PLAN_U_2_0/PLAN_U_2_0_Evidence_Discovery_Package/data/curated/'
              'turgeon_2023_table1_equilibrium_constants.csv',
         n_rows=70, full_series=True,
         note='`data_status = reported_estimated_parameter`；5 个萃取剂全为酸性磷系'),
    dict(id='Belfqueh2024', role='**排除（全文未获取 + 1.6 M 乙酸不同体系）**',
         file='PLAN_U_2_0/PLAN_U_2_0_Evidence_Discovery_Package/data/curated/'
              'belfqueh_2024_table1_feed_composition.csv',
         n_rows=7, full_series=False,
         note='只有元数据+摘要；LOQ 表存在但未获取'),
    dict(id='Petraglia2026', role='**排除（变配体/变 A/O，非金属进料扰动）**',
         file='PLAN_U_2_0/PLAN_U_2_0_Evidence_Discovery_Package/data/curated/'
              'petraglia_2026_table12_D_SF.csv',
         n_rows=13, full_series=False,
         note='成分不均衡的多元进料'),
    dict(id='Salehi2025', role='**排除（仅 5 个轻稀土，非全序列）**',
         file='PLAN_U_2_0/week1/salehi_2025_extracted.csv',
         n_rows=12, full_series=False,
         note='La/Ce/Pr/Nd/Sm；12 个 SF'),
    dict(id='Thakur1993', role='**排除（单金属饱和 + Table 2 是理论推算）**',
         file='PLAN_U_2_0/week3/m4_acid_constraint.csv',
         n_rows=20, full_series=False,
         note='Table 1 单金属 Nd；Table 2 computed theoretically'),
    dict(id='Baldwin2018', role='**正交约束（非 D 数据，不进切分）**',
         file='PLAN_U_2_0/week1/orthogonal_evidence.csv',
         n_rows=10, full_series=False,
         note='LOC + 水共萃取 + DFT 外球'),
    dict(id='ORNL-DGA-2021', role='**正交约束（EXAFS，不进切分）**',
         file='PLAN_U_2_0/week2/ornl_exafs_constraints.csv',
         n_rows=4, full_series=False,
         note='CN(6,3,6,6)'),
    dict(id='Kajan2021', role='**排除（仅 log-log 斜率）**',
         file='PLAN_U/december_sprint/outputs_auditor/n3_vs_kajan.csv',
         n_rows=None, full_series=False,
         note='Eu/Am 斜率'),
]


def sha256_of(path):
    if not os.path.exists(path):
        return None
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ Week 4 ①：冻结来源级切分与哈希")
    print("=" * 100)

    print("\n【1】切分的可行性判定")
    print("=" * 100)
    print("""
  **★ Week 4 原文**：「external prediction on untouched sources/families **if enough exist**」
  **⇒ 条件是 `if enough exist`。**

  **★ 按 Week 3 的协调结果**：
  · **真正独立的同口径来源：0 个**（没有一个与 Gergoric 在酸+稀释剂+相比上同口径）；
  · **独立的全序列 logD 来源：2 个**（Liu2022、Flores2022），但条件不同。

  **★★ ⇒ 「enough」的答案是【不够】**：
  **外部预测要求「训练集 + 完全未参与的测试来源」，且测试来源要**足够多**才能区分
  「模型误差」与「来源效应」。**
  **2 个来源做留一 ⇒ 训练集只剩 1 个 ⇒ 无法区分来源效应（DEC-1260/1276）。**

  **⇒ 因此本脚本冻结的是一个【诚实但不可执行】的切分。**
""")

    # ---------- 计算哈希 ----------
    print("\n【2】来源清单与数据文件哈希")
    print("=" * 100)
    ts = time.strftime('%Y-%m-%dT%H:%M:%S%z')
    print("\n  冻结时间：%s" % ts)
    print("\n  %-18s %-46s %-12s %s"
          % ("来源", "角色", "SHA256 前 16", "行数"))
    rows = []
    for s in SOURCES:
        h = sha256_of(s['file'])
        hs = (h[:16] + '…') if h else '**文件缺失**'
        print("  %-18s %-46s %-12s %s"
              % (s['id'], s['role'][:44], hs, s['n_rows'] if s['n_rows'] else '?'))
        rows.append(dict(id=s['id'], role=s['role'].replace('**', ''),
                         file=s['file'], sha256=h or 'MISSING',
                         n_rows=s['n_rows'], full_series=s['full_series'],
                         note=s['note']))

    # ---------- 切分方案 ----------
    print("\n" + "=" * 100)
    print("【3】冻结的切分方案（不可执行，仅预注册）")
    print("=" * 100)
    print("""
  | 角色 | 来源 | 理由 |
  |---|---|---|
  | **训练** | Gergoric2017 | **唯一有浓度序列** ⇒ 唯一能识别 M0–M3 的来源 |
  | **训练** | Liu2022 | 全序列 A |
  | **测试** | Flores2022 | 全序列 B（唯一未被训练使用过的全序列来源）|
  | **禁止进入** | Zhao2025（同源）、Turgeon2023（估计参数）、Thakur1993（单金属）、
    Belfqueh2024（体系不同）、Salehi2025（非全序列）、Kajan2021（仅斜率）、
    Petraglia2026（非进料扰动）、Zhang2020（二手综述）| 各自理由见上表 |

  **★★ 为什么【不可执行】—— 三个理由，缺一不可**：
  **① 测试集成只有 1 个来源（Flores2022） ⇒ 任何「预测误差」都无法区分
     「模型不好」与「Flores 恰好特殊」；**
  **② 训练集里的 Gergoric（浓度序列）与 Liu2022（全序列）**条件不同**
     （3 M HNO₃ + 5 稀释剂 vs LI/LII + HCl 系）⇒ 训练本身就混了口径；**
  **③ 没有任何来源同时具备「浓度序列」与「全序列」**
     ⇒ **无法同时检验「浓度响应」与「镧系序列」两类预测。**
""")

    # ---------- 写文件 ----------
    fp = os.path.join(OUT, 'frozen_split.csv')
    with io.open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['source_id', 'role', 'file', 'sha256', 'n_rows',
                    'full_series', 'note'])
        for r in rows:
            w.writerow([r['id'], r['role'], r['file'], r['sha256'],
                        r['n_rows'] if r['n_rows'] else '', r['full_series'],
                        r['note']])
    print("\n-> %s" % fp)

    md = os.path.join(OUT, 'FROZEN_SPLIT_DECLARED.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# Week 4 ①：冻结的来源级切分（预注册，不可执行）\n\n")
        W("**生成**：`scripts/pe_g216_week4_freeze_split.py`\n")
        W("**冻结时间**：%s\n\n---\n\n" % ts)
        W("## 一、可行性判定\n\n")
        W("**Week 4 原文**：「external prediction on untouched sources/families **if enough exist**」\n\n")
        W("**★ 按 Week 3 的结果**：真正独立的同口径来源 **0 个**；独立全序列 logD 来源 **2 个**。\n\n")
        W("**⇒ 「enough」的答案是【不够】。**\n\n")
        W("## 二、来源清单与哈希\n\n")
        W("| 来源 | 角色 | SHA256（前 16）| 全序列 |\n|---|---|---|---|\n")
        for r in rows:
            hs = (r['sha256'][:16] + '…') if r['sha256'] != 'MISSING' else '**MISSING**'
            W("| %s | %s | `%s` | %s |\n"
              % (r['id'], r['role'], hs, '✓' if r['full_series'] else '✗'))
        W("\n**完整哈希见 `frozen_split.csv`。**\n\n")
        W("## 三、冻结的切分方案\n\n")
        W("| 角色 | 来源 |\n|---|---|\n")
        W("| **训练** | Gergoric2017（唯一有浓度序列）+ Liu2022（全序列 A）|\n")
        W("| **测试** | Flores2022（全序列 B）|\n")
        W("| **禁止进入** | Zhao2025、Turgeon2023、Thakur1993、Belfqueh2024、Salehi2025、Kajan2021、Petraglia2026、Zhang2020 |\n\n")
        W("## 四、为什么不可执行（三个理由）\n\n")
        W("1. **测试集只有 1 个来源** ⇒ 无法区分「模型不好」与「Flores 恰好特殊」；\n")
        W("2. **训练集内部条件不同**（Gergoric 是 3 M HNO₃ + 5 稀释剂；Liu 是 LI/LII + HCl 系）⇒ 训练就混了口径；\n")
        W("3. **没有任何来源同时具备「浓度序列」与「全序列」** ⇒ 无法同时检验两类预测。\n\n")
        W("## 五、这个冻结有什么价值\n\n")
        W("**它是一个【可验证的预注册】**：将来若有新来源，只需按此表加入测试集即可执行，\n")
        W("无需重新决定切分方式（避免事后选择偏倚）。\n\n")
        W("**但绝不能声称「已做外部预测」。**\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())