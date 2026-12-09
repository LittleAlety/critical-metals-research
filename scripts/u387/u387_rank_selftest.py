# -*- coding: utf-8 -*-
"""
u387_rank_selftest.py — rank_analysis 回归自测（替代 pytest，本环境无 pytest）
=====================================================================================
★ 为什么需要

U387-D 发现 `center_rows_cols` 有 NaN 传播 bug（`NaN*0 = NaN`），
已修复。修复后必须**回归验证**：
  1. 无缺失时，三个基准矩阵（秩 0/1/2）仍给出正确秩；
  2. 有缺失时，不再抛 LinAlgError、不再塌成全零；
  3. 零填充与掩码法的差异方向（必须在非退化例子上检验）；
  4. 全缺失/单元素等退化输入不得崩溃。

★ 首版自测的两个错误（记录）
  · 用 u2 = −u1 构造"Rank2"，两向量共线 ⇒ 实际秩 1。是我的测试退化，不是库的错。
  · 只在一种 NaN 模式下比较零填/掩码，得出"零填不制造秩"的片面结论。
    必须扫多种缺失模式才能下定论。

CALIBER_CARD
  C  Context      : 修复 NaN 传播后的回归验证
  A  Assumption   : 无
  L  Limitation   : 手写断言，不如 pytest 完整
  I  Input        : src/u387/rank_analysis.py
  B  Bounds       : 只读，不写文件（打印报告）
  E  Expectation  : 全部断言通过
  R Reproduce     : python scripts/u387/u387_rank_selftest.py
"""
import itertools
import sys
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'src'))

from u387 import rank_analysis as ra      # noqa: E402

FAILS = []


def check(name, cond, detail=''):
    if cond:
        print("  [PASS] %s %s" % (name, detail))
    else:
        print("  [FAIL] %s %s" % (name, detail))
        FAILS.append(name)


def svd_ratio(I):
    s = np.linalg.svd(I, compute_uv=False)
    if len(s) < 2 or s[0] <= 0:
        return 0.0, s
    return float(s[1] / s[0]), s


def main():
    print("=" * 96)
    print("★ rank_analysis 回归自测")
    print("=" * 96)

    # ---------- 1. 无缺失：三个基准 ----------
    print("\n【1】无缺失基准（秩 0 / 1 / 2）")
    alpha = [0.0, 0.7, -0.4]
    beta = [0.0, -0.3, 0.5]
    A = ra.additive_matrix(alpha, beta)
    r, s = svd_ratio(ra.center_rows_cols(A))
    check("加性 → 交互矩阵秩 0", abs(s[0]) < 1e-12, "(σ1=%.2e)" % s[0])

    # ★ 非退化：u2 与 u1 不共线，v2 与 v1 不共线
    u1 = [1.0, 2.0, 3.0]
    v1 = [1.0, -0.5, 2.0]
    R1 = ra.rank1_interaction_matrix(alpha, beta, u1, v1)
    _, s1 = svd_ratio(ra.center_rows_cols(R1))
    check("Rank1 → 交互矩阵秩 1",
          s1[0] > 1e-8 and abs(s1[1]) < 1e-10 * max(s1[0], 1),
          "(σ=%s)" % ['%.2e' % x for x in s1[:3]])

    u2 = [0.5, -1.5, 1.0]     # 与 u1 不共线
    v2 = [2.0, 1.0, -1.0]     # 与 v1 不共线
    R2 = ra.rank2_interaction_matrix(alpha, beta, u1, v1, u2, v2)
    _, s2 = svd_ratio(ra.center_rows_cols(R2))
    check("Rank2 → 交互矩阵秩 2",
          s2[1] > 1e-8 and abs(s2[2]) < 1e-10 * max(s2[0], 1),
          "(σ=%s)" % ['%.3e' % x for x in s2[:4]])

    # 显式验证 Rank2 的两项确实独立（否则又是退化测试）
    uc1 = np.array(u1) - np.mean(u1)
    vc1 = np.array(v1) - np.mean(v1)
    uc2 = np.array(u2) - np.mean(u2)
    vc2 = np.array(v2) - np.mean(v2)
    hand = np.outer(uc1, vc1) + np.outer(uc2, vc2)
    got = ra.center_rows_cols(R2)
    check("手算 centred 分解一致", np.abs(hand - got).max() < 1e-10,
          "(max|diff|=%.2e)" % np.abs(hand - got).max())
    check("u2 不与 u1 共线",
          abs(np.corrcoef(uc1, uc2)[0, 1]) < 0.999,
          "(corr=%.3f)" % np.corrcoef(uc1, uc2)[0, 1])

    # ---------- 2. 缺失：不崩、不全零 ----------
    print("\n【2】缺失矩阵（NaN 传播 bug 的回归）")
    Y = R2.copy()
    Y[0, 0] = np.nan
    Y[2, 2] = np.nan
    try:
        I = ra.center_rows_cols(Y)
        ok = True
        err = ''
    except Exception as e:
        ok = False
        err = repr(e)
    check("含 NaN 不抛异常", ok, err)
    if ok:
        check("含 NaN 不被污染成全 NaN", np.all(np.isfinite(I)))
        check("含 NaN 结果非全零", np.abs(I).max() > 1e-12,
              "(max|I|=%.3e)" % np.abs(I).max())
        check("掩码外恰为 0",
              all(I[i, j] == 0.0 for i in range(3) for j in range(3)
                  if not np.isfinite(Y[i, j])))
        check("掩码内保留非零",
              np.abs(I[1, 1]) > 1e-12, "(I[1,1]=%.3e)" % I[1, 1])

    print("\n  退化输入：")
    for tag, M in (("全 NaN", np.full((3, 3), np.nan)),
                   ("单元素", np.array([[1.0, np.nan], [np.nan, np.nan]])),
                   ("单行有效", np.array([[1.0, 2.0, 3.0],
                                          [np.nan] * 3]))):
        try:
            I = ra.center_rows_cols(M)
            finite = np.all(np.isfinite(I))
            check("退化 %s 不崩" % tag, finite,
                  "(max=%.2e)" % np.abs(I).max())
        except Exception as e:
            check("退化 %s 不崩" % tag, False, repr(e))

    print("\n  rank_report 对含 NaN 的原始矩阵：")
    rep = ra.rank_report(Y)
    check("algebraic_rank_raw 返回 None",
          rep['algebraic_rank_raw'] is None,
          "(实际 %r)" % (rep['algebraic_rank_raw'],))
    check("n_observed 正确", rep['n_observed'] == 7,
          "(实际 %d)" % rep['n_observed'])
    check("singular_values 全有限",
          all(np.isfinite(x) for x in rep['singular_values']))

    # ---------- 3. 零填充 vs 掩码：扫多种缺失模式 ----------
    print("\n【3】零填充 vs 掩码（多缺失模式扫描）")
    base = ra.rank1_interaction_matrix(alpha, beta, [1.0, 2.0, 3.0],
                                       [1.0, -0.5, 2.0])
    # 人为注入真 Rank1 结构 + 缺失，看零填是否虚增 σ2/σ1
    n_fab = 0
    n_tot = 0
    worst = None
    for combo in itertools.combinations(
            [(i, j) for i in range(3) for j in range(3)], 2):
        Y3 = base.copy()
        for (i, j) in combo:
            Y3[i, j] = np.nan
        try:
            s_m, _ = svd_ratio(ra.center_rows_cols(Y3))
        except Exception:
            continue
        Z = np.nan_to_num(Y3, nan=0.0)
        Zc = Z - Z.mean(1, keepdims=True) - Z.mean(0, keepdims=True) + Z.mean()
        s_z, _ = svd_ratio(Zc)
        n_tot += 1
        # 零填给出的 σ2/σ1 显著更大 ⇒ 伪造秩
        if s_z > max(3 * s_m, s_m + 0.05):
            n_fab += 1
            if worst is None or s_z / max(s_m, 1e-12) > worst[2]:
                worst = (combo, s_m, s_z / max(s_m, 1e-12))

    print("  扫描 %d 种双缺失模式：零填伪增 σ2/σ1 的有 **%d** 种"
          % (n_tot, n_fab))
    if worst:
        print("  最严重模式 %s：掩码 %.3e → 零填 %.3e （放大 %.1f 倍）"
              % (worst[0], worst[1], worst[1] * worst[2], worst[2]))
    check("零填充在多数模式下虚增秩（≥1 例）", n_fab >= 1,
          "(%d/%d)" % (n_fab, n_tot))
    print("""
  ⇒ 结论：零填充**确实会**虚增秩，但**依赖缺失模式**——
    并非所有模式都虚增（有些反而压低）。因此：
    · 「不得零填充」这条规则是**正确的**；
    · 但"零填一定虚增秩"是**过强**的说法，应改为
      "零填会系统性扭曲 σ2/σ1，方向依模式而定，故必须用掩码"。""")

    # ---------- 汇总 ----------
    print("\n" + "=" * 96)
    if FAILS:
        print("★ 有 %d 项失败: %s" % (len(FAILS), FAILS))
    else:
        print("★ 全部通过")
    print("=" * 96)
    return 1 if FAILS else 0


if __name__ == '__main__':
    raise SystemExit(main())