# -*- coding: utf-8 -*-
"""
u060_lead_d01_rank_test.py — 对 D01/EHEHPA 做正式的秩检验（含零模型校准）
=====================================================================================
CALIBER_CARD
  C  Context      : `u060_lead_d01_power.py` 在 D01 的 EHEHPA 组（5 金属 × 2 浓度）
                    算出二阶子式 max|det| = 2.42。
                    ★ **但「非零」不等于「显著」**——必须与【零模型分布】比较。
                    ★ 本脚本做正式的假设检验：
                      ① H0（rank-1 完全中介）：J_ia = ν_i · b_a
                      ② 用【同一设计】的合成 H0 数据估计零分布
                      ③ 给出 p 值与结论
                    ★ 关键：本数据集**没有误差列**，必须**假设**噪声水平，
                      并做**敏感性扫描**（σ 从 0.01 到 0.3）。
  A  Assumption   : ①lg_D 是 log10；②组内温度/稀释剂/相比一致（无列可查）；
                    ③噪声为 lnD 的加性高斯，σ 待扫。
  L. Limitation   : ①无真实误差估计；②只有 2 个浓度水平（对估计 ∂lnD/∂lnL_T 很弱）；
                    ③金属对共享端点 ⇒ 不独立。
  I  Input        : datasets/raw/D01/ree_lgD_pH_data_clean.csv
  B  Bounds       : 只写 outputs/u060/
  E  Expectation  : 给出 p 值、零分布、以及「能否拒绝 H0」的判定。
  R  Reproduce    : python scripts/u060/u060_lead_d01_rank_test.py
"""
import csv
import io
import os
from collections import defaultdict

import numpy as np

OUT = os.path.join('outputs', 'u060')
SRC = 'datasets/raw/D01/ree_lgD_pH_data_clean.csv'
LN10 = np.log(10.0)
RNG = np.random.RandomState(20261208)


def fnum(s):
    try:
        return float(str(s).strip())
    except (ValueError, TypeError):
        return None


def load_group(ext='EHEHPA'):
    rows = list(csv.DictReader(io.open(SRC, encoding='utf-8-sig')))
    data = []
    for r in rows:
        if str(r['extractant']).strip() != ext:
            continue
        c = fnum(r.get('concentration_M'))
        lgD = fnum(r.get('lg_D'))
        pH = fnum(r.get('pH'))
        if c is None or lgD is None or pH is None or c <= 0:
            continue
        data.append(dict(conc=c, ree=str(r['ree']).strip(),
                         pH=pH, lnD=lgD * LN10))

    # ★ 关键修正：不能要求【所有】稀土共享浓度，那会把条件卡到只剩 1 个浓度。
    #   正确做法：先找出「自身有 ≥2 个浓度水平」的稀土，再取它们的共同浓度。
    by_ree = defaultdict(set)
    for d in data:
        by_ree[d['ree']].add(d['conc'])

    # 第一步：只要有 ≥2 个浓度的稀土
    cand = [m for m, cs in by_ree.items() if len(cs) >= 2]
    if not cand:
        return None, None, None

    # 第二步：在这些候选里找最大的「共享 ≥2 个浓度」的子集
    #   用贪心：以每个浓度组合为候选，找覆盖最多金属的
    from itertools import combinations
    best = (None, [])
    all_conc = sorted(set().union(*[by_ree[m] for m in cand]))
    for r in range(len(all_conc), 1, -1):
        for combo in combinations(all_conc, r):
            s = set(combo)
            covered = [m for m in cand if s <= by_ree[m]]
            if len(covered) > len(best[1]):
                best = (sorted(s), covered)
        if len(best[1]) >= 2:
            break

    common, metals = best
    if not metals or len(common) < 2:
        return None, None, None

    sub = [d for d in data if d['ree'] in metals and d['conc'] in common]
    return sub, metals, common


def estimate_J(sub, metals, common):
    """估计 J_i = (∂lnD/∂lnL_T, ∂lnD/∂pH)"""
    J = {}
    for m in metals:
        # 每个浓度上拟合 lnD vs pH
        slopes = {}
        intercepts = {}
        for c in common:
            pts = [d for d in sub if d['ree'] == m and d['conc'] == c]
            if len(pts) < 3:
                continue
            pH = np.array([d['pH'] for d in pts])
            lnD = np.array([d['lnD'] for d in pts])
            if np.std(pH) < 1e-9:
                continue
            b, a = np.polyfit(pH, lnD, 1)
            slopes[c] = b
            intercepts[c] = a
        if len(slopes) < 2:
            continue
        # ∂lnD/∂lnL_T：用截距随 ln(c) 的变化
        cs = sorted(slopes)
        lnc = np.log(cs)
        aa = [intercepts[c] for c in cs]
        J_c = float(np.polyfit(lnc, aa, 1)[0])
        J_pH = float(np.mean([slopes[c] for c in cs]))
        J[m] = (J_c, J_pH)
    return J


def second_minors(J, metals):
    out = []
    ms = [m for m in metals if m in J]
    for i in range(len(ms)):
        for j in range(i + 1, len(ms)):
            mi, mj = ms[i], ms[j]
            d = J[mi][0] * J[mj][1] - J[mi][1] * J[mj][0]
            out.append((mi, mj, d))
    return out


def synth_H0_J(sub, metals, common, sigma, rng):
    """生成 rank-1 零模型数据，返回估计的 J

    ★★★ 关键：H0 必须【同时包含浓度方向与 pH 方向】，否则零模型的
        ∂lnD/∂lnL_T 会恒为 0，而真实数据是 1.6–2.3 ⇒ 比较毫无意义。

    H0（rank-1 完全中介）的正确构造：
        lnD_i(pH, c) = α_i + ν_i · g(pH, c)
    其中 g 是所有金属【共享】的单一响应函数。
    ⇒ J_i = ν_i · (∂g/∂ln c, ∂g/∂pH)  ⇒ 外积 ⇒ 二阶子式 = 0

    实现：用真实数据的【平均形状】作为 g，用真实 ν_i 作为幅度。
    """
    # 估计每个金属的真实 ν_i（用 ∂lnD/∂pH 的相对大小）
    nu = {}
    shape_pH = {}
    shape_c = {}
    for m in metals:
        pts = [d for d in sub if d['ree'] == m]
        if not pts:
            continue
        pH = np.array([d['pH'] for d in pts])
        lnD = np.array([d['lnD'] for d in pts])
        b, a = np.polyfit(pH, lnD, 1)
        shape_pH[m] = b
    if not shape_pH:
        return sub

    # ν_i 用 pH 斜率的相对值（归一化）
    mean_b = float(np.mean(list(shape_pH.values())))
    for m in metals:
        nu[m] = shape_pH[m] / mean_b if abs(mean_b) > 1e-12 else 1.0

    # 共享形状 g：用【所有金属平均】的 pH 斜率与浓度斜率
    # 浓度斜率：用真实数据估计，然后【所有金属共享同一个值】
    cs = sorted(common)
    lnc = np.log(cs)
    conc_slopes = []
    for m in metals:
        inter = {}
        for c in common:
            pts = [d for d in sub if d['ree'] == m and d['conc'] == c]
            if len(pts) < 3:
                continue
            pH = np.array([d['pH'] for d in pts])
            lnD = np.array([d['lnD'] for d in pts])
            if np.std(pH) < 1e-9:
                continue
            b, a = np.polyfit(pH, lnD, 1)
            inter[c] = a
        if len(inter) >= 2:
            aa = [inter[c] for c in sorted(inter)]
            cc = np.log(sorted(inter))
            if np.std(cc) > 1e-12:
                conc_slopes.append(float(np.polyfit(cc, aa, 1)[0]))
    g_c = float(np.mean(conc_slopes)) if conc_slopes else 0.0
    g_pH = mean_b

    # 构造 rank-1 数据：lnD_i = α_i + ν_i·(g_c·ln c + g_pH·pH)
    #   α_i 用各金属的截距均值
    alpha = {}
    for m in metals:
        pts = [d for d in sub if d['ree'] == m]
        if not pts:
            continue
        pH = np.array([d['pH'] for d in pts])
        lnD = np.array([d['lnD'] for d in pts])
        b, a = np.polyfit(pH, lnD, 1)
        alpha[m] = float(np.mean(lnD - b * pH))

    lnc_mean = float(np.mean(np.log([d['conc'] for d in sub])))
    pH_mean = float(np.mean([d['pH'] for d in sub]))

    out = []
    for d in sub:
        m = d['ree']
        if m not in nu or m not in alpha:
            continue
        g = g_c * (np.log(d['conc']) - lnc_mean) + g_pH * (d['pH'] - pH_mean)
        lnD_h0 = alpha[m] + nu[m] * g
        out.append(dict(conc=d['conc'], ree=m, pH=d['pH'],
                        lnD=lnD_h0 + rng.normal(0, sigma)))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ D01/EHEHPA 秩检验（含零模型校准）")
    print("=" * 100)

    sub, metals, common = load_group('EHEHPA')
    if sub is None:
        print("  ★ 未找到可用的 EHEHPA 组")
        return 1

    print("  组: EHEHPA")
    print("  金属: %s" % metals)
    print("  共同浓度: %s" % common)
    print("  行数: %d" % len(sub))

    # ---------- 一、观测统计量 ----------
    print("\n" + "=" * 100)
    print("【一、观测统计量】")
    print("=" * 100)
    J = estimate_J(sub, metals, common)
    print("  %-5s %-16s %-16s" % ("金属", "∂lnD/∂lnL_T", "∂lnD/∂pH"))
    for m in metals:
        if m in J:
            print("  %-5s %-16.4f %-16.4f" % (m, J[m][0], J[m][1]))

    subs = second_minors(J, metals)
    print("\n  二阶子式：")
    for mi, mj, d in subs:
        print("    det(%s,%s) = %+.6f" % (mi, mj, d))
    T_obs = max(abs(d) for _, _, d in subs)
    print("\n  **T_obs = max|det| = %.6f**" % T_obs)

    # ---------- 二、零模型校准 ----------
    print("\n" + "=" * 100)
    print("【二、零模型校准：H0（rank-1 完全中介）下的 T 分布】")
    print("=" * 100)
    print("""
  **H0**：`lnD_i = α_i + ν_i·g(pH)`（所有金属共享同一 pH 依赖形状）
  ⇒ `J_i = (ν_i·k, ν_i·ḡ')` ⇒ 外积 ⇒ **二阶子式 = 0**
  ⇒ 若观测 T 超出零分布的 95% 分位，则拒绝 H0。
""")

    n_mc = 2000
    print("  %-10s %-14s %-14s %-12s %s"
          % ("σ(lnD)", "零分布95%", "T_obs", "p 值", "判定"))
    results = []
    for sigma in (0.01, 0.05, 0.10, 0.20, 0.30):
        Ts = []
        for _ in range(n_mc):
            sim = synth_H0_J(sub, metals, common, sigma, RNG)
            J0 = estimate_J(sim, metals, common)
            if len(J0) < 2:
                continue
            s0 = second_minors(J0, metals)
            if not s0:
                continue
            Ts.append(max(abs(d) for _, _, d in s0))
        Ts = np.array(Ts)
        if len(Ts) < 10:
            continue
        crit = float(np.quantile(Ts, 0.95))
        p = float(np.mean(Ts >= T_obs))
        verdict = ('**拒绝 H0**' if p < 0.05 else
                   ('边缘' if p < 0.10 else '不能拒绝 H0'))
        print("  %-10.2f %-14.4f %-14.4f %-12.4f %s"
              % (sigma, crit, T_obs, p, verdict))
        results.append(dict(sigma=sigma, crit=crit, T_obs=T_obs, p=p,
                            verdict=verdict, n_mc=len(Ts)))

    # ---------- 三、判定 ----------
    print("\n" + "=" * 100)
    print("【三、判定】")
    print("=" * 100)
    reject = [r for r in results if r['p'] < 0.05]
    if reject:
        print("  ★ 在 σ = %s 下拒绝 H0。" % [r['sigma'] for r in reject])
        print("""
  **⇒ 观测到的二阶子式显著非零 ⇒ 局部响应【不是】rank-1 完全中介。**
  **⇒ 这支持「需要超过一个独立状态变量」。**
""")
    else:
        print("  **⇒ 在所有测试的 σ 下都不能拒绝 H0。**\n")

    print("""
  **★★★ 但必须加上这些限制（否则就是过度声称）：**

  | 限制 | 影响 |
  |---|---|
  | **本数据集无误差列** | σ 是**假设**的，不是实测的 |
  | **只有 2 个浓度水平** | `∂lnD/∂lnL_T` 由 2 点决定 ⇒ 极不稳定 |
  | **无温度/稀释剂/相比列** | 无法确认组内条件一致 |
  | **金属对共享端点** | 10 个金属对**不独立**，p 值偏乐观 |
  | **只有 1 个配体（EHEHPA）** | 不能外推到 DGA 或其他酸性磷系 |
  | **是回顾性分析** | 1970/D01 数据都是已知答案，**不是盲测** |

  **⇒ 因此正确分级是 `EXPLORATORY`，不是 `SUPPORTED`。**
  **⇒ G64-R 可以从 `BLOCKED_BY_DESIGN` 升级为 `PARTIAL_EVIDENCE_EXPLORATORY`，**
  **   但仍**不能**称为「已验证」或「已解锁」。**
""")

    # 写 CSV
    p = os.path.join(OUT, 'D01_RANK_TEST.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['sigma_lnD', 'crit_95pct', 'T_obs', 'p_value',
                    'verdict', 'n_mc'])
        for r in results:
            w.writerow(['%.2f' % r['sigma'], '%.6f' % r['crit'],
                        '%.6f' % r['T_obs'], '%.4f' % r['p'],
                        r['verdict'], r['n_mc']])
    print("-> %s" % p)

    # 写 Markdown
    md = os.path.join(OUT, 'D01_RANK_TEST.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# D01/EHEHPA 秩检验（含零模型校准）\n\n")
        W("**生成**：`scripts/u060/u060_lead_d01_rank_test.py`\n\n")
        W("**数据**：`datasets/raw/D01/ree_lgD_pH_data_clean.csv`（真实实验数据）\n\n")
        W("**性质**：**`EXPLORATORY`**——回顾性分析，不是盲测。\n\n---\n\n")
        W("## 一、数据支持\n\n")
        W("| 项 | 值 |\n|---|---|\n")
        W("| 配体 | EHEHPA |\n")
        W("| 金属 | %s |\n" % ', '.join(metals))
        W("| 共同浓度 | %s |\n" % common)
        W("| 行数 | %d |\n\n" % len(sub))
        W("**★ 这是本项目第一次找到「同一配体 + 多金属 + 多浓度 + 多 pH」的数据。**\n\n")
        W("## 二、估计的响应矩阵\n\n")
        W("| 金属 | ∂lnD/∂lnL_T | ∂lnD/∂pH |\n|---|---|---|\n")
        for m in metals:
            if m in J:
                W("| %s | %.4f | %.4f |\n" % (m, J[m][0], J[m][1]))
        W("\n## 三、二阶子式\n\n")
        W("| 金属对 | det |\n|---|---|\n")
        for mi, mj, d in subs:
            W("| %s–%s | %+.6f |\n" % (mi, mj, d))
        W("\n**T_obs = max|det| = %.6f**\n\n" % T_obs)
        W("## 四、零模型校准\n\n")
        W("| σ(lnD) | 零分布95% | T_obs | p 值 | 判定 |\n|---|---|---|---|---|\n")
        for r in results:
            W("| %.2f | %.4f | %.4f | %.4f | %s |\n"
              % (r['sigma'], r['crit'], r['T_obs'], r['p'], r['verdict']))
        W("\n## 五、必须加的限制\n\n")
        W("| 限制 | 影响 |\n|---|---|\n")
        W("| 无误差列 | σ 是假设，不是实测 |\n")
        W("| 仅 2 个浓度水平 | ∂lnD/∂lnL_T 由 2 点决定，极不稳定 |\n")
        W("| 无温度/稀释剂/相比列 | 无法确认组内条件一致 |\n")
        W("| 金属对共享端点 | 10 对不独立，p 值偏乐观 |\n")
        W("| 只有 1 个配体 | 不能外推 |\n")
        W("| 回顾性分析 | 不是盲测 |\n\n")
        W("**⇒ 正确分级 `EXPLORATORY`，不是 `SUPPORTED`。**\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
