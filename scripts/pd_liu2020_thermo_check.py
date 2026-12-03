#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Liu2020 Table 2 热力学自洽性检验
检验 ΔG = ΔH − T·ΔS 在原文数据上的自洽性
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Liu2020 Table 2 数据（来自 LEAD_REF16_DEEP_CHECK.md）
# T = 298 K（标准温度，原文未明写但隐含）
T = 298.0

DATA = [
    # (metal, dH, dS, dG_printed)
    ("La",  -13.53, -10.91, -16.78),
    ("Ce",  -15.68, -17.10, -20.78),
    ("Pr",  -18.39, -18.42, -23.88),
    ("Nd",  -27.47, -34.08, -37.62),
    ("Sm",  -41.97, -45.38, -56.09),
    ("Eu",  -43.93, -46.43, -59.25),
    ("Gd",  -43.15, -47.03, -57.16),
    ("Tb",  -47.10, -46.61, -60.99),
    ("Dy",  -48.37, -48.23, -62.74),
    ("Ho",  -49.55, -47.66, -63.75),
    ("Er",  -56.13, -66.67, -76.00),
    ("Tm",  -55.52, -62.03, -74.01),
    ("Yb",  -56.42, -66.43, -76.21),
    ("Lu",  -57.64, -68.68, -78.11),
]

def main():
    print("=" * 80)
    print("Liu2020 Table 2 热力学自洽性检验")
    print(f"假设 T = {T} K（标准温度）")
    print("=" * 80)
    
    print("\n{:<6} {:<10} {:<10} {:<10} {:<12} {:<12} {:<8} {:<8} {:<8}".format(
        "Metal", "ΔH", "ΔS", "ΔG_printed", "ΔH-TΔS", "ΔH+TΔS", "match_?", "dev_corr", "dev_wrong"))
    print("-" * 100)
    
    correct_count = 0
    wrong_count = 0
    neither_count = 0
    
    for metal, dH, dS, dG_print in DATA:
        dS_kJ = dS / 1000.0  # convert J to kJ
        dG_corr = dH - T * dS_kJ
        dG_wrong = dH + T * dS_kJ
        
        dev_corr = dG_print - dG_corr
        dev_wrong = dG_print - dG_wrong
        
        # Determine which formula matches (within 0.1 kJ/mol tolerance)
        tol = 0.1
        match_corr = abs(dev_corr) < tol
        match_wrong = abs(dev_wrong) < tol
        
        if match_corr and not match_wrong:
            status = "✓ correct"
            correct_count += 1
        elif match_wrong and not match_corr:
            status = "✗ wrong"
            wrong_count += 1
        elif match_corr and match_wrong:
            status = "~ both"
            correct_count += 1  # count as correct
        else:
            status = "? neither"
            neither_count += 1
        
        print("{:<6} {:<10.2f} {:<10.2f} {:<12.2f} {:<12.2f} {:<12.2f} {:<8} {:<+8.2f} {:<+8.2f}".format(
            metal, dH, dS, dG_print, dG_corr, dG_wrong, status, dev_corr, dev_wrong))
    
    print("\n" + "=" * 80)
    print("统计结果")
    print("=" * 80)
    print(f"总金属数:     {len(DATA)}")
    print(f"符合正确公式:  {correct_count}  (ΔG = ΔH − T·ΔS)")
    print(f"符合错符号:    {wrong_count}  (ΔG = ΔH + T·ΔS)")
    print(f"都不符合:      {neither_count}")
    print(f"\n结论: {correct_count}/{len(DATA)} 自洽，{wrong_count}/{len(DATA)} 符号错误，{neither_count}/{len(DATA)} 异常")
    
    # Check Liu2022 cross-reference
    print("\n" + "=" * 80)
    print("Liu2022 LI 列交叉核对（原文已报告）")
    print("=" * 80)
    liu2022_li = {
        "La": -10.28,
        "Nd": -17.31,
        "Lu": -37.18,
    }
    for metal, ref_g in liu2022_li.items():
        for m, dH, dS, _ in DATA:
            if m == metal:
                dS_kJ = dS / 1000.0
                dG_corr = dH - T * dS_kJ
                dev = ref_g - dG_corr
                print(f"  {metal}: Liu2022 LI ΔG = {ref_g:.2f}, 本文重算 = {dG_corr:.2f}, 偏差 = {dev:+.2f} kJ/mol")
    
    return {
        "correct": correct_count,
        "wrong": wrong_count,
        "neither": neither_count,
        "total": len(DATA)
    }

if __name__ == "__main__":
    main()
