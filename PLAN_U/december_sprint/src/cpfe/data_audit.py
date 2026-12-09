"""CSV structural checks. Passing these checks is not scientific validation."""
from __future__ import annotations
import csv
from pathlib import Path

REQUIRED = {
 "absolute_d.csv": {"record_id","source_id","experiment_id","metal","D_value","D_type","data_status","page"},
 "separation_factor.csv": {"record_id","source_id","experiment_id","metal_numerator","metal_denominator","SF_value","data_status","page"},
 "aqueous_implied.csv": {"record_id","source_id","experiment_id","metal","feed_M_aq","phase_ratio_org_aq","D_value","Caq_implied_M","derivation_formula"},
 "measurement_method.csv": {"experiment_id","instrument","reported_range_text","LOD_value","LOQ_value","dilution_factor"}
}


def validate_csv(path: Path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        headers = set(reader.fieldnames or [])
        missing = sorted(REQUIRED.get(path.name, set()) - headers)
        rows = list(reader)
    errors = [f"missing required columns: {missing}"] if missing else []
    for i, row in enumerate(rows, start=2):
        if "record_id" in headers and not row.get("record_id"):
            errors.append(f"row {i}: blank record_id")
        if "data_status" in headers and row.get("data_status") not in {
            "observed","digitized","derived","simulated",""
        }:
            errors.append(f"row {i}: invalid data_status={row.get('data_status')}")
    return {"path": str(path), "n_rows": len(rows), "errors": errors, "ok": not errors}


def validate_directory(directory: Path):
    return [validate_csv(p) for name in REQUIRED if (p := directory / name).exists()]
