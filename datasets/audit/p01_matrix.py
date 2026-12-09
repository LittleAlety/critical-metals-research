#!/usr/bin/env python3
"""P01: Create LITERATURE_MATRIX from existing data"""
import json, csv
from pathlib import Path

OUT = Path("F:/偷偷做点东西/Critical-Metals-Research-v0.2/outputs/p01")

# Load literature database
papers = []
with open(OUT / 'LITERATURE_DATABASE.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        papers.append(row)

# Create matrix: papers x features
matrix_rows = []
for p in papers:
    matrix_rows.append({
        'paper_id': p['paper_id'][:20],
        'year': p['year'],
        'journal': p['journal'][:30],
        'direction': p.get('search_direction', 'unknown'),
        'research_type': p['research_type'],
        'has_fulltext': 'YES' if p['access_status'] == 'OA_FULL' else 'NO',
        'doi_available': 'YES' if p['doi'] else 'NO'
    })

with open(OUT / 'LITERATURE_MATRIX.csv', 'w', encoding='utf-8', newline='') as f:
    if matrix_rows:
        writer = csv.DictWriter(f, fieldnames=matrix_rows[0].keys())
        writer.writeheader()
        writer.writerows(matrix_rows)

print(f"LITERATURE_MATRIX.csv: {len(matrix_rows)} rows")

# List all deliverables
print("\nP01 deliverables:")
for f in sorted(OUT.glob("*")):
    if f.name != '.gitkeep' and f.suffix in ['.md', '.csv', '.json']:
        print(f"  {f.name}: {f.stat().st_size} bytes")
