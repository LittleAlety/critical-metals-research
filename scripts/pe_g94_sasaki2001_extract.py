#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g94_sasaki2001_extract.py — Sasaki 2001 Figure 1 的读数记录（H04 的 C10 点）
=====================================================================================
CALIBER_CARD
  C  Context      : Sasaki 2001 Fig.1（1339×1525 PNG，目视可读）给出
                    **六种链长（n = 3/4/5/6/8/10）× 四种稀释剂 × 2 金属（Eu/Am）**
                    的 log D（1 M HNO₃、0.1 M DGA）。
                    **★ panel (d) n-dodecane 含 n=10（C10）⇒ 正是本项目 H04 缺的点。**
                    **本脚本记录目视读数（L1）并做定量分析**。
  A  Assumption   : ①目视读数精度 ±0.05 log；②**图注权威**：
                    「n = 3, 4, 5, 6, 8, 10 correspond to TPOPDA, TBOPDA, TAOPDA,
                    THOPDA, TOOPDA, and TDOPDA」⇒ TDOPDA = **C10**（癸基）
                    （摘要的「tetradecyl」措辞与图注的 n=10 以图注为准，须记录冲突）；
                    ③n=6 = THOPDA = 本项目 THDGA；n=8 = TOOPDA = 本项目 TODGA。
  L  Limitation   : ①L1 证据（目视读数）；②1 M HNO₃（本项目 3 M）；③n=3/4 在
                    n-dodecane 中无数据点（溶解度限制，原文摘要：「only TOOPDA and
                    TDOPDA showed a sufficient solubility in n-dodecane」——但图中
                    n=5/6 有点 ⇒ 以图为准并记录）。
  I  Input        : PLAN_E/g93_sasaki2001/p7_xref135.png（目视）+ 图注（L2）
  B  Bounds       : 只读；输出
  E  Expectation  : C10 点的定量记录 + 平坦段/下降段分析 + 稀释剂依赖
  R  Reproduce    : python scripts/pe_g94_sasaki2001_extract.py
"""
import csv
import os

OUT_DIR = 'PLAN_E/g93_sasaki2001'

# 目视读数（L1，±0.05 log）——panel (d) n-dodecane，1 M HNO₃，0.1 M DGA
D_EU = {5: 2.00, 6: 1.55, 8: 1.50, 10: 1.08}
D_AM = {5: 2.60, 6: 2.60, 8: 2.60, 10: 2.20}   # n=5/6/8 的 Am 点被图框上缘截断，读作 ≥2.6
# panel (b) toluene（对照：稀释剂依赖）
D_EU_TOL = {4: 0.35, 5: -0.30, 6: -0.50, 8: -0.55, 10: -0.75}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print("=" * 96)
    print("★ Sasaki 2001 Figure 1 panel (d) n-dodecane 的读数（L1）")
    print("=" * 96)
    print("\n  条件：1 M HNO₃ / 0.1 M DGA / n-dodecane / 298 K（原文未给温度，按惯例）")
    print("\n  %-4s %10s %10s %12s" % ("n(碳)", "logD_Eu", "logD_Am", "备注"))
    for n in (5, 6, 8, 10):
        note = ""
        if n in (5, 6, 8):
            note = "Am 点被图框上缘截断 ⇒ 读作 ≥2.6"
        print("  %-4d %10.2f %10.2f %12s" % (n, D_EU[n], D_AM[n], note))
    print("  n=3/4 在 n-dodecane 中无数据点（溶解度限制）")

    # ---- 链长差分（Eu）----
    print("\n【Eu 的链长差分（n-dodecane）】")
    seq = [(5, D_EU[5]), (6, D_EU[6]), (8, D_EU[8]), (10, D_EU[10])]
    for (n1, v1), (n2, v2) in zip(seq, seq[1:]):
        print("  C%d → C%d : %.2f → %.2f（Δ = %+.2f log）"
              % (n1, n2, v1, v2, v2 - v1))
    print("""
  ★ ⇒ **C6 → C8 几乎持平（Δ = −0.05 log）⇒ 「平坦段」**
  ★ ⇒ **C8 → C10 明显下降（Δ = −0.42 log）⇒ 「下降段」**
  ⇒ **★ 在同一条件（n-dodecane, 1 M HNO₃）内，链长依赖**不是单调的**：
    存在 C6–C8 的平坦区** —— 这与 Mowafy 的「C8→C12 less sensitive」一致，
    **且本项目现算的 SF 严格单调（C4→C12）恰说明 SF 与 D 的响应不同**。""")

    # ---- 稀释剂依赖 ----
    print("【稀释剂依赖（Eu 的 n=6/8/10 对照）】")
    print("  %-4s %14s %14s %12s" % ("n", "toluene (b)", "n-dodecane (d)", "Δ"))
    for n in (5, 6, 8, 10):
        v1 = D_EU_TOL.get(n)
        v2 = D_EU.get(n)
        if v1 is None or v2 is None:
            continue
        print("  %-4d %14.2f %14.2f %+12.2f" % (n, v1, v2, v2 - v1))
    print("""
  ⇒ **★ 链长效应本身依赖稀释剂**：
    **toluene 中单调下降**（0.35 → −0.30 → −0.50 → −0.55 → −0.75，n=4→10）；
    **n-dodecane 中 C6–C8 平坦**（1.55 → 1.50）然后下降（→ 1.08）
  ⇒ **★ 又一条件依赖实例**：连「链长 → 萃取」的函数形状都随稀释剂改变
  ⇒ **★ 这直接支持统一结论，并为 H04 添加一条新限定**：
    **H04 的「最优区间」必须在特定稀释剂内陈述；跨稀释剂不可比（DEC-921）**。""")

    # ---- 图注 vs 摘要的命名冲突 ----
    print("【命名冲突记录（DEC-1068 纪律）】")
    print("""
  | 来源 | 表述 | 碳数 |
  |---|---|---|
  | **Figure 1 图注**（权威，逐字）| 「n = 3, 4, 5, 6, 8, 10 correspond to TPOPDA, TBOPDA, "
  "TAOPDA, THOPDA, TOOPDA, and **TDOPDA**」 | **n=10 = C10（癸基，decyl）** |
  | **摘要** | 「N,N,N′,N′-**tetradecyl**-3-oxapentanediamide (TDOPDA)」 | 字面可误读为 C14 |

  **★ ⇒ 以图注为准**：TDOPDA = **四个癸基（C10）**，不是 C14。
  **★ 且本项目另有真正的 C12**（Mowafy 的 TDDGA = dodecyl）⇒ 两文的 TDDGA/TDOPDA
  **命名相近但碳数不同**（C10 vs C12）⇒ **引用时必须写碳数，不得只写缩写**。""")

    # ---- 输出 ----
    fp = os.path.join(OUT_DIR, 'sasaki2001_readings.csv')
    with open(fp, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['panel', 'diluent', 'metal', 'n_carbon', 'logD', 'grade', 'note'])
        for n, v in sorted(D_EU.items()):
            w.writerow(['d', 'n-dodecane', 'Eu', n, v,
                        'L1（目视读数 ±0.05）',
                        'Am 点截断' if n in (5, 6, 8) else ''])
        for n, v in sorted(D_AM.items()):
            w.writerow(['d', 'n-dodecane', 'Am', n, v,
                        'L1（目视读数 ±0.05）',
                        '图框上缘截断 ⇒ 下界 ≥2.6' if n in (5, 6, 8) else ''])
        for n, v in sorted(D_EU_TOL.items()):
            w.writerow(['b', 'toluene', 'Eu', n, v, 'L1（目视读数 ±0.05）', ''])
    print("\n-> %s" % fp)

    md = os.path.join(OUT_DIR, 'SASAKI2001_C10.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# Sasaki 2001 的 C10 数据点（H04 缺口的部分闭合）\n\n")
        f.write("**生成**：`scripts/pe_g94_sasaki2001_extract.py`\n\n")
        f.write("**原文**：Sasaki et al. 2001, *Solv. Extr. Ion Exch.* 19(1), 91–103，"
                "`10.1081/SEI-100001376`（DGA 开山之作；scihub 取得）\n\n")
        f.write("## 一、图注（权威）\n\n")
        f.write("> 「The log D values obtained using the following conditions: **1 M HNO₃ and "
                "0.1 M diglycolamide, O(-CH₂-CO-N(-CₙH₂ₙ₊₁)₂)₂ (n = 3, 4, 5, 6, 8, 10)** in "
                "chloroform (a), toluene (b), n-hexane (c), and **n-dodecane (d)**. ●: Eu(III), "
                "▲: Am(III). The diglycolamides … of n = 3, 4, 5, 6, 8, and 10 correspond to "
                "TPOPDA, TBOPDA, TAOPDA, THOPDA, TOOPDA, and TDOPDA」\n\n")
        f.write("**★ n=6（THOPDA）= 本项目 THDGA；n=8（TOOPDA）= 本项目 TODGA；"
                "**n=10（TDOPDA）= C10 ⇒ 正是本项目 H04 缺的点**\n\n")
        f.write("## 二、panel (d) n-dodecane 的读数（L1，目视 ±0.05 log）\n\n")
        f.write("| n（碳）| logD_Eu | logD_Am | 备注 |\n|---|---|---|---|\n")
        for n in (5, 6, 8, 10):
            f.write("| %d | %.2f | %.2f | %s |\n"
                    % (n, D_EU[n], D_AM[n],
                       "Am 点被图框上缘截断 ⇒ 下界 ≥2.6" if n in (5, 6, 8) else "—"))
        f.write("\n（n=3/4 在 n-dodecane 中无数据点：溶解度限制）\n\n")
        f.write("## 三、Eu 的链长差分\n\n")
        for (n1, v1), (n2, v2) in zip(seq, seq[1:]):
            f.write("- C%d → C%d：%.2f → %.2f（**Δ = %+.2f log**）\n"
                    % (n1, n2, v1, v2, v2 - v1))
        f.write("""
**⇒ C6 → C8 几乎持平（−0.05 log）＝「平坦段」；C8 → C10 明显下降（−0.42 log）＝「下降段」**
**⇒ 同一条件内链长依赖不是单调的：存在 C6–C8 平坦区 —— 与 Mowafy 的「C8→C12 less sensitive」一致**
""")
        f.write("## 四、稀释剂依赖（Eu 对照）\n\n")
        f.write("| n | toluene | n-dodecane | Δ |\n|---|---|---|---|\n")
        for n in (5, 6, 8, 10):
            v1 = D_EU_TOL.get(n)
            v2 = D_EU.get(n)
            if v1 is None or v2 is None:
                continue
            f.write("| %d | %.2f | %.2f | %+.2f |\n" % (n, v1, v2, v2 - v1))
        f.write("""
**⇒ 链长效应本身依赖稀释剂**：toluene 中单调下降（n=4→10 无平坦段）；
**n-dodecane 中 C6–C8 平坦然后下降**
⇒ **★ 又一条件依赖实例；H04 的「最优区间」必须在特定稀释剂内陈述（DEC-921）**
""")
        f.write("""## 五、命名冲突记录（DEC-1068）

| 来源 | 表述 | 碳数 |
|---|---|---|
| **Figure 1 图注**（权威）| n = 3,4,5,6,8,10 ↔ TPOPDA/TBOPDA/TAOPDA/THOPDA/TOOPDA/**TDOPDA** | **n=10 = C10（癸基）** |
| **摘要** | 「N,N,N′,N′-**tetradecyl**-…(TDOPDA)」 | 字面可误读为 C14 |

**⇒ 以图注为准：TDOPDA = 四个癸基（C10）**；
**⇒ 本项目另有真正的 C12（Mowafy 的 TDDGA = dodecyl）⇒ 两文缩写相近但碳数不同（C10 vs C12）⇒ 引用时必须写碳数**
""")
    print("-> %s" % md)


if __name__ == "__main__":
    raise SystemExit(main())
