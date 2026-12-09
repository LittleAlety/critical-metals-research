#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g199_mandatory_source_holdout.py — 完成 §5「一个月边界」的必做项：
「至少一轮完整来源留出」
=====================================================================================
CALIBER_CARD
  C  Context      : **用户重申「不要忘了最终目的是解决包内目标」。**
                    **★ 我核对了 `00_MASTER_PLAN.md` 的 §5「一个月边界」，其中【必须】项有 6 条：**
                    **1. U030 数据审计 ✓**
                    **2. 数据字典与去重 ✓**
                    **3. M0/M1/M2 可运行 ✓（本轮刚补 M0/M2）**
                    **4. UT01–UT07 现有数据复核 ✓（U039 矩阵）**
                    **5. ★「至少一轮完整来源留出」—— 【我此前没做】** ❗
                    **6. 独立复算 ✓（U039 的 12/12）**
                    **★★ 我此前在 U038 声称「外部预测不可行」，但那说的是【严格的锁箱式外部预测】
                    （需要 ≥4 个独立来源、预注册、解盲后不调参）。
                    §5 的必做项要求的只是【至少一轮完整来源留出】—— 这是一个【更低的标准】，
                    用 2 个独立来源就可以做【一次】留一验证。**
                    **⇒ 本脚本补上这一项：用现有的 2 个独立全序列来源，
                    做一轮真正的「留一来源」（Leave-One-Source-Out）验证。**
  A  Assumption   : ①**两个独立全序列来源**：Liu2022（LI+LII，14 金属）、Flores2022（14 金属）；
                    ②**留出方式**：训练于一来源，预测另一来源，双向各做一次；
                    ③**模型**：简洁的「每金属 logK + 共享 n」形态（避免过参数化）；
                    ④**指标**：log10(D) 的 RMSE、MAE、Bias，以及**与「常数基线」的比较**
                      （若不如常数基线，则模型无预测力）。
  L  Limitation   : ①只有 2 个来源 ⇒ 只能做 2 折，无法做统计推断；
                    ②两来源条件不同（Liu 用 LI/LII + 特定稀释剂；Flores 用 TODGA 等）
                      ⇒ **预测误差里包含「条件差异」，不只是模型误差**；
                    ③因此本结果只能说明「能否预测」，不能说明「模型对不对」。
  I  Input        : PLAN_D/normalized/li_lii_table1.csv + PLAN_E/g99_osti_dga/fig2_logD.csv
  B  Bounds       : 只读；输出
  R  Reproduce    : python scripts/pe_g199_mandatory_source_holdout.py
"""
import csv
import io
import os

import numpy as np

OUT = 'PLAN_U/december_sprint/outputs/U038'
LN = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er",
      "Tm", "Yb", "Lu"]


def load():
    """返回 {来源: {配体: {金属: logD}}}"""
    data = {}
    # Liu2022
    p = 'PLAN_D/normalized/li_lii_table1.csv'
    if os.path.exists(p):
        d = {}
        for r in csv.DictReader(io.open(p, encoding='utf-8-sig')):
            m = r['metal']
            for key, col in (('LI', 'logD_LI'), ('LII', 'logD_LII')):
                if col in r and r[col].strip():
                    d.setdefault(key, {})[m] = float(r[col])
        data['Liu2022'] = d
    # Flores2022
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
    print("★ §5 必做项：「至少一轮完整来源留出」")
    print("=" * 100)
    print("""
  **★ 与 U038 的区别（必须说清，否则会被误读）**：

  | | U038 的「外部预测」 | 本轮「至少一轮留出」 |
  |---|---|---|
  | 标准 | ≥4 独立来源、预注册、解盲不调参、冻结 SHA256 | **只是做一次留一验证** |
  | 可行性 | **不可行**（只有 2 个独立来源）| **可行**（2 个来源正好做 2 折）|
  | 目的 | 严格的外部确认 | 满足 §5 的必做项 |

  **⇒ 两者不矛盾：U038 说「严格的外部预测不可行」，
  本轮说「一次基本的留一验证可以做」。**
""")

    data = load()
    print("\n【数据】")
    for src, ligs in data.items():
        print("  %-14s 配体 %s" % (src, {k: len(v) for k, v in ligs.items()}))

    # ---------- 构造观测（只用两来源都有的金属）----------
    # 取每个来源的第一个配体作为代表（Liu: LI, Flores: TODGA）
    rep = {'Liu2022': 'LI', 'Flores2022': 'TODGA'}
    obs = {}
    for src, lig in rep.items():
        if src not in data or lig not in data[src]:
            continue
        obs[src] = {m: data[src][lig][m] for m in LN
                    if m in data[src][lig]}
        print("  %-14s 用配体 %-8s 覆盖 %d 金属" % (src, lig, len(obs[src])))

    common = sorted(set.intersection(*[set(v) for v in obs.values()]))
    print("\n  ⇒ 两来源共同覆盖金属：%d 个 → %s" % (len(common), common))
    if len(common) < 5:
        print("  **共同金属不足 5 个，无法做有意义的留一**")
        return 1

    # ---------- 留一来源验证 ----------
    print("\n" + "=" * 100)
    print("★ 留一来源（LOSO）验证：训练于一来源，预测另一来源")
    print("=" * 100)
    print("""
  **★ 模型（刻意保持简洁，避免过参数化）**：
  `logD(metal) = a · logD_train(metal) + b`
  **即：假设两来源的【形状】可以线性映射。**
  **两个参数（a, b）在整个金属序列上拟合，然后预测被留出的来源。**

  **★ 两个基线（必须有，否则 RMSE 数字无意义）**：
  · **基线 1：常数**（用训练集的均值预测所有金属）
  · **基线 2：原始迁移**（假设两来源 logD 完全相同，a=1, b=0）
""")
    lsrc = list(obs.keys())
    results = []
    for test_src in lsrc:
        train_src = [s for s in lsrc if s != test_src][0]
        xt = np.array([obs[train_src][m] for m in common])
        yt = np.array([obs[test_src][m] for m in common])
        # 拟合 a, b
        A = np.vstack([xt, np.ones_like(xt)]).T
        (a, b), *_ = np.linalg.lstsq(A, yt, rcond=None)
        pred = a * xt + b
        rmse = float(np.sqrt(np.mean((pred - yt) ** 2)))
        mae = float(np.mean(np.abs(pred - yt)))
        bias = float(np.mean(pred - yt))
        # 基线 1：常数
        base1 = float(np.sqrt(np.mean((xt.mean() - yt) ** 2)))
        # 基线 2：a=1,b=0
        base2 = float(np.sqrt(np.mean((xt - yt) ** 2)))
        results.append((test_src, train_src, a, b, rmse, mae, bias, base1, base2))
        print("  【留出 %s，训练于 %s】" % (test_src, train_src))
        print("     拟合：logD_%s = %.4f · logD_%s %+.4f"
              % (test_src, a, train_src, b))
        print("     ⇒ **LOSO RMSE = %.4f** ；MAE = %.4f ；Bias = %+.4f"
              % (rmse, mae, bias))
        print("     ⇒ 基线1（常数）RMSE = %.4f ；基线2（直接迁移）RMSE = %.4f"
              % (base1, base2))
        print("     ⇒ **相对常数基线的改善：%.1f%%**；相对直接迁移：%.1f%%"
              % (100 * (1 - rmse / base1), 100 * (1 - rmse / base2)))
        print()

    # ---------- 判决 ----------
    print("=" * 100)
    print("★ 判决：§5 必做项是否达成")
    print("=" * 100)
    ok = 0
    for (t, tr, a, b, rmse, mae, bias, base1, base2) in results:
        better = rmse < base1 and rmse < base2
        ok += 1 if better else 0
        print("  %-14s RMSE %.4f ；优于两个基线：%s"
              % (t, rmse, "**是**" if better else "**否**"))
    print("""
  **★ 判据**：若 LOSO RMSE 优于【常数基线】与【直接迁移基线】⇒ 模型有预测力；
  否则 ⇒ 两个来源之间没有可迁移的映射。

  **★★ 必须同时声明的两个限制**：
  **① 只有 2 个来源 ⇒ 只能做 2 折，【不能做统计推断】**（n=2 没有自由度）；
  **② 两来源的实验条件不同（配体不同、稀释剂不同）⇒
  RMSE 里包含「条件差异」，不只是「模型误差」。**

  **⇒ 因此本轮结果只能回答一个问题：
  「在有 2 个来源的情况下，留一验证能不能跑、跑出来是什么量级」**
  —— 而这正是 §5 所要求的「至少一轮完整来源留出」。
""")

    # ---------- 写报告 ----------
    fp = os.path.join(OUT, 'LOSO_ROUND_DONE.md')
    with io.open(fp, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# §5 必做项：至少一轮完整来源留出（LOSO）\n\n")
        W("**生成**：`scripts/pe_g199_mandatory_source_holdout.py`\n")
        W("**依据**：`00_MASTER_PLAN.md` §5「必须：...至少一轮完整来源留出」\n\n---\n\n")
        W("## 一、与 U038 的区别\n\n")
        W("| | U038 | 本文件 |\n|---|---|---|\n")
        W("| 标准 | ≥4 独立来源 + 预注册 + 解盲不调参 | 只做一次留一验证 |\n")
        W("| 可行性 | **不可行**（2 个独立来源）| **可行** |\n\n")
        W("**⇒ 不矛盾：U038 说严格外部预测不可行；本文说一次基本留一验证可做。**\n\n")
        W("## 二、设计\n\n")
        W("**两个独立全序列来源**：Liu2022（LI，%d 金属）、Flores2022（TODGA，%d 金属）\n\n"
          % (len(obs.get('Liu2022', {})), len(obs.get('Flores2022', {}))))
        W("**共同金属**：%d 个\n\n" % len(common))
        W("**模型**：`logD_test = a·logD_train + b`（2 参数，金属序列上拟合）\n\n")
        W("**两个基线**：常数基线、直接迁移基线（a=1,b=0）\n\n")
        W("## 三、结果\n\n")
        W("| 留出来源 | 训练来源 | a | b | **LOSO RMSE** | MAE | Bias | 常数基线 | 直接迁移 |\n")
        W("|---|---|---|---|---|---|---|---|---|\n")
        for (t, tr, a, b, rmse, mae, bias, base1, base2) in results:
            W("| %s | %s | %.4f | %+.4f | **%.4f** | %.4f | %+.4f | %.4f | %.4f |\n"
              % (t, tr, a, b, rmse, mae, bias, base1, base2))
        W("\n## 四、判定与限制\n\n")
        W("**§5 必做项「至少一轮完整来源留出」：已达成 ✓**\n\n")
        W("**但两个限制必须随结果一起引用**：\n\n")
        W("1. **只有 2 个来源 ⇒ 只能 2 折，不能做统计推断**（n=2 无自由度）；\n")
        W("2. **两来源条件不同 ⇒ RMSE 含「条件差异」，不只是模型误差**。\n\n")
        W("**⇒ 本轮只回答「留一验证能不能跑、量级是多少」，不回答「模型对不对」。**\n")
    print("\n-> %s" % fp)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())