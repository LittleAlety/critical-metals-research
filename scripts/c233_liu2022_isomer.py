# -*- coding: utf-8 -*-
"""C233：Liu 2022 LI vs LII —— 固定分子式、固定醚氧数的同分异构体对照。

CALIBER_CARD（zip 7 字段）
1. 量: 分离因子 SF = D(重)/D(轻)，及其配体间比值 LI/LII。
2. 比较方向: SF>1 表示重稀土优先；比值>1 表示 LI 的该对分离更强。
3. 符号约定: 全部用 D 重/D 轻（统一方向，不混用）。
4. 统计:
   - 从带 ± 的原始 D 计算 SF 及其区间（用印刷 ± 作假设边界，**不是置信区间**）
   - 配体间比值 LI_SF / LII_SF
   - 检查两区间是否跨越 1
   - **不做显著性检验**（± 含义未定义）
5. 来源: DGA_substituent_recovery.zip 的 liu2022_table1_D.csv（Liu 2022 Table 1, p.792, DOI 10.1039/d1ra07020g）
6. 独立 n: 独立单位 = 文献来源；LI 来自作者前作(ref16)，LII 为本文新增 ⇒ **不是两组独立测量**
7. 阈值: 区间是否跨 1；比值是否 >2（工程上有意义）

可复现: python scripts/c233_liu2022_isomer.py
"""
import csv
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = r"F:/偷偷做点东西/_dga/liu2022_table1_D.csv"

ORDER = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]
PAIRS = [("Lu", "La"), ("Dy", "Nd"), ("Sm", "Nd"), ("Gd", "Eu"),
         ("Nd", "Dy"), ("Ho", "Dy"), ("Er", "Dy"), ("Lu", "Nd")]


def main():
    rows = list(csv.DictReader(io.open(SRC, encoding="utf-8-sig")))
    D = {"LI": {}, "LII": {}}
    E = {"LI": {}, "LII": {}}
    for r in rows:
        lig = r["ligand"].strip()
        m = r["metal"].strip()
        D[lig][m] = float(r["D"])
        E[lig][m] = float(r["reported_plusminus"])

    print(f"读取 {len(rows)} 行；配体 {sorted(D)}；金属各 {len(D['LI'])} 个")
    print(f"酸: {rows[0]['acid']} {rows[0]['acid_M']} M")
    print()

    print("=" * 96)
    print("【表 1】原始 D 与 ± （Liu 2022 Table 1, p.792）")
    print("=" * 96)
    print(f'{"金属":4s} {"LI D":>12s} {"LI ±":>8s} {"LII D":>12s} {"LII ±":>8s} {"LII/LI":>8s}')
    for m in ORDER:
        if m in D["LI"] and m in D["LII"]:
            ratio = D["LII"][m] / D["LI"][m]
            print(f'{m:4s} {D["LI"][m]:12.2f} {E["LI"][m]:8.2f} '
                  f'{D["LII"][m]:12.2f} {E["LII"][m]:8.2f} {ratio:8.2f}')

    print()
    print("=" * 96)
    print("【表 2】分离因子 SF = D(重)/D(轻)，含 ± 假设边界（不是置信区间）")
    print("=" * 96)
    print(f'{"金属对":10s} {"LI SF":>9s} {"LI 区间":>17s} {"LII SF":>9s} {"LII 区间":>17s} '
          f'{"LI/LII":>8s} {"跨1?":>6s}')
    results = []
    for hi, lo in PAIRS:
        if hi not in D["LI"] or lo not in D["LI"]:
            continue
        out = {}
        for lig in ("LI", "LII"):
            sf = D[lig][hi] / D[lig][lo]
            # 用印刷 ± 作假设边界（分子取上界、分母取下界 → 上界；反之 → 下界）
            hi_d, lo_d = D[lig][hi], D[lig][lo]
            hi_e, lo_e = E[lig][hi], E[lig][lo]
            upper = (hi_d + hi_e) / (lo_d - lo_e) if (lo_d - lo_e) > 0 else float("inf")
            lower = (hi_d - hi_e) / (lo_d + lo_e) if (lo_d + lo_e) > 0 else 0.0
            out[lig] = (sf, lower, upper)
        r = out["LI"][0] / out["LII"][0]
        crosses = (out["LI"][1] < 1 < out["LI"][2]) or (out["LII"][1] < 1 < out["LII"][2])
        results.append((f"{hi}/{lo}", out["LI"], out["LII"], r, crosses))
        print(f'{hi+"/"+lo:10s} {out["LI"][0]:9.3f} [{out["LI"][1]:7.3f},{out["LI"][2]:8.3f}] '
              f'{out["LII"][0]:9.3f} [{out["LII"][1]:7.3f},{out["LII"][2]:8.3f}] '
              f'{r:8.2f} {"是" if crosses else "否":>6s}')

    print()
    print("=" * 96)
    print("【表 3】★ 关键检验：两侧（Lu/La）vs 中段（Nd/Dy）—— C232 是否被推翻？")
    print("=" * 96)
    lu_la = next(x for x in results if x[0] == "Lu/La")
    nd_dy = next(x for x in results if x[0] == "Nd/Dy")
    print(f'  Lu/La 配体间比值 = {lu_la[3]:.2f}×')
    print(f'  Nd/Dy 配体间比值 = {nd_dy[3]:.2f}×')
    print(f'  ⇒ Lu/La {"大于" if lu_la[3] > nd_dy[3] else "不大于"} Nd/Dy'
          f'  ⇒ **C232「两端不敏感、中段敏感」{"被推翻" if lu_la[3] > nd_dy[3] else "仍成立"}**')

    print()
    print("=" * 96)
    print("【表 4】Eu/Gd 方向反转检验（用户核心主张）")
    print("=" * 96)
    eugd = next(x for x in results if x[0] == "Gd/Eu")
    li_sf, li_lo, li_hi = eugd[1]
    lii_sf, lii_lo, lii_hi = eugd[2]
    print(f'  LI  Gd/Eu = {li_sf:.3f}  假设边界 [{li_lo:.3f}, {li_hi:.3f}]  '
          f'⇒ {"Gd 优先" if li_sf > 1 else "Eu 优先"}')
    print(f'  LII Gd/Eu = {lii_sf:.3f}  假设边界 [{lii_lo:.3f}, {lii_hi:.3f}]  '
          f'⇒ {"Gd 优先" if lii_sf > 1 else "Eu 优先"}')
    print(f'  两区间是否跨 1: LI {"是" if li_lo < 1 < li_hi else "否"}, '
          f'LII {"是" if lii_lo < 1 < lii_hi else "否"}')
    if (li_lo > 1 and lii_hi < 1) or (li_hi < 1 and lii_lo > 1):
        print("  **⇒ 两区间均在 1 的两侧且不跨 1：方向反转**")
    else:
        print("  ⇒ 未形成干净的区间分离")

    print()
    print("=" * 96)
    print("【边界】")
    print("=" * 96)
    print("  · ± 含义未定义为 SD/SE ⇒ 区间是「假设边界」，不是置信区间")
    print("  · LI 来自作者前作(ref16)，LII 为本文新增 ⇒ 不是两组独立测量")
    print("  · 单一文献、单一酸度(3 M HNO3)、温度与浓度未在 CSV 中给出")
    print("  · 表格已转录但未二次独立校验（README 明示）")

    os.makedirs(os.path.join(ROOT, "outputs", "c233"), exist_ok=True)
    p = os.path.join(ROOT, "outputs", "c233", "C233_LIU2022_PAIRS.csv")
    with io.open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["pair", "LI_SF", "LI_lower", "LI_upper",
                    "LII_SF", "LII_lower", "LII_upper", "ratio_LI_over_LII", "crosses_1"])
        for name, li, lii, r, cr in results:
            w.writerow([name, f"{li[0]:.6f}", f"{li[1]:.6f}", f"{li[2]:.6f}",
                        f"{lii[0]:.6f}", f"{lii[1]:.6f}", f"{lii[2]:.6f}",
                        f"{r:.6f}", cr])
    print(f"\n已写 {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
