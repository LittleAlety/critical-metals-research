# -*- coding: utf-8 -*-
"""C236：Chen 2020 表格校验 + 跨文献条件与排序对比。

CALIBER_CARD（zip 7 字段）
1. 量: Chen 2020 Table 1（28 SF）、Table 4（4 NMR）、Table 5（48 量）的转录校验；
        以及 Chen / Mowafy / Liu 三文献的条件与萃取强度排序对比。
2. 比较方向: 排序对比用「萃取强度由强到弱」；条件对比为并列。
3. 符号约定: 不适用。
4. 统计:
   - 逐值比对 CSV 与原文（我读取 PDF 后硬编码参考值）
   - 排序：仅列顺序，**不做秩相关检验**（n=4 配体，且条件不同）
   - 条件表格：并列，不判断可比性
5. 来源: chen2020_*.csv + 1-s2.0-S0020169320311282-main.pdf（Inorg. Chim. Acta 513 (2020) 119928）
        + liu2022 + Mowafy（v6 table_source_pilot）
6. 独立 n: 独立单位 = 文献。
7. 阈值: 数值不一致 = |差| > 1e-9；排序差异只记录不判定。

可复现: python scripts/c236_chen2020_check.py
"""
import csv
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DGA = r"F:/偷偷做点东西/_dga"

# PDF 第 8 页 Table 4
PDF_NMR = {
    "TBDGA": (4.32, 4.75, 0.43),
    "THDGA": (4.31, 4.51, 0.20),
    "TODGA": (4.34, 4.69, 0.35),
    "T2EHDGA": (4.35, 4.36, 0.01),
}

# PDF 第 9 页 Table 5（logβ1/2/3，Eu，甲醇）
PDF_BETA = {
    "TBDGA": (4.24, 8.20, 11.70),
    "THDGA": (4.08, 7.82, 11.10),
    "TODGA": (5.30, 10.10, 12.30),
    "T2EHDGA": (3.83, 7.38, 10.60),
}

# PDF 第 5 页 Table 1（TODGA 互分离因子，3.0 M HNO3）
# 上三角，键 (轻,重)
PDF_SF = {
    ("La", "Pr"): 3.16, ("La", "Nd"): 5.19, ("La", "Eu"): 15.5,
    ("La", "Gd"): 18.7, ("La", "Y"): 30.3, ("La", "Er"): 64.1, ("La", "Yb"): 83.4,
    ("Pr", "Nd"): 1.64, ("Pr", "Eu"): 4.91, ("Pr", "Gd"): 5.93,
    ("Pr", "Y"): 9.58, ("Pr", "Er"): 20.2, ("Pr", "Yb"): 26.3,
    ("Nd", "Eu"): 2.99, ("Nd", "Gd"): 3.61, ("Nd", "Y"): 5.84,
    ("Nd", "Er"): 12.3, ("Nd", "Yb"): 16.1,
    ("Eu", "Gd"): 1.2, ("Eu", "Y"): 1.95, ("Eu", "Er"): 4.12, ("Eu", "Yb"): 5.36,
    ("Gd", "Y"): 1.62, ("Gd", "Er"): 3.41, ("Gd", "Yb"): 4.45,
    ("Y", "Er"): 2.11, ("Y", "Yb"): 2.75,
    ("Er", "Yb"): 1.30,
}


def check_nmr():
    rows = list(csv.DictReader(io.open(os.path.join(DGA, "chen2020_table4_NMR.csv"),
                                       encoding="utf-8-sig")))
    print("=" * 84)
    print("【一】Table 4（NMR 化学位移）校验")
    print("=" * 84)
    print(f'{"配体":10s} {"CSV before":>11s} {"PDF before":>11s} '
          f'{"CSV after":>10s} {"PDF after":>10s} {"CSV Δδ":>8s} {"PDF Δδ":>8s} {"判定":>6s}')
    ok = bad = 0
    for r in rows:
        lig = r["ligand"].strip()
        if lig not in PDF_NMR:
            continue
        b, a, d = float(r["before_ppm"]), float(r["after_ppm"]), float(r["delta_ppm"])
        pb, pa, pd = PDF_NMR[lig]
        good = abs(b - pb) < 1e-9 and abs(a - pa) < 1e-9 and abs(d - pd) < 1e-9
        ok, bad = (ok + 1, bad) if good else (ok, bad + 1)
        print(f'{lig:10s} {b:11.2f} {pb:11.2f} {a:10.2f} {pa:10.2f} '
              f'{d:8.2f} {pd:8.2f} {"一致" if good else "不一致":>6s}')
    print(f"  ⇒ {ok}/{ok+bad} 一致" if bad == 0 else f"  ⇒ {bad} 处不一致")
    return bad


def check_beta():
    rows = list(csv.DictReader(io.open(os.path.join(DGA, "chen2020_table5_complexation.csv"),
                                       encoding="utf-8-sig")))
    print()
    print("=" * 84)
    print("【二】Table 5（Eu 络合稳定常数）校验")
    print("=" * 84)
    print(f'{"配体":10s} {"n":>2s} {"CSV logβ":>9s} {"PDF logβ":>9s} {"判定":>6s}')
    ok = bad = 0
    for r in rows:
        lig = r["ligand"].strip()
        n = int(r["stoichiometric_ligand_count"])
        v = float(r["log_beta"])
        if lig not in PDF_BETA:
            continue
        pv = PDF_BETA[lig][n - 1]
        good = abs(v - pv) < 1e-9
        ok, bad = (ok + 1, bad) if good else (ok, bad + 1)
        print(f'{lig:10s} {n:2d} {v:9.2f} {pv:9.2f} {"一致" if good else "不一致":>6s}')
    print(f"  ⇒ {ok}/{ok+bad} 一致" if bad == 0 else f"  ⇒ {bad} 处不一致")
    return bad


def check_sf():
    rows = list(csv.DictReader(io.open(os.path.join(DGA, "chen2020_table1_SF.csv"),
                                       encoding="utf-8-sig")))
    print()
    print("=" * 84)
    print("【三】Table 1（TODGA 互分离因子）校验")
    print("=" * 84)
    print(f"  CSV 行数: {len(rows)}; PDF 上三角对数: {len(PDF_SF)}")
    print(f'{"分子/分母":14s} {"CSV SF":>9s} {"PDF SF":>9s} {"CSV ±":>7s} {"判定":>6s}')
    ok = bad = 0
    seen = set()
    for r in rows:
        num = r["numerator"].strip()
        den = r["denominator"].strip()
        v = float(r["SF"])
        pm = float(r["reported_plusminus"])
        key = (den, num)   # PDF 表按 (轻, 重)
        if key in PDF_SF:
            pv = PDF_SF[key]
            good = abs(v - pv) < 1e-9
            ok, bad = (ok + 1, bad) if good else (ok, bad + 1)
            seen.add(key)
            print(f'{num+"/"+den:14s} {v:9.2f} {pv:9.2f} {pm:7.2f} '
                  f'{"一致" if good else "不一致":>6s}')
        else:
            print(f'{num+"/"+den:14s} {v:9.2f} {"未在PDF表":>9s} {pm:7.2f}     -')
    missing = set(PDF_SF) - seen
    print(f"  ⇒ {ok}/{ok+bad} 一致" + (f"; PDF 中未在 CSV 出现: {missing}" if missing else ""))
    return ok, bad


def ordering():
    print()
    print("=" * 84)
    print("【四】★ 跨文献萃取强度排序对比（同 4 个配体）")
    print("=" * 84)
    # Chen 2020 PDF p.4: "D values followed: T2EHDGA < THDGA < TODGA < TBDGA"
    chen = ["TBDGA", "TODGA", "THDGA", "T2EHDGA"]
    # Mowafy 2014（v6 pilot）La 的 log10 D
    mowafy_la = {"TBDGA": -0.02, "THDGA": -0.06, "TODGA": -0.12, "T2EHDGA": -0.14}
    mow = sorted(mowafy_la, key=lambda k: -mowafy_la[k])
    print(f'  Chen 2020（原文 p.4，任意 REE）: {" > ".join(chen)}')
    print(f'  Mowafy 2014（La 的 log10D）    : {" > ".join(mow)}')
    print()
    if chen[1:3] != mow[1:3]:
        print("  **⇒ THDGA 与 TODGA 在两文献中排序相反：Chen 是 TODGA>THDGA，Mowafy 是 THDGA>TODGA**")
        print("     Chen 原文解释：TODGA 位阻大但溶解度好于 THDGA，所以 TODGA>THDGA")
    else:
        print("  ⇒ 排序一致")

    print()
    print("=" * 84)
    print("【五】Chen 内部：络合序 vs 萃取序 vs NMR 序")
    print("=" * 84)
    ligs = ["TBDGA", "THDGA", "TODGA", "T2EHDGA"]
    by_beta = sorted(ligs, key=lambda k: -PDF_BETA[k][2])
    by_nmr = sorted(ligs, key=lambda k: -PDF_NMR[k][2])
    print(f'  logβ₃ 序     : {" > ".join(by_beta)}')
    print(f'  NMR Δδ 序    : {" > ".join(by_nmr)}')
    print(f'  萃取强度序   : {" > ".join(chen)}')
    print()
    print(f'  logβ₃ 序 == 萃取序 ? {"是" if by_beta == chen else "**否**"}')
    print(f'  NMR 序  == 萃取序 ? {"是" if by_nmr == chen else "**否**"}')
    print()
    print("  ⇒ 原文说「NMR 位移顺序与萃取能力顺序一致」（属实）")
    print("  ⇒ 但 **logβ₃ 序 ≠ 萃取序**：TODGA 的 logβ₃ 最高（12.30）但萃取排第二；")
    print("     TBDGA 的 logβ₃ 次之（11.70）但萃取最强。")
    print("     ⇒ 单靠结合常数不足以预测萃取能力（原文自己也说需考虑溶解度/位阻）")


def conditions():
    print()
    print("=" * 84)
    print("【六】三文献条件并列（不做可比性判断）")
    print("=" * 84)
    rows = [
        ["文献", "酸", "有机相", "O:A", "[金属]", "[配体]"],
        ["Liu 2022", "3 M HNO3", "40/60 n-octanol/kerosene", "1:1", "3 mM", "0.024 M"],
        ["Chen 2020", "3.0 M HNO3", "30/70 n-octanol/kerosene", "未在表1给出", "1000 ppm", "0.10 M"],
        ["Mowafy 2014", "1.5 M HNO3", "甲苯", "未给出", "未给出", "0.1 M"],
        ["Shimada 2004", "1-5 M HNO3", "氯仿", "未给出", "未给出", "0.5 M"],
    ]
    widths = [max(len(r[i]) for r in rows) for i in range(6)]
    for r in rows:
        print("  " + " | ".join(c.ljust(widths[i]) for i, c in enumerate(r)))
    print()
    print("  **⇒ 四篇文献的溶剂、酸度、配体浓度、金属浓度全都不同。**")
    print("     任何跨文献的「配体排序」比较，都必须先承认这一点。")


def main():
    b1 = check_nmr()
    b2 = check_beta()
    check_sf()
    ordering()
    conditions()
    return 0 if (b1 == 0 and b2 == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
