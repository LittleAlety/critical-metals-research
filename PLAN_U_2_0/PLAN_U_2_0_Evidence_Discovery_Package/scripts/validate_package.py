#!/usr/bin/env python3
import csv
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
required = [
    "data/source_registry.csv","data/evidence_availability_matrix.csv","data/digitization_queue.csv",
    "data/ut07_intervention_audit.csv",
    "data/curated/turgeon_2023_table1_equilibrium_constants.csv",
    "data/curated/petraglia_2026_table12_D_SF.csv",
    "data/curated/allahkarami_2022_table4_cyanex572_pH.csv",
    "data/curated/belfqueh_2024_table3_loading_capacity.csv"
]
errors=[]
for rel in required:
    path=ROOT/rel
    if not path.exists():
        errors.append(f"missing {rel}"); continue
    with path.open(newline="",encoding="utf-8-sig") as f:
        rows=list(csv.DictReader(f))
    if not rows: errors.append(f"empty {rel}")
    print(f"{rel}: {len(rows)} rows")
if errors:
    print("FAIL"); print("\n".join(errors)); raise SystemExit(1)
print("PASS: required package tables exist and are non-empty.")
