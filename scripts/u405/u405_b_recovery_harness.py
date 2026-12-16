# -*- coding: utf-8 -*-
"""
u405_b_recovery_harness.py — U405-B 回收测试 R1–R3（估计器验证，无需量子软件）
=====================================================================================
★ 这个 harness 检验什么、不检验什么

  检验：**统计估计器**（提议 → 权重 → 双比值 F）能否在已知真值下回收 F。
  不检验：力场/DFT 的物理精度（那是 R4–R6，需要 xTB/DFT，当前 BLOCKED）。

★ 为什么必须分开

  P6 预实验的失败有两个候选原因：
    (a) 估计器无效（对非玻尔兹曼提议做 exp(-beta E) 重加权）
    (b) 采样不足（N 太小）
  本 harness 用**真值可精确枚举**的离散模型把这两者分离，
  并回答关键问题：当提议密度 q 未知或被误设为 q ∝ g 时，误差是否随 N 消失？

★ 模型（精确可解）

  离散态 k = 1..K，能量 E_k，简并度 g_k（盆地体积）。
  真实玻尔兹曼权重  p_k ∝ g_k exp(-beta E_k)。
  "就绪测度"        D_{M,L} = sum_{k in ready} g_k exp(-beta E_k)
  交互选择性双比值  F = (D_A,I D_B,II) / (D_B,I D_A,II)   （T-U405-1）

  提议密度（可调）  q_k ∝ g_k exp(-lam beta E_k)，lam=1 为正确玻尔兹曼采样；
                    lam>1 表示"偏向低能构象"（ETKDG 类偏差）。

  估计器：
    IS-full  : w_k = g_k exp(-beta E_k) / q_k    （知道 q，自归一化 IS）
    IS-Boltz : w_k = exp(-beta E_k)              （不知道 q/g，假设 q ∝ g —— P6 预实验做法）

CALIBER_CARD
  C  Context      : U405-B 回收测试中可离线执行的部分（R1–R3）
  A  Assumption   : 离散态模型；精确可枚举真值；提议密度已知或被误设
  L  Limitation   : 不涉及真实分子、力场、溶剂；只验证估计器，不验证物理
  I  Input        : 无（自洽构造）
  B  Bounds       : outputs/u405/method_validation/
  E  Expectation  : IS-Boltz 在 lam≠1 时有 N-无关偏差；IS-full 收敛
  R Reproduce     : python scripts/u405/u405_b_recovery_harness.py
"""
import csv
import io
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'outputs', 'u405', 'method_validation')

RT = 0.00198720425864 * 298.15          # kcal/mol, 298.15 K
BETA = 1.0 / RT
SEED = 20261216
N_GRID = (32, 128, 512, 2048, 8192)
N_SEEDS = 40
K = 12                                   # 盆地（提议）数
READY = np.arange(4)                     # 就绪子集（前 4 个盆地）


def landscape(offset_ready=0.0, base_step=0.30, degeneracy_pow=1.0):
    """构造一个"胞"的能量与简并度"""
    E = base_step * np.arange(K, dtype=float)
    E[:len(READY)] += offset_ready
    g = (np.arange(1, K + 1, dtype=float)) ** degeneracy_pow
    return E, g


def exact_D(E, g):
    """D = sum_{k in ready} g_k exp(-beta E_k)"""
    return float(np.sum(g[READY] * np.exp(-BETA * E[READY])))


def proposal(E, g, lam):
    """q_k ∝ g_k exp(-lam beta E_k)"""
    w = g * np.exp(-lam * BETA * E)
    return w / w.sum()


def estimate_D(E, g, q, samples, mode):
    """由提议样本估计 D"""
    if mode == 'IS-full':
        w = (g * np.exp(-BETA * E)) / q
    elif mode == 'IS-Boltz':
        w = np.exp(-BETA * E)
    else:
        raise ValueError(mode)
    ws = w[samples]
    ready = np.zeros(K, dtype=float)
    ready[READY] = 1.0
    return float(np.sum(ws * ready[samples]))


def build_cells(scenario):
    """返回 4 个胞 (E,g)，键为 (metal, ligand)"""
    if scenario == 'null':
        E, g = landscape(0.0)
        return {(m, l): (E.copy(), g.copy()) for m in 'AB' for l in ('I', 'II')}
    offs = {('A', 'I'): 0.00, ('B', 'I'): 0.20,
            ('A', 'II'): 0.35, ('B', 'II'): 0.15}
    return {k: landscape(v) for k, v in offs.items()}


def exact_F(cells):
    D = {k: exact_D(E, g) for k, (E, g) in cells.items()}
    return (D[('A', 'I')] * D[('B', 'II')]) / (D[('B', 'I')] * D[('A', 'II')]), D


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 96)
    print("U405-B 回收测试 R1–R3：估计器验证（真值精确可枚举）")
    print("=" * 96)
    print("  RT = %.4f kcal/mol ; beta = %.6f ; K=%d 个盆地 ; 就绪子集 %d 个"
          % (RT, BETA, K, len(READY)))
    print("  种子基准 = %d ; 每个 (N, 估计器, lam) 组合 %d 次独立重复"
          % (SEED, N_SEEDS))

    rows = []
    for scenario in ('null', 'interaction'):
        cells = build_cells(scenario)
        F_true, D_true = exact_F(cells)
        dG_true = RT * np.log(F_true)
        print("\n" + "=" * 96)
        print("场景 = %s   F_true = %.6f   ddG_true = %+.4f kcal/mol (%.3f kJ/mol)"
              % (scenario, F_true, dG_true, dG_true * 4.184))
        print("=" * 96)
        print("  %-10s %-6s %-9s %-11s %-11s %-10s %s"
              % ('估计器', 'lam', 'N', 'ddG 中位', 'ddG 95%区间', 'ESS/N', '偏差'))

        for lam in (0.0, 1.0, 1.3, 1.6):
            for mode in ('IS-full', 'IS-Boltz'):
                for N in N_GRID:
                    dgs, esss = [], []
                    rng = np.random.default_rng(SEED)
                    for _ in range(N_SEEDS):
                        Dhat = {}
                        for key, (E, g) in cells.items():
                            q = proposal(E, g, lam)
                            s = rng.choice(K, size=N, p=q)
                            Dhat[key] = estimate_D(E, g, q, s, mode)
                            if mode == 'IS-full':
                                w = (g * np.exp(-BETA * E)) / q
                            else:
                                w = np.exp(-BETA * E)
                            ws = w[s]
                            esss.append(float(ws.sum() ** 2 / np.sum(ws ** 2)))
                        num = Dhat[('A', 'I')] * Dhat[('B', 'II')]
                        den = Dhat[('B', 'I')] * Dhat[('A', 'II')]
                        if num > 0 and den > 0:
                            Fh = num / den
                            if Fh > 0:
                                dgs.append(RT * np.log(Fh))
                    if not dgs:
                        continue
                    dgs = np.array(dgs)
                    med = float(np.median(dgs))
                    lo, hi = np.percentile(dgs, [2.5, 97.5])
                    bias = med - dG_true
                    ess_mean = float(np.mean(esss) / N) if esss else float('nan')
                    print("  %-10s %-6.1f %-9d %+-11.4f [%+-7.4f,%+-7.4f] %-10.4f %+.4f"
                          % (mode, lam, N, med, lo, hi, ess_mean, bias))
                    rows.append(dict(scenario=scenario, estimator=mode, lam=lam,
                                     N=N, F_true=round(F_true, 6),
                                     dG_true=round(dG_true, 6),
                                     dG_median=round(med, 6),
                                     dG_lo=round(lo, 6), dG_hi=round(hi, 6),
                                     bias=round(bias, 6),
                                     ess_over_N=round(ess_mean, 6),
                                     covers_truth=int(lo <= dG_true <= hi)))

    # ---------- 关键判读 ----------
    print("=" * 96)
    print("★ 判读")
    print("=" * 96)

    def pick(scn, est, lam, N, key):
        for r in rows:
            if (r['scenario'] == scn and r['estimator'] == est
                    and abs(r['lam'] - lam) < 1e-9 and r['N'] == N):
                return r[key]
        return float('nan')

    print("\n  【R1】真值可枚举 => IS-full 在 lam=1 时应近似无偏")
    for N in N_GRID:
        print("    N=%-6d IS-full lam=1 中位 ddG=%+.5f  偏差=%+.5f"
              % (N, pick('interaction', 'IS-full', 1.0, N, 'dG_median'),
                 pick('interaction', 'IS-full', 1.0, N, 'bias')))

    print("\n  【R2a】边界：lam=0（均匀提议 q∝g）时 IS-Boltz 是否无偏？")
    for N in N_GRID:
        print("    N=%-6d IS-Boltz lam=0 偏差=%+.5f   ESS/N=%.4f"
              % (N, pick('interaction', 'IS-Boltz', 0.0, N, 'bias'),
                 pick('interaction', 'IS-Boltz', 0.0, N, 'ess_over_N')))
    print("    IS-full lam=0 对照：")
    for N in N_GRID:
        print("    N=%-6d IS-full  lam=0 偏差=%+.5f   ESS/N=%.4f"
              % (N, pick('interaction', 'IS-full', 0.0, N, 'bias'),
                 pick('interaction', 'IS-full', 0.0, N, 'ess_over_N')))

    print("\n  【R2】提议偏差 lam=1.6 时：IS-Boltz 的偏差是否随 N 消失？")
    for N in N_GRID:
        print("    N=%-6d IS-Boltz lam=1.6 偏差=%+.5f   ESS/N=%.4f"
              % (N, pick('interaction', 'IS-Boltz', 1.6, N, 'bias'),
                 pick('interaction', 'IS-Boltz', 1.6, N, 'ess_over_N')))
    print("    IS-full lam=1.6 对照（知道 q => 应无偏收敛）：")
    for N in N_GRID:
        print("    N=%-6d IS-full  lam=1.6 偏差=%+.5f   ESS/N=%.4f"
              % (N, pick('interaction', 'IS-full', 1.6, N, 'bias'),
                 pick('interaction', 'IS-full', 1.6, N, 'ess_over_N')))

    print("\n  【R3】零对照：真值 ddG=0 时，区间是否覆盖 0（假阳性控制）")
    for lam in (0.0, 1.0, 1.3, 1.6):
        for mode in ('IS-full', 'IS-Boltz'):
            cov = pick('null', mode, lam, 8192, 'covers_truth')
            lo = pick('null', mode, lam, 8192, 'dG_lo')
            hi = pick('null', mode, lam, 8192, 'dG_hi')
            print("    lam=%-4.1f %-9s N=8192 区间=[%+.4f,%+.4f]  覆盖0=%s"
                  % (lam, mode, lo, hi, 'YES' if cov == 1 else '**NO**'))

    p = os.path.join(OUT, 'R1_R3_ESTIMATOR_RESULTS.csv')
    with io.open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow(r)
    print("\n-> %s  (%d 行)" % (p, len(rows)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
