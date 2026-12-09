import sys
sys.stdout.reconfigure(encoding='utf-8')

import csv
import numpy as np
from collections import defaultdict

# ========================================
# H02: Branching position effect analysis
# ========================================

print("=== H02: Same Molecular Formula Group Analysis ===")
print("Loading Stamberga 2020 Table 1 data...")

# Load Stamberga data
stamberga_data = []
with open(r'F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_E\g12_stamberga2020\stamberga2020_table1_15_DGA.csv', 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    for row in reader:
        entry = {
            'no': row['no'],
            'abbrev': row['abbrev'] if row['abbrev'] else f"L{row['no']}",
            'N_N': row['N_N_substituent'],
            'Nprime_Nprime': row['Nprime_Nprime_substituent'],
            'branching_position': row['branching_position'],
            'D_La': float(row['D_La']) if row['D_La'] else None,
            'D_Sm': float(row['D_Sm']) if row['D_Sm'] else None,
            'SF_Sm_La': float(row['SF_Sm_La']) if row['SF_Sm_La'] else None,
            'D_Pr': float(row['D_Pr']) if row['D_Pr'] else None,
            'D_Nd': float(row['D_Nd']) if row['D_Nd'] else None,
            'SF_Nd_Pr': float(row['SF_Nd_Pr']) if row['SF_Nd_Pr'] else None,
        }
        stamberga_data.append(entry)

print(f"Loaded {len(stamberga_data)} ligands")

# Analyze molecular composition
print("\n=== Molecular Composition Analysis ===")

for entry in stamberga_data:
    # Parse substituents
    n_n = entry['N_N']
    n_prime = entry['Nprime_Nprime']
    
    # Count carbons (approximate)
    c_count = 0
    for sub in [n_n, n_prime]:
        if 'methyl' in sub.lower():
            c_count += 1
        elif 'ethyl' in sub.lower():
            c_count += 2
        elif 'propyl' in sub.lower():
            c_count += 3
        elif 'octyl' in sub.lower():
            c_count += 8
        elif 'butyl' in sub.lower():
            c_count += 4
        elif 'hexyl' in sub.lower():
            c_count += 6
        elif 'decyl' in sub.lower():
            c_count += 10
    
    entry['approx_c'] = c_count
    print(f"  {entry['abbrev'] or entry['no']:6s}: N-N={n_n:20s}, N'-N'={n_prime:20s}, C≈{c_count:2d}, branch={entry['branching_position']:6s}")

# Find groups with same molecular formula (same C, same N, same branching concept)
print("\n=== Same Formula Group Identification ===")

# Groups based on substituent type patterns
groups = []

# Group 1: Methyl + C8 (TEHDGA-like)
group1 = [e for e in stamberga_data if ('methyl' in e['N_N'].lower() or 'methyl' in e['Nprime_Nprime'].lower()) and ('octyl' in e['N_N'].lower() or 'octyl' in e['Nprime_Nprime'].lower())]
if group1:
    groups.append(('Methyl+Octyl', group1))

# Group 2: Octyl + Octyl (TODGA-like)
group2 = [e for e in stamberga_data if ('octyl' in e['N_N'].lower() and 'octyl' in e['Nprime_Nprime'].lower())]
if group2:
    groups.append(('Octyl+Octyl', group2))

# Group 3: Mixed alkyl groups (2-ethylhexyl variants)
group3 = [e for e in stamberga_data if '2-ethylhexyl' in e['N_N'].lower() or '2-ethylhexyl' in e['Nprime_Nprime'].lower()]
if group3:
    groups.append(('2-ethylhexyl variants', group3))

# Group 4: Octyl + C10 (longer chain)
group4 = [e for e in stamberga_data if 'octyl' in e['N_N'].lower() and ('decyl' in e['Nprime_Nprime'].lower() or 'decyl' in e['Nprime_Nprime'].lower())]
if group4:
    groups.append(('Octyl+Decyl', group4))

print(f"Identified {len(groups)} groups")

# Analyze SF within each group
print("\n=== SF Analysis Within Groups ===")

results = []
for group_name, group in groups:
    print(f"\n{group_name}: {len(group)} ligands")
    if len(group) < 2:
        print(f"  Skipped (only {len(group)} member)")
        continue
    
    # Calculate SF ranges
    sf_sm_la = [e['SF_Sm_La'] for e in group if e['SF_Sm_La']]
    sf_nd_pr = [e['SF_Nd_Pr'] for e in group if e['SF_Nd_Pr']]
    
    if sf_sm_la:
        min_sf, max_sf = min(sf_sm_la), max(sf_sm_la)
        ratio = max_sf / min_sf if min_sf > 0 else None
        direction = "inconsistent" if ratio and ratio > 2 else "consistent"
        print(f"  SF_Sm_La: min={min_sf:.1f}, max={max_sf:.1f}, ratio={ratio:.2f}x" if ratio else "  SF_Sm_La: N/A")
        
        results.append({
            'group': group_name,
            'n': len(group),
            'sf_type': 'SF_Sm_La',
            'min': min_sf,
            'max': max_sf,
            'ratio': ratio,
            'direction_consistency': direction
        })
    
    if sf_nd_pr:
        min_sf, max_sf = min(sf_nd_pr), max(sf_nd_pr)
        ratio = max_sf / min_sf if min_sf > 0 else None
        direction = "inconsistent" if ratio and ratio > 2 else "consistent"
        print(f"  SF_Nd_Pr: min={min_sf:.1f}, max={max_sf:.1f}, ratio={ratio:.2f}x" if ratio else "  SF_Nd_Pr: N/A")
        
        results.append({
            'group': group_name,
            'n': len(group),
            'sf_type': 'SF_Nd_Pr',
            'min': min_sf,
            'max': max_sf,
            'ratio': ratio,
            'direction_consistency': direction
        })

# ========================================
# Check specific branching position hypothesis
# ========================================
print("\n=== H02 Hypothesis: Branching Position Effect ===")
print("Hypothesis: 'Branching closer to amide N → stronger HREE suppression'")

# Ligands 4, 5, 6: Methyl + C8 with different branching positions (β, δ, ε)
branching_ligands = [e for e in stamberga_data if e['no'] in ['4', '5', '6']]
print(f"\nBranching series (Ligands 4-6): {len(branching_ligands)} entries")

for e in branching_ligands:
    print(f"  {e['no']:2s}: {e['Nprime_Nprime']:25s} branch={e['branching_position']:4s}, SF_Sm_La={e['SF_Sm_La']:.1f}, SF_Nd_Pr={e['SF_Nd_Pr']:.1f}")

# Check if SF_Sm_La decreases with branching position
if len(branching_ligands) == 3:
    sfs = [(e['no'], e['branching_position'], e['SF_Sm_La']) for e in branching_ligands if e['SF_Sm_La']]
    sfs.sort(key=lambda x: x[0])  # Sort by ligand number
    
    print("\nSF_Sm_La trend:")
    for no, pos, sf in sfs:
        print(f"  L{no} (branch {pos}): SF={sf:.1f}")
    
    # Check monotonicity
    sf_values = [sf for _, _, sf in sfs]
    is_monotonic = all(sf_values[i] >= sf_values[i+1] for i in range(len(sf_values)-1))
    print(f"\nMonotonically decreasing (β→δ→ε)? {is_monotonic}")
    
    # Compare to PC03/DEC-875 conclusion
    print("\n=== Comparison to PC03/DEC-875 ===")
    print("PC03/DEC-875: '三种支化形式效应方向不一致'")
    print(f"Current analysis: SF_Sm_La {'decreases' if is_monotonic else 'does NOT decrease monotonically'} from β to ε")
    
    if is_monotonic:
        print("  → Direction consistent with hypothesis (closer branching → lower SF)")
    else:
        print("  → Direction NOT consistent with hypothesis")

# Save results
print("\n=== Saving H02 Results ===")

with open(r'F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_U\december_sprint\outputs\U034\h02_same_formula_groups.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['group_name', 'ligand_count', 'sf_type', 'sf_min', 'sf_max', 'sf_ratio', 'direction_consistency'])
    for r in results:
        writer.writerow([r['group'], r['n'], r['sf_type'], r['min'], r['max'], r['ratio'], r['direction_consistency']])

print("Saved: h02_same_formula_groups.csv")

# Generate report
print("\n=== H02 Report ===")
print(f"Total groups analyzed: {len(results)}")
print(f"Groups with consistent direction (ratio < 2x): {sum(1 for r in results if r['direction_consistency'] == 'consistent')}")
print(f"Groups with inconsistent direction (ratio >= 2x): {sum(1 for r in results if r['direction_consistency'] == 'inconsistent')}")

# Summary for H02 hypothesis
print("\n=== H02 Hypothesis Verdict ===")
branching_consistent = is_monotonic if len(branching_ligands) == 3 else False
if branching_consistent:
    print("VERDICT: Within the Methyl+C8 series (L4-L6), SF decreases monotonically from β→δ→ε.")
    print("  → This SUPPORTS the hypothesis that 'closer branching → stronger HREE suppression'")
    print("  → However, this is only 1 series (n=3), insufficient for generalization")
else:
    print("VERDICT: SF does NOT decrease monotonically with branching position.")
    print("  → This CONTRADICTS the hypothesis")
    print("  → H02: UNVERIFIED (requires more data)")
