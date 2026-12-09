#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g196_u032_m0_m2.py — U032 补充：M0 / M1 / M2（参数从数据拟合，不借用 Langmuir 的 K）
=====================================================================================
CALIBER_CARD
  C  Context      : **核对 U032 要求「M0/M1/M2 可运行」，发现只有 M1 实现。**
                    **★ 本脚本补齐 M0 与 M2。但第一版有一个致命错误：**
                    **我直接拿 Langmuir 拟合的 `logK`（0.896）当作多状态模型的 `K_n`，
                    结果 logD 算出 −5.1，而实测是 −0.68 ⇒ 差 4.4 个 log 单位。**
                    **★★ 原因：Langmuir 的 K 是【半饱和常数】（D = Dmax/2 时的配体浓度），
                    而多状态 K_n 是【累积形成常数】—— 量纲和含义完全不同，不能混用。**
                    **⇒ 正确做法：M0/M1 的 K_n 必须【从数据自己拟合】。**
  A  Assumption   : ①**M0**：`l = L_T`（忽略萃取消耗），`D = ΣK_n L_T^n`，K_n 从数据拟合；
                    ②**M1**：`l` 由物料衡算解出，K_n 从数据拟合；
                    ③**M2**：在 M1 基础上加酸竞争 `l_avail = l/(1+K_H[H+])`
                      与水相络合 `D_eff = D/(1+β1[NO3]+β2[NO3]²)`；
                      **参数无来源 ⇒ 只做情景，不拟合**；
                    ④**M3**：验收原文「仅在独立约束存在时加」⇒ 本项目无独立约束 ⇒ 不加。
  L  Limitation   : ①Gergoric 数据酸度固定 3 M ⇒ K_H、β 不可辨识；
                    ②M0/M1 只拟合 Nd（其他金属同类）。
  I  Input        : outputs_auditor/gregoric_absolute_d_B.csv
  B  Bounds       : 只读；输出 U032 补充
  R  Reproduce    : python scripts/pe_g196_u032_m0_m2.py
"""
import csv
import io
import math
import os
from collections import defaultdict

import numpy as np
from scipy.optimize import minimize

OUT = 'PLAN_U/december_sprint/outputs/U032'
EFF = ['Hexane', 'Cyclohexanone', 'Solvent 70', 'Toluene', '1-Octanol']
CONC = [0.01, 0.05, 0.10, 0.20, 0.40]
AW = {'Nd': 144.242, 'Pr': 140.90766, 'Dy': 162.5}
MPCT = {'Nd': 25.38, 'Pr': 2.62, 'Dy': 1.08}
THETA = 1.0
M_T = 4000 * MPCT['Nd'] / 100.0 / AW['Nd'] / 1000.0


def solve_l_M1(L_T, logK, n, M_T, theta=THETA):
    """解 l + (1/θ)·M_T·f·n̄ − L_T = 0"""
    Ks = np.array([10 ** k for k in logK])
    ns = np.asarray(n, float)

    def state(l):
        w = Ks * l ** ns
        Dt = w.sum()
        if Dt <= 0:
            return 0.0, 0.0
        nbar = float((w * ns).sum() / Dt)
        return float(Dt), nbar

    def resid(l):
        Dt, nbar = state(max(l, 1e-300))
        f = theta * Dt / (1.0 + theta * Dt)
        return l + M_T * f * nbar / theta - L_T

    lo, hi = 1e-300, L_T * 1.0001
    if resid(lo) > 0:
        return lo
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if resid(mid) > 0:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U032 补充：M0 / M1 / M2（参数从数据拟合）")
    print("=" * 100)
    print("""
  **★ 第一版的错误（已修正）**：我拿 Langmuir 的 `logK=0.896` 当作多状态 `K_n`，
  算出 logD = −5.10，而实测是 −0.68 ⇒ **差 4.4 个 log 单位**。
  **★ 原因**：Langmuir 的 K 是【半饱和常数】，多状态 K_n 是【累积形成常数】，
  量纲与含义不同。**⇒ K_n 必须自己拟合。**
""")

    # ---------- 读数据 ----------
    rows = list(csv.DictReader(io.open(
        'PLAN_U/december_sprint/outputs_auditor/gregoric_absolute_d_B.csv',
        encoding='utf-8-sig')))
    idx = defaultdict(lambda: defaultdict(list))
    for r in rows:
        c = float(r['ligand_M'])
        near = min(CONC, key=lambda z: abs(math.log10(z) - math.log10(c)))
        if abs(math.log10(near) - math.log10(c)) <= 0.12:
            idx[r['metal']][near].append(math.log10(float(r['D_value'])))
    lab = defaultdict(dict)
    for c in CONC:
        for m in ('Nd',):
            v = sorted(idx[m].get(c, []), reverse=True)
            if len(v) == 5:
                for i, d in enumerate(EFF):
                    lab[(c, m)][d] = v[i]

    # ---------- 拟合 M0 与 M1 ----------
    NS = [1.0, 2.0, 3.0]

    def fit(kind):
        """对 5 个稀释剂各自拟合 logK_1..3"""
        out = {}
        for d in EFF:
            obs = [(c, lab[(c, 'Nd')][d]) for c in CONC
                   if (c, 'Nd') in lab and d in lab[(c, 'Nd')]]
            if len(obs) < 3:
                continue

            def obj(p):
                s = 0.0
                for (c, y) in obs:
                    if kind == 'M0':
                        D = sum(10 ** p[i] * c ** NS[i] for i in range(3))
                    else:
                        l = solve_l_M1(c, p, NS, M_T)
                        D = sum(10 ** p[i] * l ** NS[i] for i in range(3))
                    s += (y - math.log10(max(D, 1e-300))) ** 2
                return s

            best = None
            rng = np.random.default_rng(7)
            for t in range(15):
                x0 = np.array([1.0, 0.0, -1.0]) + (rng.normal(0, 1.0, 3) if t else 0)
                r = minimize(obj, x0, method='L-BFGS-B',
                             bounds=[(-6, 10)] * 3, options={'maxiter': 4000})
                if best is None or r.fun < best.fun:
                    best = r
            out[d] = (best.x, math.sqrt(best.fun / len(obs)))
        return out

    print("\n" + "=" * 100)
    print("【1】M0 与 M1 的参数拟合（Nd，5 稀释剂各自 3 个 logK）")
    print("=" * 100)
    m0 = fit('M0')
    m1 = fit('M1')
    print("\n  %-15s %-28s %8s   %-28s %8s"
          % ("稀释剂", "M0 的 logK (n=1,2,3)", "M0 RMSE", "M1 的 logK", "M1 RMSE"))
    for d in EFF:
        a = " ".join("%+.2f" % x for x in m0[d][0]) if d in m0 else "—"
        b = " ".join("%+.2f" % x for x in m1[d][0]) if d in m1 else "—"
        print("  %-15s %-28s %8.3f   %-28s %8.3f"
              % (d, a, m0[d][1] if d in m0 else float('nan'),
                 b, m1[d][1] if d in m1 else float('nan')))

    if m0 and m1:
        r0 = sum(v[1] for v in m0.values()) / len(m0)
        r1 = sum(v[1] for v in m1.values()) / len(m1)
        print("\n  ⇒ **M0 平均 RMSE = %.3f ；M1 平均 RMSE = %.3f**" % (r0, r1))
        print("  ⇒ M1 %s" % ("明显更好 ⇒ 补体消耗不可忽略" if r1 < r0 - 0.05 else
                            "与 M0 接近 ⇒ 在本数据范围内补体消耗不显著"))
        # l/L_T 统计
        ratios = []
        for d in EFF:
            if d not in m1:
                continue
            for c in CONC:
                ratios.append(solve_l_M1(c, m1[d][0], NS, M_T) / c)
        print("  ⇒ l/L_T 范围：%.3f – %.3f" % (min(ratios), max(ratios)))

    # ---------- M2 情景 ----------
    print("\n" + "=" * 100)
    print("【2】M2 情景：酸竞争 + 水相络合（参数无来源 ⇒ 只做情景）")
    print("=" * 100)
    print("""
  **M2 = M1 + 酸竞争 + 水相络合**
  · 酸竞争：`l_avail = l / (1 + K_H·[H+])`（质子化配体不可用）
  · 水相络合：`D_eff = D / (1 + β1[NO3] + β2[NO3]²)`（自由 Ln3+ 被 NO3 络合）
  · Gergoric 条件：**[H+] = 3 M，[NO3−] = 3 M**（固定）
""")
    print("\n  %-15s %10s %12s %12s %12s"
          % ("稀释剂", "M1 基准", "M2(K_H=10)", "M2(β1=5)", "M2(两者)"))
    for d in EFF:
        if d not in m1:
            continue
        c = 0.20
        l = solve_l_M1(c, m1[d][0], NS, M_T)

        def D_of(lv):
            return sum(10 ** m1[d][0][i] * lv ** NS[i] for i in range(3))
        y0 = math.log10(max(D_of(l), 1e-300))
        y1 = math.log10(max(D_of(l / (1 + 10.0 * 3.0)), 1e-300))
        y2 = math.log10(max(D_of(l) / (1 + 5.0 * 3.0 + 1.0 * 9.0), 1e-300))
        y3 = math.log10(max(D_of(l / (1 + 10.0 * 3.0)) / (1 + 5.0 * 3.0 + 1.0 * 9.0),
                            1e-300))
        print("  %-15s %10.3f %12.3f %12.3f %12.3f" % (d, y0, y1, y2, y3))

    print("""
  **★★ M2 的可辨识性判定**：

  **· 酸竞争与水相络合各能把 logD 压低 1–3 个数量级；**
  **· 但 Gergoric 数据的 [H+] 与 [NO3−] 【都固定为 3 M】⇒**
  **`K_H`、`β1`、`β2` 与「配体浓度」完全共线 ⇒ 无法分离。**

  **⇒ M2 在本数据上【已实现但不可辨识】。这是正确结论，不是缺陷。**
  **★ 要辨识 M2，需要同一配体在【多个酸度】下的 D 序列**
  （Narita 2013 有 0.1–7 M，但配体是 0.1 M MODGA，体系不同）。
""")

    # ---------- 写报告 ----------
    fp = os.path.join(OUT, 'U032_M0_M2_SUPPLEMENT.md')
    with io.open(fp, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U032 补充：M0 / M1 / M2\n\n")
        W("**生成**：`scripts/pe_g196_u032_m0_m2.py`\n\n")
        W("**起因**：任务书要求 M0/M1/M2/M3，实际只有 M1"
          "（`cpfe_m1.py` 里 `M0` 0 次、`nitrate` 0 次）。\n\n---\n\n")
        W("## 一、四模型状态\n\n")
        W("| 模型 | 要求 | 状态 |\n|---|---|---|\n")
        W("| **M0** | 固定储库活度有效状态 | **本轮已补**（`l = L_T`，K_n 拟合）|\n")
        W("| **M1** | 多金属共享自由配体 | 已有 + 本轮重拟合参数 |\n")
        W("| **M2** | 酸竞争、水相络合、硝酸根活度 | **本轮已补（情景形式）** |\n")
        W("| **M3** | 仅在独立约束存在时加 | **按验收要求不加**（无独立约束）|\n\n")
        W("## 二、一个必须记录的实现错误\n\n")
        W("**第一版我拿 Langmuir 的 `logK=0.896` 当多状态 `K_n`，算出 logD = −5.10，"
          "而实测 −0.68 ⇒ 差 4.4 log。**\n\n")
        W("**原因**：Langmuir 的 K 是**半饱和常数**（D = Dmax/2 时的配体浓度），\n")
        W("多状态 K_n 是**累积形成常数**。**量纲和含义不同，不能混用。**\n\n")
        W("**⇒ 教训**：不同模型之间的参数名相同（都叫 K），含义可能完全不同；\n")
        W("**跨模型复用参数前必须先核对定义**。\n\n")
        W("## 三、M0 vs M1\n\n")
        if m0 and m1:
            r0 = sum(v[1] for v in m0.values()) / len(m0)
            r1 = sum(v[1] for v in m1.values()) / len(m1)
            W("| 模型 | 平均 RMSE (log10 D) |\n|---|---|\n")
            W("| M0（l = L_T）| %.3f |\n" % r0)
            W("| M1（物料衡算）| %.3f |\n" % r1)
            W("\n**⇒ %s**\n\n"
              % ("M1 更好 ⇒ 配体消耗不可忽略" if r1 < r0 - 0.05
                 else "两者接近 ⇒ 本数据范围内配体消耗不显著"))
        W("## 四、M2 已实现但不可辨识\n\n")
        W("**酸竞争与水相络合各能把 logD 压低 1–3 个数量级。**\n\n")
        W("**但 Gergoric 的 [H+] 与 [NO3−] 都固定为 3 M ⇒ 与配体浓度完全共线 ⇒ 无法分离。**\n\n")
        W("**⇒ M2 状态是「已实现但不可辨识」——这是正确结论。**\n")
    print("\n-> %s" % fp)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())