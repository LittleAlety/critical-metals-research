import pandas as pd

print("=" * 70)
print("TASK D: Third confounding factor - acid type?")
print("=" * 70)

# Load D16
xlsx = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\datasets\raw\D16\au2c00122_si_002.xlsx"
df_train = pd.read_excel(xlsx, sheet_name='training set')
df_val = pd.read_excel(xlsx, sheet_name='validation set')
df = pd.concat([df_train, df_val], ignore_index=True)

# Check ref=5
ref5 = df[df['reference'] == 5]
print(f"\nRef 5 acid c.c./M: {ref5['acid c.c./M'].unique()}")
print(f"Ref 5 acid type column: {'acid type' in ref5.columns or 'acid_type' in ref5.columns}")

# Check what acid-related columns exist
acid_cols = [c for c in ref5.columns if 'acid' in c.lower()]
print(f"\nAcid-related columns: {acid_cols}")

# Check if there's any acid type info
for col in acid_cols:
    if col in ref5.columns:
        unique_vals = ref5[col].unique()
        print(f"  {col}: {unique_vals}")

# Check C210 findings about acid type
print("\n" + "=" * 70)
print("C210 finding: acid type is ABSENT_STRUCTURAL")
print("=" * 70)
print("""
From SCHEMA_SEMANTICS_AUDIT.md §7:
  | *(不存在)* | 酸类型 | — | `acid_type` | 否 | ABSENT_STRUCTURAL（做法正确） |

This means the SI does NOT have an acid type column.
All 1202 rows have acid_type = "NOT_SPECIFIED_IN_SI".
""")

# Verify in ref=5
print("Ref 5 acid type values:")
if 'acid_type' in ref5.columns:
    print(f"  acid_type: {ref5['acid_type'].unique()}")
else:
    print("  acid_type column NOT FOUND in D16")

print("\n" + "=" * 70)
print("CONCLUSION")
print("=" * 70)
print("""
Yes, acid type is a THIRD confounding factor:
1. Both ligands have acid_M = 4.0 (same concentration)
2. But acid TYPE is unknown (NOT_SPECIFIED_IN_SI)
3. This means we don't know if it's HNO3, HCl, or other acid
4. Different acids can have different effects on extraction

This is documented in C210 as ABSENT_STRUCTURAL.
The L-A report does NOT mention this third confounder.
""")
