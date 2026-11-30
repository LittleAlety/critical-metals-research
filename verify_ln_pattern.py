import pandas as pd

print("=" * 70)
print("VERIFY: Ln c.c./mM = 0.0 is source-level unreported encoding")
print("=" * 70)

# Load D16
xlsx = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\datasets\raw\D16\au2c00122_si_002.xlsx"
df_train = pd.read_excel(xlsx, sheet_name='training set')
df_val = pd.read_excel(xlsx, sheet_name='validation set')
df = pd.concat([df_train, df_val], ignore_index=True)

print(f"\n--- Ln c.c./mM distribution ---")
ln_counts = df['Ln c.c./mM'].value_counts().sort_index()
print(ln_counts)

print(f"\n--- Sources with Ln c.c./mM = 0 ---")
ref_ln = df.groupby('reference')['Ln c.c./mM'].apply(lambda x: (x == 0).sum() / len(x) * 100)
for ref, pct in ref_ln.items():
    if pct == 100:
        total = len(df[df['reference'] == ref])
        print(f"  ref={ref}: {pct:.0f}% zeros ({total} rows)")

print(f"\n--- Total sources ---")
print(f"Total sources: {df['reference'].nunique()}")
print(f"Sources with 100% Ln=0: {sum(1 for p in ref_ln if p == 100)}")

# Verify ref=5 specifically
ref5 = df[df['reference'] == 5]
print(f"\n--- Ref 5 verification ---")
print(f"Total rows: {len(ref5)}")
print(f"Ln c.c./mM = 0: {(ref5['Ln c.c./mM'] == 0).sum()}")
print(f"Ln c.c./mM unique: {ref5['Ln c.c./mM'].unique()}")
