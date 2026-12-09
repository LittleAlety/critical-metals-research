import sys
sys.stdout.reconfigure(encoding='utf-8')

import csv
import math

# Load Liu2020 LI data
liu_data = {}
with open(r'F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_C\raw\tables\liu2022_table1_D_condition_aware.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row['ligand'] == 'LI':
            liu_data[row['metal']] = float(row['D'])

# Load Mowafy2014 DMDODGA data
mow_data = {}
with open(r'F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_C\raw\tables\mowafy2014_table1_D_transcribed.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row['normalized_ligand'] == 'DMDODGA':
            mow_data[row['metal']] = float(row['D'])

print("=== SOURCE DATA ===")
print(f"Liu2020 LI metals: {sorted(liu_data.keys())}")
print(f"Mowafy2014 DMDODGA metals: {sorted(mow_data.keys())}")

common_metals = sorted(set(liu_data.keys()) & set(mow_data.keys()))
print(f"Common metals: {common_metals}")

# Table 1: Per-metal D and ratios
print("\n=== TABLE 1: PER-METAL D AND RATIOS ===")
print(f"{'Metal':<6} {'D_Liu':>8} {'D_Mow':>8} {'Ratio A/B':>10} {'logD_Liu':>10} {'logD_Mow':>10} {'ΔlogD':>10}")
ratios = []
for metal in common_metals:
    d_liu = liu_data[metal]
    d_mow = mow_data[metal]
    ratio = d_liu / d_mow
    logd_liu = math.log10(d_liu)
    logd_mow = math.log10(d_mow)
    delta_logd = logd_liu - logd_mow
    ratios.append(ratio)
    print(f"{metal:<6} {d_liu:>8.2f} {d_mow:>8.2f} {ratio:>10.4f} {logd_liu:>10.4f} {logd_mow:>10.4f} {delta_logd:>10.4f}")

print(f"\nRatio range: {min(ratios):.1f}x ~ {max(ratios):.1f}x")
print(f"Ratio span: {math.log10(max(ratios)/min(ratios)):.1f} orders of magnitude")

# Table 2: Separation factors
print("\n=== TABLE 2: SEPARATION FACTORS ===")
pairs = [
    ('Lu', 'La'),
    ('Nd', 'Dy'),
    ('Lu', 'Nd'),
    ('Sm', 'Nd'),
    ('Gd', 'Eu'),
    ('Dy', 'Nd'),
    ('Er', 'Dy')
]

sf_ratios = []
print(f"{'Pair':<8} {'SF_Liu':>10} {'SF_Mow':>10} {'SF_ratio':>10} {'A/B abs hi':>12} {'A/B abs lo':>12} {'Direction':>10}")
for heavy, light in pairs:
    sf_liu = liu_data[heavy] / liu_data[light]
    sf_mow = mow_data[heavy] / mow_data[light]
    sf_ratio = sf_liu / sf_mow
    abs_ratio_hi = liu_data[heavy] / mow_data[heavy]
    abs_ratio_lo = liu_data[light] / mow_data[light]
    
    # Direction: which metal has higher D?
    liu_dir = f"{heavy}>{light}" if liu_data[heavy] > liu_data[light] else f"{light}>{heavy}"
    mow_dir = f"{heavy}>{light}" if mow_data[heavy] > mow_data[light] else f"{light}>{heavy}"
    direction_same = (liu_data[heavy] > liu_data[light]) == (mow_data[heavy] > mow_data[light])
    
    sf_ratios.append(sf_ratio)
    print(f"{heavy}/{light:<6} {sf_liu:>10.4f} {sf_mow:>10.4f} {sf_ratio:>10.4f} {abs_ratio_hi:>12.4f} {abs_ratio_lo:>12.4f} {'✓' if direction_same else '✗':>10}")

print(f"\nSF ratio range: {min(sf_ratios):.2f}x ~ {max(sf_ratios):.2f}x")
print(f"SF ratio median: {sorted(sf_ratios)[len(sf_ratios)//2]:.2f}x")

# Verify specific claims
print("\n=== VERIFICATION OF SPECIFIC CLAIMS ===")
print(f"1. 7/7 direction consistent: {all((liu_data[h] > liu_data[l]) == (mow_data[h] > mow_data[l]) for h, l in pairs)}")

# Lu/La specific
lu_la_liu = liu_data['Lu'] / liu_data['La']
lu_la_mow = mow_data['Lu'] / mow_data['La']
print(f"2. Lu/La SF: Liu={lu_la_liu:.2f}, Mow={lu_la_mow:.2f}, ratio={lu_la_liu/lu_la_mow:.1f}x")
print(f"   Max absolute D ratio: {max(ratios):.1f}x (Lu)")
print(f"   Is SF ratio > max abs D ratio? {lu_la_liu/lu_la_mow > max(ratios)}")

# Median absolute D ratio
sorted_ratios = sorted(ratios)
median_ratio = sorted_ratios[len(sorted_ratios)//2]
print(f"3. Median absolute D ratio: {median_ratio:.2f}x")

# Median SF ratio
sorted_sf = sorted(sf_ratios)
median_sf = sorted_sf[len(sorted_sf)//2]
print(f"4. Median SF ratio: {median_sf:.2f}x")
