#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g203_g4_curve_shape_and_rank.py — G4 的后两项：
「曲线形状」与「响应矩阵有效秩」
=====================================================================================
CALIBER_CARD
  C  Context      : **G4 = 「检验 UT01–UT07、曲线形状和响应矩阵有效秩」。**
                    **★ UT01–UT07 已在 U039 完成；但【曲线形状】与【响应矩阵有效秩】
                    这两项我此前没有单独做。**
                    **★★ 关键发现（本轮）：`PLAN_E/g99_osti_dga/fig2_logD.csv` 其实含
                    【3 个配体】（TODGA / DEHPDGA / DMDODGA），每个覆盖 14 个金属；**
                    **加上 Liu2022 的 LI / LII ⇒ 共 **5 条全序列曲线**。**
                    **⇒ 这比 UT02 之前用的「4 条曲线」多一条，可以做更实的秩分析。**
                    **★ 本脚本做两件事**：
                    **① 曲线形状**：5 条曲线的 SVD，看有效秩、每主成分解释什么；
                    **② 响应矩阵有效秩**：把「金属 × 曲线」矩阵当作响应矩阵，
                      检验它的有效秩 —— 并【严格区分】「统计秩」与「物理秩」（UT07 的要求）。
  A  Assumption   : ①**5 条曲线**：Liu-LI、Liu-LII、Flores-TODGA、Flores-DEHPDGA、Flores-DMDODGA；
                    ②**共同金属**：14 个（除 DMDODGA 缺 Eu，取 13 个共同）；
                    ③**秩的判据**：奇异值谱 + 累计解释方差；**有效秩用「>1% 方差」而非「>0」**；
                    ④**关键区分**：**统计有效秩 ≠ 物理物种数**（PLAN U 红线）。
  L  Limitation   : ①5 条曲线来自 2 个来源 ⇒ 不能做独立验证；
                    ②3 个 Flores 配体共享同一批实验 ⇒ **不是 3 个独立曲线**（独立性仅 2）；
                    ③因此「秩」只能作为【描述性】指标，不能作为 UT07 的检验。
  I  Input        : PLAN_D/normalized/li_lii_table1.csv + PLAN_E/g99_osti_dga/fig2_logD.csv
  B  Bounds       : 只读；输出 G4 交付
  R  Reproduce    : python scripts/pe_g203_g4_curve_shape_and_rank.py
"""
import csv
import io
import math
import os

import numpy as np

OUT = 'PLAN_U/december_sprint/outputs/G4'
LN = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er",
      "Tm", "Yb", "Lu"]


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ G4 后两项：曲线形状 与 响应矩阵有效秩")
    print("=" * 100)

    # ---------- 载入 5 条曲线 ----------
    curves = {}
    p = 'PLAN_D/normalized/li_lii_table1.csv'
    if os.path.exists(p):
        for r in csv.DictReader(io.open(p, encoding='utf-8-sig')):
            m = r['metal']
            for key, col in (('Liu-LI', 'logD_LI'), ('Liu-LII', 'logD_LII')):
                if col in r and r[col].strip():
                    curves.setdefault(key, {})[m] = float(r[col])
    p = 'PLAN_E/g99_osti_dga/fig2_logD.csv'
    if os.path.exists(p):
        for r in csv.DictReader(io.open(p, encoding='utf-8-sig')):
            el = r.get('element') or r.get('metal')
            lig = r.get('ligand')
            if el and lig and r.get('logD', '').strip():
                curves.setdefault('Flores-%s' % lig, {})[el] = float(r['logD'])

    print("\n【1】载入的曲线")
    print("=" * 100)
    for k, v in curves.items():
        print("  %-20s %2d 金属" % (k, len(v)))

    # 共同金属
    common = sorted(set.intersection(*[set(v) for v in curves.values()]),
                    key=lambda x: LN.index(x) if x in LN else 99)
    print("\n  ⇒ 全部曲线的共同金属：%d 个 → %s" % (len(common), common))
    if len(common) < 8:
        print("  **共同金属太少，无法做秩分析**")
        return 1

    names = sorted(curves.keys())
    X = np.array([[curves[n][m] for m in common] for n in names])
    print("  ⇒ 矩阵：%d 曲线 × %d 金属" % X.shape)

    # ---------- 曲线形状：SVD ----------
    print("\n" + "=" * 100)
    print("【2】曲线形状：SVD 分析")
    print("=" * 100)
    print("""
  **★ 两种标准化（必须都报告，因为结论可能依赖它）**：
  · **A. 仅去均值**（保留水平差异）
  · **B. 去均值 + 除标准差**（只保留形状）
""")
    for tag, M in (('A. 仅去均值', X - X.mean(axis=1, keepdims=True)),
                   ('B. 标准化', (X - X.mean(axis=1, keepdims=True))
                    / X.std(axis=1, keepdims=True))):
        U, s, Vt = np.linalg.svd(M, full_matrices=False)
        var = s ** 2
        frac = var / var.sum()
        print("  【%s】" % tag)
        print("     %-6s %14s %14s %s" % ("成分", "奇异值", "方差占比", "累计"))
        cum = 0.0
        for i in range(len(s)):
            cum += frac[i]
            print("     %-6d %14.4f %13.2f%% %12.2f%%"
                  % (i + 1, s[i], 100 * frac[i], 100 * cum))
        # 有效秩：>1% 方差
        n_eff = int(np.sum(frac > 0.01))
        print("     ⇒ **有效秩（>1%% 方差）= %d / %d**" % (n_eff, len(s)))
        print()

    # ---------- 响应矩阵有效秩 ----------
    print("=" * 100)
    print("【3】响应矩阵有效秩（按 UT07 的要求严格区分统计秩与物理秩）")
    print("=" * 100)
    print("""
  **★★ UT07 的原始命题**：「单一共享自由配体通道下局部金属响应矩阵 rank ≤ 1；
  多共享变量时秩受有效维数约束。」

  **★★ 但这里必须做三件事，否则会犯 PLAN U 明确禁止的错误**：
  **① 不能把「跨配体的曲线矩阵」当作「响应矩阵」** ——
    响应矩阵的定义是 `J_ij = ∂logD_i / ∂logM_j`（对【金属进料】的导数），
    而这里是 `logD(金属, 配体)`，**两者是不同的东西**。
  **② 不能把「统计有效秩」当作「物理物种数」**（红线：「有效状态不自动等于真实物种」）。
  **③ 不能把「同一来源的 3 个配体」当作 3 条独立曲线**。

  **⇒ 因此下面这个矩阵【只能】用来描述「曲线形状的低维性」，
  不能用来说 UT07 的 rank ≤ 1。**
""")

    M = X - X.mean(axis=1, keepdims=True)
    U, s, Vt = np.linalg.svd(M, full_matrices=False)
    print("  【实际计算】%d 曲线 × %d 金属，去均值后的奇异值：" % M.shape)
    print("     %s" % " ".join("%.3f" % x for x in s))
    print("     ⇒ 第 1 主成分解释 %.1f%% 方差"
          % (100 * s[0] ** 2 / (s ** 2).sum()))

    print("""
  **★★ ⇒ 对 UT07 的判定：仍为 `NOT_TESTED`，且本轮【不改变】。**

  **★ 为什么不能因为「第 1 主成分解释 90%+ 方差」就判 UT07 支持？**
  **· UT07 说的是【对金属进料的导数矩阵】的秩，而这里是【金属 × 配体】的值矩阵；**
  **· 两者的秩可能完全不同：前者反映「金属间耦合」，后者反映「镧系序列的共性形状」；**
  **· 镧系元素的 logD 序列本来就高度相似（同一化学族）⇒ 第 1 主成分必然大，
    这与「耦合通道数」无关。**
  **⇒ 用这个矩阵判 UT07 是【跨口径拼接】（DEC-921）。**
""")

    # ---------- 「曲线形状」的结论 ----------
    print("=" * 100)
    print("【4】曲线形状的结论（这是 G4 能回答的部分）")
    print("=" * 100)
    frac1 = s[0] ** 2 / (s ** 2).sum()
    print("""
  **★ 可以说的**：
  **· 5 条全序列曲线（2 个独立来源、5 个配体）在去均值后，
    第 1 主成分解释 **%.1f%%** 方差 ⇒ 「镧系选择性曲线的形状高度共性」。**
  **· 这与 UT02（本轮已升为 SUPPORTED_WEAK）的 LOSO 结果（RMSE 0.16–0.18）【方向一致】。**

  **★ 不能说的**：
  **· 不能说「所以只有 1 个物理自由度」** —— **统计低秩 ≠ 物理机制数；**
  **· 不能说「所以 UT07 成立」** —— **响应矩阵不是这个矩阵；**
  **· 不能说「5 条独立曲线」** —— **实际只有 2 个独立来源。**

  **★★ ⇒ G4 的「曲线形状」部分：达成（描述性，E1）；**
  **G4 的「响应矩阵有效秩」部分：未达成（无进料扰动数据，UT07 维持 NOT_TESTED）。**
""" % (100 * frac1))

    # ---------- 写报告 ----------
    fp = os.path.join(OUT, 'CURVE_SHAPE_AND_RANK.md')
    with io.open(fp, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# G4：曲线形状 与 响应矩阵有效秩\n\n")
        W("**生成**：`scripts/pe_g203_g4_curve_shape_and_rank.py`\n")
        W("**目标**：`00_MASTER_PLAN.md` 的 G4「检验 UT01–UT07、曲线形状和响应矩阵有效秩」\n\n---\n\n")
        W("## 一、数据（本轮新发现）\n\n")
        W("**`fig2_logD.csv` 其实含 3 个配体**（TODGA / DEHPDGA / DMDODGA），各覆盖 14 金属；\n")
        W("加上 Liu2022 的 LI / LII ⇒ **共 5 条全序列曲线**。\n\n")
        W("| 曲线 | 金属数 |\n|---|---|\n")
        for k, v in curves.items():
            W("| %s | %d |\n" % (k, len(v)))
        W("\n**共同金属：%d 个**\n\n" % len(common))
        W("**★ 但独立性只有 2 条来源**（Liu2022 一条、Flores2022 一条）——\n")
        W("3 个 Flores 配体共享同一批实验，不是 3 条独立曲线。\n\n")
        W("## 二、曲线形状（SVD）\n\n")
        W("**去均值后第 1 主成分解释 %.1f%% 方差** ⇒ 镧系选择性曲线高度共性。\n\n" % (100 * frac1))
        W("**与 UT02 的 LOSO 结果（RMSE 0.16–0.18）方向一致。**\n\n")
        W("## 三、响应矩阵有效秩：不能用这个矩阵\n\n")
        W("**★★ 三件必须避免的事（PLAN U 红线）**：\n\n")
        W("1. **不能把「跨配体的曲线矩阵」当作「响应矩阵」** ——\n")
        W("   响应矩阵是 `J_ij = ∂logD_i/∂logM_j`（对金属进料的导数），\n")
        W("   而这里是 `logD(金属, 配体)`，**两者是不同的东西**。\n")
        W("2. **不能把「统计有效秩」当作「物理物种数」**。\n")
        W("3. **不能把「同源的 3 个配体」当作 3 条独立曲线**。\n\n")
        W("**⇒ UT07 维持 `NOT_TESTED`；本轮不改变。**\n\n")
        W("## 四、G4 的完成度\n\n")
        W("| 子项 | 状态 |\n|---|---|\n")
        W("| UT01–UT07 | **已完成**（U039，7 条均有判定）|\n")
        W("| **曲线形状** | **达成（描述性 E1）** —— 5 条曲线第 1 主成分 %.1f%% |\n" % (100 * frac1))
        W("| **响应矩阵有效秩** | **未达成** —— 无进料扰动数据，且不能用值矩阵替代 |\n")
    print("\n-> %s" % fp)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())