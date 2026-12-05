# PLAN U 2.0 — Evidence Discovery Package

**Version:** 0.1.0  
**Discovery date:** 2026-12-05  
**Scope:** dry-lab literature discovery, evidence triage, reproducible data extraction templates.  
**Repository mutation:** none. This package is local; it has not been pushed to GitHub.

## Contents
- Curated source register with DOI/URLs, data availability and caveats.
- Structured tables transcribed from accessible primary-paper HTML/PDF tables.
- A secondary-review dataset explicitly segregated from primary observations.
- Orthogonal evidence availability matrix.
- Figure/SI digitization queue and UT07 natural-intervention audit.
- Agent task cards, extraction schema, validation and hash scripts.
- SHA256 manifest.

## Important scientific rule

This is **not** a merged model-ready dataset. It is an evidence-discovery package. Sources differ in ligand, aqueous medium, phase ratio, feed composition, temperature, analytical method and definition of D. Do not pool records until conditions and source independence are verified.

## First run

```bash
python scripts/validate_package.py
python scripts/hash_manifest.py --root . --output outputs/package_files.sha256
```

Optional D conversion:

```bash
python scripts/derive_D_from_extraction_fraction.py --fraction 0.95 --A-over-O 1.0
```

For a single equilibrium two-phase contact, if E is the fraction of aqueous-feed metal transferred to organic and A/O = V_aq/V_org:

`D = (E/(1-E)) * (A/O)`

Use only when the extraction percentage has that exact definition and no precipitation, sampling loss, entrainment, volume change, non-equilibrium or third phase is present. The script calculates; it does not validate those assumptions.

## Data classes

- `reported_table_value`: directly transcribed from a source table.
- `reported_estimated_parameter`: fitted/estimated model parameter reported by authors.
- `secondary_review_summary`: review-level value, not primary data.
- `figure_digitization_candidate`: not yet digitized.
- `literature_only_until_fulltext_digitized`: abstract/metadata only.
- `orthogonal_measurement`: structural/spectroscopic/thermodynamic constraint.

## No fabricated data

Blank values remain blank. ND is not zero. Rounded values remain rounded. Figure data not digitized are not numerical points. No inaccessible supplementary file is represented as downloaded.
