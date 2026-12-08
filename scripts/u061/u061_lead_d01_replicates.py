# -*- coding: utf-8 -*-
"""
u061_lead_d01_replicates.py — 检查 D01 是否有重复点（决定误差能否估计）
=====================================================================================
CALIBER_CARD
  C  Context      : D01 没有误差列。误差能否估计，取决于**是否有重复点**。
                    ★ 这是把 rank-1 拒绝从 `EXPLORATORY` 升级的关键前提：
                    若同一 (extractant, ree, conc, pH) 有多个 lg_D，可直接算 SD；
                    若没有，只能用拟合残差（较弱）。
                    ★ 本脚本做严格检查，并给出**分级**的误差估计。
  A  Assumption   : ①`lg_D` 是 log10；②同一组的残差反映测量噪声。
  L. Limitation   : ①残差含模型误差（不只是测量误差）；②无温度/稀释剂列。
  I  Input        : datasets/raw/D01/ree_lgD_pH_data_clean.csv
  B  Bounds       : 只写 outputs/u061/
  E  Expectation  : 给出 MEASURED_SD / ESTIMATED_FROM_RESIDUAL / ASSUMED 三级估计。
  R  Reproduce    : python scripts/u061/u061_lead_d01_replicates.py
"""
import csv
import io
import os
from collections import defaultdict

import numpy as np

OUT = os.path.join('outputs', 'u061')
SRC = 'datasets/raw/D01/ree_lgD_pH_data_clean.csv'


def fnum(s):
    try:
        return float(str(s).strip())
    except (ValueError, TypeError):
        return None


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ D01 重复点检查与误差估计")
    print("=" * 100)

    rows = list(csv.DictReader(io.open(SRC, encoding='utf-8-sig')))
    print("  原始行数: %d" % len(rows))

    data = []
    for r in rows:
        c = fnum(r.get('concentration_M'))
        lgD = fnum(r.get('lg_D'))
        pH = fnum(r.get('pH'))
        if lgD is None:
            continue
        data.append(dict(
            ext=str(r['extractant']).strip(),
            ree=str(r['ree']).strip(),
            conc=c, pH=pH, lgD=lgD,
            conf=str(r.get('confidence', '')).strip(),
            ref=str(r.get('source_ref', '')).strip(),
            gid=str(r.get('group_id', '')).strip(),
            sid=str(r.get('subgroup_id', '')).strip(),
        ))
    print("  有效行: %d" % len(data))

    # ---------- 一、精确重复点 ----------
    print("\n" + "=" * 100)
    print("【一、精确重复点（同 extractant+ree+conc+pH）】")
    print("=" * 100)
    key = defaultdict(list)
    for d in data:
        k = (d['ext'], d['ree'], d['conc'], d['pH'])
        key[k].append(d['lgD'])

    multi = {k: v for k, v in key.items() if len(v) > 1}
    print("  唯一键: %d" % len(key))
    print("  有重复的键: %d" % len(multi))
    if multi:
        sds = [np.std(v, ddof=1) for v in multi.values() if len(v) >= 2]
        print("  ⇒ 可从 %d 个重复组直接算 SD" % len(sds))
        print("     合并 SD（log10 单位）: %.6f" % float(np.sqrt(np.mean(np.square(sds)))))
        print("     合并 SD（ln 单位）:    %.6f"
              % float(np.sqrt(np.mean(np.square(sds))) * np.log(10)))
        for k, v in list(multi.items())[:5]:
            print("     %s -> %s (SD=%.4f)" % (k, v, np.std(v, ddof=1)))
    else:
        print("  **⇒ 无精确重复点。**")

    # ---------- 二、拟合残差估计 ----------
    print("\n" + "=" * 100)
    print("【二、从拟合残差估计误差（同组内 lg_D vs pH 的残差）】")
    print("=" * 100)

    groups = defaultdict(list)
    for d in data:
        groups[(d['ext'], d['ree'], d['conc'])].append(d)

    resid_all = []
    per_group = []
    for k, rs in groups.items():
        if len(rs) < 4:
            continue
        pH = np.array([r['pH'] for r in rs if r['pH'] is not None])
        lg = np.array([r['lgD'] for r in rs if r['pH'] is not None])
        if len(pH) < 4 or np.std(pH) < 1e-9:
            continue
        # 二次拟合（比线性更能吸收曲率，残差更接近噪声）
        for deg in (1, 2):
            if len(pH) <= deg + 1:
                continue
        coef = np.polyfit(pH, lg, 2) if len(pH) >= 5 else np.polyfit(pH, lg, 1)
        pred = np.polyval(coef, pH)
        resid = lg - pred
        per_group.append(dict(
            ext=k[0], ree=k[1], conc=k[2], n=len(pH),
            resid_rms=float(np.sqrt(np.mean(resid**2))),
            resid_max=float(np.max(np.abs(resid)))))
        resid_all.extend(resid.tolist())

    if resid_all:
        resid_all = np.array(resid_all)
        pooled = float(np.sqrt(np.mean(resid_all**2)))
        print("  可拟合组数: %d" % len(per_group))
        print("  合并残差 RMS（log10）: %.6f" % pooled)
        print("  合并残差 RMS（ln）:    %.6f" % (pooled * np.log(10)))
        print("  残差 95%% 分位（log10）: %.6f" % float(np.quantile(np.abs(resid_all), 0.95)))
        print("\n  残差最大的 5 组：")
        for g in sorted(per_group, key=lambda x: -x['resid_rms'])[:5]:
            cv = ('%.4g' % g['conc']) if g['conc'] is not None else 'NA'
            print("    %-14s / %-3s / %-8s : n=%d RMS=%.4f max=%.4f"
                  % (g['ext'][:12], g['ree'], cv, g['n'],
                     g['resid_rms'], g['resid_max']))
        print("\n  残差最小的 5 组：")
        for g in sorted(per_group, key=lambda x: x['resid_rms'])[:5]:
            cv = ('%.4g' % g['conc']) if g['conc'] is not None else 'NA'
            print("    %-14s / %-3s / %-8s : n=%d RMS=%.4f"
                  % (g['ext'][:12], g['ree'], cv, g['n'], g['resid_rms']))
    else:
        pooled = None
        print("  **⇒ 无法估计残差。**")

    # ---------- 三、按 confidence 分组 ----------
    print("\n" + "=" * 100)
    print("【三、按 confidence 标注分组】")
    print("=" * 100)
    by_conf = defaultdict(list)
    for d in data:
        by_conf[d['conf'] or '(blank)'].append(d['lgD'])
    print("  %-14s %-8s %s" % ("confidence", "n", "备注"))
    for k in sorted(by_conf):
        print("  %-14s %-8d" % (k, len(by_conf[k])))

    # ---------- 四、EHEHPA 组的专门检查 ----------
    print("\n" + "=" * 100)
    print("【四、EHEHPA/Er,Ho,Y 组（秩检验用的那组）的专门检查】")
    print("=" * 100)
    eh = [d for d in data if d['ext'] == 'EHEHPA'
          and d['ree'] in ('Er', 'Ho', 'Y')]
    print("  行数: %d" % len(eh))
    if eh:
        print("  %-5s %-10s %-10s %-10s %s"
              % ("ree", "conc", "n_pH", "pH范围", "source_ref 样例"))
        for ree in ('Er', 'Ho', 'Y'):
            for c in sorted(set(d['conc'] for d in eh if d['ree'] == ree)):
                sub = [d for d in eh if d['ree'] == ree and d['conc'] == c
                       and d['pH'] is not None]
                if not sub:
                    continue
                phs = [d['pH'] for d in sub]
                print("  %-5s %-10.4g %-10d [%.2f,%.2f]  %s"
                      % (ree, c, len(sub), min(phs), max(phs),
                         sub[0]['ref'][:28]))
        # 重复点
        kk = defaultdict(list)
        for d in eh:
            kk[(d['ree'], d['conc'], d['pH'])].append(d['lgD'])
        rep = {k: v for k, v in kk.items() if len(v) > 1}
        print("\n  EHEHPA 组内精确重复点: %d" % len(rep))
        if rep:
            for k, v in list(rep.items())[:5]:
                print("    %s -> %s" % (k, v))

    # ---------- 五、结论 ----------
    print("\n" + "=" * 100)
    print("【五、结论：误差估计的分级】")
    print("=" * 100)
    ln10 = np.log(10)
    if multi:
        sd_log = float(np.sqrt(np.mean(np.square(
            [np.std(v, ddof=1) for v in multi.values()]))))
        grade = 'MEASURED_SD'
        sd_ln = sd_log * ln10
        print("  **%s**：从 %d 个重复组直接算" % (grade, len(multi)))
    elif pooled is not None:
        grade = 'ESTIMATED_FROM_RESIDUAL'
        sd_log = pooled
        sd_ln = pooled * ln10
        print("  **%s**：从拟合残差估计（含模型误差，偏大）" % grade)
    else:
        grade = 'ASSUMED'
        sd_log = None
        sd_ln = None
        print("  **%s**：无法估计" % grade)

    if sd_log is not None:
        print("  σ(lg D) = %.6f  ⇒  σ(ln D) = %.6f" % (sd_log, sd_ln))
        print("""
  **★★ 这个 σ 对秩检验的意义：**
  **Lead 的秩检验在 σ = 0.01–0.30 下都拒绝 H0。**
  **若实测 σ 落在这个范围内 ⇒ 结论稳健。**
""")
        in_range = 0.01 <= sd_ln <= 0.30
        print("  **实测 σ(ln D) = %.4f %s 检验区间 [0.01, 0.30]"
              % (sd_ln, '落在' if in_range else '**不在**'))
        if in_range:
            print("  ⇒ **秩检验结论在实测噪声水平下稳健 ✅**")
        else:
            print("  ⇒ **需重新评估**")

    # 写 CSV
    p = os.path.join(OUT, 'D01_ERROR_ESTIMATE.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['method', 'n_groups', 'sigma_log10', 'sigma_ln',
                    'grade', 'note'])
        if multi:
            w.writerow(['exact_replicates', len(multi), '%.6f' % sd_log,
                        '%.6f' % sd_ln, 'MEASURED_SD',
                        'same extractant+ree+conc+pH repeated'])
        if pooled is not None:
            w.writerow(['fit_residual', len(per_group), '%.6f' % pooled,
                        '%.6f' % (pooled * ln10), 'ESTIMATED_FROM_RESIDUAL',
                        'includes model error, upper bound on noise'])
        w.writerow(['assumed_range', '', '0.01-0.30', '0.023-0.69', 'ASSUMED',
                    'the range scanned by the Lead rank test'])
    print("\n-> %s" % p)

    # Markdown
    md = os.path.join(OUT, 'D01_ERROR_ESTIMATE.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# D01 误差估计\n\n")
        W("**生成**：`scripts/u061/u061_lead_d01_replicates.py`\n\n")
        W("**目的**：D01 没有误差列。误差能否估计，决定 rank-1 拒绝能否从 "
          "`EXPLORATORY` 升级。\n\n---\n\n")
        W("## 一、精确重复点\n\n")
        W("| 项 | 值 |\n|---|---|\n")
        W("| 唯一键 (ext, ree, conc, pH) | %d |\n" % len(key))
        W("| 有重复的键 | **%d** |\n" % len(multi))
        if multi:
            W("| 合并 SD (log10) | **%.6f** |\n" % sd_log)
            W("| 合并 SD (ln) | **%.6f** |\n" % sd_ln)
        W("\n")
        if not multi:
            W("**⇒ 无精确重复点 ⇒ 不能用此法估计误差。**\n\n")
        W("## 二、拟合残差估计\n\n")
        if resid_all is not None and len(resid_all):
            W("| 项 | 值 |\n|---|---|\n")
            W("| 可拟合组数 | %d |\n" % len(per_group))
            W("| 合并残差 RMS (log10) | **%.6f** |\n" % pooled)
            W("| 合并残差 RMS (ln) | **%.6f** |\n" % (pooled * np.log(10)))
            W("\n**★ 注意：残差含【模型误差】（二次拟合不足以描述真实曲率），"
              "因此这是噪声的【上界】。**\n\n")
        W("## 三、误差估计分级\n\n")
        W("| 级别 | 方法 | 可信度 |\n|---|---|---|\n")
        W("| `MEASURED_SD` | 重复点直接算 | 最高 |\n")
        W("| `ESTIMATED_FROM_RESIDUAL` | 拟合残差 | 中（含模型误差）|\n")
        W("| `ASSUMED` | 只能假设 | 最低 |\n\n")
        W("**本次结论：`%s`**\n\n" % grade)
        W("## 四、对秩检验的意义\n\n")
        W("Lead 的秩检验在 `σ = 0.01–0.30`（ln 单位）下都拒绝 H0。\n\n")
        if sd_ln is not None:
            W("**实测 σ(ln D) = %.4f ⇒ %s 检验区间。**\n\n"
              % (sd_ln, '落在' if 0.01 <= sd_ln <= 0.30 else '**不在**'))
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
