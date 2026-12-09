# -*- coding: utf-8 -*-
"""
u062_lead_d01_gradient_check.py — 核实 D01 数据集是否有「干净的单变量 L_T 梯度」
=====================================================================================
CALIBER_CARD
  C  Context      : `datasets/raw/D01/ree_lgD_pH_data_clean.csv` 有 764 行、
                    26 种萃取剂、18 个配体浓度、308 个 pH。**这是真实实验数据。**
                    ★ 但「有多个浓度」不等于「有干净的梯度」：
                      要能用它做 FIM，必须是【同一萃取剂 + 同一稀土 + 只变浓度】，
                      且最好 pH 也覆盖。
                    本脚本做这个交叉表核实。
  A  Assumption   : ①CSV 已规范化；②concentration_M 是配体总浓度。
  L. Limitation   : ①未核对原始文献的相比/温度；②空字符串浓度需剔除。
  I  Input        : datasets/raw/D01/ree_lgD_pH_data_clean.csv
  B  Bounds       : 只写 outputs/u062/
  E  Expectation  : 给出「可做梯度分析」的 (extractant, ree) 组合清单。
  R  Reproduce    : python scripts/u062/u062_lead_d01_gradient_check.py
"""
import csv
import io
import os
from collections import defaultdict

OUT = os.path.join('outputs', 'u062')
SRC = 'datasets/raw/D01/ree_lgD_pH_data_clean.csv'


def fnum(s):
    try:
        return float(str(s).strip())
    except (ValueError, TypeError):
        return None


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ 核实 D01 是否有干净的单变量 L_T 梯度")
    print("=" * 100)

    rows = list(csv.DictReader(io.open(SRC, encoding='utf-8-sig')))
    print("  原始行数: %d" % len(rows))

    # 剔除无浓度的行
    clean = []
    for r in rows:
        c = fnum(r.get('concentration_M'))
        lgD = fnum(r.get('lg_D'))
        pH = fnum(r.get('pH'))
        if c is None or lgD is None:
            continue
        clean.append(dict(extractant=str(r['extractant']).strip(),
                          conc=c, ree=str(r['ree']).strip(),
                          pH=pH, lgD=lgD,
                          conf=str(r.get('confidence', '')).strip(),
                          ref=str(r.get('source_ref', '')).strip()))
    print("  有效行数（有浓度+有lgD）: %d" % len(clean))

    # ---------- 一、按 (extractant, ree) 分组 ----------
    print("\n" + "=" * 100)
    print("【一、按 (萃取剂, 稀土) 分组：哪些有多个浓度水平】")
    print("=" * 100)

    groups = defaultdict(list)
    for r in clean:
        groups[(r['extractant'], r['ree'])].append(r)

    print("  总组数: %d" % len(groups))

    # 分级
    real_grad = []      # ≥3 个浓度水平
    two_lv = []         # 2 个
    one_lv = []         # 1 个

    for (ext, ree), rs in sorted(groups.items()):
        concs = sorted(set(r['conc'] for r in rs))
        phs = [r['pH'] for r in rs if r['pH'] is not None]
        item = dict(extractant=ext, ree=ree, n_rows=len(rs),
                    n_conc=len(concs), concs=concs,
                    n_pH=len(set(phs)),
                    pH_range=(min(phs), max(phs)) if phs else None)
        if len(concs) >= 3:
            real_grad.append(item)
        elif len(concs) == 2:
            two_lv.append(item)
        else:
            one_lv.append(item)

    print("  多水平（≥3 个浓度）: %d 组" % len(real_grad))
    print("  两水平: %d 组" % len(two_lv))
    print("  单水平: %d 组" % len(one_lv))

    # ---------- 二、多水平组明细 ----------
    print("\n" + "=" * 100)
    print("【二、多水平组明细（可做梯度分析）】")
    print("=" * 100)
    if real_grad:
        print("  %-22s %-5s %-7s %-8s %-8s %s"
              % ("萃取剂", "稀土", "行数", "浓度数", "pH数", "浓度范围"))
        for it in sorted(real_grad, key=lambda x: -x['n_rows'])[:25]:
            print("  %-22s %-5s %-7d %-8d %-8d [%.4g, %.4g]"
                  % (it['extractant'][:20], it['ree'], it['n_rows'],
                     it['n_conc'], it['n_pH'],
                     it['concs'][0], it['concs'][-1]))
    else:
        print("  **无多水平组。**")

    # ---------- 三、最优候选：浓度多 AND pH 覆盖广 ----------
    print("\n" + "=" * 100)
    print("【三、最优候选（浓度多 + pH 覆盖广 ⇒ 能做二维分析）】")
    print("=" * 100)

    scored = []
    for it in real_grad:
        # 打分：浓度水平数 × log(pH 点数)
        import math
        score = it['n_conc'] * math.log1p(it['n_pH'])
        scored.append((score, it))
    scored.sort(key=lambda x: -x[0])

    if scored:
        print("  %-22s %-5s %-6s %-6s %-6s %-12s %s"
              % ("萃取剂", "稀土", "浓度", "pH", "行数", "pH范围", "打分"))
        for sc, it in scored[:12]:
            rng = ('[%.2f,%.2f]' % it['pH_range']) if it['pH_range'] else '—'
            print("  %-22s %-5s %-6d %-6d %-6d %-12s %.2f"
                  % (it['extractant'][:20], it['ree'], it['n_conc'],
                     it['n_pH'], it['n_rows'], rng, sc))

        best = scored[0][1]
        print("""
  **★ 最佳候选**：`%s` / `%s`
  · 浓度水平: %d 个 → %s
  · pH 点数: %d
  · 行数: %d
""" % (best['extractant'], best['ree'], best['n_conc'],
       ['%.4g' % c for c in best['concs'][:10]], best['n_pH'],
       best['n_rows']))

    # ---------- 四、关键判断 ----------
    print("=" * 100)
    print("【四、关键判断：能否用于 FIM 分析】")
    print("=" * 100)
    print("""
  **★ 能做梯度分析的条件（全部必须满足）：**
  1. **同一萃取剂**（不能混不同配体）—— ✅ 分组已保证
  2. **同一稀土**—— ✅ 分组已保证
  3. **≥3 个浓度水平**—— 见上表
  4. **同一温度**—— ❓ **本数据集没有温度列，无法确认**
  5. **同一稀释剂**—— ❓ **本数据集没有稀释剂列，无法确认**
  6. **同一相比**—— ❓ **本数据集没有相比列，无法确认**

  **⇒ 条件 1–3 满足，但 4–6 无法从本数据集确认。**
  **⇒ 按协议，这不足以声称「干净的单变量梯度」。**

  **★ 但有一个更强的用法：**
  **本数据集有 pH 列（308 个值）⇒ 酸度方向是有的。**
  **若某个 (萃取剂, 稀土) 组同时有【多个浓度】和【多个 pH】，
  则可尝试二维支持——这正是 G64-R 需要的。**
""")

    # 检查二维支持
    two_d = [it for it in real_grad if it['n_conc'] >= 3 and it['n_pH'] >= 3]
    print("  满足「≥3 浓度 AND ≥3 pH」的组: %d" % len(two_d))
    if two_d:
        print("  %-22s %-5s %-6s %-6s %s"
              % ("萃取剂", "稀土", "浓度", "pH", "行数"))
        for it in sorted(two_d, key=lambda x: -x['n_rows'])[:15]:
            print("  %-22s %-5s %-6d %-6d %d"
                  % (it['extractant'][:20], it['ree'], it['n_conc'],
                     it['n_pH'], it['n_rows']))

        # 对最佳组做共线性检查
        print("\n" + "=" * 100)
        print("【五、对最佳组做共线性检查（决定 G64-R 能否解锁）】")
        print("=" * 100)
        import numpy as np
        best2 = sorted(two_d, key=lambda x: -x['n_rows'])[0]
        rs = groups[(best2['extractant'], best2['ree'])]
        conc = np.array([r['conc'] for r in rs])
        ph = np.array([r['pH'] for r in rs if r['pH'] is not None])
        rs_ph = [r for r in rs if r['pH'] is not None]
        conc2 = np.array([r['conc'] for r in rs_ph])
        if len(conc2) > 3 and np.std(conc2) > 0 and np.std(ph) > 0:
            corr = float(np.corrcoef(np.log(conc2), ph)[0, 1])
            print("  组: %s / %s，n=%d"
                  % (best2['extractant'], best2['ree'], len(conc2)))
            print("  corr(ln[L_T], pH) = %.6f" % corr)
            print("  ⇒ %s"
                  % ('**共线**（|r|>0.9）⇒ 仍不能做二维分析'
                     if abs(corr) > 0.9 else
                     '**不共线** ⇒ 可能可以做二维分析 ★'))
            X = np.column_stack([np.ones_like(ph), np.log(conc2), ph])
            sv = np.linalg.svd(X, compute_uv=False)
            print("  设计矩阵条件数 = %.3e" % (sv[0] / sv[-1]))
        else:
            print("  数据不足以做共线性检查")

    # ---------- 写 CSV ----------
    p = os.path.join(OUT, 'D01_GRADIENT_CHECK.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['extractant', 'ree', 'n_rows', 'n_conc_levels',
                    'n_pH_levels', 'conc_min', 'conc_max', 'pH_min', 'pH_max',
                    'grade'])
        for it in real_grad + two_lv + one_lv:
            g = ('MULTI_LEVEL' if it in real_grad else
                 ('TWO_LEVEL' if it in two_lv else 'SINGLE_LEVEL'))
            w.writerow([it['extractant'], it['ree'], it['n_rows'],
                        it['n_conc'], it['n_pH'],
                        '%.6g' % it['concs'][0], '%.6g' % it['concs'][-1],
                        '%.4f' % it['pH_range'][0] if it['pH_range'] else '',
                        '%.4f' % it['pH_range'][1] if it['pH_range'] else '',
                        g])
    print("\n-> %s" % p)

    # Markdown
    md = os.path.join(OUT, 'D01_GRADIENT_CHECK.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# D01 数据集：是否存在干净的单变量 L_T 梯度\n\n")
        W("**生成**：`scripts/u062/u062_lead_d01_gradient_check.py`\n\n")
        W("**数据**：`datasets/raw/D01/ree_lgD_pH_data_clean.csv`（%d 行）\n\n" % len(rows))
        W("**★ 这是真实实验数据**：%d 种萃取剂、%d 种稀土、%d 个配体浓度、%d 个 pH。\n\n"
          % (len(set(r['extractant'] for r in rows)),
             len(set(r['ree'] for r in rows)),
             len(set(str(r['concentration_M']) for r in rows)),
             len(set(str(r['pH']) for r in rows))))
        W("---\n\n## 一、分组统计\n\n")
        W("| 级别 | 组数 |\n|---|---|\n")
        W("| 多水平（≥3 浓度）| **%d** |\n" % len(real_grad))
        W("| 两水平 | %d |\n" % len(two_lv))
        W("| 单水平 | %d |\n\n" % len(one_lv))
        W("## 二、多水平组（可做梯度分析）\n\n")
        if real_grad:
            W("| 萃取剂 | 稀土 | 行数 | 浓度数 | pH 数 | 浓度范围 |\n")
            W("|---|---|---|---|---|---|\n")
            for it in sorted(real_grad, key=lambda x: -x['n_rows'])[:20]:
                W("| %s | %s | %d | %d | %d | [%.4g, %.4g] |\n"
                  % (it['extractant'], it['ree'], it['n_rows'], it['n_conc'],
                     it['n_pH'], it['concs'][0], it['concs'][-1]))
        else:
            W("**无。**\n")
        W("\n## 三、能做梯度分析的六个条件\n\n")
        W("| # | 条件 | 状态 |\n|---|---|---|\n")
        W("| 1 | 同一萃取剂 | ✅ 分组保证 |\n")
        W("| 2 | 同一稀土 | ✅ 分组保证 |\n")
        W("| 3 | ≥3 个浓度水平 | ✅ %d 组满足 |\n" % len(real_grad))
        W("| 4 | 同一温度 | ❓ **数据集无温度列** |\n")
        W("| 5 | 同一稀释剂 | ❓ **数据集无稀释剂列** |\n")
        W("| 6 | 同一相比 | ❓ **数据集无相比列** |\n\n")
        W("**⇒ 条件 1–3 满足，4–6 无法确认 ⇒ 不能声称「干净的单变量梯度」。**\n\n")
        W("**★ 但本数据集有 pH 列（%d 个值）⇒ 酸度方向存在。**\n\n"
          % len(set(str(r['pH']) for r in rows)))
        W("**⇒ 若某组同时有「多浓度 + 多 pH」，可尝试二维支持（G64-R 需要的）。**\n\n")
        W("**满足「≥3 浓度 AND ≥3 pH」的组：%d 个。**\n" % len(two_d))
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
