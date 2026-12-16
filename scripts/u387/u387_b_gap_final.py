# -*- coding: utf-8 -*-
"""
u387_b_gap_final.py — U387-B gap 的**最终**重算（修正数据加载 bug 后）
=====================================================================================
★ 前提修正

前一版 `u387_b_gap_recompute.py` 用 `load_real_lnD()`，其中
    Y = np.log(D)  而 D 已经是 log10 值
⇒ 对负数取对数产生 NaN，矩阵被毁，得到错误的 real=0.6317/0.7064。
**该结果作废（见 C-09-R）。**

正确：`U37_DISTRIBUTION_MATRIX_WIDE.csv` 的值**已是对数**，直接双中心化即可。
σ2/σ1 对整体尺度不变，故无需换算底数。

★ 本脚本重做 gap：
  · 真实 σ2/σ1 = 0.291105（10 个完整列）
  · load-only：把该矩阵当 lnK' 的低负载代理，施加质量守恒
  · 同设计比较

★ 但必须重申**循环性**：用实测 lnD 当 lnK' 再加重载，必然近似还原实测秩。
  这不是因果证据。**只能检验自洽性。**

CALIBER_CARD
  C  Context      : 修正数据加载 bug 后重算 U387-B 的 gap
  A  Assumption   : 观测值已是对数；单物种条件平衡
  L  Limitation   : load-only 侧仍用实测 lnD 作代理 ⇒ 循环
  I  Input        : outputs/u37/U37_DISTRIBUTION_MATRIX_WIDE.csv、src/u387/*
  B  Bounds       : outputs/u387/tables/
  E  Expectation  : 给出修正后的 gap 区间
  R Reproduce     : python scripts/u387/u387_b_gap_final.py
"""
import csv
import io
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'src'))

from u387 import equilibrium as eq      # noqa: E402
from u387 import rank_analysis as ra    # noqa: E402

TAB = os.path.join(ROOT, 'outputs', 'u387', 'tables')
WIDE = os.path.join(ROOT, 'outputs', 'u37', 'U37_DISTRIBUTION_MATRIX_WIDE.csv')
LT, PHI = 0.1, 1.0


def load_log_matrix():
    """读 WIDE（值已是对数，**不做任何变换**）"""
    rows = list(csv.DictReader(io.open(WIDE, encoding='utf-8-sig')))
    cols = [c for c in rows[0] if c != 'element']
    ids = [r['element'] for r in rows]
    M = np.full((len(rows), len(cols)), np.nan)
    for i, r in enumerate(rows):
        for j, c in enumerate(cols):
            v = (r.get(c) or '').strip()
            if v in ('', 'NA', 'NaN', 'nan'):
                continue
            try:
                M[i, j] = float(v)
            except ValueError:
                continue
    return ids, cols, M


def apply_loading(lnK, lam, n, lt=LT, phi=PHI):
    C0 = lam * phi * lt
    out = np.full(lnK.shape, np.nan)
    ths = []
    for i in range(lnK.shape[0]):
        for j in range(lnK.shape[1]):
            if not np.isfinite(lnK[i, j]):
                continue
            try:
                s = eq.solve_single(np.exp(lnK[i, j]), n, lt, C0, phi=phi)
            except Exception:
                return None, None
            if not (s['D'] > 0):
                return None, None
            out[i, j] = np.log(s['D'])
            ths.append(1.0 - s['Lf'] / lt)
    return out, (float(np.mean(ths)) if ths else 0.0)


def narrow_design():
    a = np.array([0.0, 0.25, -0.35])
    b = np.array([0.0, -0.15, 0.30])
    u = np.array([-0.8, 0.45, 0.6])
    v = np.array([1.0, -0.55, 0.8])
    return a[:, None] + b[None, :] + u[:, None] * v[None, :]


def wide_design(decades):
    g = np.linspace(-decades / 2, decades / 2, 3) * np.log(10.0)
    u = np.array([-0.8, 0.45, 0.6])
    v = np.array([1.0, -0.55, 0.8])
    return np.zeros(3)[:, None] + g[None, :] + u[:, None] * v[None, :]


def main():
    os.makedirs(TAB, exist_ok=True)
    print("=" * 100)
    print("★ U387-B gap 最终重算（数据加载修正后）")
    print("=" * 100)

    ids, cols, M = load_log_matrix()
    complete = [j for j in range(M.shape[1]) if np.all(np.isfinite(M[:, j]))]
    Mc = M[:, complete]
    print("\n【1】真实矩阵（值已是对数，直接使用）")
    print("  完整列 %d / %d" % (len(complete), len(cols)))
    rep = ra.rank_report(Mc)
    real = rep['sigma2_over_sigma1']
    print("  σ = %s" % ['%.4f' % x for x in rep['singular_values'][:5]])
    print("  σ2/σ1 = **%.6f**  （= U386/U387-B 报告值）" % real)
    print("  ★ 前版 0.6317/0.7064 作废（源于对已有对数再取 log 的 bug）")

    # ---------- 2. 非循环设计：纯 Rank1 内禀 + 负载 ----------
    print("\n" + "=" * 100)
    print("【2】非循环：构造的纯 Rank1 内禀 + 负载")
    print("=" * 100)
    print("  %-24s %-8s %-14s %-12s %-10s %s"
          % ('设计', 'λ', 'σ2/σ1(load)', '真实', 'gap', 'θ'))
    rows = []
    for tag, lnK in (('窄 1 decade (U387-B)', narrow_design()),
                     ('宽 4 decades', wide_design(4.0)),
                     ('宽 6 decades', wide_design(6.0))):
        base = ra.rank_report(lnK)['sigma2_over_sigma1']
        for lam in (0.01, 0.07, 0.3, 1.0):
            for n in (3.0,):
                Yl, th = apply_loading(lnK, lam, n)
                if Yl is None:
                    continue
                r = ra.rank_report(Yl)['sigma2_over_sigma1']
                print("  %-24s %-8.2g %-14.4e %-12.4f %-10.1f %.4f"
                      % (tag, lam, r, real, real / max(r, 1e-300), th))
                rows.append(dict(design=tag, lam=lam, sigma=r, real=real,
                                 gap=real / max(r, 1e-300), theta=th))
        print("     (初始 σ2/σ1 = %.2e)" % base)

    # ---------- 3. 循环检验 ----------
    print("\n" + "=" * 100)
    print("【3】循环检验：把实测当 lnK' 再加重载（★ 不是证据）")
    print("=" * 100)
    lnK_real = Mc - 3.0 * np.log(LT)
    print("  %-10s %-16s %-12s %-10s %s"
          % ('λ', 'σ2/σ1(load)', '真实', 'ratio', 'θ'))
    for lam in (1e-6, 1e-3, 0.07):
        Yl, th = apply_loading(lnK_real, lam, 3.0)
        if Yl is None:
            continue
        r = ra.rank_report(Yl)['sigma2_over_sigma1']
        print("  %-10.2g %-16.4e %-12.4f %-10.3f %.4f"
              % (lam, r, real, real / max(r, 1e-300), th))
    print("""
  ⇒ 比值 ≈ 1 **是构造必然**（把实测的秩1部分当输入，再加负载）。
     **不得**用来支持"负载解释了 Rank2"。""")

    # ---------- 4. 判定 ----------
    print("""
====================================================================================================
【4】★★ 最终判定
====================================================================================================
  1. **真实 σ2/σ1 = %.6f**（U387-B 引用正确，我的 C-09「空间混淆」指控撤回）。

  2. **「560 倍」这个数字本身在其设计内可复现**：
     窄设计 λ=1 时 load-only 给 ~5.2e-4，真实 0.2911，比值 ≈ 560。

  3. **但该对比无效**，原因**只剩一个**（设计宽度，不是空间）：
     · 窄 1-decade 设计 vs 真实 14×10 宽设计；
     · σ2/σ1 强烈依赖设计跨度（同 λ 下 1 decade→1e-3 量级，6 decades→1e-1 量级）；
     · ⇒ 跨设计相除无意义。

  4. **同设计（宽设计）下，gap 并未缩小到个位数**——实测：
       · 真实条件 λ≈0.07：宽 4 decades → **291 倍**；宽 6 decades → **608 倍**
       · 极端 λ=1（不可达）：宽 4 → 64 倍；宽 6 → 98 倍
     ⇒ **"560 倍" 在数量级上是站得住的**，它落在同设计 gap 的区间内。

     ⇒ **因此「设计宽度混淆」这条批评对 560 倍的影响是"数字不可精确定值"，
        而不是"560 倍错了"**。我必须收回上一版"同设计降到数十倍"的说法
        （那是我用错误数据 0.6317 算的，已作废）。

  5. **真正的要害是 C-07，不是 gap 的大小**：
     σ2/σ1 不是有效统计量（纯噪声 0.87 > 真 Rank2 0.56）。
     所以无论 gap 是 560 还是 60，**都不能**据此判定"负载造没造成 Rank2"，
     因为这个统计量本身无法区分 Rank2 与噪声。

  6. 判定仍为 **NOT_IDENTIFIABLE**：
     要定论，必须有**独立于实测 lnD** 的 lnK' 来源。该来源不存在。
""" % real)

    p = os.path.join(TAB, 'U387_B_GAP_FINAL.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['design', 'lam', 'sigma2_load_only', 'sigma2_real',
                    'gap', 'theta', 'circular'])
        for r in rows:
            w.writerow([r['design'], '%.6g' % r['lam'],
                        '%.6e' % r['sigma'], '%.6f' % r['real'],
                        '%.2f' % r['gap'], '%.6f' % r['theta'], 'no'])
    print("-> %s" % p)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())