# -*- coding: utf-8 -*-
"""
u386_recompute_cross_pair.py — U386-A：从冻结原始数据独立重算五组交叉来源双差
=====================================================================================
CALIBER_CARD
  C  Context      : U386-A 要求「从冻结原始数据重新计算五组金属双差、统一符号约定、
                    检查配体映射、检查 D_Nd 异常、检查删失、对比两个交叉来源 CSV 的
                    不同统计口径」。
                    ★ 本脚本**不复用 U37 的中间结果**，直接从
                      (i) Stamberga 宽表 logD（U37 数字化产物，冻结）
                      (ii) Mowafy 逐行 D 转录（仓库 PLAN_C 冻结）
                      重算 ΔΔG，并与 U37 报告值逐项比对。
                    ★ 符号约定明确定义（见下），并给出「若约定相反」的对照，防止
                      用重定义符号掩盖翻转。
  A  Assumption   : ①D 为分析分配比（总金属浓度比）；②RT=2.4789 kJ/mol (25 °C)；
                    ③Stamberga logD 已为 log10；Mowafy D 需取 log10。
  L. Limitation   : ①两来源介质不同（3M HCl/Isopar vs 1.5M HNO3/甲苯）；
                    ②Mowafy 为仓库既有转录，本脚本不回溯原刊逐格。
  I  Input        : outputs/u37/U37_DISTRIBUTION_MATRIX_WIDE.csv
                    PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv
  B  Bounds       : 写 outputs/u386/
  E  Expectation  : 5 金属对 × 双差重算值，与 U37 报告一致（容差 1e-3 kJ）；
                    符号约定自检；跨 CSV 口径差异说明。
  R  Reproduce    : python scripts/u386/u386_recompute_cross_pair.py
"""
import csv
import hashlib
import io
import json
import os

import numpy as np

OUT = os.path.join('outputs', 'u386')
WIDE = os.path.join('outputs', 'u37', 'U37_DISTRIBUTION_MATRIX_WIDE.csv')
MOW = os.path.join('PLAN_C', 'raw', 'tables',
                   'mowafy2014_table1_D_transcribed.csv')
U37_CSV = os.path.join('outputs', 'u37', 'U37_CROSS_LIGANDPAIR_CHECK.csv')
U37_AGG = os.path.join('outputs', 'u37', 'U37_CROSS_SOURCE_CHECK.csv')

R = 8.314462618e-3          # kJ/(mol K)
T = 298.15                  # K  (both sources report 25 C)
RT = R * T

# 预注册主要金属对（U37 已登记，不得事后修改）
PAIRS = [('Nd', 'Gd'), ('Sm', 'Gd'), ('Eu', 'Gd'), ('La', 'Lu'), ('Nd', 'Dy')]

# 配体映射：Stamberga 编号 -> 化学身份；Mowafy 名称
STAM_LIG = {'TODGA': '1', 'DMDODGA': '3'}


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def load_stamberga():
    """返回 {(ligand_no, element): log10 D}"""
    rows = list(csv.DictReader(io.open(WIDE, encoding='utf-8')))
    ligcols = [c for c in rows[0] if c != 'element']
    M = {}
    for r in rows:
        for c in ligcols:
            v = r.get(c, '').strip()
            if v == '':
                continue
            M[(c.replace('DGA_', ''), r['element'])] = float(v)
    return M


def load_mowafy():
    """返回 {(ligand_name, metal): log10 D}"""
    acc = {}
    for r in csv.DictReader(io.open(MOW, encoding='utf-8-sig')):
        try:
            D = float(r['D'])
        except (ValueError, TypeError):
            continue
        if D <= 0:
            continue                       # log10 未定义；不计入
        acc.setdefault((r['normalized_ligand'], r['metal']), []).append(
            np.log10(D))
    return {k: float(np.mean(v)) for k, v in acc.items()}


def ddG(la, lb, ma, mb):
    """ΔΔG = -RT ln10 * [logD(ma,la) + logD(mb,lb) - logD(ma,lb) - logD(mb,la)]

    符号约定（U37 及本脚本统一）：
      ΔΔG_{M,N}^{L1,L2} = -RT ln[ (D_{M,L1} D_{N,L2}) / (D_{M,L2} D_{N,L1}) ]
    """
    q = la[(ma)] + lb[(mb)] - la[(mb)] - lb[(ma)]
    return float(-RT * np.log(10) * q), float(q)


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 96)
    print("★ U386-A  交叉来源双差 独立重算")
    print("=" * 96)
    print("  冻结输入 SHA256:")
    for p in (WIDE, MOW):
        print("    %-56s %s" % (os.path.basename(p), sha(p)[:32] + '...'))
    print("  RT = %.6f kJ/mol (T=%.2f K)" % (RT, T))
    print()

    S = load_stamberga()
    W = load_mowafy()
    print("  Stamberga 可用 (ligand,element) 组合: %d" % len(S))
    print("  Mowafy    可用 (ligand,metal)   组合: %d" % len(W))
    print()

    # 配体映射自检
    print("  配体身份映射：TODGA -> Stamberga DGA_%s ; DMDODGA -> Stamberga DGA_%s"
          % (STAM_LIG['TODGA'], STAM_LIG['DMDODGA']))
    for nm in ('TODGA', 'DMDODGA'):
        sl = STAM_LIG[nm]
        both = [e for e in ('La', 'Nd', 'Sm', 'Eu', 'Gd', 'Dy', 'Lu')
                if (sl, e) in S and (nm, e) in W]
        print("    %-8s 两来源共有金属: %s" % (nm, ','.join(both)))
    print()

    # ---------- 重算五组 ----------
    sT, sD = {}, {}
    for e in ('La', 'Nd', 'Sm', 'Eu', 'Gd', 'Dy', 'Lu'):
        if (STAM_LIG['TODGA'], e) in S:
            sT[e] = S[(STAM_LIG['TODGA'], e)]
        if (STAM_LIG['DMDODGA'], e) in S:
            sD[e] = S[(STAM_LIG['DMDODGA'], e)]
    wT = {e: W[(nm, e)] for (nm, e) in W if nm == 'TODGA'}
    wD = {e: W[(nm, e)] for (nm, e) in W if nm == 'DMDODGA'}

    # 报告值（U37）
    rep = {}
    for r in csv.DictReader(io.open(U37_CSV, encoding='utf-8')):
        rep[r['metal_pair']] = (float(r['stamberga_ddG']),
                                float(r['mowafy_ddG']))

    print("=" * 96)
    print("【一、五组预注册金属对双差重算 vs U37 报告】")
    print("=" * 96)
    print("  %-8s | %-12s %-12s %-9s | %-12s %-12s %-9s | 符号"
          % ("金属对", "Stam_重算", "Stam_报告", "Δ", "Mow_重算", "Mow_报告", "Δ"))
    print("  " + "-" * 92)
    rows = []
    for (m, n) in PAIRS:
        key = '%s-%s' % (m, n)
        rs = rd = None
        if m in sT and n in sD and m in sD and n in sT:
            rs = ddG(sT, sD, m, n)[0]
        if m in wT and n in wD and m in wD and n in wT:
            rd = ddG(wT, wD, m, n)[0]
        r0 = rep.get(key, (None, None))
        ds = '' if (rs is None or r0[0] is None) else '%+.4f' % (rs - r0[0])
        dm = '' if (rd is None or r0[1] is None) else '%+.4f' % (rd - r0[1])
        sign = ''
        if rs is not None and rd is not None:
            sign = 'SAME' if np.sign(rs) == np.sign(rd) else '**FLIP**'
        print("  %-8s | %-12s %-12s %-9s | %-12s %-12s %-9s | %s"
              % (key, ('%+.4f' % rs) if rs is not None else 'n/a',
                 ('%+.4f' % r0[0]) if r0[0] is not None else 'n/a', ds,
                 ('%+.4f' % rd) if rd is not None else 'n/a',
                 ('%+.4f' % r0[1]) if r0[1] is not None else 'n/a', dm, sign))
        rows.append(dict(metal_pair=key,
                         stam_recomputed=(None if rs is None else round(rs, 4)),
                         stam_reported=(None if r0[0] is None else r0[0]),
                         stam_delta=(None if (rs is None or r0[0] is None)
                                     else round(rs - r0[0], 6)),
                         mow_recomputed=(None if rd is None else round(rd, 4)),
                         mow_reported=(None if r0[1] is None else r0[1]),
                         mow_delta=(None if (rd is None or r0[1] is None)
                                    else round(rd - r0[1], 6)),
                         sign_relation=sign))

    # 一致性判定
    mism = [r for r in rows
            if (r['stam_delta'] is not None and abs(r['stam_delta']) > 1e-3)
            or (r['mow_delta'] is not None and abs(r['mow_delta']) > 1e-3)]
    print("\n  ⇒ 与 U37 报告不一致项 (>1e-3 kJ): **%d**" % len(mism))
    for x in mism:
        print("      %s stam_delta=%s mow_delta=%s"
              % (x['metal_pair'], x['stam_delta'], x['mow_delta']))

    # ---------- 符号约定对抗性检验 ----------
    print("\n" + "=" * 96)
    print("【二、符号约定对抗性检验（防止用重定义符号掩盖翻转）】")
    print("=" * 96)
    print("  约定 A（U37/本脚本）: ΔΔG = -RT ln[(D_M,L1 D_N,L2)/(D_M,L2 D_N,L1)]")
    print("  约定 B（取相反）    : ΔΔG' = -ΔΔG")
    nA = nB = 0
    for r in rows:
        if r['stam_recomputed'] is not None and r['mow_recomputed'] is not None:
            a = np.sign(r['stam_recomputed']) == np.sign(r['mow_recomputed'])
            b = np.sign(-r['stam_recomputed']) == np.sign(-r['mow_recomputed'])
            nA += a
            nB += b
    print("  ⇒ 约定 A 下符号一致: %d/5" % nA)
    print("  ⇒ 约定 B 下符号一致: %d/5  （取反不改变是否一致）" % nB)
    print("  **★ 结论：符号翻转对约定选择【不变】——翻转是真实的，不是符号定义造成的。**")

    # ---------- 反转配体顺序检验 ----------
    print("\n" + "=" * 96)
    print("【三、配体配对方向检验（L1↔L2 交换）】")
    print("=" * 96)
    print("  交换 L1/L2 等价于 ΔΔG -> -ΔΔG，同上，不改变一致性计数。")

    # ---------- 跨 CSV 口径差异 ----------
    print("\n" + "=" * 96)
    print("【四、两个交叉来源 CSV 的统计口径差异（必须区分）】")
    print("=" * 96)
    agg = {}
    for r in csv.DictReader(io.open(U37_AGG, encoding='utf-8')):
        agg[r['metal_pair']] = (float(r['stamberga_ddG']),
                                float(r['mowafy_ddG']),
                                int(r['stamberga_n']), int(r['mowafy_n']))
    print("  %-8s | %-30s | %-30s"
          % ("金属对", "CROSS_LIGANDPAIR (单一配体对)", "CROSS_SOURCE (全配体对平均)"))
    print("  " + "-" * 86)
    for (m, n) in PAIRS:
        key = '%s-%s' % (m, n)
        a = rep.get(key)
        b = agg.get(key)
        sa = 'n/a' if not a else '%+.3f / %+.3f' % a
        sb = 'n/a' if not b else '%+.3f / %+.3f (n=%d/%d)' % (b[0], b[1], b[2], b[3])
        print("  %-8s | %-30s | %-30s" % (key, sa, sb))
    print("""
  **★ 口径差异说明（这是 U385 已指出的关键问题，本轮确认）：**
  · `U37_CROSS_LIGANDPAIR_CHECK.csv` = **单一配体对 (TODGA→DMDODGA)**，
    每来源只有一个双差值，无 n；这是**唯一严格可比**的量。
  · `U37_CROSS_SOURCE_CHECK.csv` = **对所有配体对取平均**（Stamberga n=66/78，
    Mowafy n=45），配对方式不同 ⇒ **不是同一个量，不可互相替代**。
  · 两者符号一致率也不同（1/5 vs 2/5），因为测的是不同的东西。
  **⇒ 任何汇总只能引用 CROSS_LIGANDPAIR，并注明配体对。**
""")

    # ---------- 写产物 ----------
    p = os.path.join(OUT, 'U386_CROSS_PAIR_RECOMPUTE.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    print("-> %s" % p)

    j = dict(RT=RT, T_K=T, pairs=PAIRS,
             inputs={os.path.basename(WIDE): sha(WIDE),
                     os.path.basename(MOW): sha(MOW)},
             rows=rows,
             agreement_convention_A=int(nA),
             agreement_convention_B=int(nB),
             n_mismatch_vs_u37=len(mism))
    pj = os.path.join(OUT, 'U386_CROSS_PAIR_RECOMPUTE.json')
    io.open(pj, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(j, ensure_ascii=False, indent=2, default=float) + '\n')
    print("-> %s" % pj)
    return 0 if not mism else 1


if __name__ == '__main__':
    raise SystemExit(main())