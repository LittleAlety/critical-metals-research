#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Liu2022 Table 2 热力学自洽性检验（LII 列）
验证 ΔG_LII = ΔH_LII − T·ΔS_LII
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Liu2022 Table 2 数据（来自 PDF 提取）
# 格式: (metal, dH_LII, dS_LII, dG_LII, dG_LI)
T = 298.0  # 标准温度

DATA = [
    ("La",  -22.82,  -30.38,  -13.77,  -10.28),
    ("Ce",  -27.45,  -48.80,  -12.91,  -10.58),
    ("Pr",  -33.95,  -80.24,  -10.04,  -12.90),
    ("Nd",  -36.10,  -64.55,  -15.46,  -17.31),
    ("Sm",  -35.61,  -54.91,  -19.25,  -28.45),
    ("Eu",  -34.38,  -62.57,  -15.73,  -30.09),
    ("Gd",  -40.11,  -66.41,  -20.32,  -29.13),
    ("Tb",  -46.98, -101.65,  -16.69,  -33.21),
    ("Dy",  -49.03, -107.87,  -16.89,  -34.00),
    ("Ho",  -55.01, -108.27,  -22.74,  -35.34),
    ("Er",  -51.19, -100.13,  -21.35,  -36.26),
    ("Tm",  -61.22, -127.76,  -23.14,  -37.04),
    ("Yb",  -58.84, -118.23,  -23.60,  -36.62),
    ("Lu",  -60.13, -120.94,  -24.09,  -37.18),
]

def main():
    print("=" * 80)
    print("Liu2022 Table 2 热力学自洽性检验（LII 列）")
    print(f"假设 T = {T} K")
    print("=" * 80)
    
    print("\n{:<6} {:<12} {:<12} {:<12} {:<12} {:<12} {:<8}".format(
        "Metal", "ΔH_LII", "ΔS_LII", "ΔG_printed", "ΔH−TΔS", "偏差", "匹配?"))
    print("-" * 80)
    
    match_count = 0
    wrong_count = 0
    neither_count = 0
    
    for metal, dH, dS, dG_LII, dG_LI in DATA:
        dS_kJ = dS / 1000.0  # convert J to kJ
        dG_calc = dH - T * dS_kJ
        deviation = dG_LII - dG_calc
        
        # 容差 ±0.5 kJ/mol（考虑到 PDF 提取和舍入误差）
        tol = 0.5
        if abs(deviation) < tol:
            status = "✓ 正确"
            match_count += 1
        else:
            status = "✗ 不符"
            wrong_count += 1
        
        print("{:<6} {:<12.2f} {:<12.2f} {:<12.2f} {:<12.2f} {:<+12.2f} {:<8}".format(
            metal, dH, dS, dG_LII, dG_calc, deviation, status))
    
    print("\n" + "=" * 80)
    print("统计结果")
    print("=" * 80)
    print(f"总金属数:     {len(DATA)}")
    print(f"符合正确公式:  {match_count}  (ΔG = ΔH − T·ΔS)")
    print(f"不符合:        {wrong_count}")
    print(f"\n结论: LII 列 {match_count}/{len(DATA)} 自洽")
    
    # 检查 LI 列（与 Liu2020 对比）
    print("\n" + "=" * 80)
    print("LI 列交叉核对（与 Liu2020 Table 2 对比）")
    print("=" * 80)
    
    # Liu2020 的 ΔH/ΔS（来自 DEC-882）
    LIU2020_DATA = {
        "La": (-13.53, -10.91),
        "Ce": (-15.68, -17.10),
        "Pr": (-18.39, -18.42),
        "Nd": (-27.47, -34.08),
        "Sm": (-41.97, -45.38),
        "Eu": (-43.93, -46.43),
        "Gd": (-43.15, -47.03),
        "Tb": (-47.10, -46.61),
        "Dy": (-48.37, -48.23),
        "Ho": (-49.55, -47.66),
        "Er": (-56.13, -66.67),
        "Tm": (-55.52, -62.03),
        "Yb": (-56.42, -66.43),
        "Lu": (-57.64, -68.68),
    }
    
    li_match = 0
    print("{:<6} {:<12} {:<12} {:<12}".format("Metal", "Liu2022 LI", "Liu2020 ΔG", "偏差"))
    print("-" * 50)
    for metal, dH, dS, dG_LII, dG_LI in DATA:
        if metal in LIU2020_DATA:
            dH_old, dS_old = LIU2020_DATA[metal]
            dG_old_calc = dH_old - T * (dS_old / 1000.0)
            deviation = dG_LI - dG_old_calc
            print("{:<6} {:<12.2f} {:<12.2f} {:<+12.2f}".format(metal, dG_LI, dG_old_calc, deviation))
            if abs(deviation) < 0.5:
                li_match += 1
    
    print(f"\nLI 列 {li_match}/{len(DATA)} 与 Liu2020 重算一致")

if __name__ == "__main__":
    main()
