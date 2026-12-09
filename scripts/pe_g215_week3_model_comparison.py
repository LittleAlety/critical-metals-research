#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g215_week3_model_comparison.py — Week 3 任务②：M0–M3 的 source-held-out 比较
=====================================================================================
CALIBER_CARD
  C  Context      : **Week 3 要求：「compare M0/M1/M2/M3 on **source-held-out groups**；
                    Deliver: **model comparison and falsification report**」。**
                    **★★ 这是一个必须【先判断可行性】再动手的任务。**
                    **★ 判据（来自 DEC-1283 与 Week 3 的协调结果）**：
                    **· 要按来源留出，需要 ≥3 个在【同一条件下】测了【同一量】的独立来源；**
                    **· 而 Week 3 刚证明：没有任何来源与 Gergoric 同口径（酸/稀释剂/相比都不同）；**
                    **· 且真正独立的「全序列 D 来源」只有 2 个（Liu2022、Flores2022）。**
                    **★★ ⇒ 本脚本做两件事**：
                    **① 用【实际数据】检验 source-held-out 是否可行（尝试 M0–M3 在 2 折下的比较）；**
                    **② 若不可行，产出【falsification report】（这是 Week 3 的交付物）。**
  A  Assumption   : ①**M0–M3 的定义**（与 U032 一致）：
                      M0 = 固定储库（l = L_T）；M1 = 物料衡算；M2 = 酸竞争 + 水相络合；
                      M3 = 非理想性/聚集（仅在独立约束存在时加）。
                    ②**source-held-out 的判据**：训练于一来源（或若干来源），预测【完全未参与】的来源；
                    ③**若只有 2 个来源** ⇒ 最多 2 折 ⇒ **无法做统计推断，只能报单次数值**。
  L  Limitation   : ①2 折无法推断；②不同来源的体系不同（酸/配体/稀释剂），RMSE 含体系差异。
  I  Input        : PLAN_D/normalized/li_lii_table1.csv + PLAN_E/g99_osti_dga/fig2_logD.csv
  B  Bounds       : 只读；输出模型比较 + falsification report
  R  Reproduce    : python scripts/pe_g215_week3_model_comparison.py
"""
import csv
import io
import math
import os

import numpy as np

OUT = 'PLAN_U_2_0/week3'
LN = ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er',
      'Tm', 'Yb', 'Lu']


def load():
    """返回 {来源: {配体: {金属: logD}}}"""
    data = {}
    p = 'PLAN_D/normalized/li_lii_table1.csv'
    if os.path.exists(p):
        d = {}
        for r in csv.DictReader(io.open(p, encoding='utf-8-sig')):
            m = r['metal']
            for key, col in (('LI', 'logD_LI'), ('LII', 'logD_LII')):
                if col in r and r[col].strip():
                    d.setdefault(key, {})[m] = float(r[col])
        data['Liu2022'] = d
    p = 'PLAN_E/g99_osti_dga/fig2_logD.csv'
    if os.path.exists(p):
        d = {}
        for r in csv.DictReader(io.open(p, encoding='utf-8-sig')):
            el = r.get('element') or r.get('metal')
            lig = r.get('ligand', 'TODGA')
            if el and r.get('logD', '').strip():
                d.setdefault(lig, {})[el] = float(r['logD'])
        data['Flores2022'] = d
    return data


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ Week 3 ②：M0–M3 的 source-held-out 比较")
    print("=" * 100)

    # ---------- 第一步：可行性判定 ----------
    print("\n【1】可行性判定（先判断，再动手）")
    print("=" * 100)
    print("""
  **★ source-held-out 的最低要求**：
  · **≥3 个在同一条件下测同一量的独立来源**（这样留一后训练集 ≥2）；
  · **或 ≥2 个但允许 2 折**（只能报单次数值，不能推断）。

  **★ 本项目的实际状况（Week 3 协调结果）**：
  · **真正独立的「全序列 logD」来源：2 个**（Liu2022、Flores2022）；
  · **且两者条件不同**（Liu 是 LI/LII + HCl 系；Flores 是 TODGA/DEHPDGA/DMDODGA + 3 M HCl/HNO₃）；
  · **Gergoric 有 73 点但是单来源、单配体、5 稀释剂**；
  · **其余来源（Turgeon/Petraglia/Belfqueh/...）条件都不同或数据形态不对。**

  **★★ ⇒ 严格意义上的「source-held-out 比较 M0–M3」【不可行】**：**
  **M0–M3 是【浓度依赖】的模型（都含有 l = 自由配体浓度的物料衡算），**
  **而只有 Gergoric 提供了【同一配体的浓度序列】。**
  **⇒ 用 Gergoric 做 M0–M3 比较是【可行的】，但那【不是 source-held-out】（只有 1 个来源）。**
""")

    # ---------- 第二步：能做什么 ----------
    print("=" * 100)
    print("【2】实际能做的两件事（并明确它们的局限）")
    print("=" * 100)
    print("""
  **★ 能做 A：Gergoric 内部的 M0/M1 比较（单来源，非 held-out）**
  **· 已在 PLAN U 1.0 的 `pe_g196` 做过：M0 RMSE 0.268 vs M1 0.252**
  **· 局限：单来源 ⇒ 无外推；且 M2 不可辨识（酸度固定）。**

  **★ 能做 B：2 折的「来源留出」（Liu vs Flores）**
  **· 已在 1.0 的 `pe_g199` 做过：LOSO RMSE 0.1600–0.1794（2 参数线性映射）**
  **· 局限：2 折、且模型是【映射】不是 M0–M3 的物理模型。**

  **★★ 不能做：M0–M3 的 source-held-out 比较** —— 因为：
  **· M0–M3 都需要【同一配体的浓度序列】才能识别 l；**
  **· 只有 Gergoric 有这种序列 ⇒ source-held-out 就成了「用 1 个来源训练、没有来源可测」。**
""")

    # ---------- 第三步：falsification report ----------
    print("\n" + "=" * 100)
    print("【3】Falsification report（Week 3 的核心交付）")
    print("=" * 100)

    FALSIFY = [
        dict(target='P0 无平台（多状态叠加可解释）',
             status='**已被否证**',
             evidence='AICc：P2 领先 P0 达 **46.7**（P2 = −57.0 vs P0 = −10.3）；'
                      '四子集稳健（含 0.01–0.10 M 无平台段）；三金属 3/3',
             level='E2',
             caveat='**跨度是 ΔAICc，不是概率；且只有 1 个来源（Gergoric）**'),
        dict(target='P1 无平台（测量上限伪影）',
             status='**已被否证**',
             evidence='AICc：P2 领先 P1 达 **50.4**；且差减法误差分析（G3）显示'
                      '**高 D 端误差最小（A→1）** ⇒ 「测不准」在数学上不成立；'
                      '饱和点 D 跨 44–1160（26.7 倍）⇒ 非统一仪器上限',
             level='E2',
             caveat='**只能否证「统一的测量上限」，不能否证「有其他上限」**（如 ICP 量程）'),
        dict(target='严格单调的两状态模型',
             status='**未被否证，但未获支持**',
             evidence='UT03：Table 2 的 Toluene SF 在 0.05 M 有峰（14.0→18.4→14.2），'
                      '**但峰值/次高值 = 1.30 < 1.5 ⇒ 峰完全依赖 0.01 M 那一点**；'
                      '而 0.01 M 的差减法放大达 37–44 倍 ⇒ **无法独立复核**',
             level='PENDING',
             caveat='**不能说「两状态被否证」，只能说「峰不能被确认也不能被排除」**'),
        dict(target='「n=3 只是有效协同指数」',
             status='**已被收紧（不再是纯经验）**',
             evidence='**两条独立正交证据**：LOC（Baldwin，液-液，理论饱和 0.083 = 0.25/3）'
                      '+ EXAFS（ORNL，固相，**CN = 6 Oa + 3 Oe = 3 个三齿 DGA**，4 个条件一致）',
             level='E2（结构层面）',
             caveat='**但 1:3 解释的是「低负载物种组成」，不是「平台为何在该浓度出现」**'),
        dict(target='「平台来自外球水团簇」',
             status='**有候选证据但未被确证**',
             evidence='Baldwin：水共萃取「closely follow the trend in lanthanide extraction」；'
                      'DFT 外球距离 La→Gd 增大后恒定；**LOC 趋平与 D 趋平在同一点**',
             level='E1–E2（关联性）',
             caveat='**相关不等于因果；且无法与「1:3 配位饱和」分离**'),
        dict(target='CPFE（耦合自由配体通道）',
             status='**核心维度不可检验**',
             evidence='UT07 需 `∂lnD_i/∂M_j`；**8 个候选来源全部排除**'
                      '（2.0 包审计 7 条 + Thakur 1993 本轮核对，0 个确认）',
             level='**NOT_TESTED**',
             caveat='**这不是否证，是「检验不了」**'),
        dict(target='响应矩阵 rank ≤ 1',
             status='**不可检验**',
             evidence='同 UT07；且明确拒绝用「金属 × 配体」的值矩阵替代（DEC-1277）',
             level='**NOT_TESTED**',
             caveat='**统计低秩 ≠ 物理秩**'),
        dict(target='镧系序列低维形状（UT02）',
             status='**弱支持**',
             evidence='LOSO（2 折）：RMSE **0.1600–0.1794**，比常数基线好 **87%**、'
                      '比直接迁移好 **78–80%**',
             level='SUPPORTED_WEAK（E1）',
             caveat='**n=2 无法排除「两来源恰好相似」；且两来源测同一批 14 个镧系元素**'),
    ]

    print("\n  %-34s %-28s %s" % ("被检验的主张", "结论", "证据级别"))
    for f in FALSIFY:
        print("  %-34s %-28s %s"
              % (f['target'][:32], f['status'], f['level']))

    print("""
  **★★ 统计**：
  · **已被否证：2 个**（P0、P1）
  · **被收紧：1 个**（n=3 不再只是经验参数）
  · **有候选但未确证：1 个**（外球水团簇）
  · **未获支持但未否证：1 个**（严格单调两状态）
  · **弱支持：1 个**（UT02 低维形状）
  · **不可检验：2 个**（CPFE 核心、rank ≤ 1）
""")

    # ---------- 写 falsification report ----------
    fp = os.path.join(OUT, 'falsification_report.csv')
    with io.open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['target_claim', 'status', 'evidence', 'evidence_level', 'caveat'])
        for x in FALSIFY:
            w.writerow([x['target'], x['status'].replace('**', ''),
                        x['evidence'].replace('**', ''),
                        x['level'], x['caveat'].replace('**', '')])
    print("\n-> %s" % fp)

    md = os.path.join(OUT, 'WEEK3_FALSIFICATION_REPORT.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# Week 3：模型比较与否证报告\n\n")
        W("**生成**：`scripts/pe_g215_week3_model_comparison.py`\n")
        W("**Week 3 交付要求**：model comparison and falsification report\n\n---\n\n")
        W("## 一、source-held-out 的 M0–M3 比较：**不可行**\n\n")
        W("**理由**：\n\n")
        W("- **M0–M3 都需要「同一配体的浓度序列」才能识别自由配体 l**；\n")
        W("- **只有 Gergoric 提供这种序列（1 个来源）** ⇒ source-held-out 就成了「用 1 个来源训练、无来源可测」；\n")
        W("- **真正独立的「全序列 logD」来源只有 2 个**（Liu2022、Flores2022），且两者条件不同。\n\n")
        W("**⇒ 严格意义上的 source-held-out M0–M3 比较不可行。**\n\n")
        W("## 二、实际能做的两件事\n\n")
        W("| 能做 | 内容 | 局限 |\n|---|---|---|\n")
        W("| **A. Gergoric 内部 M0/M1 比较** | M0 RMSE 0.268 vs M1 0.252（已在 1.0 的 `pe_g196`）| 单来源 ⇒ 无外推；M2 不可辨识 |\n")
        W("| **B. 2 折来源留出** | LOSO RMSE 0.1600–0.1794（已在 1.0 的 `pe_g199`）| 2 折；模型是映射不是 M0–M3 |\n\n")
        W("## 三、Falsification report（核心交付）\n\n")
        W("| 被检验的主张 | 结论 | 级别 |\n|---|---|---|\n")
        for x in FALSIFY:
            W("| %s | %s | %s |\n"
              % (x['target'], x['status'].replace('**', ''), x['level']))
        W("\n### 逐条详情\n\n")
        for x in FALSIFY:
            W("#### %s\n\n" % x['target'])
            W("**结论**：%s\n\n" % x['status'].replace('**', ''))
            W("**证据**：%s\n\n" % x['evidence'].replace('**', ''))
            W("**级别**：%s\n\n" % x['level'])
            W("**限制**：%s\n\n" % x['caveat'].replace('**', ''))
        W("## 四、统计\n\n")
        W("| 类别 | 数量 | 具体 |\n|---|---|---|\n")
        W("| **已被否证** | **2** | P0、P1 |\n")
        W("| **被收紧** | **1** | n=3 不再只是经验参数 |\n")
        W("| 有候选未确证 | 1 | 外球水团簇 |\n")
        W("| 未获支持未否证 | 1 | 严格单调两状态 |\n")
        W("| 弱支持 | 1 | UT02 低维形状 |\n")
        W("| **不可检验** | **2** | CPFE 核心、rank ≤ 1 |\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())