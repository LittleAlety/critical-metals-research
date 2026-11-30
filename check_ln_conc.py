import pandas as pd
import numpy as np

print("=" * 70)
print("CRITICAL CHECK: Ln c.c./mM = 0.0 in ref=5")
print("=" * 70)

# Load D16
xlsx = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\datasets\raw\D16\au2c00122_si_002.xlsx"
df_train = pd.read_excel(xlsx, sheet_name='training set')
df_val = pd.read_excel(xlsx, sheet_name='validation set')
df = pd.concat([df_train, df_val], ignore_index=True)

# Check ref=5
ref5 = df[df['reference'] == 5]
print(f"\nRef 5 total rows: {len(ref5)}")
print(f"Ln c.c./mM values: {ref5['Ln c.c./mM'].unique()}")
print(f"Ln c.c./mM value counts:")
print(ref5['Ln c.c./mM'].value_counts())

# Check what log_D values look like
print(f"\n--- log_D statistics for ref=5 ---")
print(f"log_D range: {ref5['log_D'].min():.4f} to {ref5['log_D'].max():.4f}")
print(f"log_D mean: {ref5['log_D'].mean():.4f}")
print(f"log_D median: {ref5['log_D'].median():.4f}")

# Check if log_D is negative (which would indicate D < 1, typical for extraction)
print(f"\nlog_D < 0: {(ref5['log_D'] < 0).sum()} / {len(ref5)}")
print(f"log_D > 0: {(ref5['log_D'] > 0).sum()} / {len(ref5)}")

# Check other references for comparison
print(f"\n--- Comparison with other references ---")
for ref in [1, 2, 3, 4, 5, 6]:
    sub = df[df['reference'] == ref]
    if len(sub) > 0:
        ln_vals = sub['Ln c.c./mM'].unique()
        print(f"Ref {ref}: Ln c.c./mM = {ln_vals[:5]}... ({len(ln_vals)} unique)")

# Check the metal column
print(f"\n--- Metal identification ---")
print(f"Ref 5 Atomic Number_metal values: {ref5['Atomic Number_metal '].unique()}")
print(f"Atomic numbers: {sorted(ref5['Atomic Number_metal '].unique())}")

# Map atomic numbers to elements
atomic_to_metal = {57: 'La', 58: 'Ce', 59: 'Pr', 60: 'Nd', 62: 'Sm', 
                   63: 'Eu', 64: 'Gd', 65: 'Tb', 66: 'Dy', 67: 'Ho',
                   68: 'Er', 69: 'Tm', 70: 'Yb', 71: 'Lu'}
ref5['metal'] = ref5['Atomic Number_metal '].map(atomic_to_metal)
print(f"\nRef 5 metals: {sorted(ref5['metal'].unique())}")

# Check if log_D varies by metal
print(f"\n--- log_D by metal in ref=5 ---")
for metal in sorted(ref5['metal'].unique()):
    sub = ref5[ref5['metal'] == metal]
    print(f"{metal}: log_D = {sub['log_D'].iloc[0]:.6f} (n={len(sub)})")

print("\n" + "=" * 70)
print("INTERPRETATION")
print("=" * 70)
print("""
If Ln c.c./mM = 0.0, this means:
1. These are NOT metal-ligand extraction data
2. log_D likely represents solvent background or acid blank
3. The "14 metal pairs" comparison is comparing solvent backgrounds, not selectivities
4. The +4 log unit difference is likely due to solvent composition differences between the two ligands
5. This does NOT support H1 (ether effect on metal selectivity)
""")
