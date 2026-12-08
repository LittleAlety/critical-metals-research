# -*- coding: utf-8 -*-
"""
u060_lead_d01_power.py — 对 D01 的二维组做真实功效评估（能否解锁 G64-R）
=====================================================================================
CALIBER_CARD
  C  Context      : `u062_lead_d01_gradient_check.py` 发现 `D2EHPA/Y` 组有
                    3 个浓度 × 12 个 pH，且 `corr(ln[L_T], pH) = 0.130`（几乎正交），
                    条件数 6.16（比 1970 的 3.09e3 改善 500 倍）。
                    ★ 这**可能**解锁 G64-R。但必须做**严格功效评估**，
                    不能因为「条件数好」就宣布解锁。
                    ★ 关键限制：只有 3 个浓度水平 + 1 个稀土
                    ⇒ 二阶子式需要【至少 2 个金属】，单金属做不到。
  A  Assumption   : ①D01 的 lg_D 是 log10，需转 ln；②同组内温度/稀释剂/相比未知但假定一致。
  L. Limitation   : ①只有 1 个稀土 ⇒ 无法算金属间二阶子式；
                    ②3 个浓度水平对估计曲率不足；③未含实验误差协方差。
  I  Input        : datasets/raw/D01/ree_lgD_pH_data_clean.csv
  B  Bounds       : 只写 outputs/u060/
  E  Expectation  : 给出「能否解锁 G64-R」的定量判定。
  R  Reproduce    : python scripts/u060/u060_lead_d01_power.py
"""
import csv
import io
import os
from collections import defaultdict

import numpy as np

OUT = os.path.join('outputs', 'u060')
SRC = 'datasets/raw/D01/ree_lgD_pH_data_clean.csv'
LN10 = np.log(10.0)


def fnum(s):
    try:
        return float(str(s).strip())
    except (ValueError, TypeError):
        return None


def load():
    rows = list(csv.DictReader(io.open(SRC, encoding='utf-8-sig')))
    out = []
    for r in rows:
        c = fnum(r.get('concentration_M'))
        lgD = fnum(r.get('lg_D'))
        pH = fnum(r.get('pH'))
        if c is None or lgD is None or pH is None or c <= 0:
            continue
        out.append(dict(ext=str(r['extractant']).strip(),
                        conc=c, ree=str(r['ree']).strip(),
                        pH=pH, lnD=lgD * LN10,
                        conf=str(r.get('confidence', '')).strip()))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ D01 二维组的功效评估：能否解锁 G64-R")
    print("=" * 100)

    data = load()
    print("  有效行（有浓度+lgD+pH）: %d" % len(data))

    groups = defaultdict(list)
    for r in data:
        groups[(r['ext'], r['ree'])].append(r)

    # 找满足 ≥3 浓度 AND ≥3 pH 的组
    multi = {k: v for k, v in groups.items()
             if len(set(r['conc'] for r in v)) >= 3
             and len(set(r['pH'] for r in v)) >= 3}

    print("  满足 ≥3 浓度 AND ≥3 pH 的组: %d" % len(multi))

    # ---------- 一、二阶子式需要几个金属？----------
    print("\n" + "=" * 100)
    print("【一、根本限制：二阶子式需要 ≥2 个金属】")
    print("=" * 100)
    print("""
  **二阶子式**：`det[[J_i1,J_i2],[J_j1,J_j2]] = J_i1·J_j2 − J_i2·J_j1`
  ⇒ **需要【至少两个金属 i, j】**。

  本数据集的二维组：
""")
    for (ext, ree), rs in sorted(multi.items(),
                                 key=lambda kv: -len(kv[1])):
        concs = sorted(set(r['conc'] for r in rs))
        phs = sorted(set(r['pH'] for r in rs))
        print("  %-12s / %-3s : %d 浓度 × %d pH = %d 行  ⇒ 金属数 = 1"
              % (ext[:10], ree, len(concs), len(phs), len(rs)))

    print("""
  **⇒ 每个组只有【1 个稀土】⇒ 无法构造二阶子式 ⇒ 无法直接检验 rank-1 假设。**
""")

    # ---------- 二、检查：能否把多个稀土拼成一组？----------
    print("=" * 100)
    print("【二、能否把多个稀土拼成一组（共享浓度/酸度网格）？】")
    print("=" * 100)

    # 对每个萃取剂，看多个稀土的 (conc, pH) 网格是否有重叠
    by_ext = defaultdict(list)
    for (ext, ree), rs in multi.items():
        by_ext[ext].append(ree)

    for ext, rees in sorted(by_ext.items(), key=lambda kv: -len(kv[1])):
        print("\n  萃取剂 `%s`：%d 个稀土有多水平数据 → %s"
              % (ext, len(rees), rees))
        if len(rees) < 2:
            print("    ⇒ 单金属，无法拼")
            continue
        # 检查浓度网格是否一致
        grids = {}
        for ree in rees:
            rs = multi[(ext, ree)]
            grids[ree] = (set(r['conc'] for r in rs),
                          set(r['pH'] for r in rs))
        conc_sets = [grids[r][0] for r in rees]
        common_conc = set.intersection(*conc_sets)
        print("    各组浓度集合: %s" % {r: sorted(grids[r][0]) for r in rees})
        print("    **共同浓度**: %s（%d 个）"
              % (sorted(common_conc), len(common_conc)))
        if len(common_conc) >= 2:
            print("    ⇒ ★ 有共同浓度，**可能**可拼成多金属组")
        else:
            print("    ⇒ 无足够共同浓度，**不能**拼")

    # ---------- 三、对 EHEHPA 多金属组做实际检验 ----------
    print("\n" + "=" * 100)
    print("【三、对有多金属的组做实际二阶子式检验】")
    print("=" * 100)

    results = []
    for ext, rees in by_ext.items():
        if len(rees) < 2:
            continue
        # 取共同浓度
        conc_sets = [set(r['conc'] for r in multi[(ext, ree)]) for ree in rees]
        common = set.intersection(*conc_sets)
        if len(common) < 2:
            continue
        print("\n  组: %s，稀土 = %s，共同浓度 = %s"
              % (ext, rees, sorted(common)))

        # 对每个共同浓度，拟合 lnD vs pH（得到 ∂lnD/∂pH）
        slopes = {}
        for ree in rees:
            rs = [r for r in multi[(ext, ree)] if r['conc'] in common]
            for c in sorted(common):
                sub = [r for r in rs if r['conc'] == c]
                if len(sub) < 3:
                    continue
                pH = np.array([r['pH'] for r in sub])
                lnD = np.array([r['lnD'] for r in sub])
                if np.std(pH) < 1e-9:
                    continue
                # 线性拟合 lnD = a + b*pH
                b, a = np.polyfit(pH, lnD, 1)
                # 同时估 ∂lnD/∂ln[L_T]：用不同浓度在同一 pH 附近
                slopes.setdefault(ree, {})[c] = (b, a, len(sub))

        # 打印
        for ree in rees:
            if ree in slopes:
                for c, (b, a, n) in sorted(slopes[ree].items()):
                    print("    %-3s  [L_T]=%.4g : ∂lnD/∂pH = %+.4f  (n=%d)"
                          % (ree, c, b, n))

        # 二阶子式：需要 (金属 i, 金属 j) × (方向 1=ln L_T, 方向 2=pH)
        # ∂lnD_i/∂ln L_T 用不同浓度在同一 pH 的斜率近似
        if len(rees) >= 2 and len(common) >= 2:
            # 用共同浓度上的 pH 斜率作为 J_i2
            J_pH = {}
            for ree in rees:
                if ree in slopes:
                    vals = [v[0] for v in slopes[ree].values()]
                    J_pH[ree] = float(np.mean(vals))
            # 用浓度变化的平均斜率作为 J_i1
            J_c = {}
            for ree in rees:
                if ree in slopes and len(slopes[ree]) >= 2:
                    cs = sorted(slopes[ree])
                    # 用 a 截距在不同浓度的变化
                    aa = [slopes[ree][c][1] for c in cs]
                    lnc = np.log(cs)
                    if np.std(lnc) > 1e-9:
                        J_c[ree] = float(np.polyfit(lnc, aa, 1)[0])
            common_metals = [r for r in rees if r in J_pH and r in J_c]
            if len(common_metals) >= 2:
                print("\n    可算二阶子式的金属: %s" % common_metals)
                print("    %-5s %-14s %-14s" % ("金属", "∂lnD/∂lnL_T", "∂lnD/∂pH"))
                for m in common_metals:
                    print("    %-5s %-14.4f %-14.4f" % (m, J_c[m], J_pH[m]))
                # 二阶子式
                subs = []
                for i in range(len(common_metals)):
                    for j in range(i + 1, len(common_metals)):
                        mi, mj = common_metals[i], common_metals[j]
                        d = J_c[mi] * J_pH[mj] - J_pH[mi] * J_c[mj]
                        subs.append((mi, mj, d))
                print("\n    二阶子式：")
                for mi, mj, d in subs:
                    print("      det(%s,%s) = %+.6f" % (mi, mj, d))
                mx = max(abs(d) for _, _, d in subs)
                print("    max|det| = %.6f" % mx)
                results.append(dict(ext=ext, metals=common_metals,
                                    max_det=mx, n_subs=len(subs)))
            else:
                print("    ⇒ 共同金属不足 2 个，无法算二阶子式")

    # ---------- 四、判定 ----------
    print("\n" + "=" * 100)
    print("【四、判定：G64-R 能否解锁】")
    print("=" * 100)
    if not results:
        print("""
  **⇒ 无法解锁。**
  **原因：每个 (萃取剂, 稀土) 组只有 1 个金属，且不同稀土之间的浓度网格不一致**
  **⇒ 无法构造「同一基点、两个独立方向、至少两个金属」的二维支持。**

  **★ 这比「没有数据」更精确：数据是有的，但【网格不共享】。**
""")
    else:
        print("  找到 %d 个可算二阶子式的组：" % len(results))
        for r in results:
            print("    %-12s 金属=%s  max|det|=%.6f"
                  % (r['ext'], r['metals'], r['max_det']))
        print("""
  **★ 但即使算出来，仍需**：
  · 实验误差（本数据集无误差列）；
  · 零模型分布（需模拟）；
  · 确认温度/稀释剂/相比一致（本数据集无这些列）。
  **⇒ 只能标 `EXPLORATORY`，不足以解锁 G64-R。**
""")

    # 写 CSV
    p = os.path.join(OUT, 'D01_POWER_ASSESSMENT.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['extractant', 'metals', 'n_common_conc', 'max_second_minor',
                    'can_unlock_G64R', 'reason'])
        for r in results:
            w.writerow([r['ext'], ';'.join(r['metals']), '',
                        '%.6f' % r['max_det'], 'NO',
                        'missing error column, temperature, diluent, phase ratio'])
        if not results:
            w.writerow(['—', '—', 0, '', 'NO',
                        'each group has only 1 metal; concentration grids not shared across metals'])
    print("\n-> %s" % p)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
