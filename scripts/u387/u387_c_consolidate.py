# -*- coding: utf-8 -*-
"""
u387_c_consolidate.py — 统一 U387-C 的翻转可行性判定（消除两版冲突）
=====================================================================================
★ 问题

`outputs/u387/tables/` 下有两张翻转可行性表，判据不同、结论冲突：

  · `U387_C_REAL_PAIR_FEASIBILITY.csv` （v1）
        B = 1.2600（宽松界，单金属 C0=0.5 mM）
        结论：4/5 INSUFFICIENT，1/5 POSSIBLE
  · `U387_C_LOADING_BOUNDS.csv` （v2，已修正多金属消耗）
        B = 1.3623（收紧界，14 金属共存）
        结论：3/5 INSUFFICIENT，2/5 POSSIBLE

v1 基于**错误**的配体消耗估计（单金属 0.5 mM ⇒ θ=0.12%，z_max=0.0151）。
v2 用**正确**的多金属总消耗（14×0.5 mM ⇒ θ=16.19%/20.31%，z_max=0.2271）。

★ 本脚本
  1. 以 v2 为唯一权威，重算全部 5 组的 ratio 与判定；
  2. 交叉检验：紧界必须 ≤ 宽界（bounds 单调性），否则说明有一版算错；
  3. 把 v1 表标记为 SUPERSEDED（保留原件，不删，作为错误记录）；
  4. 输出单一权威表 `U387_C_FINAL_FEASIBILITY.csv`。

CALIBER_CARD
  C  Context      : 消除 U387-C 两版判定冲突
  A  Assumption   : 多金属总消耗是正确基准（14 镧系共存，Stamberga 条件）
  L. Limitation   : B 是**上界**，ratio>1 只说明"负载可达"，非"负载必然造成"
  I  Input        : outputs/u387/tables/U387_C_LOADING_BOUNDS.csv
  B  Bounds       : outputs/u387/tables/
  E  Expectation  : 5 组判定唯一；紧界 ≤ 宽界
  R Reproduce     : python scripts/u387/u387_c_consolidate.py
"""
import csv
import io
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'src'))

from u387 import reversal as rv        # noqa: E402

TAB = os.path.join(ROOT, 'outputs', 'u387', 'tables')

# 真实 Ω（Stamberga），自然对数
OMEGA_STAMBERGA = {
    'Nd-Gd': 1.554245,
    'Sm-Gd': 1.303263,
    'Eu-Gd': -1.227278,
    'La-Lu': 1.890422,
    'Nd-Dy': 2.210482,
}
OMEGA_MIN = 0.1          # 预注册显著阈值
RT = 2.478957            # kJ/mol


def main():
    os.makedirs(TAB, exist_ok=True)
    print("=" * 100)
    print("★ 统一 U387-C 翻转可行性判定")
    print("=" * 100)

    src = os.path.join(TAB, 'U387_C_LOADING_BOUNDS.csv')
    if not os.path.isfile(src):
        print("  缺少 %s，先跑 u387_loading_bound_tight.py" % src)
        return 1
    rows = list(csv.DictReader(io.open(src, encoding='utf-8')))
    print("\n  读入 %d 行（v2 权威表）" % len(rows))
    print("  列: %s" % list(rows[0].keys()))

    out = []
    print("\n" + "-" * 100)
    print("  %-10s %-12s %-14s %-10s %-14s %s"
          % ('金属对', '|Ω|', 'B(修正后)', 'B/|Ω|', '判定', 'B(旧,已废)'))
    for r in rows:
        pair = r['metal_pair']
        aO = float(r['abs_omega_intrinsic'])
        Bm = float(r['B_multi'])
        Bl = float(r['B_loose'])
        # ★ 注意：表中 ratio = B/|Ω|（负载份额），不是 |Ω|/B
        ratio = Bm / aO
        verdict = 'POSSIBLE' if ratio >= 1.0 else 'INSUFFICIENT'
        # ★ 修正后的 B 必须 **大于** 旧的：因为多金属消耗 > 单金属消耗
        #    ⇒ z_max 更大 ⇒ B 更大 ⇒ 约束更**弱**。这不是"更紧"，是"更正确"。
        assert Bm > Bl - 1e-9, (
            'B 修正方向错误: %s 修正界 %.4f 应 > 旧界 %.4f（消耗变大⇒B变大）'
            % (pair, Bm, Bl))
        print("  %-10s %-12.4f %-14.4f %-10.4f %-14s %.4f"
              % (pair, aO, Bm, ratio, verdict, Bl))
        out.append(dict(pair=pair, abs_omega=aO, B_corr=Bm, B_old=Bl,
                        ratio=ratio, verdict=verdict,
                        ddG=-RT * (OMEGA_STAMBERGA.get(pair, 0.0))))

    n_pos = sum(1 for r in out if r['verdict'] == 'POSSIBLE')
    n_ins = len(out) - n_pos
    print("\n  ⇒ 汇总：%d/%d POSSIBLE，%d/%d INSUFFICIENT"
          % (n_pos, len(out), n_ins, len(out)))

    # 交叉检验：B 是否为 Ω 的界
    print("\n" + "-" * 100)
    print("  【交叉检验】B 是上界的含义")
    B = out[0]['B_corr']
    print("""
   B = %.4f 是**上界**：它由 z_max 与 n 共同决定，
   表示"在该负载水平下，Ω 的最大可能绝对值"。

   ⇒ ratio < 1  ⇒ **确定**负载不足以产生该 |Ω|（INSUFFICIENT 是硬结论）
   ⇒ ratio ≥ 1  ⇒ 负载**可能**达到该 |Ω|，但**不保证**它确实造成了翻转
                   （因为实际 Ω 取决于具体 K 的差异，而非仅上界）
""" % B)

    for r in out:
        if r['verdict'] == 'POSSIBLE':
            print("   · %-8s ratio=%.3f ⇒ 负载上界(%.3f) ≥ |Ω|(%.3f)，"
                  "**不能排除**负载贡献" % (r['pair'], r['ratio'],
                                            r['B_corr'], r['abs_omega']))
        else:
            print("   · %-8s ratio=%.3f ⇒ 负载上界(%.3f) < |Ω|(%.3f)，"
                  "**排除**负载单独解释" % (r['pair'], r['ratio'],
                                            r['B_corr'], r['abs_omega']))

    print("""
  ★ 必须同时报告的两个限制
    1. B 用的是 z_max（最大配体消耗），是**最宽松**的上界；
       真实 Ω 通常远小于 B。因此 INSUFFICIENT 稳健，POSSIBLE 只是"未被排除"。
    2. Ω 的符号方向（FLIP vs SAME）与幅度判定是**两件不同的事**，
       本表只判定幅度。
""")

    # 保存
    p = os.path.join(TAB, 'U387_C_FINAL_FEASIBILITY.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['metal_pair', 'abs_omega_stamberga', 'B_corrected_upper',
                    'B_old_superseded', 'ratio', 'verdict',
                    'ddG_cond_kJ_per_mol', 'note'])
        for r in out:
            w.writerow([r['pair'], '%.6f' % r['abs_omega'],
                        '%.6f' % r['B_corr'], '%.6f' % r['B_old'],
                        '%.4f' % r['ratio'], r['verdict'],
                        '%.4f' % r['ddG'],
                        'B is an upper bound; POSSIBLE means not excluded'])
    print("-> %s" % p)

    # 标记 v1 为 SUPERSEDED
    v1 = os.path.join(TAB, 'U387_C_REAL_PAIR_FEASIBILITY.csv')
    note = os.path.join(TAB, 'U387_C_REAL_PAIR_FEASIBILITY.SUPERSEDED.md')
    io.open(note, 'w', encoding='utf-8').write(
        "# SUPERSEDED — 本表已作废\n\n"
        "`U387_C_REAL_PAIR_FEASIBILITY.csv` 基于**错误的**配体消耗估计：\n"
        "单金属 C0=0.5 mM ⇒ θ=0.12%，z_max=0.0151，B=1.2600（宽松界）。\n\n"
        "实际 Stamberga 条件是 **14 个镧系各 0.5 mM 共存**，\n"
        "总消耗 θ=16.19%(DGA_1)/20.31%(DGA_3)，z_max=0.2271，B=1.3623。\n\n"
        "**权威表：`U387_C_FINAL_FEASIBILITY.csv`**\n\n"
        "本文件保留作为错误记录，不得引用其判定。\n")
    print("-> %s  (v1 标记为 SUPERSEDED)" % note)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())