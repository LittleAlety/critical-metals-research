import sys
sys.stdout.reconfigure(encoding='utf-8')

import csv

# Load Stamberga data
stamberga = {}
with open(r'F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_E\g12_stamberga2020\stamberga2020_table1_15_DGA.csv', 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    for row in reader:
        stamberga[row['no']] = {
            'abbrev': row['abbrev'] if row['abbrev'] else f"L{row['no']}",
            'N_N': row['N_N_substituent'],
            'Nprime_Nprime': row['Nprime_Nprime_substituent'],
            'branching': row['branching_position'],
            'D_La': float(row['D_La']) if row['D_La'] else None,
            'D_Sm': float(row['D_Sm']) if row['D_Sm'] else None,
            'SF_Sm_La': float(row['SF_Sm_La']) if row['SF_Sm_La'] else None,
            'D_Pr': float(row['D_Pr']) if row['D_Pr'] else None,
            'D_Nd': float(row['D_Nd']) if row['D_Nd'] else None,
            'SF_Nd_Pr': float(row['SF_Nd_Pr']) if row['SF_Nd_Pr'] else None,
        }

print("=== H02 δ/ε Pair Verification ===")

# Group A: Methyl anchor, δ=L5, ε=L6
print("\nGroup A (Methyl anchor):")
print(f"  L5 (δ): {stamberga['5']}")
print(f"  L6 (ε): {stamberga['6']}")

l5 = stamberga['5']
l6 = stamberga['6']

# Verify SF_Sm_La
sf_sm_la_delta = l5['SF_Sm_La']
sf_sm_la_epsilon = l6['SF_Sm_La']
ratio_sm_la = sf_sm_la_epsilon / sf_sm_la_delta

# Verify SF_Nd_Pr
sf_nd_pr_delta = l5['SF_Nd_Pr']
sf_nd_pr_epsilon = l6['SF_Nd_Pr']
ratio_nd_pr = sf_nd_pr_epsilon / sf_nd_pr_delta

print(f"\n  SF_Sm/La: δ={sf_sm_la_delta}, ε={sf_sm_la_epsilon}, ε/δ={ratio_sm_la:.3f}")
print(f"  SF_Nd/Pr: δ={sf_nd_pr_delta}, ε={sf_nd_pr_epsilon}, ε/δ={ratio_nd_pr:.3f}")

# Check internal consistency
consistent_a = (ratio_sm_la < 1) == (ratio_nd_pr < 1)
print(f"  Internal consistency: {'YES' if consistent_a else 'NO (contradictory)'}")

# Group B: n-octyl anchor, δ=L14, ε=L15
print("\nGroup B (n-octyl anchor):")
print(f"  L14 (δ): {stamberga['14']}")
print(f"  L15 (ε): {stamberga['15']}")

l14 = stamberga['14']
l15 = stamberga['15']

# Verify SF_Sm_La
sf_sm_la_delta_b = l14['SF_Sm_La']
sf_sm_la_epsilon_b = l15['SF_Sm_La']
ratio_sm_la_b = sf_sm_la_epsilon_b / sf_sm_la_delta_b

# Verify SF_Nd_Pr
sf_nd_pr_delta_b = l14['SF_Nd_Pr']
sf_nd_pr_epsilon_b = l15['SF_Nd_Pr']
ratio_nd_pr_b = sf_nd_pr_epsilon_b / sf_nd_pr_delta_b

print(f"\n  SF_Sm/La: δ={sf_sm_la_delta_b}, ε={sf_sm_la_epsilon_b}, ε/δ={ratio_sm_la_b:.3f}")
print(f"  SF_Nd/Pr: δ={sf_nd_pr_delta_b}, ε={sf_nd_pr_epsilon_b}, ε/δ={ratio_nd_pr_b:.3f}")

# Check internal consistency
consistent_b = (ratio_sm_la_b < 1) == (ratio_nd_pr_b < 1)
print(f"  Internal consistency: {'YES' if consistent_b else 'NO'}")

# Direction relative to H02
print(f"\n=== Direction vs H02 Hypothesis ===")
print("H02: 'closer branching → stronger HREE suppression' → SF should be LOWER for δ (closer) than ε (farther)")
print("→ Expected: ε/δ > 1 (ε has higher SF than δ)")
print()

print(f"Group A SF_Sm/La: ε/δ = {ratio_sm_la:.3f} {'>' if ratio_sm_la > 1 else '<'} 1 → {'OPPOSITE' if ratio_sm_la < 1 else 'consistent'} with H02")
print(f"Group A SF_Nd/Pr: ε/δ = {ratio_nd_pr:.3f} {'>' if ratio_nd_pr > 1 else '<'} 1 → {'OPPOSITE' if ratio_nd_pr < 1 else 'consistent'} with H02")
print()
print(f"Group B SF_Sm/La: ε/δ = {ratio_sm_la_b:.3f} {'>' if ratio_sm_la_b > 1 else '<'} 1 → {'OPPOSITE' if ratio_sm_la_b < 1 else 'consistent'} with H02")
print(f"Group B SF_Nd/Pr: ε/δ = {ratio_nd_pr_b:.3f} {'>' if ratio_nd_pr_b > 1 else '<'} 1 → {'OPPOSITE' if ratio_nd_pr_b < 1 else 'consistent'} with H02")

print("\n=== Verification Summary ===")
print(f"Group A (Methyl anchor): Internal consistency = {'YES' if consistent_a else 'NO'}")
print(f"  - SF_Sm/La: ε < δ (ratio {ratio_sm_la:.3f}) → {'ε has LOWER SF (opposite H02)' if ratio_sm_la < 1 else 'ε has HIGHER SF (consistent with H02)'}")
print(f"  - SF_Nd/Pr: ε {'>' if ratio_nd_pr > 1 else '<'} δ (ratio {ratio_nd_pr:.3f}) → {'contradicts Sm/La' if not consistent_a else 'consistent with Sm/La'}")
print()
print(f"Group B (n-octyl anchor): Internal consistency = {'YES' if consistent_b else 'NO'}")
print(f"  - Both SF ratios < 1 → ε has LOWER SF than δ in both cases")
print(f"  - Direction: {'OPPOSITE to H02 (ε farther but has lower SF)' if ratio_sm_la_b < 1 and ratio_nd_pr_b < 1 else '?'}")

print("\n=== Carbon Count Check ===")
# 4-butyldecyl = C14, 5,9-dimethyldecyl = C12
print("L5 (δ): 4-butyldecyl → C14")
print("L6 (ε): 5,9-dimethyldecyl → C12")
print("ΔC = 2")
print()
print("L14 (δ): n-octyl + 4-butyldecyl → C8 + C14 = C22")
print("L15 (ε): n-octyl + 5,9-dimethyldecyl → C8 + C12 = C20") 
print("ΔC = 2")
print()
print("Both pairs have ΔC = 2, not equal carbon.")
