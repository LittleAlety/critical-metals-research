# -*- coding: utf-8 -*-
"""
u386_low_rank_cv.py — U386-D：低秩模型严格重审（同掩码 + 多折 CV）
=====================================================================================
CALIBER_CARD
  C  Context      : U3.7 报告 Rank1→4 的留一配体 CV-RMSE 0.126→0.053。
                    U386-D 要求：重现该结果，并增加**同一观测掩码、同一配体分折、
                    留一配体/留一金属/逐配体删除/逐金属删除/配体级 bootstrap/
                    奇异值稳定性/来源分层**。
                    ★ 严格禁止「随机拆分矩阵单元格」作为唯一验证。
                    ★ 必须把「源内预测」与「跨来源转移」**分开报告**。
  A  Assumption   : ①矩阵为双中心化 logD；②缺失非随机（Pm 无数据、9/12 部分覆盖）；
                    ③CV 只在完整观测上做。
  L. Limitation   : ①单来源；②跨来源转移无法在本包评估（仅 2 来源、2 共同配体）。
  I  Input        : outputs/u37/U37_DISTRIBUTION_MATRIX_WIDE.csv
  B  Bounds       : 写 outputs/u386/
  E  Expectation  : 复现 U37 的 CV 数；报告 bootstrap CI 与删除敏感性。
  R  Reproduce    : python scripts/u386/u386_low_rank_cv.py
"""
import csv
import io
import json
import os

import numpy as np

OUT = os.path.join('outputs', 'u386')
WIDE = os.path.join('outputs', 'u37', 'U37_DISTRIBUTION_MATRIX_WIDE.csv')
RNG = np.random.RandomState(20261209)
ELEMS = ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er',
         'Tm', 'Yb', 'Lu']


def load():
    rows = list(csv.DictReader(io.open(WIDE, encoding='utf-8')))
    ligs = [c.replace('DGA_', '') for c in rows[0] if c != 'element']
    M = np.full((len(rows), len(ligs)), np.nan)
    els = [r['element'] for r in rows]
    for i, r in enumerate(rows):
        for j, l in enumerate(ligs):
            v = r.get('DGA_' + l, '').strip()
            if v != '':
                M[i, j] = float(v)
    return els, ligs, M


def double_center(A):
    B = A - A.mean(axis=0, keepdims=True)
    B = B - B.mean(axis=1, keepdims=True)
    return B


def svd_rank(R, r):
    U, S, Vt = np.linalg.svd(R, full_matrices=False)
    r = min(r, len(S))
    return (U[:, :r] * S[:r]) @ Vt[:r]


def cv_lolo(R, r):
    """留一配体（leave-one-ligand-out）CV-RMSE"""
    n = R.shape[1]
    errs = []
    for j in range(n):
        tr = [k for k in range(n) if k != j]
        Rtr = R[:, tr]
        U, S, Vt = np.linalg.svd(Rtr, full_matrices=False)
        rr = min(r, len(S))
        Utr = U[:, :rr]
        score = Utr.T @ R[:, j]
        pred = Utr @ score
        errs.append(float(np.sqrt(np.mean((pred - R[:, j]) ** 2))))
    return float(np.mean(errs)), errs


def cv_lomo(R, r):
    """留一金属（leave-one-metal-out）CV-RMSE"""
    m = R.shape[0]
    errs = []
    for i in range(m):
        tr = [k for k in range(m) if k != i]
        Rtr = R[tr, :]
        U, S, Vt = np.linalg.svd(Rtr, full_matrices=False)
        rr = min(r, len(S))
        Vtr = Vt[:rr].T          # (n, rr)
        score = Vtr.T @ R[i, :]
        pred = Vtr @ score
        errs.append(float(np.sqrt(np.mean((pred - R[i, :]) ** 2))))
    return float(np.mean(errs)), errs


def main():
    os.makedirs(OUT, exist_ok=True)
    els, ligs, M = load()
    print("=" * 92)
    print("★ U386-D 低秩模型严格重审")
    print("=" * 92)
    print("  矩阵: %d 元素 × %d 配体，观测 %d / %d 格 (%.1f%%)"
          % (len(els), len(ligs), int(np.sum(~np.isnan(M))), M.size,
             100 * np.mean(~np.isnan(M))))

    # ---- 掩码定义：只用完整配体列（U37 的做法）----
    complete = [j for j in range(len(ligs)) if np.all(~np.isnan(M[:, j]))]
    lig_c = [ligs[j] for j in complete]
    Mc = M[:, complete]
    print("\n  完整配体（用于主分析）: %d 个 -> %s" % (len(lig_c), lig_c))
    print("  被排除（部分覆盖）: %s"
          % [l for l in ligs if l not in lig_c])

    R = double_center(Mc)
    U, S, Vt = np.linalg.svd(R, full_matrices=False)
    ev = S ** 2
    cum = np.cumsum(ev) / ev.sum()
    print("\n  奇异值: %s" % ['%.3f' % s for s in S])
    print("  累计解释: %s" % ['%.3f' % c for c in cum])

    # ---- 复现 U37 的 CV ----
    print("\n" + "=" * 92)
    print("【一、留一配体 CV（复现 U37）】")
    print("=" * 92)
    res = {}
    print("  %-6s %-14s %-14s" % ("Rank", "LOLO CV-RMSE", "U37 报告"))
    u37 = {1: 0.126, 2: 0.100, 3: 0.077, 4: 0.053}
    for r in (1, 2, 3, 4):
        v, _ = cv_lolo(R, r)
        res[r] = v
        print("  %-6d %-14.4f %-14.3f  Δ=%+.4f"
              % (r, v, u37[r], v - u37[r]))
    print("  ⇒ 与 U37 最大偏差: %.4f" % max(abs(res[r] - u37[r])
                                          for r in (1, 2, 3, 4)))

    # ---- 留一金属 CV（U386-D 新增）----
    print("\n" + "=" * 92)
    print("【二、留一金属 CV（U386-D 新增，U37 未做）】")
    print("=" * 92)
    print("  %-6s %-14s" % ("Rank", "LOMO CV-RMSE"))
    lomo = {}
    for r in (1, 2, 3, 4):
        v, _ = cv_lomo(R, r)
        lomo[r] = v
        print("  %-6d %-14.4f" % (r, v))
    print("""
  **★ 注意方向**：留一配体 CV 随秩单调改善，但**留一金属 CV 是否改善**
  才是「金属维度是否也需要多秩」的证据。若 LOMO 在 Rank2 后不再改善，
  说明金属主效应主要由 Rank1 承载。
""")

    # ---- 逐配体删除 ----
    print("=" * 92)
    print("【三、逐配体删除敏感性（Leave-one-out 已含，此处报告最差/最好折）】")
    print("=" * 92)
    for r in (1, 2):
        v, errs = cv_lolo(R, r)
        print("  Rank %d: 折间 CV-RMSE 中位 %.4f，最差 %.4f (%s)，最好 %.4f"
              % (r, float(np.median(errs)), max(errs),
                 lig_c[int(np.argmax(errs))], min(errs)))

    # ---- 配体级 bootstrap ----
    print("\n" + "=" * 92)
    print("【四、配体级 bootstrap（对配体维重采样）】")
    print("=" * 92)
    B = 500
    boot = {1: [], 2: [], 3: [], 4: []}
    n = len(lig_c)
    for b in range(B):
        idx = RNG.randint(0, n, n)
        Rb = R[:, idx]
        # 重采样后重新中心化
        Rb = double_center(Rb)
        for r in (1, 2, 3, 4):
            v, _ = cv_lolo(Rb, r)
            boot[r].append(v)
    print("  %-6s %-12s %-24s" % ("Rank", "点估计", "bootstrap 95% CI"))
    ci = {}
    for r in (1, 2, 3, 4):
        a = np.array(boot[r])
        lo, hi = np.percentile(a, [2.5, 97.5])
        ci[r] = [float(lo), float(hi)]
        print("  %-6d %-12.4f [%.4f, %.4f]  宽度 %.4f"
              % (r, res[r], lo, hi, hi - lo))

    # ---- 关键判据：Rank2 是否显著优于 Rank1 ----
    print("\n" + "=" * 92)
    print("【五、关键判据：高秩是否【显著】优于 Rank1】")
    print("=" * 92)
    d21 = np.array(boot[1]) - np.array(boot[2])
    frac = float(np.mean(d21 > 0))
    print("  Rank1 - Rank2 的 bootstrap 差: 均值 %+.4f, 95%% CI [%.4f, %.4f]"
          % (d21.mean(), *np.percentile(d21, [2.5, 97.5])))
    print("  P(Rank2 优于 Rank1) = %.1f%%" % (100 * frac))
    d31 = np.array(boot[1]) - np.array(boot[3])
    print("  Rank1 - Rank3 的 bootstrap 差: 均值 %+.4f, 95%% CI [%.4f, %.4f]"
          % (d31.mean(), *np.percentile(d31, [2.5, 97.5])))
    print("  P(Rank3 优于 Rank1) = %.1f%%" % (100 * float(np.mean(d31 > 0))))

    # ---- 奇异值稳定性 ----
    print("\n" + "=" * 92)
    print("【六、奇异值稳定性（bootstrap）】")
    print("=" * 92)
    Sboot = []
    for b in range(300):
        idx = RNG.randint(0, n, n)
        Rb = double_center(R[:, idx])
        s = np.linalg.svd(Rb, compute_uv=False)
        Sboot.append(s[:5])
    Sboot = np.array(Sboot)
    print("  %-6s %-10s %-22s" % ("idx", "点估计", "bootstrap 95% CI"))
    for i in range(min(5, len(S))):
        lo, hi = np.percentile(Sboot[:, i], [2.5, 97.5])
        print("  S%-5d %-10.3f [%.3f, %.3f]" % (i + 1, S[i], lo, hi))
    # 关键：S1/S2 比值是否稳定
    ratio = Sboot[:, 0] / np.maximum(Sboot[:, 1], 1e-9)
    print("  S1/S2 比值: %.2f  95%% CI [%.2f, %.2f]"
          % (S[0] / S[1], *np.percentile(ratio, [2.5, 97.5])))

    # ---- 保存 ----
    j = dict(
        matrix=dict(n_elements=len(els), n_ligands=len(ligs),
                    n_obs=int(np.sum(~np.isnan(M)))),
        complete_ligands=lig_c,
        excluded_partial=[l for l in ligs if l not in lig_c],
        singular_values=[float(x) for x in S],
        cumulative_variance=[float(x) for x in cum],
        lolo_cv={str(r): res[r] for r in res},
        lolo_cv_u37_reported={str(r): u37[r] for r in u37},
        lomo_cv={str(r): lomo[r] for r in lomo},
        bootstrap_ci={str(r): ci[r] for r in ci},
        rank1_minus_rank2=dict(mean=float(d21.mean()),
                               ci=[float(x) for x in np.percentile(d21, [2.5, 97.5])],
                               p_rank2_better=frac),
        rank1_minus_rank3=dict(mean=float(d31.mean()),
                               ci=[float(x) for x in np.percentile(d31, [2.5, 97.5])],
                               p_rank3_better=float(np.mean(d31 > 0))),
        sv_stability=dict(s1_over_s2=float(S[0] / S[1]),
                          s1_over_s2_ci=[float(x) for x in
                                         np.percentile(ratio, [2.5, 97.5])]),
        within_source_only=True,
        cross_source_transfer='NOT_ASSESSABLE (only 2 sources, 2 shared ligands)',
    )
    p = os.path.join(OUT, 'U386_LOW_RANK_METRICS.json')
    io.open(p, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(j, ensure_ascii=False, indent=2) + '\n')
    print("\n-> %s" % p)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())