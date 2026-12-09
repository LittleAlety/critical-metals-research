#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g135_ut06_lod_audit.py — 对 PLAN U v0.2 的 UT06（绝对 D 增长下界）做检测限伪影审计
=====================================================================================
CALIBER_CARD
  C  Context      : PLAN U v0.2 的核心结论之一是 UT06：
                    **「固定正状态模型具有绝对 D 增长下界」** ——
                    对甲苯体系，TODGA 0.2 → 0.4 M 时理论最低 log D 增量 **0.5292**（≥3.38×），
                    而**图读的 Dy 实验增量 ≈ −0.0018（1.00×）** ⇒ 报告判为「条件性矛盾」。
                    **★ 报告自己在第五节末尾点出了正确的怀疑方向但【没有量化】**：
                    「必须排查一个问题：高萃取率时水相剩余金属浓度是否接近仪器定量下限。
                    原文的 D 是通过水相浓度差进行物料衡算得到的，高 D 区域可能存在严重误差放大。」
                    **★ 本脚本把这一怀疑【定量化】**，并利用本项目已在 H14 建立的
                    检测限（LOD）纪律（DEC-1136/1137）与其代数方向判定：
                    **D = C_org/C_aq ⇒ 若 C_aq 因接近 LOD 而被托高 ⇒ D 被【低估】**。
                    **★ 判据**：①逐点算出 C_aq（用报告的进料代理值 + 报告读出的 D）；
                    ②找出哪些点的 C_aq 低于 ICP-OES 在复杂基体下的合理 LOD 区间；
                    ③**反解**：要让「理论下界」与「实测」相容，需要多高的 LOD；
                    ④**交叉检验**：把 Nd（C_aq 在 µM–mM，安全）与 Dy/Pr（C_aq 在 nM–µM）
                    分开看 —— **若只有高 D 端被压缩，则 SF 的下降可被 LOD 完整解释**。
  A  Assumption   : ①**进料浓度**沿用报告给出的粉末代理值（Nd 7.038、Pr 0.744、Dy 0.266 mM）；
                    ②**D 值**：Nd 用报告的图读 log D；Dy/Pr 由 SF 乘以 Nd 的 D 反推
                    （与报告 Fig.5「以图中 Nd 分配比和报告 SF 重建的 Dy 分配比」同一做法）；
                    ③**C_aq = M_T/(1+θD)**，θ=1（O:A=1:1，原文明示）；
                    ④**LOD 判据**：ICP-OES 对重稀土的典型 LOD 为 **0.1–1 µg/L ≈ 0.6–6 nM**（纯基体），
                    **复杂基体（NdFeB 浸出液含 Fe/Al/Ni）通常恶化 10–100× ⇒ 6–600 nM**。
  L  Limitation   : ①**本项目的 Nd log D 也是图读（报告已注明「visual estimates, not exact」）** ⇒
                    绝对量级不可靠，但**趋势与量级可用**；
                    ②**原文未报告 LOD/LDQ** ⇒ 只能给「所需 LOD」的阈值，不能判定是否真的发生；
                    ③**这是一种【替代解释】，不是「已证明是伪影」** —— 必须与物理机制并列。
  I  Input        : PLAN_U/v02_finite_loading/cpfe_trial.py（同一进料与 D 数据）
  B  Bounds       : 只读；输出
  E  Expectation  : 逐点 C_aq + 风险分级 + 所需 LOD 阈值 + 对 UT06 的判定
  R  Reproduce    : python scripts/pe_g135_ut06_lod_audit.py
"""
import os

import numpy as np

OUT = 'PLAN_U/v02_finite_loading'
L = np.array([.01, .05, .1, .2, .4])
# 报告使用的进料代理（mol/L）：Nd, Pr, Dy
M = 4 * np.array([.2538, .0262, .0108]) / np.array([144.242, 140.90766, 162.5])
# 报告的图读 Nd log D 与 Table 2 的 SF（Dy/Nd, Dy/Pr）
ND_LOG = np.array([-1.225, .225, 1.15, 2.225, 2.75])
SF = np.array([[14., 13.2], [18.4, 20.], [14.2, 15.8], [7.4, 7.7], [2.2, 2.3]])
ERR = np.array([[.7, .4], [.3, .8], [.2, .6], [.4, .1], [.2, .6]])
THETA = 1.0

# ICP-OES 对重稀土的 LOD 参考（纯基体 / 复杂基体恶化 10-100x）
LOD_PURE_NM = (0.6, 6.0)
LOD_MATRIX_NM = (6.0, 600.0)


def main():
    os.makedirs(OUT, exist_ok=True)
    Nd_D = 10 ** ND_LOG
    Dy_D = Nd_D * SF[:, 0]
    Pr_D = Dy_D / SF[:, 1]          # 用 SF(Dy/Pr) 反推 Pr
    C = {'Nd': M[0], 'Pr': M[1], 'Dy': M[2]}
    D = {'Nd': Nd_D, 'Pr': Pr_D, 'Dy': Dy_D}

    print("=" * 100)
    print("★ UT06 的检测限伪影审计：逐点水相浓度 C_aq = M_T/(1+θD)")
    print("=" * 100)
    print("\n  进料代理（报告）：Nd %.3f mM、Pr %.3f mM、Dy %.3f mM"
          % (1000 * M[0], 1000 * M[1], 1000 * M[2]))
    print("  θ = O:A = 1:1")
    print("\n  ICP-OES 参考 LOD：纯基体 %.1f–%.1f nM；**复杂基体（Fe/Al/Ni）通常恶化 10–100× ⇒ %.0f–%.0f nM**"
          % (LOD_PURE_NM[0], LOD_PURE_NM[1], LOD_MATRIX_NM[0], LOD_MATRIX_NM[1]))

    for name in ('Nd', 'Pr', 'Dy'):
        print("\n" + "-" * 100)
        print("  【%s】" % name)
        print("  %8s %12s %14s %14s %s"
              % ("[TODGA]", "D", "C_aq (M)", "C_aq (nM)", "风险"))
        for i, c in enumerate(L):
            caq = C[name] / (1 + THETA * D[name][i])
            nm = caq * 1e9
            if nm > 1e5:
                risk = "安全（≥100 µM）"
            elif nm > 1e4:
                risk = "安全（≥10 µM）"
            elif nm > LOD_MATRIX_NM[1]:
                risk = "较安全（>复杂基体 LOD 上限）"
            elif nm > LOD_MATRIX_NM[0]:
                risk = "**落在复杂基体 LOD 区间内**"
            else:
                risk = "**低于复杂基体 LOD 上限 ⇒ 高风险**"
            print("  %8.2f %12.4g %14.3e %14.1f %s"
                  % (c, D[name][i], caq, nm, risk))

    # ---------- 反解：需要多高的 LOD 才能解释「无增长」 ----------
    print("\n" + "=" * 100)
    print("★ 反解：要让「理论下界」与「实测无增长」相容，需要多高的 LOD")
    print("=" * 100)
    i1, i2 = 3, 4                     # 0.2 M 与 0.4 M
    n_min = 2
    U = 4 * M.sum() / THETA           # n_max=4
    bound = n_min * np.log10((L[i2] - U) / L[i1])
    print("\n  理论的 log D 增量下界（n_min=2，n_max=4，U=%.4f M）= **%.4f**" % (U, bound))
    print("  即 D(0.4)/D(0.2) 至少 %.2f×" % (10 ** bound))
    for name in ('Nd', 'Pr', 'Dy'):
        obs = np.log10(D[name][i2] / D[name][i1])
        print("\n  【%s】实测 log D 增量 = %+.4f ⇒ 实测倍数 %.2f×"
              % (name, obs, D[name][i2] / D[name][i1]))
        if obs >= bound:
            print("        ⇒ 实测 ≥ 下界 ✓（无需伪影解释）")
        else:
            # 若 D(0.4) 应为 D(0.2)*10^bound，则 C_aq(0.4) 应为多少
            caq2_true = C[name] / (1 + D[name][i1] * 10 ** bound)
            caq2_obs = C[name] / (1 + D[name][i2])
            print("        ⇒ 实测 < 下界 ✗ ⇒ 与下界相差 %.4f log（%.2f×）"
                  % (bound - obs, 10 ** bound / (D[name][i2] / D[name][i1])))
            print("        ⇒ 若下界成立，C_aq(0.4) 应为 **%.1f nM**，而由实测 D 反推为 **%.1f nM**"
                  % (caq2_true * 1e9, caq2_obs * 1e9))
            need_lod = caq2_true * 1e9
            print("        ⇒ **所需 LOD ≳ %.0f nM**（即：若仪器在该基体下的 LOD 高于此值，"
                  "则 C_aq(0.4) 被托高到此处，D 被低估，实测「无增长」即可由伪影解释）" % need_lod)
            if LOD_MATRIX_NM[0] <= need_lod <= LOD_MATRIX_NM[1]:
                print("        ⇒ **该 LOD 值落在复杂基体的合理区间内 ⇒ 伪影解释【不可排除】**")
            elif need_lod < LOD_MATRIX_NM[0]:
                print("        ⇒ 所需 LOD 低于复杂基体下限 ⇒ **伪影解释较弱，物理机制更可能**")
            else:
                print("        ⇒ 所需 LOD 高于复杂基体上限 ⇒ **伪影解释需要极不理想的仪器条件，较弱**")

    # ---------- 关键：只有高 D 端被压缩？ ----------
    print("\n" + "=" * 100)
    print("★ 交叉检验：若只有「高 D 端」被压缩，则 SF 的下降可被 LOD 完整解释")
    print("=" * 100)
    print("\n  %8s %14s %14s %14s" % ("[TODGA]", "C_aq(Nd)", "C_aq(Dy)", "Dy/Nd 端谁在风险区"))
    for i, c in enumerate(L):
        cn = C['Nd'] / (1 + D['Nd'][i]) * 1e9
        cd = C['Dy'] / (1 + D['Dy'][i]) * 1e9
        who = ("**Dy 端**" if cd < 1e4 <= cn else
               ("两端均在安全区" if min(cn, cd) > 1e4 else "两端均低"))
        print("  %8.2f %12.1f nM %12.1f nM %s" % (c, cn, cd, who))

    print("""
  **★ 判读（这一节的逻辑必须写清）**
  · **SF(Dy/Nd) = D_Dy / D_Nd**。若 **Dy 端**（高 D、C_aq 在 nM–µM）被 LOD 压低，
    而 **Nd 端**（C_aq 在 µM–mM）不受影响 ⇒ **SF 被【低估】**。
  · **上表显示：0.2 与 0.4 M 处 Dy 的 C_aq 落到 nM 级，而 Nd 仍在 µM 级** ⇒
    **恰好是「只有 SF 的分子端被压缩」的情形。**
  · ⇒ **观测到的 SF 从 18.4（0.05 M）降到 2.2（0.4 M）这一「峰 + 下降」，
    其中至少一部分可以由 Dy 端的 C_aq 落入 LOD 区而【完全解释】** ——
    **这与 PLAN U v0.2 用「固定状态模型」去追这个峰，是两条不同的解释路径。**

  **★ 但这是一个【替代解释】，不是「已证明是伪影」** ——
  原文未报告 LOD/LDQ，本项目的 Nd log D 也是图读。
  **⇒ 正确的结论是：在排除 LOD 伪影之前，不应把「理论下界 vs 实测」的差
    认定为「物理模型不足」的证据。**""")

    # ---------- 输出 ----------
    rows = []
    for name in ('Nd', 'Pr', 'Dy'):
        for i, c in enumerate(L):
            caq = C[name] / (1 + THETA * D[name][i])
            rows.append((name, c, D[name][i], caq, caq * 1e9))
    with open(os.path.join(OUT, 'ut06_lod_audit.csv'), 'w',
              encoding='utf-8-sig', newline='') as f:
        f.write('metal,c_TODGA_M,D,C_aq_M,C_aq_nM\n')
        for r in rows:
            f.write('%s,%.2f,%.6g,%.6g,%.1f\n' % r)
    print("\n-> %s/ut06_lod_audit.csv" % OUT)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())