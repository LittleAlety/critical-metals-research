import pandas as pd
import numpy as np
import json
import sys

# Read D16 xlsx
xlsx_path = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\datasets\raw\D16\au2c00122_si_002.xlsx"
print("Loading xlsx...")
xl = pd.ExcelFile(xlsx_path)
print("Sheets:", xl.sheet_names)

# Load training and validation sheets
df_train = pd.read_excel(xlsx_path, sheet_name='training set')
df_val = pd.read_excel(xlsx_path, sheet_name='validation set')

print(f"Training set: {len(df_train)} rows, columns: {list(df_train.columns)[:15]}...")
print(f"Validation set: {len(df_val)} rows")

# Combine
df_all = pd.concat([df_train, df_val], ignore_index=True)
df_all['_dataset'] = ['training']*len(df_train) + ['validation']*len(df_val)

# Sample 10 random rows
np.random.seed(42)  # Reproducible for audit trail
sample_idx = np.random.choice(df_all.index, size=10, replace=False)
sample = df_all.iloc[sample_idx].copy()

# Select key columns for comparison
key_cols = ['reference', 'Ln c.c./mM', 'log_D', 'acid c.c./M', 'temperature', 
            'ligand c.c./mM', 'volume ratio of solvent a', 'volume ratio of solvent b',
            'solvent a', 'solvent b', 'ECFP-1']

# Rename for clarity
sample_out = sample[['_dataset'] + [c for c in key_cols if c in df_all.columns]].copy()
sample_out['_original_row_index'] = sample_idx

print("\n=== 10 Random D16 Samples ===")
for i, row in sample_out.iterrows():
    print(f"\nRow {i}:")
    for col in sample_out.columns:
        print(f"  {col}: {row[col]}")

# Also load PAIRS_REBUILT and check coverage
pairs = pd.read_csv(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c211\PAIRS_REBUILT.csv")
print(f"\nPAIRS_REBUILT: {len(pairs)} pairs")
print(f"Columns: {list(pairs.columns)}")

# Check if sample rows appear in pairs
measurement_ids = set(pairs['measurement_id_A']).union(set(pairs['measurement_id_B']))
print(f"Unique measurement IDs in PAIRS: {len(measurement_ids)}")

# For each sampled row, check if it appears in any pair
for i, row in sample.iterrows():
    ref = row.get('reference', 'N/A')
    ln_cc = row.get('Ln c.c./mM', 'N/A')
    logd = row.get('log_D', 'N/A')
    print(f"Row {i}: ref={ref}, Ln={ln_cc}, logD={logd}")
