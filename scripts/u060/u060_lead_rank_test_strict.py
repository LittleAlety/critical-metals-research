# -*- coding: utf-8 -*-
"""
u060_lead_rank_test_strict.py — 用【严格支持域】重做秩检验
=====================================================================================
CALIBER_CARD
  C  Context      : 先前的 `u060_lead_d01_rank_test.py` 用了 EHEHPA
                    Er/Ho/Y × (0.0236, 0.5, 1.0) 三个浓度，
                    **但 0.5 与 1.0 的 pH 区间 [−0.6,0] 与 0.0236 的 [0.45,0.9] 不重叠**
                    ⇒ 那是拼接假象。
                    ★ 严格筛选后找到 4 个 pH 区间真正重叠的组。
                    **本脚本用这些严格组重做秩检验，并对每个组做零模型校准。**
  A  Assumption   : ①同组内温度/稀释剂假定一致（无列可查）；②噪声 σ 用残差估计 0.088。
  L. Limitation   : ①仍无温度/稀释剂列；②部分组共同金属少，功效低。
  I  Input        : datasets/raw/D01/ree_lgD_pH_data_clean.csv
  B  Bounds       : 只写 outputs/u060/
  E  Expectation  : 对 4 个严格组分别给出二阶子式、p 值、判定。
  R  Reproduce    : python scripts/u060/u060_lead_rank_test_strict.py
"""
import csv
import io
import os
from collections import defaultdict

import numpy as np

OUT = os.path.join('outputs', 'u060')
SRC = 'datasets/raw/D01/ree_lgD_pH_data_clean.csv'
LN10 = np.log(10.0)
SIGMA = 0.088    # 由残差估计（见 D01_ERROR_ESTIMATE.csv）
RNG = np.random.RandomState(20261208)

# 严格筛选出的组（来自 u060_lead_d01_strict_support.py）
STRICT_GROUPS = [
    ('Cyanex 272', [0.1, 1.0], 1.75, 2.70),
    ('Cyanex 572', [0.145, 1.0], 0.72, 0.99),
    ('D2EHPA', [0.15, 0.3], 0.98, 1.27),
    ('EHEHPA', [0.0236, 1.0], 0.45, 1.77),
]


def fnum(s):
    try:
        return float(str(s).strip())
    except (ValueError, TypeError):
        return None


def load():
    rows = list(csv.DictReader(io.open(SRC, encoding='utf-8-sig')))
    data = []
    for r in rows:
        c = fnum(r.get('concentration_M'))
        lgD = fnum(r.get('lg_D'))
        pH = fnum(r.get('pH'))
        if c is None or lgD is None or pH is None:
            continue
        data.append(dict(ext=str(r['extractant']).strip(),
                         ree=str(r['ree']).strip(),
                         conc=c, pH=pH, lnD=lgD * LN10,
                         ref=str(r.get('source_ref', '')).strip()))
    return data


def estimate_J(sub, metals, concs):
    """J_i = (dlnD/dlnc, dlnD/dpH)，用同 pH 区间内的截距差估计浓度效应"""
    J = {}
    for m in metals:
        slopes, inter = {}, {}
        for c in concs:
            pts = [d for d in sub if d['ree'] == m and d['conc'] == c]
            if len(pts) < 3:
                continue
            pH = np.array([d['pH'] for d in pts])
            lnD = np.array([d['lnD'] for d in pts])
            if np.std(pH) < 1e-9 or len(pH) < 3:
                continue
            b, a = np.polyfit(pH, lnD, 1)
            slopes[c] = b
            inter[c] = a
        if len(slopes) < 2:
            continue
        cs = sorted(slopes)
        lnc = np.log(cs)
        aa = [inter[c] for c in cs]
        if np.std(lnc) < 1e-12:
            continue
        J_c = float(np.polyfit(lnc, aa, 1)[0])
        J_pH = float(np.mean([slopes[c] for c in cs]))
        J[m] = (J_c, J_pH)
    return J


def minors(J, metals):
    out = []
    ms = [m for m in metals if m in J]
    for i in range(len(ms)):
        for j in range(i + 1, len(ms)):
            a, b = ms[i], ms[j]
            out.append((a, b, J[a][0] * J[b][1] - J[a][1] * J[b][0]))
    return out


def synth_H0(sub, metals, concs, sigma, rng):
    """rank-1 零模型：所有金属共享同一 g(pH, c)"""
    shape_pH = {}
    for m in metals:
        pts = [d for d in sub if d['ree'] == m]
        if len(pts) < 3:
            continue
        pH = np.array([d['pH'] for d in pts])
        lnD = np.array([d['lnD'] for d in pts])
        if np.std(pH) < 1e-9:
            continue
        b, a = np.polyfit(pH, lnD, 1)
        shape_pH[m] = (a, b)
    if len(shape_pH) < 2:
        return None
    mean_b = float(np.mean([v[1] for v in shape_pH.values()]))
    nu = {m: (v[1] / mean_b if abs(mean_b) > 1e-12 else 1.0)
          for m, v in shape_pH.items()}

    # 共享浓度斜率
    cs_list = []
    for m in metals:
        inter = {}
        for c in concs:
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
            cc = np.log(sorted(inter))
            aa = [inter[c] for c in sorted(inter)]
            if np.std(cc) > 1e-12:
                cs_list.append(float(np.polyfit(cc, aa, 1)[0]))
    g_c = float(np.mean(cs_list)) if cs_list else 0.0

    pH_mean = float(np.mean([d['pH'] for d in sub]))
    lnc_mean = float(np.mean([np.log(d['conc']) for d in sub]))

    out = []
    for d in sub:
        m = d['ree']
        if m not in nu or m not in shape_pH:
            continue
        a_i = shape_pH[m][0]
        g = (g_c * (np.log(d['conc']) - lnc_mean)
             + mean_b * (d['pH'] - pH_mean))
        out.append(dict(ext=d['ext'], ree=m, conc=d['conc'], pH=d['pH'],
                        lnD=a_i + nu[m] * g + rng.normal(0, sigma)))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ 用【严格支持域】重做秩检验")
    print("=" * 100)
    print("""
  **★ 与先前版本的区别**：
  · 先前：EHEHPA × (0.0236, 0.5, 1.0)，**pH 区间不重叠** ⇒ 拼接假象
  · 现在：每个组的浓度**pH 区间真正重叠**

  **噪声 σ(lnD) = %.3f（由残差估计）**
""" % SIGMA)

    data = load()
    print("  有效行: %d" % len(data))

    results = []
    for ext, concs, lo, hi in STRICT_GROUPS:
        print("\n" + "=" * 100)
        print("【%s】浓度 = %s，pH 交集 = [%.2f, %.2f]" % (ext, concs, lo, hi))
        print("=" * 100)

        # 只取 pH 在交集内的点
        sub = [d for d in data
               if d['ext'] == ext and d['conc'] in concs
               and lo - 1e-9 <= d['pH'] <= hi + 1e-9]

        # 找每个金属在两个浓度都有 >=3 点的
        cnt = defaultdict(lambda: defaultdict(int))
        for d in sub:
            cnt[d['ree']][d['conc']] += 1
        metals = [m for m in cnt if all(cnt[m].get(c, 0) >= 3 for c in concs)]
        print("  交集内行数: %d" % len(sub))
        print("  两浓度都有 ≥3 点的金属: %s" % (metals or '(无)'))

        if len(metals) < 2:
            print("  ⇒ **共同金属不足 2 个 ⇒ 无法算二阶子式**")
            results.append(dict(ext=ext, concs=concs, ph_lo=lo, ph_hi=hi,
                                metals=metals, n=len(sub), T=np.nan,
                                p=np.nan, verdict='INSUFFICIENT_METALS'))
            continue

        J = estimate_J(sub, metals, concs)
        print("\n  %-5s %-18s %-16s" % ("金属", "∂lnD/∂lnL_T", "∂lnD/∂pH"))
        for m in metals:
            if m in J:
                print("  %-5s %-18.4f %-16.4f" % (m, J[m][0], J[m][1]))

        subs = minors(J, metals)
        if not subs:
            print("  ⇒ 无法算二阶子式")
            results.append(dict(ext=ext, concs=concs, ph_lo=lo, ph_hi=hi,
                                metals=metals, n=len(sub), T=np.nan,
                                p=np.nan, verdict='NO_MINORS'))
            continue

        T_obs = max(abs(d) for _, _, d in subs)
        print("\n  二阶子式（%d 个）：" % len(subs))
        for a, b, d in subs[:8]:
            print("    det(%-3s,%-3s) = %+10.6f" % (a, b, d))
        if len(subs) > 8:
            print("    ... 共 %d 个" % len(subs))
        print("  **T_obs = %.6f**" % T_obs)

        # 零模型
        Ts = []
        for _ in range(400):
            sim = synth_H0(sub, metals, concs, SIGMA, RNG)
            if not sim:
                continue
            J0 = estimate_J(sim, metals, concs)
            if len(J0) < 2:
                continue
            s0 = minors(J0, [m for m in metals if m in J0])
            if s0:
                Ts.append(max(abs(d) for _, _, d in s0))
        if len(Ts) < 20:
            print("  ⇒ 零模型样本不足（%d）⇒ 无法校准" % len(Ts))
            results.append(dict(ext=ext, concs=concs, ph_lo=lo, ph_hi=hi,
                                metals=metals, n=len(sub), T=T_obs,
                                p=np.nan, verdict='NO_NULL_MODEL'))
            continue

        Ts = np.array(Ts)
        crit = float(np.quantile(Ts, 0.95))
        p = float(np.mean(Ts >= T_obs))
        print("\n  零模型（H0 真 rank-1，σ=%.3f）：" % SIGMA)
        print("    中位 %.4f，95%% 分位 %.4f" % (float(np.median(Ts)), crit))
        print("    T_obs = %.4f ⇒ **p = %.4f**" % (T_obs, p))
        verdict = ('REJECT_H0' if p < 0.05 else 'CANNOT_REJECT')
        print("    ⇒ **%s**" % verdict)

        results.append(dict(ext=ext, concs=concs, ph_lo=lo, ph_hi=hi,
                            metals=metals, n=len(sub), T=T_obs, p=p,
                            verdict=verdict))

    # ---------- 汇总 ----------
    print("\n" + "=" * 100)
    print("【汇总】")
    print("=" * 100)
    print("  %-14s %-18s %-8s %-12s %-10s %s"
          % ("extractant", "concs", "n_metal", "T_obs", "p", "verdict"))
    for r in results:
        print("  %-14s %-18s %-8d %-12s %-10s %s"
              % (r['ext'][:12], str([round(c, 3) for c in r['concs']])[:16],
                 len(r['metals']),
                 ('%.4f' % r['T']) if np.isfinite(r['T']) else 'NA',
                 ('%.4f' % r['p']) if np.isfinite(r['p']) else 'NA',
                 r['verdict']))

    n_rej = sum(1 for r in results if r['verdict'] == 'REJECT_H0')
    n_test = sum(1 for r in results if r['verdict'] in ('REJECT_H0',
                                                        'CANNOT_REJECT'))
    print("\n  可检验组: %d，其中拒绝 H0: %d" % (n_test, n_rej))

    if n_rej == 0:
        print("""
  **⇒ 在严格支持域下，【没有】任何组拒绝 rank-1。**
  **⇒ 先前的「拒绝」确实是拼接假象。**

  **★ 这是对我先前结论的证伪。**
  **⇒ G64-R 必须回退为 `BLOCKED_BY_DESIGN`。**
""")
    elif n_rej < n_test:
        print("""
  **⇒ 部分组拒绝、部分不拒绝 ⇒ 结论不一致。**
  **⇒ 需要检查哪些组可靠。**
""")
    else:
        print("""
  **⇒ 所有可检验组都拒绝 H0。**
  **⇒ 但需注意：仍需确认温度/稀释剂一致性。**
""")

    # CSV
    p = os.path.join(OUT, 'D01_RANK_TEST_STRICT.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['extractant', 'concentrations', 'ph_overlap',
                    'n_metals', 'metals', 'n_rows', 'T_obs', 'p_value',
                    'verdict'])
        for r in results:
            w.writerow([r['ext'],
                        ';'.join('%.6g' % c for c in r['concs']),
                        '[%.2f,%.2f]' % (r['ph_lo'], r['ph_hi']),
                        len(r['metals']), ';'.join(r['metals']),
                        r['n'],
                        ('%.6f' % r['T']) if np.isfinite(r['T']) else '',
                        ('%.4f' % r['p']) if np.isfinite(r['p']) else '',
                        r['verdict']])
    print("\n-> %s" % p)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
